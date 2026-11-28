"""Lit les flux RSS publics des chaînes YouTube de Jérémy et liste les vidéos récentes.

Usage : python3 scripts/youtube_feeds.py [sortie.json]
Écrit une liste JSON (chaîne, titre, date, vues, lien) et affiche les vidéos des 21 derniers jours.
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
    # "Aliens" : chaîne à identifier
}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}


def main():
    out = []
    for nom, cid in CHAINES.items():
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
                "videoId": e.find("yt:videoId", NS).text,
                "title": e.find("a:title", NS).text,
                "published": e.find("a:published", NS).text,
                "views": int(st.get("views")) if st is not None else None,
                "url": e.find("a:link", NS).get("href"),
            })
    with open(sys.argv[1] if len(sys.argv) > 1 else "videos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    limite = (datetime.datetime.utcnow() - datetime.timedelta(days=21)).isoformat()
    for v in sorted(out, key=lambda v: v["published"], reverse=True):
        if v["published"] >= limite:
            print(v["published"][:10], v["channel"], "|", v["title"], "|", v["views"], "|", v["url"])


if __name__ == "__main__":
    main()
