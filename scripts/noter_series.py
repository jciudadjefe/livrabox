"""Critères de reco des séries : statistiques sur les séries vues, et note sur 10 des recos.

Les règles et leur justification sont dans criteres.md.

Usage :
  python3 scripts/noter_series.py stats            ce que disent les notes et abandons (bibliotheque.json + familles.txt)
  python3 scripts/noter_series.py test             qualité des prédictions sur les séries déjà notées
  python3 scripts/noter_series.py notes            note calculée pour chaque reco de data/notation_series.tsv
  python3 scripts/noter_series.py appliquer        écrit ces notes et l'ordre dans recommendations/recos.md
"""
import json
import re
import sys

import numpy as np

from recos_md import MD, parse
from suivi import closes, suivi

# Points sur 10, pour ce que les notes ne permettent pas de tester (voir criteres.md).
AJUST = {"court": .5, "encours": -.5, "coupee_offre": -.5, "sansfin": -.5, "ados": -1, "createur+": 1, "createur-": -1,
         "mafia": -2, "proche": .5, "netflix": -2, "fin": -1, "suite": -.5}
RIDGE = 3  # freine l'effet des familles qui ont peu de séries
PLAFOND = 9


def familles(path="data/seriebox/familles.txt"):
    return {k: v.split() for k, v in (l.rstrip("\n").rsplit(": ", 1) for l in open(path, encoding="utf-8"))}


def stats():
    fam = familles()
    vues = [s for s in json.load(open("data/bibliotheque.json"))["series"] if s["vus"] > 0]
    absentes = [s["t"] for s in vues if s["t"] not in fam]
    if absentes:
        print("À classer dans familles.txt :", ", ".join(absentes))
    vues = [s for s in vues if "web" not in fam.get(s["t"], ["web"])]

    def ligne(nom, lot):
        notes = [s["note"] for s in lot if "note" in s]
        closes = [s for s in lot if s["statut"] in ("Terminée", "À jour", "Abandonnée")]
        if len(notes) < 4 or not closes:
            return
        finies = sum(s["statut"] != "Abandonnée" for s in closes) / len(closes)
        rejets = sum(s["statut"] == "Abandonnée" and s["vus"] <= 5 for s in closes) / len(closes)
        print(f"{nom:10} {len(lot):4} séries  note {sum(notes) / len(notes):.1f}  17 et plus {sum(n >= 17 for n in notes) / len(notes):4.0%}"
              f"  finies {finies:4.0%}  lâchées en 5 ép. ou moins {rejets:4.0%}")

    ligne("toutes", vues)
    for a, b in ((1, 8), (9, 26), (27, 50), (51, 100), (101, 9999)):
        ligne(f"{a}-{b} ép.", [s for s in vues if a <= s["total"] <= b])
    for f in sorted({f for s in vues for f in fam[s["t"]]}):
        ligne(f, [s for s in vues if f in fam[s["t"]]])


def lignes(chemin):
    return [l.rstrip("\n").split("\t") for l in open(chemin, encoding="utf-8") if l.strip() and not l.startswith("#")]


def imdb():
    return {i: float(n) for i, n, _ in lignes("data/seriebox/imdb_notes.tsv")}


def modele():
    """Note /20 attendue = moyenne + effet de la note IMDb + effet des familles, ajusté sur toutes les séries notées."""
    fam, im = familles(), imdb()
    vues = [s for s in json.load(open("data/bibliotheque.json"))["series"]
            if s["vus"] > 0 and "note" in s and s.get("imdb") in im and "web" not in fam.get(s["t"], ["web"])]
    # (familles, note IMDb, note /20) par œuvre : les exports, puis ce qu'il a noté depuis dans Suivi Médias
    lot = {s["imdb"]: (fam[s["t"]], im[s["imdb"]], s["note"]) for s in vues}
    fiches = {l[0]: l for l in lignes("data/notation_series.tsv")}
    for rid, note in suivi("serie").items():
        if rid in fiches and fiches[rid][2] in im:
            _, fams, tt, _ = fiches[rid]
            lot[tt] = (fams.split(","), im[tt], note)
    lot = list(lot.values())
    tout = [f for v in lot for f in v[0]]
    noms = sorted(f for f in set(tout) if tout.count(f) >= 6)
    # la note IMDb compte par demi-point, pour que RIDGE pèse peu sur elle
    x = np.array([[2 * v[1]] + [f in v[0] for f in noms] for v in lot], float)
    y = np.array([v[2] for v in lot], float)
    return noms, x, y


