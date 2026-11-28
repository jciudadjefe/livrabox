# Livrabox

Dépôt privé qui regroupe mes profils de lecture et de visionnage, pour en tirer des recommandations personnalisées.

## Contenu

- [`profil.md`](profil.md) : mon profil de lecteur et de spectateur (ce que j'aime, ce que je n'aime pas, mes habitudes).

| Dossier | Rôle |
|---|---|
| `data/livraddict/` | Exports de mon profil [Livraddict](https://www.livraddict.com) (livres lus, en cours, à lire, notes) |
| `data/kindle/` | Livres achetés sur Kindle (d'après les reçus Amazon), avec leur statut lu ou à lire |
| `data/seriebox/` | Exports de mon profil [Seriebox](https://www.seriebox.com) (séries vues, en cours, à voir, notes) |
| `recommendations/` | Recommandations de lecture et de visionnage générées à partir des exports |

## Fonctionnement

1. Exporter les profils depuis Livraddict et Seriebox (CSV, HTML ou capture, peu importe le format).
2. Déposer les fichiers bruts dans le dossier `data/` correspondant, en les datant (ex. `2026-11-28_bibliotheque.csv`).
3. Les recommandations sont ajoutées dans `recommendations/`, une par date, avec les raisons de chaque suggestion.
