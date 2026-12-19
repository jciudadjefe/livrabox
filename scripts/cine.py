"""Affiche des cinémas de Niort (CGR, Moulin du Roc) pour l'onglet « Au ciné » de Suivi Médias.

Usage : python3 scripts/cine.py <films.json> <dossier_seances> <sortie.json>

- films.json : liste des films à l'affiche, avec les champs de la fiche :
  {"title", "by", "sortie" (AAAA-MM-JJ), "runtime" (min), "genre", "presse", "spect" (notes AlloCiné /5 ou null),
   "allocine" (URL https), "reco" (note /10), "why" (liste de phrases courtes, zéro spoil), "jeunesse" (bool),
   "imdb" (note /10 ou absent), "aliases" (autres titres possibles, facultatif)}
- dossier_seances : un fichier texte par cinéma (cgr.txt, roc.txt), une ligne par film :
  Titre | AAAA-MM-JJ hh:mm(VF 3D) hh:mm(VO) ; AAAA-MM-JJ hh:mm(VF) ...
  (format relevé sur cinefil.com/cinema/cgr-niort-niort/programmation et /cinema/le-moulin-du-roc-niort-2/programmation)

Sortie : {"updated", "cinemas": {...}, "films": [... avec "seances": [{"c","d","h","v"}]]}
À copier ensuite dans /mnt/project-files/livrabox/data/cine/affiche.json (la page le lit là).
"""
import datetime
import json
import os
import re
import sys
import unicodedata

CINEMAS = {
    "cgr": {"name": "CGR Niort", "url": "https://www.cinefil.com/cinema/cgr-niort-niort/programmation"},
    "roc": {"name": "Moulin du Roc", "url": "https://www.cinefil.com/cinema/le-moulin-du-roc-niort-2/programmation"},
}


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def slug(s):
    return norm(s).replace(" ", "-")[:48]


def parse(path, cin):
    out = {}
    for line in open(path, encoding="utf-8"):
        if "|" not in line:
            continue
        title, rest = line.split("|", 1)
        seances = []
        for day in rest.split(";"):
            m = re.match(r"\s*(\d{4}-\d{2}-\d{2})(.*)", day)
            if not m:
                continue
            for h, v in re.findall(r"(\d{1,2}:\d{2})\(([^)]*)\)", m.group(2)):
                v = v.upper().replace("VOSTFR", "VO")
                seances.append({"c": cin, "d": m.group(1), "h": h.zfill(5), "v": " ".join(v.split())})
        out[norm(title)] = (title.strip(), seances)
    return out


def main():
    films_path, dossier, dest = sys.argv[1:4]
    films = json.load(open(films_path, encoding="utf-8"))
    seances = {}
    for cin in CINEMAS:
        p = os.path.join(dossier, cin + ".txt")
        if os.path.exists(p):
            for k, (t, s) in parse(p, cin).items():
                seances.setdefault(k, []).extend(s)
    used = set()
    for f in films:
        f["id"] = "c-" + slug(f["title"])
        f["seances"] = []
        for name in [f["title"]] + f.get("aliases", []):
            k = norm(name)
            if k in seances and k not in used:
                f["seances"] += seances[k]
                used.add(k)
        f["seances"].sort(key=lambda x: (x["d"], x["h"]))
        f.pop("aliases", None)
    missing = [k for k in seances if k not in used]
    if missing:
        print("Séances sans fiche film :", missing, file=sys.stderr)
    empty = [f["title"] for f in films if not f["seances"]]
    if empty:
        print("Fiches sans séance :", empty, file=sys.stderr)
    data = {"updated": datetime.date.today().isoformat(), "cinemas": CINEMAS, "films": films}
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    print(dest, len(films), "films,", sum(len(f["seances"]) for f in films), "séances")


if __name__ == "__main__":
    main()
