"""Films de la semaine à la télé qui collent aux goûts de Jérémy, pour la partie « À la télé » de Suivi Médias.

Usage : python3 scripts/tele.py <sortie.json> [--tout] [--garder "Titre exact|note|raison sans spoil" ...]

Tout est automatique, sans fiche à écrire :
  1. programme TV d'environ 6 jours : fichier XMLTV public sur GitHub (heures UTC, converties en heure de Paris) ;
  2. identifiant IMDb de chaque film : Wikidata, par réalisateur puis titre ;
  3. note et votes : title.ratings de datasets.imdbws.com ;
  4. note de reco : même calcul que les films de recos.md (noter_films_livres.py), moins les films déjà vus ou écartés.
--tout affiche aussi les films non retenus et les documentaires du soir ; --garder ajoute un de ces programmes (2 au plus).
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

import noter_films_livres as nfl
from cine import norm as _norm, slug
from noter_series import fr, lignes, note_actuelle
from recos_md import MD, parse
from suivi import FICHIER

GUIDE = "https://raw.githubusercontent.com/Catch-up-TV-and-More/xmltv/master/tv_guide_fr.xml"
NOTES_IMDB = "https://datasets.imdbws.com/title.ratings.tsv.gz"
WIKIDATA = "https://query.wikidata.org/sparql"
ECARTES = "data/tv/ecartes.tsv"
PARIS = ZoneInfo("Europe/Paris")
# Chaînes gratuites de la TNT, plus Canal+ (dans son abonnement)
CHAINES = ["TF1", "France 2", "France 3", "Canal+", "France 5", "M6", "Arte", "La Chaîne Parlementaire", "W9", "TMC", "TFX", "NOVO19", "T18",
           "Gulli", "CSTAR", "France 4", "TF1 Séries Films", "L'Equipe", "6ter", "RMC Story", "RMC Découverte", "Chérie 25"]
SEUIL, MAXI, VOTES = 7, 8, 5000  # note de reco minimale, nombre de films affichés, votes IMDb minimum
ANCIEN = 1995  # avant cette année, ses notes sont 0,4 point sur 20 sous le calcul (79 films, 01/01/2027) : -0,5 sur 10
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
    """Diffusions à venir, hors pleine nuit (1 h à 8 h) : (films par titre et réalisateur, documentaires du soir, jour de fin)."""
    racine = ET.fromstring(lire(GUIDE))
    noms = {c.get("id"): c.findtext("display-name") for c in racine.findall("channel")}
    manque = set(CHAINES) - set(noms.values())
    if manque:
        print("Chaînes absentes du guide :", ", ".join(sorted(manque)), file=sys.stderr)
    films, docs, maintenant, fin = {}, {}, datetime.datetime.now(PARIS), None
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
        elif genre == "documentaire" and duree >= 45 and 20 <= d.hour < 23:
            docs.setdefault(norm(t), {"title": t, "duree": duree, "quand": []})["quand"].append(diff)
    if not fin:
        sys.exit("Le guide TV ne contient aucune diffusion à venir : il n'est plus mis à jour. Garde le fichier précédent et dis-le à Jérémy.")
    for f in [*films.values(), *docs.values()]:
        f["quand"].sort(key=lambda x: (x["d"], x["h"]))
    return list(films.values()), list(docs.values()), fin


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


def raisons(f, biblio):
    """Phrases tirées de ses vraies notes : le film du même réalisateur qu'il a le mieux noté."""
    im = nfl.imdb_films()
    memes = [x for x in biblio if x.get("note", 0) >= 15 and set(im.get(x["imdb"], (0, []))[1]) & set(f["pids"])]
    out = [f"{fr(f['note_imdb'])} sur IMDb."]
    if memes:
        m = max(memes, key=lambda x: x["note"])
        out.append(f"Tu as mis {fr(m['note'])} à {m.get('fr') or m['t']}, du même réalisateur.")
    return out


def main():
    args = sys.argv[1:]
    if not args:
        return print(__doc__)
    sortie, tout = args[0], "--tout" in args
    garder = [args[i + 1].split("|") for i, a in enumerate(args) if a == "--garder"][:2]
    films, docs, fin = programme()
    identifier(films)
    notes = {}
    voulus = {f["imdb"] for f in films if "imdb" in f}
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
        if f["votes"] < VOTES:
            rejets["trop peu de votes"].append(f["title"]); continue
        adj = "polar" if {"Policier", "Comédie policière"} & set(f["genres"]) else ""
        f["reco"] = note_actuelle(recos[rid]) if rid in recos else nfl.sur_dix(predire((f["genres"], f["note_imdb"], f["pids"], None)), adj) - (.5 if (f["an"] or 9999) < ANCIEN else 0)
        if f["reco"] < SEUIL:
            rejets["sous le seuil"].append(f"{f['title']} {fr(f['reco'])}"); continue
        retenus.append(f)
    retenus.sort(key=lambda f: (-f["reco"], -f["note_imdb"]))
    out = [{"id": f["id"], "title": f["title"], "by": ", ".join(f["reals"]), "an": f["an"], "duree": f["duree"], "genre": ", ".join(f["genres"]),
            "reco": f["reco"], "why": raisons(f, biblio), "imdb": f["imdb"], "quand": f["quand"]} for f in retenus[:MAXI]]
    for titre, note, pourquoi in garder:
        d = next((d for d in docs if norm(d["title"]) == norm(titre)), None)
        if d:
            out.append({"id": "c-tv-" + slug(titre), "title": d["title"], "duree": d["duree"], "genre": "Documentaire", "reco": float(note.replace(",", ".")), "why": [pourquoi], "quand": d["quand"]})
        else:
            print("Programme introuvable :", titre, file=sys.stderr)
    json.dump({"updated": datetime.datetime.now(PARIS).date().isoformat(), "jusquau": (fin - datetime.timedelta(hours=8)).date().isoformat(), "films": out},
              open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(films), "films au programme jusqu'au", fin.strftime("%d/%m %H:%M"), ";", len(out), "retenus")
    for f in out:
        q = f["quand"][0]
        print(f"  {fr(f['reco'])}  {f['title']} ({f.get('an')}, {f['genre']}) {q['d']} {q['h']} {q['c']} {' '.join(f['why'])}")
    if tout:
        for k, v in rejets.items():
            print(f"{k} ({len(v)}) :", " ; ".join(v))
        print("Documentaires du soir :", " ; ".join(f"{d['title']} ({d['quand'][0]['c']})" for d in docs))


if __name__ == "__main__":
    main()
