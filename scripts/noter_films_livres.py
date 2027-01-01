"""Note de reco sur 10 des films et des livres, tirée des notes de Jérémy. Règles dans criteres.md.

Usage :
  python3 scripts/noter_films_livres.py test        qualité des prédictions sur ce qu'il a déjà noté
  python3 scripts/noter_films_livres.py notes       note calculée pour chaque reco
  python3 scripts/noter_films_livres.py appliquer   écrit les notes et l'ordre dans recommendations/recos.md
"""
import collections
import json
import re
import sys

import numpy as np

from noter_series import PLAFOND, RIDGE, fr, lignes, note_actuelle
from recos_md import MD, parse
from suivi import closes, suivi

MOY_LIVRE = 16.8  # moyenne Livraddict par défaut : absente, ou moins de 30 votes
# Points sur 10 qui viennent de ce qu'il a dit, pas du calcul.
AJUST = {"twist": .5, "thriller": .5, "polar": .5, "concept": .5, "espace": .5, "temps": .5, "adapte": .5, "ancien": -.5, "documentaire": -1, "truecrime": .5, "contemplatif": -1.5, "personnages": -1.5, "classique": -1, "onirique": -1.5, "fantasy": -1, "francais": -.5, "fin": -1}


def biblio():
    return json.load(open("data/bibliotheque.json"))


def imdb_films():
    """{id: (note IMDb, réalisateurs puis scénaristes)}. Les scénaristes améliorent un peu le test à l'aveugle."""
    out = {}
    for i, n, _, reals, *scen in lignes("data/seriebox/imdb_films.tsv"):
        noms = ",".join([reals, *scen]).split(",")
        out[i] = (float(n), [x for x in dict.fromkeys(noms) if x])
    return out


def realisateurs():
    return {l[0]: {x for x in l[3].split(",") if x} for l in lignes("data/seriebox/imdb_films.tsv")}


def films():
    """(genres, note publique, créateurs, note) de chaque film noté."""
    im = imdb_films()
    lot = {f["imdb"]: ((f.get("genre") or "").split(", "), *im[f["imdb"]], f["note"]) for f in biblio()["films"]
           if "note" in f and f["imdb"] in im and f.get("genre") not in ("Making-of", "Émission spéciale")}
    fiches = {l[0]: l for l in lignes("data/notation_films.tsv")}
    for rid, note in suivi("film").items():  # notes saisies depuis dans Suivi Médias
        if rid in fiches and fiches[rid][2] in im:
            lot[fiches[rid][2]] = (fiches[rid][1].split(","), *im[fiches[rid][2]], note)
    return list(lot.values())


def livres():
    """Idem pour les livres. Une saga lue en entier (Harry Potter, Lastman) ou une réédition compte une fois."""
    lots = collections.defaultdict(list)
    for x in biblio()["livres"]:
        t = str(x["t"])
        saga = next((s for s in ("Harry Potter", "Lastman", "Il faut flinguer Ramirez") if t.startswith(s)), t)
        if "note" in x and "moy" in x:
            lots[saga].append(x)
    lot = {t.lower(): ([], np.mean([x["moy"] for x in v]), [str(v[0].get("par"))], np.mean([x["note"] for x in v])) for t, v in lots.items()}
    fiches = {l[0]: l for l in lignes("data/notation_livres.tsv")}
    recos = {r["id"]: r for r in parse(MD)}
    for rid, note in suivi("livre").items():  # notes saisies depuis dans Suivi Médias
        r = recos.get(rid)
        if not r:
            continue
        auteur = fiches[rid][1] if rid in fiches and fiches[rid][1] != "-" else auteur_export(r.get("by") or "")
        cle = r["title"].lower()
        cle = next((k for k in lot if k == cle or k.endswith(" : " + cle)), cle)
        lot[cle] = ([], r.get("avg") or MOY_LIVRE, [auteur], note)
    return list(lot.values())


def auteur_export(nom):
    """« Franck Thilliez » -> « Thilliez Franck », comme dans l'export Livraddict."""
    mots = nom.split()
    return " ".join(mots[-1:] + mots[:-1])


