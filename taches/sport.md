# Sport à la télé : page SportTV

Page privée de Jérémy : https://claude.ai/artifact/1TJxP8Y2g7nFCKYcQAokBk (slug `03ac6731-0b7e-4ad9-943f-a344ea6901db`, source `ihm/sporttv.html`). Reprise du projet « Sport TV » le 01/01/2027. Les tâches n'écrivent que dans la base (outils `db_get`, `db_list`, `db_write`, `db_write_files` du serveur claude-artifacts, via ToolSearch) ; elles ne republient jamais la page.

Une seule tâche récurrente, chaque matin : partie A tous les jours, puis partie B le jeudi. Elle programme des synchros ponctuelles (partie C) après les courses.

## Règle n°1 : anti-spoil absolu

- Jérémy ne veut aucun résultat (qualifs, course, classement, vainqueur, pole, abandon, réaction) d'une épreuve qu'il n'a pas vue. Jamais de résultat, ni de nom d'athlète avec sa place, dans un message, un titre, un résumé, une notification, un commit ou un champ non masqué.
- La page masque seulement : `result` / `results`, `summary` / `summaries`, `standings` / `standingsById`, et les news sans `safe`. Ne sont JAMAIS masqués : `note`, `tv`, `moved`, noms d'épreuves et de sessions, libellés de liens, tout `content/discover`.
- `seen/state` : lecture seule, seule la page l'écrit. `true` = vu, `"skip"` = pas dispo (compte comme vu), `"want"` = ça me tente, `"no"` = pas envie.
- Ne change jamais un id d'épreuve ou de session existant : la case cochée serait perdue. Une course déplacée garde son id, seul `start` change.
- Clé d'une case : `sport:eventId|sessionId` pour toute épreuve commençant à partir du 01/02/2027 ; `eventId|sessionId` avant (F1 et MotoGP partageaient leurs cases). Le cyclo-cross est toujours préfixé. Dans `results`, la clé reste toujours `eventId|sessionId`, sans préfixe.

## Ce que Jérémy suit

- F1 (priorité n°1 ; essais libres `protected:false`, tout le reste protégé), biathlon (Coupe du monde et Mondiaux), cyclo-cross (découvert le 01/01/2027, onglet demandé le même jour), MotoGP (course seulement, jamais de sprint), IndyCar, WEC / ELMS, courses près de Niort.
- Résultats : top 5 et tous les Français, hommes et femmes. Liens YouTube `https://www.youtube.com/watch?v=ID` ou Canal+, jamais formula1.com. Libellés neutres (« Highlights qualifs · YouTube »).
- Il aime les courses où tout le monde part en même temps. Jamais de rallye, slalom, ski alpin, saut à ski ni sport d'équipe.
- Sports qu'il ne connaît pas : la présence de Français est un vrai plus (01/01/2027). À niveau égal, choisis la course où il y en a, et dis-le.
- Abonnement : Canal+ Sport (avec Eurosport) en cours jusqu'au 31/05/2027. Il ne compte pas se passer de Canal+ ensuite, à cause de la F1 (01/01/2027) : ne change rien aux chaînes, le point se fait en avril.
- Dakar 2027 (9 au 23 janvier) : dans « À découvrir » seulement, sans onglet. Il le suit un peu, pour Fernando Alonso ; le rallye en général ne lui plaît pas. Jamais de position, d'abandon ni de classement dans la fiche ; n'y change que les horaires.
- Cross du Campaccio (6 janvier 2027) : cherche la diffusion la veille et complète `tv`.

## Onglet Cyclo-cross (`sport-cyclocross`)

