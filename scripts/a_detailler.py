"""Ce que Jérémy a coché dans Suivi Médias sans l'expliquer : les titres à lui faire détailler.

Usage : python3 scripts/a_detailler.py <fichier db_list> [autres collections...] [--max 5]

Un titre est à détailler s'il a un statut parlant (fini, abandonné, vu, rejeté…) sans commentaire, et
si le champ `compteRendu` est vide. Ce champ vaut « demande » une fois la question posée (on ne la
repose pas) et « fait » quand il a répondu. Les plus récents d'abord.
"""
import sys

from suivi import lire_base

QUESTIONS = {
    "fini": "ce que tu en as pensé", "vu": "ce que tu en as pensé",
    "abandonne": "ce qui t'a fait arrêter", "pas_fini": "ce qui t'a fait arrêter",
    "pas_pour_moi": "ce qui ne te tente pas", "pas_interesse": "ce qui ne te tente pas",
    "skippe": "ce qui ne te tente pas",
}


def a_detailler(docs):
    out = [d for d in docs.values() if d["data"].get("status") in QUESTIONS
           and not (d["data"].get("comment") or "").strip() and not d["data"].get("compteRendu")]
    return sorted(out, key=lambda d: d["data"].get("updatedAt") or "", reverse=True)


def main():
    args = sys.argv[1:]
    n = 5
    if "--max" in args:
        k = args.index("--max")
        n = int(args[k + 1])
        del args[k:k + 2]
    if not args:
        return print(__doc__)
    tous = a_detailler(lire_base(args))
    for d in tous[:n]:
        x = d["data"]
        note = "" if x.get("note") is not None or x["status"] not in ("fini", "vu") or "videoId" in x else " ; note sur 20 manquante"
        print(f"{d['id']} (version {d['version']}, {(x.get('updatedAt') or '')[:10]}) : {x.get('title')} — {QUESTIONS[x['status']]}{note}")
    print(len(tous), "titres à détailler,", min(n, len(tous)), "affichés")


if __name__ == "__main__":
    main()
