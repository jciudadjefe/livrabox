"""Date de sortie et nombre de vues de vidéos YouTube, lus dans les flux RSS publics des chaînes.

Usage : python3 scripts/youtube_stats.py [--channel <channelId> ...] <videoId> [<videoId> ...]
Sortie : une ligne JSON par vidéo {"videoId", "publishedAt", "views", "statsDate"}.

Les flux RSS (www.youtube.com/feeds/videos.xml) donnent les 15 dernières vidéos de chaque chaîne,
avec la date exacte et le nombre de vues (media:statistics). Les pages /watch ne sont pas lisibles
depuis l'environnement cloud (redirection vers le consentement Google, hôte bloqué).
Le script lit toutes les chaînes de youtube_feeds.py (CHAINES et DECOUVERTES) plus celles passées
avec --channel. Pour une vidéo absente des flux (plus ancienne que les 15 dernières de sa chaîne), repli sur la page
de recherche YouTube : vues seulement, "publishedAt": null (garder la date déjà connue).
À lancer sur les nouvelles recos (tâche du vendredi) et pour rafraîchir les vues des vidéos encore à voir.
"""
import datetime
import json
import os
import sys
import urllib.request
import re
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from youtube_feeds import CHAINES, DECOUVERTES, NS  # noqa: E402


def feed(cid):
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + cid
    with urllib.request.urlopen(url, timeout=20) as r:
        root = ET.fromstring(r.read())
    for e in root.findall("a:entry", NS):
        vid = e.find("yt:videoId", NS).text
        st = e.find("m:group/m:community/m:statistics", NS)
        yield vid, {
            "publishedAt": e.find("a:published", NS).text,
            "views": int(st.get("views")) if st is not None else None,
        }


def search(vid, query=None):
    """Repli : page de recherche YouTube (lisible en urllib), donne les vues mais pas la date exacte."""
    q = urllib.parse.quote('"' + vid + '"' if query is None else query)
    req = urllib.request.Request(
        "https://www.youtube.com/results?search_query=" + q + "&hl=fr&gl=FR",
        headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
                 "Accept-Language": "fr-FR"},
    )
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    i = html.find('"videoId":"' + vid + '"')
    if i < 0:
        return None
    m = re.search(r'"viewCountText":\{"simpleText":"([\d\s\u202f\xa0]+)vue', html[i:i + 6000])
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def main():
    args, extra = sys.argv[1:], []
    while "--channel" in args:
        i = args.index("--channel")
        extra.append(args[i + 1])
        del args[i:i + 2]
    wanted = set(args)
    found = {}
    cids = [v for v in CHAINES.values()] + [v[0] for v in DECOUVERTES.values()] + extra
    for cid in dict.fromkeys(cids):
        if wanted <= set(found):
            break
        try:
            for vid, d in feed(cid):
                if vid in wanted:
                    found[vid] = d
        except Exception as e:
            print("flux illisible " + cid + " : " + str(e), file=sys.stderr)
    today = datetime.date.today().isoformat()
    for vid in args:
        d = found.get(vid, {"publishedAt": None, "views": None})
        if d["views"] is None:
            try:
                d["views"] = search(vid)
            except Exception as e:
                print("recherche illisible " + vid + " : " + str(e), file=sys.stderr)
        print(json.dumps(dict(videoId=vid, statsDate=today, **d), ensure_ascii=False))


if __name__ == "__main__":
    main()
