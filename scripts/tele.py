"""Films, séries et documentaires de la semaine à la télé qui collent aux goûts de Jérémy, pour la partie « À la télé » de Suivi Médias.

Usage : python3 scripts/tele.py <sortie.json> [--tout] [--garder "Titre exact|note|raison sans spoil" ...]

Tout est automatique, sans fiche à écrire :
  1. programme TV d'environ 6 jours : fichier XMLTV public sur GitHub (heures UTC, converties en heure de Paris) ;
  2. identifiant IMDb de chaque film : Wikidata, par réalisateur puis titre ;
  3. note et votes : title.ratings de datasets.imdbws.com ;
  4. note de reco : même calcul que les films de recos.md (noter_films_livres.py), moins les films déjà vus ou écartés.
Séries : seulement celles qui démarrent en soirée (saison 1, épisode 1) et qu'il n'a jamais vues, ou la nouvelle saison d'une série qu'il suit ;
note calculée comme dans noter_series.py, familles tirées des genres Wikidata.
Documentaires : pas de note publique fiable, donc choisis à la main avec --garder (3 au plus, séries comprises).
--tout affiche aussi ce qui n'est pas retenu et les documentaires du soir.
Un film à ne pas proposer : une ligne dans data/tv/ecartes.tsv (id IMDb, titre, raison).
"""
import collections
import datetime
import gzip
import io
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

import numpy as np

import noter_films_livres as nfl
import noter_series as nse
from cine import norm as _norm, slug
from noter_series import fr, lignes, note_actuelle
from recos_md import MD, parse
from suivi import FICHIER

GUIDE = "https://raw.githubusercontent.com/Catch-up-TV-and-More/xmltv/master/tv_guide_fr.xml"
NOTES_IMDB = "https://datasets.imdbws.com/title.ratings.tsv.gz"
WIKIDATA = "https://query.wikidata.org/sparql"
ECARTES = "data/tv/ecartes.tsv"
FAMILLES_SERIES = "data/tv/familles_series.tsv"  # corrige Wikidata, surtout « proc » (une affaire par épisode), qu'il ne signale pas
PARIS = ZoneInfo("Europe/Paris")
# Chaînes gratuites de la TNT, plus Canal+ (dans son abonnement)
CHAINES = ["TF1", "France 2", "France 3", "Canal+", "France 5", "M6", "Arte", "La Chaîne Parlementaire", "W9", "TMC", "TFX", "NOVO19", "T18",
           "Gulli", "CSTAR", "France 4", "TF1 Séries Films", "L'Equipe", "6ter", "RMC Story", "RMC Découverte", "Chérie 25"]
SEUIL, MAXI, VOTES = 7, 8, 5000  # note de reco minimale, nombre de films affichés, votes IMDb minimum
MAXI_SERIES, VOTES_SERIE = 3, 1000
FAMILLES = [("polici", "enq"), ("crime", "crime"), ("criminel", "crime"), ("thriller", "thriller"), ("science-fiction", "sf"), ("mystère", "myst"), ("horreur", "horreur"),
            ("fantasy", "fantasy"), ("historique", "costume"), ("espionnage", "espion"), ("judiciaire", "jur"), ("médica", "med"), ("comédie", "com"),
            ("sitcom", "com"), ("super-héros", "super"), ("adolescen", "teen"), ("dram", "drame"), ("animation", "anim")]
ANCIEN = 1995  # avant cette année, ses notes sont 0,4 point sur 20 sous le calcul (79 films, 01/01/2027) : -0,5 sur 10
TROP_VIEUX = 1960  # « film des années 50, non, pas du tout » (01/01/2027)
GENRES = [("comédie policière", "Comédie policière"), ("comédie horrifique", "Comédie horrifique"), ("comédie romantique", "Comédie romantique"),
          ("comédie dramatique", "Comédie dramatique"), ("polici", "Policier"), ("crime", "Policier"), ("thriller", "Thriller"), ("science-fiction", "Science-Fiction"),
          ("horreur", "Horreur"), ("fantastique", "Fantastique"), ("fantasy", "Fantasy"), ("biograph", "Biographie"), ("guerre", "Guerre"), ("western", "Western"),
          ("animation", "Animation"), ("musical", "Musical"), ("aventure", "Aventure"), ("action", "Action"), ("historique", "Historique"),
          ("dram", "Drame"), ("comédie", "Comédie"), ("romantique", "Romance")]


