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
    "OK Charlotte": "UC4GRK0uZJ-cAoJNBusJE-QQ",
    "Benoît Le Corre": "UCr8f-mCR2qKrJRWJdtmQ-ZQ",
    "Depielo": "UCV4G8eTI0qxMbveC0rL3nkA",
    "Depielo+": "UCeGXJggnRMypSSkSh4I57bA",
    "Dryv": "UCM4Ye6Lr2Dv765nLWCNTj8A",
    "Eric Flag": "UCPJJkwm48LGt7LC6tUZMWZQ",
    "Feldup": "UCQVaKQcp4OxSg1eC6SF3NTw",
    "Fouloscopie": "UCLXDNUOO3EQ80VmD9nQBHPg",
    "Fabien Olicard": "UCTafEJoRl5myC8A50plIrng",
    "Les Revues du Monde": "UCnf0fDz1vTYW-sl36wbVMbg",
    "Obscuria": "UCiRXPBF5046g88LgXzVMzVQ",
    "Vzion": "UCUIGt6CyzmMMLkLiUlVz91A",
    "Sylvqin": "UCseGV3amBLISlIOMQodPfVQ",
    "Aliens": "UC4d4LhJqD2WjRX3wGSM6_cw",
    # Chaînes adoptées après les recos du 28/11/2026.
    "Micode": "UCYnvxJ-PKiGXo_tYXpWAC-w",
    # 18/12/2026 : l'export Takeout du 12/12 ne contient pas la liste des abonnements, seulement l'historique.
    # IDs de Dryv, OK Charlotte, Sylvqin et Aliens corrigés d'après l'historique. Ajout des chaînes non musicales
    # qu'il regarde souvent (90 derniers jours) : ce ne sont pas des découvertes.
    "Le Règlement": "UCcqe1EHmdaLVBwfqk5OtmXw",
    "LucasParleF1": "UCt25qnVXVq83duXaOZe5B5g",
    "G Milgram": "UCAoUBng0Mfu0qn4lPimS6MA",
    "GTWorld": "UC-yHapH6mW1ceZ_5PDUf1_g",
    "JOYCA": "UCow2IGnug1l3Xazkrc5jM_Q",
    "Major Mouvement": "UCsnRkRtbTyISkfGTGwM7VfQ",
    "Running Addict": "UCmCDB-4GipeUL6N9o4gJLqA",
    "Arthur Fu Bandini": "UCzWl8-BIuBjSdDnRwcMO2JQ",
    "EGO": "UCxH16958KSxT4Z9yL_9JYtw",
    "Scilabus": "UCeR8BYZS7IHYjk_9Mh5JgkA",
}

