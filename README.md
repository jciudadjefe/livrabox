# Livrabox

Dépôt privé qui regroupe mes profils de lecture et de visionnage, pour en tirer des recommandations personnalisées.

## Contenu

- [`profil.md`](profil.md) : mon profil de lecteur et de spectateur (ce que j'aime, ce que je n'aime pas, mes habitudes).

| Dossier | Rôle |
|---|---|
| `data/livraddict/` | Exports de mon profil [Livraddict](https://www.livraddict.com) (livres lus, en cours, à lire, notes) |
| `data/kindle/` | Livres achetés sur Kindle (d'après les reçus Amazon), avec leur statut lu ou à lire |
| `data/seriebox/` | Exports de mon profil [Seriebox](https://www.seriebox.com) (séries vues, en cours, à voir, notes) |
| `ihm/` | Source du [Suivi Médias](https://claude.ai/artifact/4mMb77oqPttE86Ez6itgVM), la page où je coche les recos et ma liste de vidéos YouTube, et de [SportTV](https://claude.ai/artifact/1TJxP8Y2g7nFCKYcQAokBk), le sport à la télé sans spoil |
| `recommendations/` | Recommandations de lecture et de visionnage générées à partir des exports |

## Fonctionnement

1. Exporter les profils depuis Livraddict et Seriebox (CSV, HTML ou capture, peu importe le format).
2. Déposer les fichiers bruts dans le dossier `data/` correspondant, en les datant (ex. `2026-11-28_bibliotheque.csv`).
3. Les recommandations sont ajoutées dans `recommendations/`, une par date, avec les raisons de chaque suggestion.

## Suivi Médias

Le [Suivi Médias](https://claude.ai/artifact/4mMb77oqPttE86Ez6itgVM) (privé, utilisable sur téléphone) affiche les recos livres, séries et films, et ma liste de vidéos YouTube. Pour chaque reco : ça me tente, en cours, fini, abandonné, pas pour moi, déjà lu ou vu, avec une note sur 20 et un commentaire. Pour chaque vidéo : à voir, vu, pas fini, skippé, plus tard, et un avis.

Les recos sont rédigées dans `recommendations/recos.md` : la page lit ce fichier directement et garde seulement mes coches dans sa base. L'onglet Livres se filtre par possession (à acheter, déjà possédés) et par genre.

Les données vivent dans la base du carnet (collections `recos`, `youtube` et `chaines` pour les chaînes YouTube conseillées). Claude les lit, met `profil.md` à jour, marque les entrées traitées comme « prises en compte » et y ajoute les nouvelles recos.
