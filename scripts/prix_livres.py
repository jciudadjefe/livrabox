"""Historique des prix des ebooks que Jérémy a envie de lire.

Usage :
  python3 scripts/prix_livres.py pages                       pages à lire (une seule fois chacune) et livres à y chercher
  python3 scripts/prix_livres.py ajouter <AAAA-MM-JJ> <fichier>   une ligne par livre : id|prix|prix barré (barré facultatif)
  python3 scripts/prix_livres.py bilan                       pour chaque livre : prix, plus bas vu, nombre de promos

« ajouter » complète data/promos/prix_livres.csv, met prix et date dans recommendations/recos.md,
puis affiche les baisses à signaler : promo nouvelle, ou prix en baisse d'au moins 20 % depuis le relevé précédent.
Une promo déjà là au relevé précédent, au même prix ou plus cher, n'est pas signalée une deuxième fois.
"""
import csv
import datetime
import os
import re
import sys

SUIVIS = "data/promos/livres_suivis.tsv"
CSV = "data/promos/prix_livres.csv"
MD = "recommendations/recos.md"
CHAMPS = ["date", "id", "titre", "prix", "prix_barre"]


def num(s):
    s = (s or "").replace("€", "").replace(",", ".").strip()
    return float(s) if s else None


def eur(v):
    return f"{v:.2f} €".replace(".", ",")


def suivis():
    lignes = [l.rstrip("\n").split("\t") for l in open(SUIVIS, encoding="utf-8") if l.strip() and not l.startswith("#")]
    return {l[0]: dict(zip(("titre", "auteur", "moyenne", "url"), l[1:])) for l in lignes}


def historique():
    if not os.path.exists(CSV):
        return {}
    h = {}
    for r in csv.DictReader(open(CSV, encoding="utf-8"), delimiter=";"):
        h.setdefault(r["id"], []).append((r["date"], num(r["prix"]), num(r["prix_barre"])))
    return {i: sorted(v, key=lambda x: x[0]) for i, v in h.items()}


def promos(releves):
    """Nombre de périodes de promo distinctes (relevés en promo qui se suivent = une seule)."""
    return sum(1 for k, r in enumerate(releves) if r[2] and not (k and releves[k - 1][2]))


def en_baisse(releves):
    _, prix, barre = releves[-1]
    avant = releves[-2] if len(releves) > 1 else None
    if avant and avant[2] and prix >= avant[1]:
        return False
    return bool(barre) or bool(avant and prix <= 0.8 * avant[1])


def maj_md(prix, date):
    blocs = re.split(r"(?m)^(?=### )", open(MD, encoding="utf-8").read())
    n = 0
    for k, b in enumerate(blocs):
        m = re.search(r"(?m)^- id : (\S+)$", b)
        if not m or m[1] not in prix or "- possédé : oui" in b:
            continue
        b = re.sub(r"(?m)^- prix(?: relevé le)? : .*\n", "", b)
        p = f"{prix[m[1]]:.2f}".replace(".", ",")
        blocs[k] = re.sub(r"(?m)^- pourquoi : ", lambda x: f"- prix : {p}\n- prix relevé le : {date}\n{x[0]}", b, count=1)
        n += 1
    open(MD, "w", encoding="utf-8").write("".join(blocs))
    return n


def main():
    a = sys.argv[1:]
    s = suivis()
    if a == ["pages"]:
        pages = {}
        for i, d in s.items():
            pages.setdefault(d["url"], []).append(f"{d['titre']} ({i})")
        for u, t in pages.items():
            print(u, "->", " ; ".join(t))
    elif len(a) == 3 and a[0] == "ajouter":
        date = datetime.date.fromisoformat(a[1]).isoformat()
        neufs = {}
        for l in open(a[2], encoding="utf-8"):
            if l.strip():
                i, prix, *barre = l.strip().split("|")
                if i not in s:
                    raise SystemExit(f"Inconnu dans {SUIVIS} : {i}")
                neufs[i] = (num(prix), num(barre[0]) if barre else None)
                if not neufs[i][0]:
                    raise SystemExit(f"Prix manquant : {i} (retire la ligne si le prix n'a pas été lu)")
        if any(r[0] >= date for v in historique().values() for r in v):
            raise SystemExit("Un relevé de cette date, ou plus récent, existe déjà.")
        nouveau = not os.path.exists(CSV)
        with open(CSV, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";", lineterminator="\n")
            if nouveau:
                w.writerow(CHAMPS)
            for i, (p, b) in neufs.items():
                w.writerow([date, i, s[i]["titre"], f"{p:.2f}".replace(".", ","), f"{b:.2f}".replace(".", ",") if b else ""])
        print(len(neufs), "prix ajoutés,", maj_md({i: p for i, (p, _) in neufs.items()}, date), "fiches de recos.md à jour")
        print("Pas relevés :", ", ".join(d["titre"] for i, d in s.items() if i not in neufs) or "aucun")
        h = historique()
        print("À signaler :")
        for i in neufs:
            if en_baisse(h[i]):
                _, p, b = h[i][-1]
                mini = min(r[1] for r in h[i])
                print(f"  {s[i]['titre']} ({s[i]['auteur']}, {s[i]['moyenne']} sur Livraddict) : {eur(p)}"
                      + (f" au lieu de {eur(b)}" if b else f", contre {eur(h[i][-2][1])} avant")
                      + f" ; plus bas vu {eur(mini)} ; {promos(h[i])} promo(s) en {len(h[i])} relevé(s)")
    elif a == ["bilan"]:
        for i, v in historique().items():
            t = s.get(i, {}).get("titre", i)
            print(f"{t} : {eur(v[-1][1])}{' (promo)' if v[-1][2] else ''} ; plus bas {eur(min(r[1] for r in v))} ; {promos(v)} promo(s) en {len(v)} relevé(s) depuis le {v[0][0]}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
