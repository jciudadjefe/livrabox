"""Recos de Suivi Médias <-> recommendations/recos.md.

Le fichier recos.md est la source des recos (titre, auteur, genre, stats, pourquoi, liens).
La page Suivi Médias le lit directement. La base de la page ne garde que ce que Jérémy coche
(statut, note, commentaire, progression), plus une copie du contenu en secours.

Usage :
  python3 scripts/recos_md.py export <dossier_json_db> [recos.md]   base -> md (une fois, ou pour repartir de la base)
  python3 scripts/recos_md.py json [recos.md] <dossier_sortie>      md -> un JSON par reco, à pousser avec ArtifactData update
  python3 scripts/recos_md.py check [recos.md]                      vérifie que le fichier se lit bien
"""
import glob
import json
import os
import re
import sys

MD = "recommendations/recos.md"
SECTIONS = [("livre", "Livres"), ("serie", "Séries"), ("film", "Films")]
# clé du md -> champ de la base. Même liste que dans ihm/carnet.html (MD_KEYS).
KEYS = [
    ("id", "id"), ("par", "by"), ("genre", "genre"), ("possédé", "owned"), ("envie livraddict", "wish"), ("source", "source"),
    ("lot", "batch"), ("ordre", "order"), ("moyenne", "avg"), ("votes", "votes"), ("lecteurs", "readers"),
    ("stats", "statsSource"), ("saisons", "seasons"), ("livraddict", "livraddict"), ("seriebox", "seriebox"),
    ("kindle", "shop"), ("prix", "price"), ("prix relevé le", "priceDate"), ("année", "year"), ("années", "years"), ("pages", "pages"), ("durée", "runtime"),
    ("plateformes", "platforms"), ("statut", "showStatus"), ("nombre de saisons", "nSeasons"), ("épisodes", "episodes"),
    ("durée épisode", "epRuntime"), ("pourquoi", "why"),
]
NUM = {"order", "year", "avg", "votes", "readers", "price", "pages", "runtime", "nSeasons", "episodes", "epRuntime"}
CONTENT = [f for _, f in KEYS if f != "id"] + ["title", "kind"]


def fmt(field, v):
    if field == "seasons":
        return ", ".join(str(x) for x in v)
    if field == "avg":
        return str(v).replace(".", ",")
    return str(v)


def export(src, out):
    docs = []
    for f in glob.glob(os.path.join(src, "*.json")):
        d = json.load(open(f))
        d = d.get("data", d)
        d["id"] = os.path.splitext(os.path.basename(f))[0]
        docs.append(d)
    lines = [
        "# Recos de Suivi Médias",
        "",
        "Source des recos affichées dans Suivi Médias. La page lit ce fichier tel quel.",
        "Ce que Jérémy coche (statut, note, commentaire, épisode vu) reste dans la base de la page.",
        "Format : un titre `###` par reco, puis des lignes `- clé : valeur`. Zéro spoil dans « pourquoi ».",
        "",
    ]
    for kind, label in SECTIONS:
        lines += ["## " + label, ""]
        for d in sorted((d for d in docs if d.get("kind") == kind), key=lambda d: (d.get("batch") or "", d.get("order") or 0)):
            lines.append("### " + d["title"])
            for key, field in KEYS:
                if field == "wish":
                    if d.get("wish"):
                        lines.append("- envie livraddict : oui")
                    continue
                if field == "owned":
                    if kind == "livre":
                        o = d.get("owned")
                        if o is None:
                            o = bool(re.search("kindle", d.get("source") or "", re.I))
                        lines.append("- possédé : " + ("oui" if o else "non"))
                    continue
                v = d.get(field)
                if v is None or v == "" or v == []:
                    continue
                if field == "shop" and re.search("kindle", d.get("source") or "", re.I):
                    continue
                lines.append("- " + key + " : " + fmt(field, v))
            lines.append("")
    open(out, "w").write("\n".join(lines))
    print(len(docs), "recos écrites dans", out)


def parse(path):
    kind, cur, out = None, None, []
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            kind = next((k for k, l in SECTIONS if l.lower() == m.group(1).lower()), None)
            cur = None
            continue
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m and kind:
            cur = {"title": m.group(1), "kind": kind}
            out.append(cur)
            continue
        m = re.match(r"^-\s*([^:]+?)\s*:\s*(.*)$", line)
        if m and cur is not None:
            key = m.group(1).strip().lower()
            field = dict(KEYS).get(key)
            if not field:
                continue
            v = m.group(2).strip()
            if field in NUM:
                v = float(v.replace(",", ".")) if v else None
                if v is not None and v.is_integer() and field != "avg" and field != "price":
                    v = int(v)
            elif field == "seasons":
                v = [int(x) for x in re.findall(r"\d+", v)]
            elif field in ("owned", "wish"):
                v = v.lower().startswith("o")
            cur[field] = v
    for r in out:
        if "id" not in r:
            raise SystemExit("Reco sans id : " + r["title"])
    return out


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == "export":
        export(a[1], a[2] if len(a) > 2 else MD)
    elif a[0] == "json":
        md, outdir = (a[1], a[2]) if len(a) > 2 else (MD, a[1])
        os.makedirs(outdir, exist_ok=True)
        for r in parse(md):
            doc = {f: r.get(f) for f in CONTENT}
            json.dump(doc, open(os.path.join(outdir, r["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
        print("JSON écrits dans", outdir)
    elif a[0] == "check":
        rs = parse(a[1] if len(a) > 1 else MD)
        print(len(rs), "recos lues :", ", ".join(r["id"] for r in rs))


if __name__ == "__main__":
    main()
