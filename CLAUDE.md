# Règles pour Claude dans ce dépôt

- Dès que tu apprends quelque chose sur les goûts de Jérémy (une note, un livre en cours, une préférence, un rejet), mets à jour `profil.md` sans attendre qu'il le demande, puis pousse sur `main`.
- Zéro spoil : ne décris jamais l'intrigue ni le point de départ d'une œuvre. Justifie les recommandations par ses notes et des comparaisons (« si tu as aimé X »).
- Nouveaux exports : fichiers bruts dans `data/<site>/AAAA-MM-JJ_<type>`. Recommandations dans `recommendations/AAAA-MM-JJ.md`. Ne recommande rien qui figure déjà dans les exports.
- Réponds en français.
- Carnet Livrabox (https://claude.ai/artifact/4mMb77oqPttE86Ez6itgVM, source `ihm/carnet.html`) : quand Jérémy demande une mise à jour ou de nouvelles recos, lis les collections `recos` et `youtube` de sa base (outil ArtifactData), reporte dans `profil.md` les entrées dont `integre` vaut false (notes, abandons, rejets, avis YouTube), puis passe `integre` à true. Les nouvelles recos s'ajoutent dans `recos` (champs kind livre|serie|film, title, by, why, source, batch, order) en plus du fichier `recommendations/`. Les recos de vidéos YouTube vont dans `youtube` avec `from: "claude"` et un `why` sans spoil. Les chaînes conseillées vont dans `chaines` (title, why, url, order, status a_voir|adoptee|bof|pas_pour_moi).
