# Mes critères de reco

**Recalcul automatique** : `python3 scripts/recalculer.py` réapprend les poids à partir des exports et de ce que je saisis dans le Suivi Médias (`data/suivi_notes.json`), puis renote tout. Un abandon sans note compte pour 13/20. La tâche du vendredi soir le lance chaque semaine. Un goût que j'exprime en mots n'est pas lu par le calcul : Claude le traduit en ajustement dans `data/notation_*.tsv`.

Séries d'abord, puis [films](#films) et [livres](#livres).

# Séries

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

- **Pourquoi j'abandonne** (mes réponses du 22/12/2026) : surtout par ennui, quand je trouve que la série perd en qualité. Un rythme lent me va si le mystère est fort, une fin ouverte ne me gâche rien, et les histoires dures ne me rebutent pas.

## La grille

1. **Note attendue sur 20**, calculée sur mes 275 séries notées qui ont une note IMDb (relevé du 22/12/2026, `data/seriebox/imdb_notes.tsv`). Effets, tous les autres critères égaux par ailleurs :
   - +0,7 par demi-point de plus sur IMDb ;
   - true crime documentaire +1,3 ; mystère +0,9 ; série française +0,5 ; drame criminel +0,4 ; enquête, thriller et espionnage +0,3 ;
   - costume -0,7 ; fantasy -0,7 ; animation -0,6 ; faits réels, comédie et judiciaire -0,2. Les autres familles comptent peu.
