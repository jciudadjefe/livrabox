# Mes critères de reco pour les séries

Tirés le 22/12/2026 de mes 286 séries commencées (export Seriebox du 28/11/2026, hors mini web-séries). Les familles (`data/seriebox/familles.txt`) ont été attribuées à la main par Claude. Une série peut en avoir plusieurs.

À refaire après chaque export : `python3 scripts/noter_series.py stats` (tableau) et `test` (fiabilité). Notes des recos : `notes`, puis `appliquer`.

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

- **La note IMDb est le meilleur indice que j'ai trouvé.** Sous 7,5 : 13,7 de moyenne chez moi et 4 % de notes à 17 et plus. À 8,6 et plus : 15,9 et 35 %. Le nombre de votes n'ajoute rien une fois la note connue.
- **Finir n'est pas aimer.** Les séries de 8 épisodes ou moins sont finies à 87 %, mais seules 13 % ont 17 ou plus. Le format court mérite un petit bonus, pas plus.
- **Un abandon n'est pas toujours un rejet.** Lâchée en 5 épisodes ou moins : 13,6 de moyenne, c'est un vrai non. Lâchée plus tard : 14,8, souvent de la lassitude.
- **Fictions sur des faits réels** (12 séries, petit échantillon) : une sur trois lâchée en 5 épisodes ou moins (*Show Me a Hero*, *When They See Us*, *Band of Brothers*).
- **Séries à une affaire par épisode** (13) : 15 % finies.

## La grille

1. **Note attendue sur 20**, calculée sur mes 277 séries notées qui ont une note IMDb (relevé du 22/12/2026, `data/seriebox/imdb_notes.tsv`). Effets, tous les autres critères égaux par ailleurs :
   - +0,7 par demi-point de plus sur IMDb ;
   - true crime documentaire +1,3 ; mystère +0,9 ; série française +0,5 ; drame criminel +0,4 ; enquête, thriller et espionnage +0,3 ;
   - costume -0,7 ; fantasy -0,7 ; animation -0,6 ; faits réels, comédie et judiciaire -0,2. Les autres familles comptent peu.
2. **Passage sur 10** : 14/20, « moyen pour moi », donne 5/10. Chaque point sur 20 en plus ajoute 1,6.
3. **Ajustements**, non testés sur mes notes :
   - terminée en 26 épisodes ou moins : +0,5 ; environ 80 épisodes ou plus : -1 ;
   - en cours, ou saisons manquantes sur la plateforme : -0,5 ; arrêtée sans vraie fin : -1 ;
   - créateur dont j'ai aimé une série (17 et plus) : +1 ; créateur qui m'a laissé froid (14 et moins) : -1 ;
   - mafia et crime organisé : -2 (rejet que j'ai exprimé) ; conseillée par un proche : +0,5.
4. Plafond à 9, arrondi au demi-point.

Les séries déjà commencées et aimées (*Fargo*, *Black Mirror*) gardent une note à part.

## Fiabilité

Test sur les séries déjà notées, en cachant chaque fois la note à deviner :

| Quart prédit | 17 et plus | 14 et moins |
|---|---|---|
| Le mieux classé | 46 % | 13 % |
| Deuxième | 22 % | 26 % |
| Troisième | 6 % | 33 % |
| Le moins bien classé | 3 % | 62 % |

- La grille trie bien les paris, mais ne devine pas une note exacte : elle se trompe en moyenne de 1,1 point sur 20, contre 1,3 en répondant toujours ma moyenne.
- Même dans le meilleur quart, une série sur deux n'est pas un coup de cœur.
- Les familles sont attribuées par Claude, et l'échantillon est petit pour certaines (true crime : 11, faits réels : 12).