def ajuster(x, y):
    mx, my = x.mean(0), y.mean()
    a = x - mx
    w = np.linalg.solve(a.T @ a + RIDGE * np.eye(a.shape[1]), a.T @ (y - my))
    return lambda v: my + (v - mx) @ w, w


def test():
    """Devine chaque note sans la regarder (validation croisée) et compare."""
    noms, x, y = modele()
    p = np.array([ajuster(np.delete(x, i, 0), np.delete(y, i))[0](x[i]) for i in range(len(y))])
    print(f"{len(y)} séries, corrélation {np.corrcoef(p, y)[0, 1]:.2f}, "
          f"erreur moyenne {abs(p - y).mean():.2f} point sur 20 ({abs(y - y.mean()).mean():.2f} en donnant toujours la moyenne)")
    for k, lot in enumerate(np.array_split(np.argsort(-p), 4), 1):
        print(f"quart {k} : 17 et plus {(y[lot] >= 17).mean():4.0%}, 14 et moins {(y[lot] <= 14).mean():4.0%}")
    w = ajuster(x, y)[1]
    print("effet sur 20 :", ", ".join(f"{n} {v:+.1f}" for n, v in sorted(zip(["IMDb (+0,5)"] + noms, w), key=lambda t: -t[1])))


def notes():
    recos = {r["id"]: r for r in parse(MD)}
    im = imdb()
    noms, x, y = modele()
    predire = ajuster(x, y)[0]
    out = {}
    deja = closes()
    for rid, fams, tt, adj in lignes("data/notation_series.tsv"):
        if rid in deja:
            continue
        fams = fams.split(",")
        note_imdb = im.get(tt) or note_dans_texte(recos[rid])
        attendue = predire(np.array([2 * note_imdb] + [f in fams for f in noms], float))
        # 14/20 est « moyen pour moi » : 5/10. 16,5/20 : 9/10.
        n = 5 + 1.6 * (attendue - 14) + sum(AJUST[a] for a in adj.split())
        out[rid] = round(max(1, min(n, PLAFOND)) * 2) / 2
    return recos, out


def note_dans_texte(r):
    m = re.search(r"(\d,\d) sur IMDb", r.get("why") or "")
    if not m:
        raise SystemExit("Pas de note IMDb pour " + r["id"])
    return float(m.group(1).replace(",", "."))


def fr(n):
    return f"{n:g}".replace(".", ",")


def note_actuelle(r):
    m = re.search(r"Note de reco : (\d+(?:,\d)?)/10", r.get("why") or "")
    return float(m.group(1).replace(",", ".")) if m else None


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "stats":
        return stats()
    if cmd == "test":
        return test()
    if cmd not in ("notes", "appliquer"):
        return print(__doc__)
    recos, out = notes()
    if cmd == "notes":
        for rid, n in sorted(out.items(), key=lambda x: -x[1]):
            print(f"{fr(n):>4}  (avant {fr(note_actuelle(recos[rid]) or 0)})  {recos[rid]['title']}")
        return
    # Les séries jamais notées ici (déjà commencées, « pas pour moi ») gardent leur note.
    toutes = {r["id"]: out.get(r["id"], note_actuelle(r)) for r in recos.values() if r["kind"] == "serie"}
    classees = sorted((i for i in toutes if toutes[i] is not None), key=lambda i: (-toutes[i], recos[i].get("order") or 0))
    ordre = {i: k + 1 for k, i in enumerate(classees)}
    texte = open(MD, encoding="utf-8").read()
    blocs = re.split(r"(?m)^(?=### )", texte)
    for k, b in enumerate(blocs):
        m = re.search(r"(?m)^- id : (\S+)", b)
        if m and m.group(1) in ordre:
            rid = m.group(1)
            b = re.sub(r"(?m)^- ordre : .*$", f"- ordre : {ordre[rid]}", b)
            if rid in out:
                b = re.sub(r"Note de reco : [\d,]+/10", f"Note de reco : {fr(out[rid])}/10", b)
            blocs[k] = b
    open(MD, "w", encoding="utf-8").write("".join(blocs))
    print(len(out), "séries notées,", len(ordre), "classées")


if __name__ == "__main__":
    main()
