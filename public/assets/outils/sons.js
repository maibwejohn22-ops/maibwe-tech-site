/* Sons pour dormir en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Les textes viennent du bloc JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const tiles = [...document.querySelectorAll('[data-son]')];

  /* Le son est périodique : 30 secondes, prises n'importe où dans le fichier, bouclent sans coupure.
     On évite le tout début, où le format MP3 ajoute un court silence ; le fichier dure un quart de
     seconde de plus pour laisser cette marge. */
  const LOOP = { start: 0.1, end: 30.1 };
  const FADE = 60; // Dernière minute de la minuterie : le son baisse doucement.

  let ctx = null;
  let master = null;
  let end = 0; // Heure d'arrêt, sur l'horloge du son. 0 : pas de minuterie.
  const playing = new Map(); // tuile → { gain, source }
  const buffers = new Map(); // son → promesse du son décodé

  const slider = (tile) => tile.nextElementSibling;
  const level = (tile) => Number(slider(tile).value) ** 2; // L'oreille entend mieux les écarts ainsi.

  function wake() {
    if (!ctx) {
      if (navigator.audioSession) navigator.audioSession.type = 'playback'; // iPhone : jouer aussi en mode silencieux.
      ctx = new AudioContext();
      master = ctx.createGain();
      master.connect(ctx.destination);
    }
    if (ctx.state !== 'running') ctx.resume();
  }

  function load(name) {
    if (!buffers.has(name)) {
      const loaded = fetch(`/assets/outils/sons/${name}.mp3`)
        .then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(answer.status))))
        .then((data) => ctx.decodeAudioData(data));
      loaded.catch(() => buffers.delete(name)); // Sera redemandé au prochain essai.
      buffers.set(name, loaded);
    }
    return buffers.get(name);
  }

  async function start(tile) {
    wake();
    const voice = { gain: ctx.createGain(), source: null };
    voice.gain.gain.value = 0;
    voice.gain.connect(master);
    playing.set(tile, voice);
    show(tile);
    $('etat').textContent = T.charge;
    try {
      const buffer = await load(tile.dataset.son);
      if (playing.get(tile) !== voice) return; // Arrêté pendant le chargement.
      voice.source = ctx.createBufferSource();
      voice.source.buffer = buffer;
      voice.source.loop = true;
      voice.source.loopStart = LOOP.start;
      voice.source.loopEnd = LOOP.end;
      voice.source.connect(voice.gain);
      voice.source.start(0, LOOP.start);
      voice.gain.gain.setTargetAtTime(level(tile), ctx.currentTime, 0.3);
      $('etat').textContent = '';
      if (end === 0) setTimer();
    } catch {
      if (playing.get(tile) === voice) stop(tile);
      $('etat').textContent = T.echec;
    }
  }

  function stop(tile) {
    const voice = playing.get(tile);
    playing.delete(tile);
    show(tile);
    if (voice.source) {
      voice.gain.gain.setTargetAtTime(0, ctx.currentTime, 0.15);
      voice.source.stop(ctx.currentTime + 1);
    }
    if (playing.size === 0) {
      end = 0;
      $('etat').textContent = '';
    }
  }

  function show(tile) {
    const on = playing.has(tile);
    tile.setAttribute('aria-pressed', on);
    slider(tile).hidden = !on;
    $('arreter').disabled = playing.size === 0;
    offer();
  }

  /* ---------- Minuterie ---------- */
  function setTimer() {
    const minutes = Number($('minuterie').value);
    const now = ctx.currentTime;
    end = minutes ? now + minutes * 60 : 0;
    master.gain.cancelScheduledValues(now);
    master.gain.setValueAtTime(1, now);
    if (end) {
      master.gain.setValueAtTime(1, end - FADE);
      master.gain.linearRampToValueAtTime(0, end);
    } else {
      $('etat').textContent = '';
    }
    tick();
  }

  function tick() {
    if (!end) return;
    const left = Math.ceil(end - ctx.currentTime);
    if (left > 0) {
      $('etat').textContent = T.reste.replace('{t}', `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`);
      return;
    }
    [...playing.keys()].forEach(stop);
    $('minuterie').value = [...$('minuterie').options].find((option) => option.defaultSelected)?.value ?? '0';
    $('etat').textContent = T.fini;
  }
  setInterval(tick, 1000);

  /* ---------- Un mélange dans un lien ---------- */
  /* Après le « # » de l'adresse : mix=rain70-brown40&min=30. Pour chaque son, son nom et la place de
     son curseur, de 0 à 100 ; puis la minuterie, et parfois le nom du mélange (nom=). L'application
     Lunavo peut écrire les mêmes liens : ne pas changer cette écriture. */
  const names = (sounds) => sounds.map((tile) => tile.textContent).join(' + ');
  const usual = $('recu-titre')?.textContent;

  /* Les boutons « Envoyer ce mélange » et « Écouter ». La page des sept soirs ne les a pas. */
  function offer() {
    if (!$('envoyer')) return;
    const sounds = tiles.filter((tile) => playing.has(tile));
    $('ecouter').hidden = sounds.length > 0;
    $('envoyer').hidden = sounds.length === 0;
    if (!sounds.length) return;
    const mix = sounds.map((tile) => tile.dataset.son + Math.round(slider(tile).value * 100)).join('-');
    const minutes = $('minuterie').value;
    $('envoyer').textContent = T.envoyer[sounds.length > 1 ? 1 : 0];
    $('envoyer').dataset.partager = T.envoi.replace('{m}', names(sounds));
    $('envoyer').dataset.adresse = `${location.pathname}#mix=${mix}${minutes === '0' ? '' : `&min=${minutes}`}`;
  }

  function read(link) {
    const asked = new URLSearchParams(link.slice(1));
    const levels = new Map(); // son → place du curseur, de 0 à 1
    for (const sound of (asked.get('mix') ?? '').split('-')) {
      const [, name, place] = sound.match(/^([a-z]+)(\d{1,3})$/) ?? [];
      if (name) levels.set(name, Math.min(place, 100) / 100);
    }
    return { levels, minutes: asked.get('min'), title: asked.get('nom')?.trim().slice(0, 40) };
  }

  function play({ levels, minutes }) {
    [...playing.keys()].forEach(stop);
    if ([...$('minuterie').options].some((option) => option.value === minutes)) $('minuterie').value = minutes;
    for (const tile of tiles.filter((one) => levels.has(one.dataset.son))) {
      slider(tile).value = levels.get(tile.dataset.son);
      start(tile);
    }
  }

  /* Le mélange du lien, ou celui de la page. Un navigateur n'a pas le droit de jouer un son sans un
     geste de la personne : le mélange attend donc derrière le bouton « Écouter ». */
  function receive(link) {
    const mix = read(link);
    const here = tiles.filter((tile) => mix.levels.has(tile.dataset.son));
    const elsewhere = Object.keys(T.dans_app).filter((name) => mix.levels.has(name)).map((name) => T.dans_app[name]);
    if (!here.length && !elsewhere.length) return;
    $('recu-titre').textContent = mix.title || usual;
    $('recu-sons').textContent = names(here);
    $('recu-app').textContent = elsewhere.length ? T.seulement.replace('{m}', elsewhere.join(' + ')) : '';
    $('ecouter').disabled = !here.length;
    $('ecouter').onclick = () => play(mix);
    $('recu').hidden = false;
  }

  /* ---------- Boutons ---------- */
  for (const tile of tiles) {
    tile.addEventListener('click', () => (playing.has(tile) ? stop(tile) : start(tile)));
    slider(tile).addEventListener('input', () => {
      playing.get(tile)?.gain.gain.setTargetAtTime(level(tile), ctx.currentTime, 0.05);
      offer();
    });
  }
  $('arreter').addEventListener('click', () => [...playing.keys()].forEach(stop));
  $('minuterie').addEventListener('change', () => {
    if (playing.size) setTimer();
    offer();
  });
  if ($('recu')) {
    for (const ready of document.querySelectorAll('.melanges a')) {
      ready.addEventListener('click', (event) => {
        event.preventDefault();
        play(read(ready.hash));
      });
    }
    const open = () => receive(/[#&]mix=/.test(location.hash) ? location.hash : $('recu').dataset.mix ?? '');
    addEventListener('hashchange', open);
    open();
  }
})();
