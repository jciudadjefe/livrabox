# Mes critères de reco pour les séries

Tirés le 22/12/2026 de mes 286 séries commencées (export Seriebox du 28/11/2026, hors mini web-séries). Les familles (`data/seriebox/familles.txt`) ont été attribuées à la main par Claude. Une série peut en avoir plusieurs.

Chiffres à refaire après chaque export : `python3 scripts/noter_series.py stats`. Notes des recos : `python3 scripts/noter_series.py notes`, puis `appliquer`.

## Ce que montrent les notes et les abandons

| Famille | Séries | Note moyenne | 17 et plus | Finies | Lâchées en 5 épisodes ou moins |
|---|---|---|---|---|---|
| Mystère, mythologie, temps | 30 | 16,0 | 40 % | 69 % | 3 % |
| True crime documentaire | 11 | 16,2 | 40 % | 82 % | 9 % |
| Drame criminel | 21 | 16,2 | 45 % | 50 % | 10 % |
| Enquête | 38 | 15,6 | 33 % | 54 % | 6 % |
| SF | 35 | 15,4 | 29 % | 44 % | 22 % |
| Drame | 32 | 15,2 | 19 % | 41 % | 31 % |
| Comédie | 65 | 14,9 | 11 % | 38 % | 18 % |
| Horreur | 21 | 14,8 | 5 % | 26 % | 26 % |
| Costume et époque | 20 | 14,6 | 10 % | 25 % | 40 % |
| Super-héros | 19 | 14,4 | 11 % | 24 % | 6 % |
| Fantasy | 21 | 14,3 | 5 % | 24 % | 38 % |
| *Toutes* | 286 | 15,2 | 20 % | 42 % | 19 % |

- **Finir n'est pas aimer.** Les séries de 8 épisodes ou moins sont finies à 87 %, mais seules 13 % ont 17 ou plus. Le format court mérite un petit bonus, pas plus.
- **Un abandon n'est pas toujours un rejet.** Lâchée en 5 épisodes ou moins : 13,6 de moyenne, c'est un vrai non. Lâchée plus tard : 14,8, souvent de la lassitude.
- **Fictions sur des faits réels** (12 séries, petit échantillon) : une sur trois lâchée en 5 épisodes ou moins (*Show Me a Hero*, *When They See Us*, *Band of Brothers*).
- **Séries à une affaire par épisode** (13) : 15 % finies.

## La grille

1. Point de départ (moyenne si plusieurs familles) : mystère et true crime 8 ; drame criminel 7,5 ; enquête 7 ; SF, drame, espionnage, judiciaire, médical 6,5 ; thriller, comédie, horreur, animation 6 ; une affaire par épisode 5,5 ; costume, fantasy, super-héros 5.
2. Ajustements :
   - terminée en 26 épisodes ou moins : +0,5 ; environ 80 épisodes ou plus : -1 ;
   - en cours, ou saisons manquantes sur la plateforme : -0,5 ; arrêtée sans vraie fin : -1 ;
   - créateur dont j'ai aimé une série (17 et plus) : +1 ; créateur qui m'a laissé froid (14 et moins) : -1 ;
   - mafia et crime organisé : -2 (rejet que j'ai exprimé) ; fiction sur des faits réels : -1 ;
   - conseillée par un proche : +0,5.
3. Accueil public : +1 si 16,5 et plus sur Seriebox avec au moins 50 votes, ou 8,5 et plus sur IMDb ; +0,5 si 16 et plus avec au moins 30 votes, ou 8 et plus sur IMDb ; -0,5 sous 15 sur Seriebox avec au moins 30 votes ; -1 et plafond à 6 sous 7 sur IMDb.
4. Plafond : 9, et 7,5 quand il y a moins de 30 votes Seriebox. Arrondi au demi-point inférieur.

Les séries déjà commencées et aimées (*Fargo*, *Black Mirror*) gardent une note à part.

## Fiabilité

- Test sur les séries déjà notées, en cachant chaque fois la série à deviner : le quart le mieux classé par famille contient 34 % de séries à 17 et plus, le quart le moins bien classé 10 %. C'est mieux que le hasard, mais loin d'être sûr : la famille seule ne prédit pas la note exacte.
- Seul le poids des familles a été testé ainsi. Les ajustements sont des choix de Claude, appuyés sur les chiffres ci-dessus et sur ce que j'ai dit.
- L'accueil public n'est pas testé : l'export ne contient pas la moyenne des séries déjà vues.