2. **Passage sur 10** : 14/20, « moyen pour moi », donne 5/10. Chaque point sur 20 en plus ajoute 1,6.
3. **Ajustements**, non testés sur mes notes :
   - terminée en 26 épisodes ou moins : +0,5 ; pas de malus pour une série longue, je peux m'y lancer si elle est excellente ;
   - en cours, ou saisons manquantes sur la plateforme : -0,5 ; arrêtée sans vraie fin : -0,5 (ce n'est pas un non d'office) ;
   - centrée sur des ados : -1 (ça ne m'intéresse plus trop, d'où l'abandon de *Stranger Things*) ;
   - créateur dont j'ai aimé une série (17 et plus) : +1 ; créateur qui m'a laissé froid (14 et moins) : -1 ;
   - disponible seulement sur Netflix : -2 (je n'y ai plus accès depuis le 31/12/2026) ;
   - mafia et crime organisé : -2 (rejet que j'ai exprimé) ; conseillée par un proche : +0,5.
4. Plafond à 9, arrondi au demi-point.

Les séries déjà commencées et aimées (*Fargo*, *Black Mirror*) gardent une note à part.

## Fiabilité

Test sur les séries déjà notées, en cachant chaque fois la note à deviner :

| Quart prédit | 17 et plus | 14 et moins |
|---|---|---|
| Le mieux classé | 45 % | 14 % |
| Deuxième | 22 % | 25 % |
| Troisième | 6 % | 35 % |
| Le moins bien classé | 3 % | 62 % |

- La grille trie bien les paris, mais ne devine pas une note exacte : elle se trompe en moyenne de 1,1 point sur 20, contre 1,3 en répondant toujours ma moyenne.
- Même dans le meilleur quart, une série sur deux n'est pas un coup de cœur.
- Les familles sont attribuées par Claude, et l'échantillon est petit pour certaines (true crime : 11, faits réels : 12).

# Films

Tirés de 701 films notés (22/12/2026), avec leur note IMDb, leur réalisateur et leurs scénaristes (`data/seriebox/imdb_films.tsv`). Moyenne 14,4, dont 13 % à 17 et plus. Calcul : `python3 scripts/noter_films_livres.py` (`test`, `notes`, `appliquer`), entrées dans `data/notation_films.tsv`.

- **La note IMDb compte plus que le genre.** Sous 6,5, presque jamais de coup de cœur ; à 8,5 et plus, 38 % de notes à 17 et plus.
- **Genres** : policier et biographie un peu au-dessus ; comédies policières et horrifiques, animation et comédies dramatiques en dessous.
- **Réalisateur et scénaristes** : on ajoute l'écart habituel entre mes notes pour leurs films et la note attendue. Scénaristes ajoutés le 01/01/2027 (remarque sur *Comancheria* : 13 à *Sicario*, du même scénariste) : le test à l'aveugle s'améliore un peu (erreur de 1,32 à 1,31).
- **Films d'avant 1960** : jamais proposés (dit le 01/01/2027).
- **Non testé** : +0,5 pour les films à twist et +0,5 pour les polars, parce que je les aime.
- **Livres, non testé** : +0,5 pour le voyage dans le temps (`temps`), goût exprimé le 01/01/2027.
- **Test à l'aveugle** : 30 % de 17 et plus dans le quart le mieux classé, 2 % dans le dernier. Erreur moyenne de 1,3 point sur 20, contre 1,5 en donnant toujours ma moyenne.

# Livres

Tirés de 82 livres notés (22/12/2026) : *Harry Potter*, *Lastman* et *Ramirez* comptent chacun pour un. Même script, entrées dans `data/notation_livres.tsv`.

- **L'auteur compte plus que la moyenne Livraddict.** Tous mes Thilliez ont 15 ou plus, Carrisi 16 ou 17, McFadden 16 et 18, Hoover 17 et 17.
- **La moyenne Livraddict aide peu** : *Vous n'aurez pas ma haine* 18 chez les autres, 12 chez moi.
- **Autrice à ne plus proposer** : Becky Chambers.
- **Le genre n'a pas amélioré la prédiction**, faute de livres. Ces réglages viennent donc de ce que j'ai dit ou de quelques livres, sans test : thriller et polar +0,5 ; SF à concept fort +0,5 ; espace +0,5 ; livre qui a donné un film +0,5 ; roman paru avant 1975 -0,5, sauf s'il a déjà le malus classique (dit le 27/12/2026) ; essai, récit vrai ou livre pratique -1 (envie de fiction, dit le 01/01/2027), sauf affaire criminelle vraie +0,5 (le true crime me prend toujours, 01/01/2027) ; fantasy -1 ; onirique ou contemplatif -1,5 ; trop de personnages -1,5 ; classique -1 ; pas de moyenne fiable -1.
- **Test à l'aveugle** (auteur et moyenne seulement) : 43 % de 17 et plus dans le quart le mieux classé, 5 % dans le dernier. Les deux quarts du milieu ne se distinguent pas, et l'erreur moyenne est presque la même qu'en donnant toujours ma moyenne (1,40 contre 1,43). La grille est donc **fragile** : elle repère surtout les auteurs sûrs et les livres à éviter.

Les notes sur 10 suivent la même échelle que les séries : 14/20 donne 5, chaque point en plus ajoute 1,6, plafond à 9.
- **Films français** : −0,5 (`francais`), « pas trop » son truc (dit le 01/01/2027). Ses notes vont dans ce sens, mais de peu : 14,3 de moyenne sur 130 films français, contre 14,6 pour les autres. Rien pour les séries françaises, qui lui réussissent.
- **Notes revues de mémoire** : `data/notes_corrigees.tsv`, appliquées par `scripts/bibliotheque.py` sans toucher aux exports.
- **Fin réputée délirante ou incompréhensible** : -1 (`fin`), films, livres et séries (*Donnie Darko* 11, *2001* 11). **Série dont la suite est réputée moins bonne** : -0,5 (`suite`) (*Severance*, *Ozark*, lâchées faute de nouveauté). Compté en silence : ne jamais l'écrire dans une fiche, un message ou un bilan (demande du 01/01/2027).
- **Pourquoi jamais 10** : le plafond est à 9. Test à l'aveugle sur 706 films (01/01/2027) : à 8,5 et plus, 54 % de notes à 17 et plus, 20 % à 14 et moins ; à 7-7,5, 25 % et 33 % ; sous 5, 2 % et 78 %. La grille écarte bien les ratés, elle ne garantit pas un coup de cœur.