def apprendre(lot, avec_genres):
    """Moyenne + effet de la note publique (+ genres), puis écart habituel du réalisateur, du scénariste ou de l'auteur."""
    compte = collections.Counter(g for x in lot for g in x[0])
    noms = [g for g, n in compte.items() if n >= 6] if avec_genres else []
    vec = lambda x: np.array([2 * x[1]] + [g in x[0] for g in noms], float)
    x, y = np.array([vec(v) for v in lot]), np.array([v[3] for v in lot], float)
    mx, my = x.mean(0), y.mean()
    a = x - mx
    w = np.linalg.solve(a.T @ a + RIDGE * np.eye(a.shape[1]), a.T @ (y - my))
    ecarts = collections.defaultdict(list)
    for v, e in zip(lot, y - my - a @ w):
        for c in v[2]:
            ecarts[c].append(e)

    def predire(v):
        perso = [sum(ecarts[c]) / (len(ecarts[c]) + 2) for c in v[2] if c in ecarts]
        return my + (vec(v) - mx) @ w + (np.mean(perso) if perso else 0)
    return predire


def test():
    for nom, lot, genres in (("films", films(), True), ("livres", livres(), False)):
        y = np.array([v[3] for v in lot], float)
        p = np.zeros(len(lot))
        for bloc in np.array_split(np.random.default_rng(0).permutation(len(lot)), 40):
            caches = set(bloc)
            f = apprendre([v for i, v in enumerate(lot) if i not in caches], genres)
            p[bloc] = [f(lot[i]) for i in bloc]
        print(f"{nom} : {len(lot)}, erreur {abs(p - y).mean():.2f} sur 20 ({abs(y - y.mean()).mean():.2f} en donnant toujours la moyenne)")
        for k, q in enumerate(np.array_split(np.argsort(-p), 4), 1):
            print(f"  quart {k} : 17 et plus {(y[q] >= 17).mean():4.0%}, 14 et moins {(y[q] <= 14).mean():4.0%}")


def sur_dix(attendue, adj):
    n = 5 + 1.6 * (attendue - 14) + sum(AJUST[a] for a in adj.split())
    return round(max(1, min(n, PLAFOND)) * 2) / 2


def notes():
    recos = {r["id"]: r for r in parse(MD)}
    im, out, deja = imdb_films(), {}, closes()
    f = apprendre(films(), True)
    for rid, genres, tt, adj in lignes("data/notation_films.tsv"):
        if rid not in deja:
            out[rid] = sur_dix(f((genres.split(","), *im[tt], None)), adj)
    f = apprendre(livres(), False)
    for rid, auteur, adj in lignes("data/notation_livres.tsv"):
        if rid in deja or rid not in recos:
            continue
        r = recos[rid]
        fiable = r.get("avg") and (r.get("votes") or 30) >= 30
        n = sur_dix(f(([], r["avg"] if fiable else MOY_LIVRE, [auteur], None)), adj)
        out[rid] = n if fiable else max(1, n - 1)  # prudence sans vraie moyenne
    return recos, out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "test":
        return test()
    if cmd not in ("notes", "appliquer"):
        return print(__doc__)
    recos, out = notes()
    if cmd == "notes":
        for rid, n in sorted(out.items(), key=lambda t: -t[1]):
            r = recos.get(rid)
            print(f"{fr(n):>4}  (avant {fr(note_actuelle(r) or 0) if r else '?'})  {r['title'] if r else rid}")
        return
    ordre = {}
    for kind in ("livre", "film"):
        t = [(-(out.get(i) or note_actuelle(r) or 0), r.get("order") or 0, i) for i, r in recos.items() if r["kind"] == kind]
        ordre.update({i: k for k, (_, _, i) in enumerate(sorted(t), 1)})
    blocs = re.split(r"(?m)^(?=### )", open(MD, encoding="utf-8").read())
    for k, b in enumerate(blocs):
        m = re.search(r"(?m)^- id : (\S+)", b)
        if m and m.group(1) in ordre:
            b = re.sub(r"(?m)^- ordre : .*$", f"- ordre : {ordre[m.group(1)]}", b)
            if m.group(1) in out:
                b = re.sub(r"Note de reco : [\d,]+/10", f"Note de reco : {fr(out[m.group(1)])}/10", b)
            blocs[k] = b
    open(MD, "w", encoding="utf-8").write("".join(blocs))
    print(len(out), "notes calculées,", len(ordre), "recos classées")


if __name__ == "__main__":
    main()
