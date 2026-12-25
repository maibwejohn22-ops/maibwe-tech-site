/* Atelier de nettoyage : la séance à projeter (étapes et minuteur), le compteur du groupe et la
   fiche de chaque personne. Les chiffres restent sur l'appareil, rien n'est envoyé. */
(() => {
  'use strict';

  const t = JSON.parse(document.getElementById('textes').textContent);
  const $ = (id) => document.getElementById(id);
  const langue = document.documentElement.lang;
  const etapes = [...document.querySelectorAll('.etapes li')];
  const titre = (n) => etapes[n].querySelector('h3').textContent;

  /* En navigation privée, certains navigateurs refusent le stockage : la page marche quand même. */
  const garde = { chiffres: [], groupe: '', avant: '', apres: '' };
  try { Object.assign(garde, JSON.parse(localStorage.getItem('atelier'))); } catch { /* Voir plus haut. */ }
  function garder() {
    try { localStorage.setItem('atelier', JSON.stringify(garde)); } catch { /* Voir plus haut. */ }
  }

  const nombre = (n, decimales = 1) => n.toLocaleString(langue, { maximumFractionDigits: decimales });
  /* Les chiffres sont gardés en Mo, et 1 Go vaut 1000 Mo, comme dans les réglages des téléphones. */
  const taille = (mo) => (mo >= 1000 ? `${nombre(mo / 1000)}\u00a0${t.unites[0]}` : `${nombre(mo, 0)}\u00a0${t.unites[1]}`);
  const lire = (champ) => Number(champ.value.trim().replace(',', '.'));

  /* ---------- La séance ---------- */

  let etape = 0;
  let reste = 0; // Secondes de l'étape en cours, quand le minuteur est arrêté.
  let fin = 0; // Heure de fin de l'étape, 0 quand le minuteur est arrêté.
  let horloge = 0;
  let audio = null;

  const secondes = () => Math.max(0, fin ? Math.ceil((fin - Date.now()) / 1000) : reste);
  function montrer() {
    const s = secondes();
    $('reste').textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    if (fin && !s) aller(etape + 1, true);
  }
  function marcher(oui) {
    reste = secondes();
    fin = oui ? Date.now() + reste * 1000 : 0;
    clearInterval(horloge);
    horloge = oui ? setInterval(montrer, 250) : 0;
    $('pause').textContent = oui ? t.pause : t.reprendre;
    montrer();
  }

  /* Deux notes douces : pendant une étape, tout le monde regarde son téléphone, pas l'écran. */
  function sonner() {
    if (!audio || !$('son').checked) return;
    [660, 880].forEach((hauteur, i) => {
      const [note, volume, debut] = [audio.createOscillator(), audio.createGain(), audio.currentTime + i * 0.25];
      note.frequency.value = hauteur;
      volume.gain.setValueAtTime(0.0001, debut);
      volume.gain.exponentialRampToValueAtTime(0.3, debut + 0.02);
      volume.gain.exponentialRampToValueAtTime(0.0001, debut + 1.1);
      note.connect(volume).connect(audio.destination);
      note.start(debut);
      note.stop(debut + 1.2);
    });
  }

  function aller(n, seul = false) {
    if (n < 0) return;
    if (seul) sonner();
    if (n >= etapes.length) { finir(true); return; }
    const marche = fin > 0 || seul;
    etape = n;
    fin = 0;
    reste = Math.round(t.minutes[n] * 60 * Number($('duree').value) / t.minutes.reduce((a, b) => a + b));
    $('consigne').replaceChildren(...[...etapes[n].children].filter((e) => !e.classList.contains('vers')).map((e) => e.cloneNode(true)));
    $('rang').textContent = t.rang.replace('{n}', n + 1).replace('{total}', etapes.length);
    $('avance').value = n + 1;
    $('ensuite').textContent = n + 1 < etapes.length ? t.ensuite.replace('{titre}', titre(n + 1)) : t.derniere;
    $('avant').disabled = !n;
    marcher(marche);
  }

  /* L'écran du projecteur ne doit pas s'éteindre au milieu d'une étape. */
  let veille = null;
  async function rester() {
    try { veille = await navigator.wakeLock?.request('screen'); } catch { /* Refusé, batterie faible par exemple. */ }
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && !$('seance').hidden) rester(); });

  function commencer() {
    audio ??= window.AudioContext ? new AudioContext() : null;
    audio?.resume();
    $('accueil').hidden = $('compteur').hidden = true;
    $('seance').hidden = false;
    $('plein').hidden = !document.fullscreenEnabled;
    fin = Date.now(); // Le minuteur part avec la première étape.
    aller(0);
    rester();
    $('scene').scrollIntoView({ block: 'start' });
    $('pause').focus({ preventScroll: true });
  }
  function finir(jusquauBout) {
    marcher(false);
    veille?.release();
    $('seance').hidden = true;
    $('accueil').hidden = jusquauBout;
    $('compteur').hidden = false;
    $('titre-compteur').textContent = jusquauBout ? t.fini : t.bilan;
    if (jusquauBout) $('chiffre').focus({ preventScroll: true });
  }

  $('commencer').addEventListener('click', commencer);
  $('avant').addEventListener('click', () => aller(etape - 1));
  $('apres').addEventListener('click', () => aller(etape + 1));
  $('pause').addEventListener('click', () => marcher(!fin));
  $('plus').addEventListener('click', () => {
    if (fin) fin += 60000; else reste += 60;
    montrer();
  });
  $('arreter').addEventListener('click', () => finir(false));
  $('plein').addEventListener('click', () => {
    if (document.fullscreenElement) document.exitFullscreen(); else $('scene').requestFullscreen();
  });
  /* Les flèches du clavier, et les boutons d'une télécommande de présentation. */
  document.addEventListener('keydown', (e) => {
    if ($('seance').hidden || e.altKey || e.ctrlKey || e.metaKey || e.target.closest('input, select')) return;
    const pas = { ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key];
    if (!pas) return;
    e.preventDefault();
    aller(etape + pas);
  });

  /* ---------- Le compteur du groupe ---------- */

  function additionner() {
    const mo = garde.chiffres.reduce((a, b) => a + b, 0);
    const photos = Number((mo / 3).toPrecision(2)); // 3 Mo par photo.
    $('somme').hidden = !garde.chiffres.length;
    $('total').textContent = taille(mo);
    $('telephones').textContent = garde.chiffres.length === 1 ? t.telephones[0] : t.telephones[1].replace('{n}', nombre(garde.chiffres.length));
    $('photos').textContent = photos >= 10 ? t.photos.replace('{n}', nombre(photos, 0)) : '';
    $('chiffres').replaceChildren(...garde.chiffres.map((x, i) => {
      const [ligne, bouton] = [document.createElement('li'), document.createElement('button')];
      bouton.type = 'button';
      bouton.textContent = `${taille(x)} ×`;
      bouton.setAttribute('aria-label', t.enlever.replace('{n}', taille(x)));
      bouton.addEventListener('click', () => {
        garde.chiffres.splice(i, 1);
        garder();
        additionner();
        $('chiffre').focus();
      });
      ligne.append(bouton);
      return ligne;
    }));
  }

  $('ajout').addEventListener('submit', (e) => {
    e.preventDefault();
    const [champ, unite] = [$('chiffre'), $('unite')];
    const mo = lire(champ) * (unite.selectedIndex ? 1 : 1000);
    const erreur = !(mo > 0) ? t.invalide : mo > 300000 ? t.enorme : '';
    $('alerte').textContent = erreur;
    champ.focus();
    if (erreur) { champ.select(); return; }
    champ.value = '';
    garde.chiffres.push(mo);
    garder();
    additionner();
  });
  $('groupe').addEventListener('input', () => { garde.groupe = $('groupe').value; garder(); });
  $('effacer').addEventListener('click', () => {
    if (!confirm(t.effacer_question)) return;
    garde.chiffres = [];
    garder();
    additionner();
  });

  /* Une image carrée à envoyer au groupe ou à publier. */
  $('image').addEventListener('click', async () => {
    const icone = new Image();
    icone.src = t.icone;
    await icone.decode().catch(() => {});
    const toile = document.createElement('canvas');
    toile.width = toile.height = 1080;
    const c = toile.getContext('2d');
    c.fillStyle = '#6a4cff';
    c.fillRect(0, 0, 1080, 1080);
    c.fillStyle = '#fff';
    c.textAlign = 'center';
    /* Le texte rétrécit jusqu'à tenir dans la largeur. */
    const ecrire = (texte, y, corps, gras = 700) => {
      do c.font = `${gras} ${corps}px system-ui, -apple-system, Roboto, sans-serif`; while (c.measureText(texte).width > 940 && (corps -= 4) > 20);
      c.fillText(texte, 540, y);
    };
    const groupe = garde.groupe.trim();
    if (groupe) ecrire(groupe, 200, 80);
    ecrire(t.total, groupe ? 330 : 290, 58, 600);
    ecrire($('total').textContent, 590, 250, 800);
    ecrire($('telephones').textContent, 720, 58, 600);
    ecrire($('photos').textContent, 800, 42, 400);
    if (icone.naturalWidth) {
      c.beginPath();
      c.arc(540, 905, 50, 0, 2 * Math.PI);
      c.save();
      c.clip();
      c.drawImage(icone, 490, 855, 100, 100);
      c.restore();
    }
    ecrire(t.site, 1015, 38, 600);
    const fichier = await new Promise((ok) => { toile.toBlob(ok, 'image/png'); });
    const lien = document.createElement('a');
    lien.href = URL.createObjectURL(fichier);
    lien.download = 'kleara.png';
    lien.click();
    setTimeout(() => URL.revokeObjectURL(lien.href), 10000);
  });

  /* ---------- La fiche de chaque personne ---------- */

  function comparer() {
    const [avant, apres] = [$('mesure-avant'), $('mesure-apres')];
    const libere = (lire(avant) - lire(apres)) * 1000;
    const pret = avant.value.trim() && apres.value.trim() && !Number.isNaN(libere);
    $('resultat').textContent = !pret ? '' : libere >= 1 ? t.votre_total.replace('{n}', taille(libere)) : t.pas_baisse;
  }
  for (const cle of ['avant', 'apres']) {
    const champ = $(`mesure-${cle}`);
    champ.value = garde[cle];
    champ.addEventListener('input', () => { garde[cle] = champ.value; garder(); });
    champ.addEventListener('change', comparer);
  }

  $('groupe').value = garde.groupe;
  additionner();
  comparer();
})();