def norm(s):
    return _norm((s or "").replace("œ", "oe").replace("Œ", "Oe"))


def lire(url, **params):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "guide-tv/1.0"})
    return urllib.request.urlopen(req, timeout=120).read()


def heure(s):
    return datetime.datetime.strptime(s[:14], "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc).astimezone(PARIS)


def programme():
    """Diffusions à venir, hors pleine nuit (1 h à 8 h) : films, débuts de saison du soir, documentaires du soir, jour de fin."""
    racine = ET.fromstring(lire(GUIDE))
    noms = {c.get("id"): c.findtext("display-name") for c in racine.findall("channel")}
    manque = set(CHAINES) - set(noms.values())
    if manque:
        print("Chaînes absentes du guide :", ", ".join(sorted(manque)), file=sys.stderr)
    films, series, docs, maintenant, fin = {}, {}, {}, datetime.datetime.now(PARIS), None
    for p in racine.findall("programme"):
        c, d = noms.get(p.get("channel")), heure(p.get("start"))
        if c not in CHAINES or d < maintenant:
            continue
        fin = max(fin or d, d)
        if 1 <= d.hour < 8:
            continue
        t, genre = (p.findtext("title") or "").strip(), p.findtext("category")
        duree = round((heure(p.get("stop")) - d).total_seconds() / 60)
        diff = {"d": d.date().isoformat(), "h": d.strftime("%H:%M"), "c": c}
        if genre == "film" and duree >= 60:
            reals = [x.text.strip() for x in p.findall("credits/director") if x.text]
            annee = re.search(r"\d{4}", p.findtext("date") or "")
            f = films.setdefault((norm(t), norm(" ".join(reals))), {"title": t, "reals": reals, "an": annee and int(annee.group()), "duree": duree, "quand": []})
            f["quand"].append(diff)
        elif genre == "serie" and 20 <= d.hour < 23:
            m = re.match(r"\s*(\d+)\s*\.\s*0\s*\.", p.findtext("episode-num") or "")  # numérotation XMLTV : 0.0. = saison 1, épisode 1
            if m:
                annee = re.search(r"\d{4}", p.findtext("date") or "")
                x = series.setdefault((norm(t), int(m.group(1)) + 1), {"title": t, "kind": "serie", "saison": int(m.group(1)) + 1, "an": annee and int(annee.group()),
                                      "duree": duree, "pays": [c.text for c in p.findall("country")], "quand": []})
                x["quand"].append(diff)
        elif genre == "documentaire" and duree >= 45 and 20 <= d.hour < 23:
            docs.setdefault(norm(t), {"title": t, "kind": "doc", "duree": duree, "quand": []})["quand"].append(diff)
    if not fin:
        sys.exit("Le guide TV ne contient aucune diffusion à venir : il n'est plus mis à jour. Garde le fichier précédent et dis-le à Jérémy.")
    for f in [*films.values(), *series.values(), *docs.values()]:
        f["quand"].sort(key=lambda x: (x["d"], x["h"]))
    return list(films.values()), list(series.values()), list(docs.values()), fin


def identifier(films):
    """Ajoute imdb, genre et réalisateurs (ids IMDb) d'après Wikidata."""
    noms = sorted({n for f in films for n in f["reals"]})
    oeuvres = {}
    for i in range(0, len(noms), 40):
        valeurs = " ".join(json.dumps(n, ensure_ascii=False) + "@" + l for n in noms[i:i + 40] for l in ("fr", "en", "mul"))
        q = """SELECT ?f ?imdb ?t ?n ?pid ?g ?date WHERE { VALUES ?n { %s } ?d rdfs:label ?n; wdt:P345 ?pid. ?f wdt:P57 ?d; wdt:P345 ?imdb; rdfs:label ?t.
          FILTER(lang(?t) IN ("fr","en","mul")) OPTIONAL { ?f wdt:P577 ?date } OPTIONAL { ?f wdt:P136/rdfs:label ?g FILTER(lang(?g)="fr") } }""" % valeurs
        for b in json.loads(lire(WIKIDATA, query=q, format="json"))["results"]["bindings"]:
            v = {k: x["value"] for k, x in b.items()}
            o = oeuvres.setdefault(v["imdb"], {"titres": set(), "reals": set(), "pids": set(), "genres": set(), "ans": set()})
            o["titres"].add(norm(v["t"])); o["reals"].add(norm(v["n"])); o["pids"].add(v["pid"])
            if "g" in v: o["genres"].add(v["g"].lower())
            if "date" in v: o["ans"].add(int(v["date"][:4]))
    for f in films:
        reals, t = {norm(r) for r in f["reals"]}, norm(f["title"])
        siens = [(i, o) for i, o in oeuvres.items() if o["reals"] & reals and i.startswith("tt")]
        bons = [x for x in siens if t in x[1]["titres"]]
        if not bons and f["an"]:  # titre un peu différent : même réalisateur, un titre contenu dans l'autre
            bons = [x for x in siens if any(len(a) > 5 and (a in t or t in a) for a in x[1]["titres"]) and any(abs(a - f["an"]) <= 1 for a in x[1]["ans"])]
        if len(bons) > 1 and f["an"]:
            bons.sort(key=lambda x: min([abs(a - f["an"]) for a in x[1]["ans"]] or [99]))
        if bons:
            f["imdb"], o = bons[0]
            f["pids"] = sorted(o["pids"])
            f["an"] = min(o["ans"]) if o["ans"] else f["an"]
            f["genres"] = list(dict.fromkeys(g for cle, g in GENRES if any(cle in x for x in o["genres"])))[:3]


def identifier_series(series):
    """Ajoute imdb et familles d'après Wikidata : même titre, et pour une saison 1, première diffusion à un an près."""
    if not series:
        return
    valeurs = " ".join(json.dumps(x["title"], ensure_ascii=False) + "@" + l for x in series for l in ("fr", "en", "mul"))
    q = """SELECT ?imdb ?t ?g ?date WHERE { VALUES ?t { %s } ?f rdfs:label ?t; wdt:P345 ?imdb; wdt:P31/wdt:P279* wd:Q5398426.
      OPTIONAL { ?f wdt:P580|wdt:P577 ?date } OPTIONAL { ?f wdt:P136/rdfs:label ?g FILTER(lang(?g)="fr") } }""" % valeurs
    trouves = {}
    for b in json.loads(lire(WIKIDATA, query=q, format="json"))["results"]["bindings"]:
        o = trouves.setdefault(b["imdb"]["value"], {"titres": set(), "genres": set(), "ans": set()})
        o["titres"].add(norm(b["t"]["value"]))
        if "g" in b: o["genres"].add(b["g"]["value"].lower())
        if "date" in b: o["ans"].add(int(b["date"]["value"][:4]))
    for x in series:
        bons = [(min([abs(a - x["an"]) for a in o["ans"]] or [9]) if x["an"] else 9, i, o) for i, o in trouves.items() if norm(x["title"]) in o["titres"]]
        bons = [b for b in sorted(bons, key=lambda b: b[:2]) if x["saison"] > 1 or b[0] <= 1]
        if bons:
            x["imdb"], o = bons[0][1:]
            x["familles"] = sorted({f for cle, f in FAMILLES if any(cle in g for g in o["genres"])} | ({"fr"} if "France" in x["pays"] else set()))


def choisir_series(series, notes, recos, saisies, ecartes, rejets):
    commencees = [x for x in nfl.biblio()["series"] if x["vus"] > 0]
    vues = {x["imdb"]: x for x in commencees if x.get("imdb")}
    par_titre = {norm(n): x for x in commencees for n in (x["t"], x.get("fr")) if n}
    par_imdb = {l[2]: l[0] for l in lignes("data/notation_series.tsv")}
    corrigees = {l[0]: l[2].split(",") for l in lignes(FAMILLES_SERIES)}
    noms, mx, my = nse.modele()
    predire, out = nse.ajuster(mx, my)[0], []
    for x in series:
        rid, vue = par_imdb.get(x.get("imdb")), vues.get(x.get("imdb")) or par_titre.get(norm(x["title"]))
        x["id"] = rid if rid in recos else "c-serie-" + slug(x["title"])
        x["genre"] = f"Série · saison {x['saison']}"
        if x["id"] in saisies or x.get("imdb") in ecartes:
            rejets["séries déjà vues ou écartées"].append(x["title"]); continue
        if vue:  # nouvelle saison d'une série aimée, pas une rediffusion
            if vue.get("note", 0) >= 16 and vue["statut"] != "Abandonnée" and x["saison"] > 1 and (x["an"] or 0) >= datetime.date.today().year - 1:
                x["reco"], x["why"] = 8, [f"Nouvelle saison : tu as mis {fr(vue['note'])} à cette série."]
                out.append(x)
            else:
                rejets["séries déjà vues ou écartées"].append(x["title"])
            continue
        if x["saison"] > 1:
            continue
        n, v = notes.get(x.get("imdb"), (0, 0))
        if rid not in recos and v < VOTES_SERIE:
            rejets["séries sans assez de votes IMDb"].append(x["title"]); continue
        attendue = predire(np.array([2 * n] + [f in corrigees.get(x.get("imdb"), x.get("familles", [])) for f in noms], float))
        proc = "proc" in corrigees.get(x.get("imdb"), [])  # -1, non testé sur ses notes : il n'en finit que 15 % (criteres.md)
        x["reco"] = note_actuelle(recos[rid]) if rid in recos else round(max(1, min(5 + 1.6 * (attendue - 14) - proc, nse.PLAFOND)) * 2) / 2
        if x["reco"] < SEUIL:
            rejets["séries sous le seuil"].append(f"{x['title']} {fr(x['reco'])}"); continue
        x["why"] = ["Elle commence au premier épisode."] + ([f"{fr(n)} sur IMDb."] if n else []) + (["Une affaire par épisode : tu finis rarement ce genre de série."] if proc else [])
        out.append(x)
    return sorted(out, key=lambda x: -x["reco"])[:MAXI_SERIES]


def raisons(f, biblio):
    """Phrases tirées de ses vraies notes : un bon argument n'est cité qu'à 16 et plus, et une note basse est signalée."""
    reals = nfl.realisateurs()
    memes = [x for x in biblio if x.get("note") and reals.get(x["imdb"], set()) & set(f["pids"])]
    out = [f"{fr(f['note_imdb'])} sur IMDb."]
    if memes:
        haut, bas = max(memes, key=lambda x: x["note"]), min(memes, key=lambda x: x["note"])
        cite = lambda x: f"{fr(x['note'])} à {x.get('fr') or x['t']}"
        if haut["note"] >= 16:
            out.append(f"Tu as mis {cite(haut)}" + (f", mais {cite(bas)}" if bas["note"] <= 14 else "") + ", du même réalisateur.")
        elif bas["note"] <= 14:
            out.append(f"Attention : tu n'as mis que {cite(bas)}, du même réalisateur.")
    return out


def main():
    args = sys.argv[1:]
    if not args:
        return print(__doc__)
    sortie, tout = args[0], "--tout" in args
    garder = [args[i + 1].split("|") for i, a in enumerate(args) if a == "--garder"][:3]
    films, series, docs, fin = programme()
    identifier(films)
    identifier_series(series)
    notes = {}
    voulus = {f["imdb"] for f in [*films, *series] if "imdb" in f}
    for l in io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(lire(NOTES_IMDB))), encoding="utf-8"):
        i, n, v = l.rstrip("\n").split("\t")
        if i in voulus:
            notes[i] = (float(n), int(v))

    biblio = nfl.biblio()["films"]
    vus = {x["imdb"] for x in biblio}
    ecartes = {l[0] for l in lignes(ECARTES)}
    saisies = {i for i, x in json.load(open(FICHIER, encoding="utf-8")).items() if x.get("status") in ("vu", "pas_interesse", "fini", "abandonne", "pas_pour_moi", "deja")}
    recos = {r["id"]: r for r in parse(MD)}
    par_imdb = {l[2]: l[0] for l in lignes("data/notation_films.tsv")}
    predire = nfl.apprendre(nfl.films(), True)
    retenus, rejets = [], collections.defaultdict(list)
    for f in films:
        rid = par_imdb.get(f.get("imdb"))
        f["id"] = rid if rid in recos else "c-" + slug(f["title"])
        if "imdb" not in f or f["imdb"] not in notes:
            rejets["pas identifiés"].append(f["title"]); continue
        f["note_imdb"], f["votes"] = notes[f["imdb"]]
        if f["imdb"] in vus or f["id"] in saisies or f["imdb"] in ecartes:
            rejets["déjà vus ou écartés"].append(f["title"]); continue
        if (f["an"] or 9999) < TROP_VIEUX:
            rejets["trop vieux"].append(f["title"]); continue
        if f["votes"] < VOTES:
            rejets["trop peu de votes"].append(f["title"]); continue
        adj = "polar" if {"Policier", "Comédie policière"} & set(f["genres"]) else ""
        f["reco"] = note_actuelle(recos[rid]) if rid in recos else nfl.sur_dix(predire((f["genres"], f["note_imdb"], f["pids"], None)), adj) - (.5 if (f["an"] or 9999) < ANCIEN else 0)
        if f["reco"] < SEUIL:
            rejets["sous le seuil"].append(f"{f['title']} {fr(f['reco'])}"); continue
        retenus.append(f)
    retenus.sort(key=lambda f: (-f["reco"], -f["note_imdb"]))
    out = [{"id": f["id"], "kind": "film", "title": f["title"], "by": ", ".join(f["reals"]), "an": f["an"], "duree": f["duree"], "genre": ", ".join(f["genres"]),
            "reco": f["reco"], "why": raisons(f, biblio), "imdb": f["imdb"], "quand": f["quand"]} for f in retenus[:MAXI]]
    out += [{k: x.get(k) for k in ("id", "kind", "title", "duree", "genre", "reco", "why", "imdb", "quand")} for x in choisir_series(series, notes, recos, saisies, ecartes, rejets)]
    for titre, note, pourquoi in garder:
        d = next((d for d in [*docs, *series] if norm(d["title"]) == norm(titre)), None)
        if d:
            out.append({"id": "c-tv-" + slug(titre), "kind": d["kind"], "title": d["title"], "duree": d["duree"], "genre": d.get("genre") or "Documentaire", "reco": float(note.replace(",", ".")), "why": [pourquoi], "quand": d["quand"]})
        else:
            print("Programme introuvable :", titre, file=sys.stderr)
    json.dump({"updated": datetime.datetime.now(PARIS).date().isoformat(), "jusquau": (fin - datetime.timedelta(hours=8)).date().isoformat(), "films": out},
              open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(films), "films et", len(series), "débuts de saison au programme jusqu'au", fin.strftime("%d/%m %H:%M"), ";", len(out), "retenus")
    for f in out:
        q = f["quand"][0]
        print(f"  {fr(f['reco'])}  {f['title']} ({f.get('an')}, {f['genre']}) {q['d']} {q['h']} {q['c']} {' '.join(f['why'])}")
    if tout:
        for k, v in rejets.items():
            print(f"{k} ({len(v)}) :", " ; ".join(v))
        print("Documentaires du soir :", " ; ".join(f"{d['title']} ({d['quand'][0]['c']})" for d in docs))


if __name__ == "__main__":
    main()