# Chaînes qu'il ne suit pas, d'où viennent les recos. Nom -> (id, genre).
# Retours du 28/11/2026 : Micode et M. Bobine adoptées (donc retirées d'ici), Nota Bene rejetée,
# Mamytwink, Poisson Fécond, ScienceEtonnante, Hygiène Mentale et Fossoyeur de Films jugées bof.
# 30/11/2026 : AstronoGeek retirée (3 vidéos supprimées par Jérémy le 29/11).
# 01/12/2026 : Underscore_ retirée (3 vidéos supprimées), Le Monde à L'envers retirée (mauvais ID, chaîne morte).
#              Ajout de Le Dessous des Cartes (géopolitique) et Balade Mentale (étrange, vulgarisation).
# 04/12/2026 : peu de vidéos longues récentes chez les candidates, ajout de Doc Seven, Victoria Charlton,
#              Le Grand JD, Max Bird, Le monde en cartes, Scilabus et ARTE.
#              Même soir, retour de Jérémy : pas de politique ni de géopolitique (retrait de Mister Geopolitix,
#              Thinkerview, Gaspard G, Le Dessous des Cartes, Le monde en cartes) ; Doc Seven et Balade Mentale
#              déjà connues ; Victoria Charlton et Le Grand JD retirées (2 vidéos supprimées chacune).
DECOUVERTES = {
    "Defakator": ("UCz8d9aIgjFatVW1IaCOmQRQ", "enquêtes et arnaques"),
    "Charles Villa": ("UCjfPQ8Zo9NhrBa0tinsSUrQ", "reportage immersif"),
    "Durendal": ("UCcliHNE38fJ4n4gYYB0TCQw", "cinéma, analyses"),
    "Captain Popcorn": ("UCZeyUZmGAyRLDfM2ir3q-OQ", "cinéma, analyses"),
    "Pierre Croce": ("UCC_r3spMB5i5QKgtdNVO0OQ", "cinéma, humour"),
    "Monsieur Phi": ("UCqA8H22FwgBVcF3GJpp0MQw", "philo et paradoxes"),
    "Max Bird": ("UC-4WUubuVGowG_R7gdgesPA", "mystères et vulgarisation"),
    "ARTE": ("UCwI-JbGNsojunnHbFAc0M4Q", "reportages et documentaires"),
    # 11/12/2026 : candidates trop maigres en vidéos longues récentes, ajout de chaînes trouvées par recherche YouTube.
    "Ælyn": ("UCVLwqB_2VR2-khCqmV2NByQ", "mystères d'Internet"),
    "Conte Fécond": ("UCLkfFkC0ALEmRdzYV6UQUag", "mystères d'Internet"),
    "Qin Hui": ("UCUuh7O6Cnp1lBgfYkD_SzCQ", "tech et immersion"),
    "L'envers du décode": ("UCrgBTSEQo13M5P7O9Rf7-oQ", "tech, vulgarisation"),
    "Fracture": ("UCHiOLb3zU6m3dCavx-0Zgyw", "espionnage, témoignages"),
    "Le Réseau": ("UC3s2TAc90Gyy3-ICd8EPiYw", "espionnage, récits"),
    "Les Coulisses soviétiques": ("UCGn2AjaxI1Psq37OtiuQidw", "espionnage, récits"),
    "Guibar": ("UC3XwDBO3dzyuPlTvRB-cGVg", "reportage immersif"),
    "Tibi Jones": ("UCSDx1E2Z9eDv0pEgW4_yubA", "reportage immersif"),
    "Léonard": ("UCWfxFVx8PSo6PejtcOR_69g", "reportage immersif"),
    # 18/12/2026 : Le Règlement (regardée 12 fois depuis octobre) et Scilabus (30 vidéos vues avant) passent dans CHAINES.
    "Conkerax": ("UCnyXbcCPqBOf_qXjyNF7dlg", "jeu vidéo, documentaires"),
    "Le Sous-Texte": ("UCAQbSQt1oEoEvC3508HgqIw", "cinéma et séries, analyses"),
    # 25/12/2026 : Jérémy veut des youtubeurs plus variés. Immersion (reportages télé) retirée, chaînes trouvées par recherche.
    "Hors Norme": ("UCssceXd5H390j573Eys-OIg", "histoires vraies"),
    "Victor B.": ("UCKpRJZK14ZH7ffHtXMwPcTg", "cinéma, analyses"),
    "PADAWAMHD": ("UCi0sGhbsYQSQTyfKmyoeqYg", "séries, analyses"),
    "Hardisk": ("UCA6rJQnIFgQOcjO-xtNV7lg", "histoires vraies"),
    "Nico Mathieux": ("UCW0c8H6A5860RyfkXwxBpnQ", "aventure"),
    "Max Dionne.": ("UCtysFd3LiVG-iRSV-DvRFMQ", "mystères"),
    "AVRE": ("UC4M0_pdWJeWRrHigdXOJ0AQ", "cinéma, histoire"),
    "Turbo": ("UC-cg9O1ye0isKYIbeHvPhog", "sport auto"),
    "Dossiers du JV": ("UCYfOtwRdGWpWNz4bTbi26BA", "jeu vidéo, documentaires"),
    "BATZAIR": ("UCCU2Tvanl8gLaJ7pYDuIYkg", "humour, tests"),
    "L'Œil du Paddock": ("UCoUAvoveOaQkrrHRnZVppmA", "sport auto"),
    "Urbexploreur": ("UCD4mPfLOVQYWshf9EPwycGw", "exploration"),
    # 01/01/2027 : aucune vidéo de la liste ne le tentait. Chaînes plus proches de ce qu'il regarde vraiment
    # (défis entre potes, humour, auto, jeu vidéo, course à pied). À regarder avant les précédentes.
    "Sylvain Lyve": ("UCB9gfNOymNLIm5J8lf4MhtA", "auto, humour"),
    "Natoo": ("UCtihF1ZtlYVzoaj_bKLQZ-Q", "humour, défi"),
    "Elian Ventre": ("UCdzO9mE0Fthril_5U0sn6zQ", "humour, défi"),
    "madroz": ("UCFSvX2oTCfUrxKovzDggwgQ", "défi, coulisses"),
    "TERO": ("UCvs886SjTVAUojZxDrfmF4w", "jeu vidéo, mystère"),
    "Nuja": ("UCQHlzESFO2Yxc6pviTIvknw", "jeu vidéo, speedrun"),
    "Mush": ("UCKygYscyPCRhDQmJmR4mOiQ", "esport, portraits"),
    "Monsieur Plouf": ("UCrt_PUTF9LdJyuDfXweHwuQ", "jeu vidéo, humour"),
    "Simon Puech": ("UCMQSwUNSnMOP4IRysfeg8EA", "enquêtes légères"),
    "Mathieu Blanchard": ("UCEfnxfmu97bdAm1HI3xWoiQ", "course à pied, films"),
    "Tev - Ici Japon": ("UCeGEv5MBdmGMgZFPrAlEmFA", "voyage, défi"),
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
