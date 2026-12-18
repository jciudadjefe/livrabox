#!/usr/bin/env python3
"""Synchronise une vraie playlist YouTube « À voir (Claude) » dans le compte de Jérémy.

Lit les identifiants dans l'environnement (jamais dans le dépôt) :
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  (OAuth, scope https://www.googleapis.com/auth/youtube)

Usage :
  python3 scripts/youtube_playlist.py check            # dit si les identifiants marchent
  python3 scripts/youtube_playlist.py sync ID1 ID2 …   # la playlist contient exactement ces vidéos, dans cet ordre
Affiche l'URL de la playlist à la fin. Coût API : ~50 unités par ajout ou retrait (quota 10 000/jour).
"""
import json, os, sys, urllib.parse, urllib.request

TITLE = "À voir (Claude)"
API = "https://www.googleapis.com/youtube/v3/"

def token():
    need = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
    miss = [k for k in need if not os.environ.get(k)]
    if miss:
        sys.exit("Identifiants absents : " + ", ".join(miss) + " (à ajouter dans l'environnement du projet).")
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]

def call(tok, method, path, params=None, body=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read()
        return json.loads(txt) if txt else {}

def playlist_id(tok):
    page = None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if page: p["pageToken"] = page
        res = call(tok, "GET", "playlists", p)
        for it in res.get("items", []):
            if it["snippet"]["title"] == TITLE:
                return it["id"]
        page = res.get("nextPageToken")
        if not page: break
    res = call(tok, "POST", "playlists", {"part": "snippet,status"},
               {"snippet": {"title": TITLE, "description": "Vidéos conseillées par Claude, mises à jour chaque vendredi."},
                "status": {"privacyStatus": "private"}})
    return res["id"]

def items(tok, pid):
    out, page = [], None
    while True:
        p = {"part": "snippet", "playlistId": pid, "maxResults": 50}
        if page: p["pageToken"] = page
        res = call(tok, "GET", "playlistItems", p)
        out += [(it["id"], it["snippet"]["resourceId"]["videoId"]) for it in res.get("items", [])]
        page = res.get("nextPageToken")
        if not page: return out

def sync(ids):
    tok = token(); pid = playlist_id(tok)
    cur = items(tok, pid)
    keep = set(ids); have = {v for _, v in cur}
    removed = added = 0
    for item_id, vid in cur:
        if vid not in keep:
            call(tok, "DELETE", "playlistItems", {"id": item_id}); removed += 1
    for pos, vid in enumerate(ids):
        if vid not in have:
            call(tok, "POST", "playlistItems", {"part": "snippet"},
                 {"snippet": {"playlistId": pid, "position": pos, "resourceId": {"kind": "youtube#video", "videoId": vid}}}); added += 1
    print(json.dumps({"playlistId": pid, "url": "https://www.youtube.com/playlist?list=" + pid, "added": added, "removed": removed, "total": len(ids)}, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "sync"):
        sys.exit(__doc__)
    if sys.argv[1] == "check":
        tok = token(); print(json.dumps({"ok": True, "playlistId": playlist_id(tok)}))
    else:
        ids = [a for a in sys.argv[2:] if len(a) == 11][:200]
        sync(ids)
