"""Recalcule toutes les notes de reco à partir des exports et de ce que Jérémy a saisi dans Suivi Médias.

Usage :
  python3 scripts/recalculer.py <collection recos> [collection cine ...] <dossier de sortie>

Les fichiers d'entrée viennent de db_list (as_file). Le script :
  1. enregistre notes et statuts dans data/suivi_notes.json ;
  2. réapprend les poids (séries, films, livres) et écrit notes et ordre dans recommendations/recos.md ;
  3. écrit dans le dossier de sortie un JSON par fiche à mettre à jour, et ops.json (à passer à db_write_files) ;
  4. affiche ce qui a changé, et les fiches qui n'ont pas encore de critères.
Il ne lit pas profil.md : un goût exprimé en mots se traduit à la main en ajustement dans data/notation_*.tsv.
"""
import json
import os
import re
import subprocess
import sys

import noter_films_livres
import noter_series
from noter_series import fr, lignes, note_actuelle
from recos_md import MD, parse
from suivi import CLOS, enregistrer, lire_base


def main():
    if len(sys.argv) < 3:
        return print(__doc__)
    *entrees, sortie = sys.argv[1:]
    docs = lire_base(entrees)
    recos_db = lire_base(entrees[:1])
    saisies = enregistrer(docs)
    avant = {r["id"]: note_actuelle(r) for r in parse(MD)}
    ici = os.path.dirname(os.path.abspath(__file__))
    for s in ("noter_series.py", "noter_films_livres.py"):
        subprocess.run([sys.executable, os.path.join(ici, s), "appliquer"], check=True)

    os.makedirs(sortie, exist_ok=True)
    recos = {r["id"]: r for r in parse(MD)}
    calcul = {**noter_series.notes()[1], **noter_films_livres.notes()[1]}
    ops, change = [], []
    for i, d in recos_db.items():
        x = d["data"]
        if i in recos:
            maj = {k: recos[i].get(k) for k in ("why", "order", "price", "priceDate") if recos[i].get(k) != x.get(k)}
            if not maj.keys() & {"why", "price", "priceDate"}:  # l'ordre seul ne change rien à l'affichage
                maj = {}
        else:  # fiche créée par la recherche, qui n'existe qu'en base
            why = re.sub(r"Note de reco : [\d,]+/10", f"Note de reco : {fr(calcul[i])}/10", x.get("why") or "") if i in calcul else x.get("why")
            maj = {"why": why} if why != x.get("why") else {}
        if maj:
            f = os.path.abspath(os.path.join(sortie, i + ".json"))
            json.dump(maj, open(f, "w", encoding="utf-8"), ensure_ascii=False)
            ops.append({"op": "update", "path": "recos/" + i, "file_path": f, "ifVersion": d["version"]})
    json.dump(ops, open(os.path.join(sortie, "ops.json"), "w"))
    for i, r in recos.items():
        if avant.get(i) != note_actuelle(r):
            change.append(f"  {r['title']} : {fr(avant.get(i) or 0)} -> {fr(note_actuelle(r) or 0)}")
    print(len(saisies), "statuts ou notes lus dans Suivi Médias ;", len(ops), "fiches à mettre à jour en base")
    print("Notes de reco modifiées :" if change else "Aucune note de reco modifiée.")
    print("\n".join(change))

    connus = {l[0] for f in ("series", "films", "livres") for l in lignes(f"data/notation_{f}.tsv")}
    vus = {t.lower() for s in json.load(open("data/bibliotheque.json"))["series"] for t in (s["t"], s.get("fr") or s["t"])}
    sans = [i for i, d in docs.items() if i not in connus and d["data"].get("kind") != "doc" and str(d["data"].get("title")).lower() not in vus
            and (i not in recos or (d["data"].get("note") is not None and recos[i]["kind"] != "livre"))
            and (d["data"].get("note") is not None or d["data"].get("status") not in CLOS + ("vu", "pas_interesse"))]
    if sans:
        print("Sans critères (à ajouter dans data/notation_*.tsv ; un livre va d'abord dans recos.md) :", ", ".join(sorted(sans)))


if __name__ == "__main__":
    main()
