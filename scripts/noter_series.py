"""Critères de reco des séries : statistiques sur les séries vues, et note sur 10 des recos.

Les règles et leur justification sont dans criteres.md.

Usage :
  python3 scripts/noter_series.py stats            ce que disent les notes et abandons (bibliotheque.json + familles.txt)
  python3 scripts/noter_series.py notes            note calculée pour chaque reco de data/notation_series.tsv
  python3 scripts/noter_series.py appliquer        écrit ces notes et l'ordre dans recommendations/recos.md
"""
import json
import math
import re
import sys

from recos_md import MD, parse

# Point de départ par famille, d'après les notes et abandons (sortie de « stats »).
BASE = {"myst": 8, "tcdoc": 8, "crime": 7.5, "enq": 7, "sf": 6.5, "drame": 6.5, "espion": 6.5, "jur": 6.5, "med": 6.5,
        "doc": 6.5, "teen": 6, "thriller": 6, "com": 6, "horreur": 6, "anim": 6, "proc": 5.5, "super": 5, "costume": 5, "fantasy": 5}
AJUST = {"court": .5, "long": -1, "encours": -.5, "coupee_offre": -.5, "sansfin": -1, "createur+": 1, "createur-": -1,
         "reel": -1, "mafia": -2, "proche": .5}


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


def public(r):
    """Effet de l'accueil public, et plafond éventuel."""
    m = re.search(r"(\d,\d) sur IMDb", r.get("why") or "")
    imdb = float(m.group(1).replace(",", ".")) if m else None
    avg, votes = r.get("avg"), r.get("votes") or 0
    if imdb and imdb < 7:
        return (-1 if not avg or avg >= 14 else -2), 6
    if avg and votes >= 30 and avg < 15:
        return -.5, 9
    plafond = 7.5 if votes < 30 else 9
    if (avg and votes >= 50 and avg >= 16.5) or (imdb and imdb >= 8.5):
        return 1, plafond
    if (avg and votes >= 30 and avg >= 16) or (imdb and imdb >= 8):
        return .5, plafond
    return 0, plafond


def notes():
    recos = {r["id"]: r for r in parse(MD)}
    out = {}
    for l in open("data/notation_series.tsv", encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        rid, fams, adj = l.rstrip("\n").split("\t")
        r = recos[rid]
        fams = fams.split(",")
        p, plafond = public(r)
        n = sum(BASE[f] for f in fams) / len(fams) + sum(AJUST[a] for a in adj.split()) + p
        out[rid] = math.floor(min(n, plafond) * 2) / 2
    return recos, out


def fr(n):
    return f"{n:g}".replace(".", ",")


def note_actuelle(r):
    m = re.search(r"Note de reco : (\d+(?:,\d)?)/10", r.get("why") or "")
    return float(m.group(1).replace(",", ".")) if m else None


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "stats":
        return stats()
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