- Une épreuve par course, sessions `femmes` (« Course F ») et `hommes` (« Course H »), toutes `protected`. Clé des cases toujours préfixée : `cyclocross:eventId|sessionId`. Chaîne différente pour les femmes et les hommes : `tv` et `note` sur la session.
- Champs d'épreuve en plus : `serie` (`cm` Coupe du monde, `sp` Superprestige, `x2o` X2O Trofee, `fr`, `mondial`), nom qui commence par le championnat (« Coupe du monde · Zonhoven (BEL) »), `interet` (« À ne pas rater », « Vaut le coup », « Facultatif ») et `interetWhy` (une phrase : niveau, stars, Français, chaîne), et la fiche `why`, `duree`, `enjeu`, `athletes`, `participants`. Ces champs sont visibles : aucun résultat, ni « général déjà joué ».
- Classements affichés directement (sa demande du 01/01/2027), la Coupe du monde en premier, les deux autres repliés. Titres exacts : « Coupe du monde hommes », « Coupe du monde femmes », et pareil pour « Superprestige » et « X2O Trofee » (`ptsCol: "Temps"`). Top 5, puis tous les Français. Un instantané par série (`standingsById`), `asOf` = fin de la course comptée : la page retient un tableau tant que la course de même série et même genre n'est pas cochée, pendant 2 jours au plus (`strict: true` sur la session : jamais sans la case).
- Pas de news. Calendrier : Coupe du monde, Superprestige, X2O, championnats de France et Mondiaux seulement, pour rester léger. En fin de saison (après février), laisse l'onglet tel quel jusqu'au calendrier suivant.
- L'UCI diffuse la Coupe du monde en direct sur YouTube (@ucichannel), sans doute bloqué en France (droits vendus). Ses vidéos « Highlights » du lendemain : à ajouter dans `links` avec un libellé neutre.

## Données (collection `content`)

- `sport-f1`, `sport-biathlon`, `sport-cyclocross`, `sport-motogp`, `sport-indycar`, `sport-endurance` : {name, season, seenUntil, tv, note, events, standings, news, results, summaries, standingsById}
- event : {id, round, name, location, dates, tv?, sessions, links, summary?} ; sessions dans l'ordre chronologique.
- session : {id, name, start (ISO UTC), durationMin, dateOnly?, protected, tv?, note?, moved?, result?, links:[{label,url}]}. `moved: true` affiche « Horaire modifié ». Biathlon : le nom finit par « H » ou « F ».
- standings : {asOf (ISO, fin de la dernière course comptée), label, tables:[{title, nameCol, rows:[{pos,name,team?,pts,fr?}|{gap:true}]}]}. La page fusionne par titre de tableau : garde des titres identiques (« Général hommes », « Sprint femmes »…).
- Pour ajouter résultats et classements, préfère les champs fusionnables (op `update`, sans réécrire les tableaux) : `results` {"eventId|sessionId": texte}, `summaries` {eventId: texte}, `standingsById` {"apres-<eventId>-<sessionId>": instantané}.
- news : {date, title, url, source, eventId?, safe?}. `discover` : {updatedAt, items:[{id, sport, name, start, durationMin, dateOnly?, place, tv, why, duree, enjeu, athletes, participants, note?, links}]}. `local` : {items:[{name, category, dates, sortDate, place, distance, price, url, linkLabel}]}. `meta` : {updatedAt}.
- Lis avec `as_file: true`, modifie avec un script, écris avec `db_write_files` et `ifVersion` (fichiers dans `.tmp/` du dépôt, ignoré par git). Conserve tous les champs que tu ne mets pas à jour. Un document reste sous 200 Ko.

## A. Chaque matin : horaires du jour et du lendemain

Demande de Jérémy (01/01/2027) : ne plus rater une course avancée ou déplacée sans le savoir.

