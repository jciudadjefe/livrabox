"""Lit les flux RSS publics des chaînes YouTube de Jérémy et liste les vidéos récentes.

Usage :
  python3 scripts/youtube_feeds.py [sortie.json]                 chaînes abonnées (référence, plus proposées)
  python3 scripts/youtube_feeds.py --decouvertes [sortie.json]   chaînes qu'il ne suit pas, pour les recos
Écrit une liste JSON (chaîne, genre, titre, date, vues, lien) et affiche les vidéos des 21 derniers jours.
"""
import datetime
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET

CHAINES = {
    "Joueur du Grenier": "UC_yP2DpIgs5Y1uWC0T03Chw",
    "Bazar du Grenier": "UCCMxHHciWRBBouzk-PGzmtQ",
    "OK Charlotte": "UCdIo52I8rkYknjdoYKbRZIg",
    "Benoît Le Corre": "UCr8f-mCR2qKrJRWJdtmQ-ZQ",
    "Depielo": "UCV4G8eTI0qxMbveC0rL3nkA",
    "Depielo+": "UCeGXJggnRMypSSkSh4I57bA",
    "Dryv": "UCaG3wZg4JV5-kuv4A9vC5YQ",
    "Eric Flag": "UCPJJkwm48LGt7LC6tUZMWZQ",
    "Feldup": "UCQVaKQcp4OxSg1eC6SF3NTw",
    "Fouloscopie": "UCLXDNUOO3EQ80VmD9nQBHPg",
    "Fabien Olicard": "UCTafEJoRl5myC8A50plIrng",
    "Les Revues du Monde": "UCnf0fDz1vTYW-sl36wbVMbg",
    "Obscuria": "UCiRXPBF5046g88LgXzVMzVQ",
    "Vzion": "UCUIGt6CyzmMMLkLiUlVz91A",
    "Sylvinq": "UCb6MVtOClXQ5Q7NXMH0M1fg",
    # "Aliens" (reportages) : chaîne non identifiée
}

# Chaînes qu'il ne suit pas, d'où viennent les recos. Nom -> (id, genre).
# Retours du 28/11/2026 : Micode et M. Bobine adoptées (donc retirées d'ici), Nota Bene rejetée,
# Mamytwink, Poisson Fécond, ScienceEtonnante, Hygiène Mentale et Fossoyeur de Films jugées bof.
# 30/11/2026 : AstronoGeek retirée (3 vidéos supprimées par Jérémy le 29/11).
# 01/12/2026 : Underscore_ retirée (3 vidéos supprimées), Le Monde à L'envers retirée (mauvais ID, chaîne morte).
#              Ajout de Le Dessous des Cartes (géopolitique) et Balade Mentale (étrange, vulgarisation).
# 04/12/2026 : peu de vidéos longues récentes chez les candidates, ajout de Doc Seven, Victoria Charlton,
#              Le Grand JD, Max Bird, Le monde en cartes, Scilabus et ARTE.
DECOUVERTES = {
    "Defakator": ("UCz8d9aIgjFatVW1IaCOmQRQ", "enquêtes et arnaques"),
    "Gaspard G": ("UCI-8QMy9n3I5Pv6mTmXoAXA", "reportage immersif"),
    "Charles Villa": ("UCjfPQ8Zo9NhrBa0tinsSUrQ", "reportage immersif"),
    "Mister Geopolitix": ("UCX9lsdsTKfTi1eqoyL-RS-Q", "géopolitique et espionnage"),
    "Thinkerview": ("UCQgWpmt02UtJkyO32HGUASQ", "interviews longues"),
    "Durendal": ("UCcliHNE38fJ4n4gYYB0TCQw", "cinéma, analyses"),
    "Captain Popcorn": ("UCZeyUZmGAyRLDfM2ir3q-OQ", "cinéma, analyses"),
    "Pierre Croce": ("UCC_r3spMB5i5QKgtdNVO0OQ", "cinéma, humour"),
    "Le Dessous des Cartes": ("UCHGMBrXUzClgjEzBMei-Jdw", "géopolitique et espionnage"),
    "Balade Mentale": ("UCS_7tplUgzJG4DhA16re5Yg", "mystères et vulgarisation"),
    "Monsieur Phi": ("UCqA8H22FwgBVcF3GJpp0MQw", "philo et paradoxes"),
    "Doc Seven": ("UC5Twj1Axp_-9HLsZ5o_cEQQ", "mystères et curiosités"),
    "Victoria Charlton": ("UCI4z28P09JTbIfhZ-aRFYfg", "true crime"),
    "Le Grand JD": ("UCzjd9v6DMprAAvOBB4sxBPA", "reportage immersif"),
    "Max Bird": ("UC-4WUubuVGowG_R7gdgesPA", "mystères et vulgarisation"),
    "Le monde en cartes": ("UCYA_ElxMgkJlvcKa4SM0dOg", "géopolitique et espionnage"),
    "Scilabus": ("UCeR8BYZS7IHYjk_9Mh5JgkA", "psychologie et vulgarisation"),
    "ARTE": ("UCwI-JbGNsojunnHbFAc0M4Q", "reportages et documentaires"),
}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}


def main():
    args = [a for a in sys.argv[1:] if a != "--decouvertes"]
    liste = {n: v for n, v in DECOUVERTES.items()} if "--decouvertes" in sys.argv else {n: (c, "abonnement") for n, c in CHAINES.items()}
    out = []
    for nom, (cid, genre) in liste.items():
        try:
            xml = urllib.request.urlopen("https://www.youtube.com/feeds/videos.xml?channel_id=" + cid, timeout=20).read()
        except Exception as e:  # une chaîne en panne ne bloque pas les autres
            print(nom, "ERREUR", e, file=sys.stderr)
            continue
        root = ET.fromstring(xml)
        for e in root.findall("a:entry", NS):
            st = e.find("m:group/m:community/m:statistics", NS)
            out.append({
                "channel": nom,
                "genre": genre,
                "videoId": e.find("yt:videoId", NS).text,
                "title": e.find("a:title", NS).text,
                "published": e.find("a:published", NS).text,
                "views": int(st.get("views")) if st is not None else None,
                "url": e.find("a:link", NS).get("href"),
            })
    with open(args[0] if args else "videos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    limite = (datetime.datetime.utcnow() - datetime.timedelta(days=21)).isoformat()
    for v in sorted(out, key=lambda v: v["published"], reverse=True):
        if v["published"] >= limite:
            print(v["published"][:10], v["channel"], "(" + v["genre"] + ")", "|", v["title"], "|", v["views"], "|", v["url"])


if __name__ == "__main__":
    main()
