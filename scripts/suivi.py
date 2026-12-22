"""Notes et abandons saisis par Jérémy dans Suivi Médias, gardés dans data/suivi_notes.json.

Ils complètent les exports Seriebox et Livraddict (et les remplacent quand ils portent sur la même œuvre).
"""
import json
import os

FICHIER = "data/suivi_notes.json"
NOTE_ABANDON = 13  # abandon sans note : ses abandons rapides de séries ont 13,6 de moyenne
CLOS = ("fini", "abandonne", "pas_pour_moi", "deja")


def lire_base(chemins):
    """Documents d'un ou plusieurs fichiers rendus par db_list (as_file) : un objet JSON par ligne."""
    docs = {}
    for c in chemins:
        for l in open(c, encoding="utf-8"):
            if "{" in l:
                d = json.loads(l[l.index("{"):])
                docs[d["id"]] = d
    return docs


def enregistrer(docs):
    out = {}
    for i, d in sorted(docs.items()):
        x = d["data"]
        if x.get("status") or x.get("note") is not None:
            x = {"kind": "film", **x}  # la collection cine n'a pas de champ kind
            out[i] = {k: x.get(k) for k in ("kind", "title", "status", "note") if x.get(k) is not None}
    json.dump(out, open(FICHIER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def suivi(kind):
    """{id: note /20} des œuvres notées ou abandonnées."""
    if not os.path.exists(FICHIER):
        return {}
    out = {}
    for i, x in json.load(open(FICHIER, encoding="utf-8")).items():
        if x.get("kind") != kind:
            continue
        if x.get("note") is not None:
            out[i] = float(x["note"])
        elif x.get("status") == "abandonne":
            out[i] = NOTE_ABANDON
    return out


def closes():
    if not os.path.exists(FICHIER):
        return set()
    return {i for i, x in json.load(open(FICHIER, encoding="utf-8")).items() if x.get("status") in CLOS}
