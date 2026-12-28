/* « 88 jours, 88 touches » : le piano de piano.js, chargé avant, gagne une touche par jour du
   1er janvier au 29 mars 2027. Les titres et les textes sont dans la page. Les jours joués restent
   sur l'appareil, rien n'est envoyé. */
(() => {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const t = JSON.parse($('textes').textContent);
  const clavier = $('clavier');
  const plan = $('plan');
  const partage = document.querySelector('[data-partager]');
  const lignes = [...document.querySelectorAll('.histoires li')];
  const touches = new Map([...plan.querySelectorAll('[data-jour]')].map((touche) => [Number(touche.dataset.jour), touche]));
  const DERNIER = lignes.length;
  const CLE = 'piano-88';
  const LA0 = 5; // Rang de la première touche blanche d'un piano, compté comme dans piano.js.

  /* 1 le 1er janvier 2027, 88 le 29 mars, à l'heure de l'appareil. */
  const rang = (d) => Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(2027, 0, 1)) / 864e5) + 1;

  /* En navigation privée, certains navigateurs refusent le stockage : la page marche quand même. */
  function lire() {
    try { return JSON.parse(localStorage.getItem(CLE)) || []; } catch { return []; }
  }
  function garder() {
    try { localStorage.setItem(CLE, JSON.stringify([...joues])); } catch { /* Voir plus haut. */ }
  }

  const joues = new Set(lire());
  let aujourdhui = 0;
  let ouvertes = 1; // Nombre de touches ouvertes.
  let jour = 1; // Jour à l'écran.

  function colorier() {
    touches.forEach((touche, n) => {
      touche.classList.toggle('ouverte', n <= ouvertes);
      touche.classList.toggle('jouee', joues.has(n));
      touche.classList.toggle('courante', n === jour);
    });
    lignes.forEach((ligne, i) => ligne.classList.toggle('joue', joues.has(i + 1)));
  }

  const titre = (n) => lignes[n - 1].querySelector('h3').textContent;

  function montrer(n) {
    jour = n;
    const ligne = lignes[n - 1];
    $('jour').textContent = t.jour.replace('{n}', n);
    $('date').textContent = ligne.querySelector('time').textContent;
    $('titre-jour').textContent = titre(n);
    $('texte-jour').textContent = ligne.querySelector('p').textContent;
    $('nouvelle').textContent = ligne.querySelector('b').textContent;
    $('avant').disabled = n === 1;
    $('apres').disabled = n === ouvertes;
    $('suivant').hidden = n === ouvertes;
    $('demain').hidden = n !== ouvertes || n === DERNIER;
    $('demain').textContent = aujourdhui < 1 ? t.attente : t.demain.replace('{titre}', titre(Math.min(n + 1, DERNIER)));
    partage.dataset.partager = t.partage.replace('{n}', n);
    colorier();
    const [bpm, notes] = t.jours[n - 1];
    clavier.dispatchEvent(new CustomEvent('jour', { detail: { touches: t.touches.slice(0, ouvertes), bpm, notes } }));
  }

  function commencer() {
    aujourdhui = rang(new Date());
    ouvertes = Math.max(1, Math.min(aujourdhui, DERNIER));
    $('compte').textContent = t.plan.replace('{n}', ouvertes);
    if (aujourdhui >= DERNIER) $('suite').textContent = t.suite_apres;
    lignes.forEach((ligne, i) => {
      ligne.classList.toggle('futur', i >= ouvertes);
      if (i >= ouvertes || ligne.querySelector('button')) return;
      const bouton = Object.assign(document.createElement('button'), { type: 'button', textContent: t.jouer });
      bouton.setAttribute('aria-label', `${t.jouer} : ${titre(i + 1)}`);
      bouton.addEventListener('click', () => {
        montrer(i + 1);
        clavier.closest('.jeu').scrollIntoView({ block: 'start' });
      });
      ligne.append(bouton);
    });
    lignes[ouvertes - 1].closest('details').open = true;
    /* Après le 29 mars, chacun continue à son rythme : le premier jour qui reste à jouer. */
    const reste = lignes.findIndex((_, i) => !joues.has(i + 1)) + 1;
    montrer(aujourdhui > DERNIER ? reste || 1 : ouvertes);
  }

  clavier.addEventListener('vue', ({ detail }) => {
    $('fenetre').setAttribute('x', (detail.first - LA0) * 10);
    $('fenetre').setAttribute('width', detail.count * 10);
  });
  clavier.addEventListener('fini', () => {
    joues.add(jour);
    garder();
    colorier();
    if (joues.size === DERNIER) $('resultat').textContent = t.fini;
  });
  plan.addEventListener('click', (e) => {
    const { left, width } = plan.getBoundingClientRect();
    clavier.dispatchEvent(new CustomEvent('voir', { detail: LA0 + Math.floor(((e.clientX - left) / width) * 52) }));
  });
  $('avant').addEventListener('click', () => montrer(jour - 1));
  $('apres').addEventListener('click', () => montrer(jour + 1));
  $('suivant').addEventListener('click', () => montrer(jour + 1));
  /* La page peut rester ouverte d'un jour à l'autre. */
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && rang(new Date()) !== aujourdhui) commencer();
  });
  commencer();

  /* Rappel dans Google Agenda, à 19 h : de demain (du 1er janvier avant cette date) au 29 mars. */
  const d = new Date();
  const debut = aujourdhui < 1 ? new Date(2027, 0, 1, 19) : new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1, 19);
  const restent = DERNIER - rang(debut) + 1;
  const date = (x) => [x.getFullYear(), x.getMonth() + 1, x.getDate()].map((n) => String(n).padStart(2, '0')).join('');
  if (restent < 1) $('rappel').hidden = $('rappel-aide').hidden = true;
  $('rappel').href += `&dates=${date(debut)}T190000/${date(debut)}T190500&recur=${encodeURIComponent(`RRULE:FREQ=DAILY;COUNT=${restent}`)}`;
})();
