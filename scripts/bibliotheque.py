"""Construit data/bibliotheque.json : tout ce que Jérémy a déjà vu ou lu, pour la recherche de Suivi Médias.

Lit les derniers exports bruts :
  data/seriebox/*_series.csv, data/seriebox/*_films_vus.csv  (CSV ; UTF-8 BOM)
  data/livraddict/*_lus.xlsx, data/livraddict/*_wishlist.xlsx

Usage : python3 scripts/bibliotheque.py [sortie]   (défaut data/bibliotheque.json)
Puis copier le fichier dans /mnt/project-files/livrabox/data/ : la page le lit là.
"""
import csv
import glob
import json
import os
import sys

import openpyxl


def latest(pattern):
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


def num(v):
    try:
        f = float(str(v).replace(",", "."))
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return None


def iso(v):
    v = str(v or "")[:10]
    return "-".join(reversed(v.split("/"))) if v.count("/") == 2 else v


def clean(d):
    return {k: v for k, v in d.items() if v not in (None, "", [])}


def series(path):
    out = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            out.append(clean({
                "t": r["Série"], "fr": r["Titre FR"] if r["Titre FR"] != r["Série"] else None,
                "note": num(r["Note /20"]) or None, "vus": num(r["Nb épisodes vus"]), "total": num(r["Nb épisodes total"]),
                "statut": r["Statut"], "imdb": r["Id IMDB"],
            }))
    return out


def films(path):
    best = {}
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            key = r["Id Seriebox"] or r["Titre VO"]
            d = clean({
                "t": r["Titre VO"], "fr": r["Titre FR"] if r["Titre FR"] != r["Titre VO"] else None,
                "an": num(r["Année"]), "note": num(r["Note /20"]) or None, "vu": (r["Date vue"] or "")[:10],
                "genre": ", ".join(g for g in (r["Genre 1"], r["Genre 2"]) if g), "imdb": r["Id IMDB"],
                "fois": num(r["No visionnage"]),
            })
            if key not in best or (d.get("fois") or 0) > (best[key].get("fois") or 0):
                best[key] = d
    return list(best.values())


def livres(path):
    ws = openpyxl.load_workbook(path, read_only=True).active
    rows = ws.iter_rows(values_only=True)
    head = next(rows)
    out = []
    for row in rows:
        r = dict(zip(head, row))
        if not r.get("Titre VF"):
            continue
        out.append(clean({
            "t": r["Titre VF"], "vo": r["Titre VO"] if r["Titre VO"] != r["Titre VF"] else None,
            "par": r["Auteur(s)"], "an": num(r["Année"]), "pages": num(r["Nombre de pages"]),
            "genre": ", ".join(g for g in (r["Genre 1"], r["Genre 2"]) if g),
            "note": num(r["Note personnelle (/20)"]), "moy": num(r["Moyenne (/20)"]),
            "lu": iso(r["Date de lecture"]),
        }))
    return out


def corriger(data, chemin="data/notes_corrigees.tsv"):
    """Notes revues de mémoire par Jérémy, sans toucher aux exports. Ignorées dès que l'export change de note."""
    if not os.path.exists(chemin):
        return
    for l in open(chemin, encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        kind, titre, avant, apres, _ = l.rstrip("\n").split("\t")
        for x in data[kind]:
            if x["t"] == titre and x.get("note") == num(avant):
                x["note"] = num(apres)


def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else "data/bibliotheque.json"
    src = {k: latest(p) for k, p in {
        "series": "data/seriebox/*_series.csv", "films": "data/seriebox/*_films_vus.csv",
        "livres": "data/livraddict/*_lus.xlsx", "wishlist": "data/livraddict/*_wishlist.xlsx"}.items()}
    data = {"sources": {k: os.path.basename(v) for k, v in src.items() if v}}
    data["series"] = series(src["series"]) if src["series"] else []
    data["films"] = films(src["films"]) if src["films"] else []
    data["livres"] = livres(src["livres"]) if src["livres"] else []
    data["wishlist"] = livres(src["wishlist"]) if src["wishlist"] else []
    corriger(data)
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(dest, {k: len(v) for k, v in data.items() if isinstance(v, list)}, os.path.getsize(dest), "octets")


if __name__ == "__main__":
    main()
