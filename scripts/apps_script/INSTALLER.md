# Installer la playlist automatique (environ 5 minutes, une seule fois)

Dans le navigateur où Jérémy est déjà connecté à Google :

1. Ouvrir la liste : https://docs.google.com/document/d/1rR0n38XND4PTQk00kUMZFnlmpgM_z9J-B8HBrb4Bd3c/edit
2. Menu **Extensions** > **Apps Script**.
3. Effacer ce qui est affiché, coller tout le contenu de `playlist.gs`, puis Ctrl+S.
4. À gauche, à côté de **Services**, cliquer sur **+**, choisir **YouTube Data API v3**, puis **Ajouter**.
5. En haut, choisir la fonction **installer**, puis **Exécuter**.
6. Google demande l'autorisation : choisir son compte. Si l'écran dit que l'appli n'est pas validée, c'est normal, puisque c'est son propre script : **Paramètres avancés**, puis **Accéder à…**, puis **Autoriser**.

Le journal en bas affiche « 5 ajout(s) » et le lien de la playlist. Le script se relance ensuite toutes les heures.

Pour tout arrêter : supprimer le déclencheur (icône réveil à gauche) ou retirer l'accès sur https://myaccount.google.com/permissions.
