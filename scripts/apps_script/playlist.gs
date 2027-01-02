/**
 * Remplit la playlist YouTube privée « À voir (Claude) » à partir du Google Doc
 * « Vidéos à voir (Claude) » (une vidéo par ligne : « videoId | chaîne », la mieux notée en premier).
 * Script lié à ce document, exécuté par Google : le PC de Jérémy peut être éteint.
 * Installation : service avancé YouTube Data API v3, manifeste appsscript.json, puis lancer installer() une fois.
 */
const TITRE = 'À voir (Claude)';

function installer() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('synchroniser').timeBased().everyHours(1).create();
  synchroniser();
}

function synchroniser() {
  const texte = DocumentApp.getActiveDocument().getBody().getText();
  const voulues = [...new Set(texte.split('\n')
    .map(l => l.split('|')[0].trim())
    .filter(id => /^[\w-]{11}$/.test(id)))].slice(0, 50);
  if (!voulues.length) { console.log('Liste vide : rien de changé.'); return; }

  const playlist = trouverPlaylist();
  const presentes = lirePlaylist(playlist);
  const dejaLa = new Set();
  presentes.forEach(p => {
    if (voulues.includes(p.videoId) && !dejaLa.has(p.videoId)) dejaLa.add(p.videoId);
    else YouTube.PlaylistItems.remove(p.id);
  });
  let ajouts = 0;
  voulues.forEach((videoId, position) => {
    if (dejaLa.has(videoId)) return;
    try {
      YouTube.PlaylistItems.insert({ snippet: { playlistId: playlist, position: position,
        resourceId: { kind: 'youtube#video', videoId: videoId } } }, 'snippet');
      ajouts++;
    } catch (e) { console.log('Vidéo ' + videoId + ' non ajoutée : ' + e.message); }
  });
  console.log(ajouts + ' ajout(s), ' + (presentes.length - dejaLa.size) + ' retrait(s) : https://www.youtube.com/playlist?list=' + playlist);
}

function trouverPlaylist() {
  let page;
  do {
    const r = YouTube.Playlists.list('snippet', { mine: true, maxResults: 50, pageToken: page });
    const p = (r.items || []).find(x => x.snippet.title === TITRE);
    if (p) return p.id;
    page = r.nextPageToken;
  } while (page);
  return YouTube.Playlists.insert({ snippet: { title: TITRE }, status: { privacyStatus: 'private' } }, 'snippet,status').id;
}

function lirePlaylist(playlist) {
  const items = [];
  let page;
  do {
    const r = YouTube.PlaylistItems.list('snippet', { playlistId: playlist, maxResults: 50, pageToken: page });
    (r.items || []).forEach(x => items.push({ id: x.id, videoId: x.snippet.resourceId.videoId }));
    page = r.nextPageToken;
  } while (page);
  return items;
}