1. Liste les sessions de tous les sports, et les suggestions de `discover` (sauf « no » et « skip »), qui ont lieu aujourd'hui ou demain (heure de Paris, nuit suivante comprise). Regarde aussi les épreuves en cours : une course prévue dans 2 ou 3 jours a pu être avancée.
2. S'il n'y en a aucune, arrête la partie A. Sinon, vérifie chaque horaire sur le web, avec des infos de moins de 24 h : reports, avances, annulations, inversions. Recoupe avec deux sources si possible ; sinon dis « à confirmer ». Une page de programme peut être restée à l'ancien horaire : cherche aussi « schedule change », « reporté », « avancé », « annulé ».
3. Si un horaire a changé : corrige `start` (et l'ordre des sessions), mets `moved: true` et une `note` courte sans spoil (« Avancé à 10h à cause du vent »). Annulée : préfixe le nom par « Annulé · », `moved: true`, `protected: false`, pour qu'elle ne bloque pas les classements. Complète les heures des sessions `dateOnly` si elles sont publiées (ce n'est pas un changement à signaler).
   Oublis : lis aussi le programme du jour et du lendemain (matchs.tv/jour/2-janvier/, changer la date ; les horaires peuvent y être périmés) et ajoute à `discover` (ou à `sport-cyclocross` pour le cyclo-cross), avec sa fiche, toute course de ses goûts diffusée sur une chaîne qu'il a et absente de la page (le cyclo-cross de Baal avait été oublié le 01/01/2027). Pas de message pour un simple ajout.
4. Programme les synchros : pour les sessions protégées qui finissent dans les 26 prochaines heures, heure = `start` + `durationMin` + 60 min. Regroupe celles qui tombent à moins de 45 min l'une de l'autre, à l'heure de la plus tardive. Vérifie d'abord avec `list_triggers` qu'aucune « Medias : synchro sport » n'est déjà prévue à ce moment ; désactive celles qui ne correspondent plus à rien. `create_trigger` : name « Medias : synchro sport JJ/MM HHhMM », `run_once_at`, `create_new_session_on_fire: true`, `notifications: {}`, `initiation: human_schedule`, prompt : « Synchro sport après course, pour Jérémy. Dans le dépôt jciudadjefe/livrabox (branche main, fais un git pull avant), lis taches/sport.md et suis sa partie C. N'écris aucun résultat dans ton message. »
5. Message à Jérémy SEULEMENT si un horaire a bougé ou si une course est annulée : une ligne par course, ancien horaire, nouvel horaire (heure de Paris), raison, chaîne. Sinon, aucun message : termine en silence et marque le fil comme terminé.

## B. Le jeudi : mise à jour de la semaine

1. Calendrier de chaque sport : horaires des 3 prochaines semaines, `dateOnly` transformés en sessions détaillées, saison suivante quand elle est annoncée, chaîne TV française. F1 : EL1 à EL3 ou qualifs Sprint + Sprint, qualifs, course.
2. Résultats manquants des 30 derniers jours, résumés des épreuves finies, classements après chaque épreuve : F1 pilotes et constructeurs ; MotoGP pilotes, équipes, constructeurs ; IndyCar pilotes ; cyclo-cross par série, H et F ; WEC Hypercar et LMGT3, ELMS par catégorie ; biathlon : général H et F, chaque discipline H et F, Coupe des nations. Top 5, `{"gap":true}`, puis tous les Français avec `fr:true`. Garde les instantanés de la saison en cours ; au-delà de 150 Ko, retire les plus vieux.
3. Liens directs vers les highlights YouTube officiels (Formula 1, MotoGP, INDYCAR, FIA WEC, IBU, Eurosport France, L'Équipe).
4. News : 5 à 10 par sport, titre réel, `safe:true` seulement sans résultat ni réaction. Retire celles de plus de 30 jours.
5. « À découvrir » : 4 à 8 épreuves des 14 prochains jours, dont au moins 3 ou 4 pour le week-end qui vient, surtout des sports à départ groupé qu'il ne suit pas encore : ski de fond (il est tombé dessus par hasard et ça peut l'intéresser ; pas d'onglet dédié, il ne le veut pas, 01/01/2027), cross en course à pied (demande du 01/01/2027 : Campaccio, Elgoibar, championnats de France, seulement s'il y a une diffusion, télé ou YouTube), VTT XC, short-track (trouvé sympa aux JO), ski cross, snowboard cross, voile au large, trail, marathon, demi-fond, natation, Formule E, WSBK, NASCAR, Super Formula, DTM. Plus de sports avec « want » ou `true`, moins de ceux avec « no », plus du tout après 3 « no » sans oui. Ids uniques, jamais réutilisés ; garde 6 semaines d'historique. Ajoute aussi les grands événements sportifs diffusés à la télé qui peuvent lui plaire (demande du 01/01/2027), y compris une équipe de France en phase finale. Pour chaque épreuve, remplis la fiche (demande du 01/01/2027, il ne connaît pas ces sports) : `duree` (d'une course, pas du créneau), `enjeu` (pour la France), `athletes` (2 à 5 noms, Français d'abord, un par ligne : « Nom (pays) : qui c'est, en quelques mots », avec un palmarès passé et vérifié ; des noms seuls ne lui disent rien, 01/01/2027), `participants` (nombre vérifié, sinon « À confirmer »). Ces champs sont visibles : aucun résultat ni classement de la saison en cours, seulement des palmarès d'éditions passées. Le matin, complète les fiches du jour et du lendemain quand les listes d'engagés sortent. Formats : le sprint de ski de fond (4 minutes) était trop court pour lui ; privilégie les courses d'au moins 30 min, évite les sprints (ski de fond, ski cross, short-track) sauf grand rendez-vous. Pas trop fan du Tour de France : pas de cyclisme sur route, sauf classique très spectaculaire (Paris-Roubaix). Le cyclo-cross a son onglet : ne le remets pas ici. Course diffusée gratuitement sur YouTube (vérifiée, pas de chaîne pirate) : `youtube: true`, la page affiche « Gratuit sur YouTube ». Aucun résultat.
6. `local` : sport mécanique à moins de 3 h de Niort (Val de Vienne, Haute Saintonge, Le Mans, courses de côte 79/86/17/16/85, karting, motocross) ; dates, prix, lien officiel. Retire le passé.
7. `meta.updatedAt` = maintenant. Aucun message à Jérémy, sauf s'il doit faire quelque chose.

## C. Synchro après course

1. Lis les documents `sport-*`. Traite toute session protégée, tous sports confondus, finie depuis au moins 30 min et moins de 4 jours, sans `result` ni `results["eventId|sessionId"]`. Aucune : arrête-toi.
2. Pour chacune, cherche le résultat officiel : top 5 (nom, pays, temps ou écart, fautes au biathlon), puis une ligne « Français : » avec tous les Français et leur place. Puis le classement général et celui de la discipline juste après cette course, s'ils sont publiés. Points IBU si besoin : 90, 75, 65, 55, 50, 45, 41, 37, 34, 31, 30, puis -1 par place ; mass start à partir de la 21e : 20, 18, puis -2.
3. Écris avec les champs fusionnables (relis la version juste avant), et `meta.updatedAt`.
4. Résultat pas encore publié : programme UN nouvel essai 2 h plus tard, même message + « (2e essai) ». Au 2e essai, n'en reprogramme pas : le jeudi rattrapera.
5. Aucun message à Jérémy : termine en silence et marque le fil comme terminé. S'il faut un texte final : « Synchro faite : N sessions ajoutées ».

## Sources

- Biathlon et ski de fond : proxcskiing.com (programmes, classements, changements d'horaires), nordicmag.info, equipe-france.fr (place de tous les Français), ski-biathlon.fr, guide-ski.fr, biathlon.live. Chaînes du jour : matchs.tv/jour/2-janvier/ (horaires parfois périmés). TV : biathlon sur La Chaîne L'Équipe et Eurosport ; ski de fond sur Eurosport. Jérémy a Eurosport 1 et 2 avec son Canal+ Sport, mais pas HBO Max (01/01/2027) : n'indique HBO Max que si c'est la seule diffusion, avec « pas dans tes abonnements », et préfère les courses qu'il peut voir.
- F1 : FIA, autosport.com, crash.net. MotoGP : motogp.com, crash.net. IndyCar : indycar.com, racer.com. WEC / ELMS : fiawec.com, sportscar365.com, rnt-motorsports.com, pitdebrief.com.
- Cyclo-cross : cyclocross24.com (calendrier et classements avec les Français : `/fr/standings/<uci-world-cup|superprestige|x2o-trofee>/2026-2027/<ME|WE>/`), todaycycling.com (engagés, horaires, chaînes), idlprocycling.com, ucicyclocrossworldcup.com, cyclo-cross.fr. Le X2O est au temps : vérifie quelle manche est comptée avant de fixer `asOf`. Cross à pied et course sur route : chaîne YouTube Stadion, worldathletics.org. Formule E : fiaformulae.com. Près de Niort : ffmoto.org, ffsa.org, 24h-lemans.com, tourisme-vienne.com.
- Les vidéos « MotoGP HIGHLIGHTS » sortent avec des semaines de retard. Auteur d'une vidéo : youtube.com/oembed.
