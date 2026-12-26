/* Feu de cheminée et cinq autres décors de nuit, en plein écran (pages créées par
   tools/applications/build.py). Sans dépendance ni suivi. Les textes viennent du bloc JSON #textes.
   La page s'ouvre aussi dans le navigateur des télés, souvent ancien : écriture de 2017 ici, donc ni
   « ?. » ni « ?? ». */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const stage = $('scene');
  const still = $('fixe');
  const film = $('film');
  const choices = Array.from(document.querySelectorAll('[data-scene]'));
  const names = choices.map((one) => one.dataset.scene);
  const say = (text) => { $('etat').textContent = text; };
  const is = (state) => stage.classList.contains(state);

  let scene = names[0];

  /* ---------- L'image ---------- */
  /* Un téléphone, ou une connexion à ménager, reçoit le film de 720 lignes, et seulement quand la
     personne le demande. */
  const saving = navigator.connection && navigator.connection.saveData;
  const light = saving || Math.min(screen.width, screen.height) < 600;
  const quiet = light || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const file = (name, end) => `/assets/outils/feu/${name}${end}`;
  const wanted = () => file(scene, light ? '-720.mp4' : '.mp4');
  let later = 0;

  function show() {
    if (film.getAttribute('src') !== wanted()) return; // L'ancien film, qui s'efface.
    film.classList.add('visible');
    say('');
  }
  function play() {
    if (film.getAttribute('src') !== wanted()) {
      film.src = wanted();
      say(T.charge);
    }
    const started = film.play();
    if (started) started.then(show).catch(() => {}); // Refusé : le navigateur attend un geste de la personne.
  }
  film.addEventListener('playing', show);
  film.addEventListener('error', () => {
    if (!film.getAttribute('src')) return;
    film.classList.remove('visible');
    film.removeAttribute('src'); // Sera redemandé au prochain choix.
    say(T.echec);
  });

  /* L'image du nouveau décor arrive sous l'ancien film, qui s'efface ; le nouveau film commence par elle. */
  function choose(name, moving) {
    scene = name;
    choices.forEach((one) => one.setAttribute('aria-pressed', one.dataset.scene === name));
    $('envoyer').dataset.adresse = location.pathname + (name === names[0] ? '' : `#${name}`);
    clearTimeout(later);
    still.onload = still.onerror = () => {
      film.classList.remove('visible');
      if (moving) later = setTimeout(play, 600);
    };
    still.alt = T.scenes[name];
    still.srcset = `${file(name, '-960.webp')} 960w, ${file(name, '.webp')} 1920w`;
    mix();
  }

  /* ---------- Le son ---------- */
  /* Les fichiers et la boucle de sons.js : trente secondes qui se répètent sans coupure, sans le court
     silence que le format MP3 ajoute au début. */
  const LOOP = { start: 0.1, end: 30.1 };
  const voices = {}; // son → réglage de son volume
  let ctx = null;
  let master = null;
  let sounding = false;

  function voice(name) {
    if (voices[name]) return voices[name];
    const gain = ctx.createGain();
    gain.gain.value = 0;
    gain.connect(master);
    voices[name] = gain;
    fetch(`/assets/outils/sons/${name}.mp3`)
      .then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(answer.status))))
      .then((data) => ctx.decodeAudioData(data))
      .then((buffer) => {
        const source = ctx.createBufferSource();
        source.buffer = buffer;
        source.loop = true;
        source.loopStart = LOOP.start;
        source.loopEnd = LOOP.end;
        source.connect(gain);
        source.start(0, LOOP.start);
      })
      .catch(() => { delete voices[name]; }); // Sera redemandé au prochain choix.
    return gain;
  }

  function mix() {
    if (!ctx) return;
    const wanted = sounding ? T.sons[scene] : {};
    const all = new Set(Object.keys(voices).concat(Object.keys(wanted)));
    all.forEach((name) => voice(name).gain.setTargetAtTime(wanted[name] || 0, ctx.currentTime, 0.4));
  }

  const loudness = () => Math.pow($('volume').value, 2); // L'oreille entend mieux les écarts ainsi.

  function sound(on) {
    sounding = on;
    $('son').setAttribute('aria-pressed', on);
    if (on) {
      if (!ctx) {
        if (navigator.audioSession) navigator.audioSession.type = 'playback'; // iPhone : jouer aussi en mode silencieux.
        ctx = new (window.AudioContext || window.webkitAudioContext)();
        master = ctx.createGain();
        master.gain.value = loudness();
        master.connect(ctx.destination);
      }
      ctx.resume();
    } else if (ctx) {
      setTimeout(() => { if (!sounding) ctx.suspend(); }, 2000); // Le son a fini de baisser.
    }
    mix();
  }

  /* ---------- S'éteindre après ---------- */
  const FADE = 60; // Dernière minute : l'image devient noire et le son baisse.
  let end = 0;

  function setTimer() {
    const minutes = Number($('minuterie').value);
    end = minutes ? Date.now() + minutes * 60000 : 0;
    stage.classList.remove('soir', 'nuit');
    if (!ctx) return;
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.setTargetAtTime(loudness(), ctx.currentTime, 0.2);
  }

  /* Un geste pendant la dernière minute, ou après : le feu repart pour la même durée. */
  function relight() {
    if (!is('soir') && !is('nuit')) return;
    setTimer();
    if (sounding) ctx.resume();
    if (is('plein')) stayAwake();
    play();
  }

  function goOut() {
    end = 0;
    stage.classList.add('nuit');
    film.pause();
    if (ctx) ctx.suspend();
    if (lock) lock.release();
  }

  function tick() {
    drift();
    showTime();
    if (!end) return;
    const left = (end - Date.now()) / 1000;
    if (left <= 0) {
      goOut();
    } else if (left <= FADE && !is('soir')) {
      stage.classList.add('soir');
      if (!ctx) return;
      master.gain.cancelScheduledValues(ctx.currentTime);
      master.gain.setValueAtTime(loudness(), ctx.currentTime);
      master.gain.linearRampToValueAtTime(0, ctx.currentTime + left);
    }
  }

  /* En plein écran, l'image dépasse un peu de chaque côté. Elle va et vient très lentement, d'un pixel
     toutes les dix secondes environ : sur une télé OLED, les bûches ne restent pas au même endroit. */
  const frame = stage.querySelector('.ecran');
  const sway = (minutes) => Math.abs((Date.now() / 60000 / minutes) % 2 - 1) * 2 - 1; // De 1 à -1, puis retour.
  function drift() {
    const x = Math.round(sway(11) * innerWidth * 0.015);
    const y = Math.round(sway(7) * innerHeight * 0.015);
    frame.style.transform = is('plein') ? `translate(${x}px, ${y}px)` : '';
  }

  /* L'heure change un peu de place à chaque minute, pour la même raison. */
  function showTime() {
    $('heure').hidden = !$('horloge').checked;
    if ($('heure').hidden) return;
    const now = new Date();
    const minute = now.getMinutes();
    $('heure').textContent = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    $('heure').style.transform = `translate(${(minute % 5) * 8}px, ${(minute % 7) * 6}px)`;
  }
  setInterval(tick, 1000);

  /* ---------- Plein écran ---------- */
  /* Là où le navigateur refuse le plein écran (iPhone), la scène remplit quand même la page. */
  let lock = null;
  let resting = 0;

  function stayAwake() {
    if (!navigator.wakeLock) return;
    navigator.wakeLock.request('screen').then((given) => { lock = given; }).catch(() => {});
  }

  function rest() {
    stage.classList.remove('repos');
    clearTimeout(resting);
    if (is('plein')) resting = setTimeout(() => stage.classList.add('repos'), 4000);
  }

  function enter() {
    const full = stage.requestFullscreen || stage.webkitRequestFullscreen;
    const asked = full && full.call(stage);
    if (asked && asked.catch) asked.catch(() => {});
    stage.classList.add('plein');
    document.documentElement.classList.add('fige');
    $('quitter').hidden = false;
    drift();
    sound(true);
    play();
    stayAwake();
    rest();
  }

  function leave() {
    if (!is('plein')) return;
    stage.classList.remove('plein');
    document.documentElement.classList.remove('fige');
    $('quitter').hidden = true;
    drift();
    if (lock) lock.release();
    lock = null;
    rest();
    relight();
    if (document.fullscreenElement) document.exitFullscreen();
    else if (document.webkitFullscreenElement) document.webkitExitFullscreen();
  }

  const changed = () => {
    if (!document.fullscreenElement && !document.webkitFullscreenElement) leave();
  };
  document.addEventListener('fullscreenchange', changed);
  document.addEventListener('webkitfullscreenchange', changed);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && is('plein') && !is('nuit')) stayAwake();
  });

  /* ---------- Boutons ---------- */
  $('plein').addEventListener('click', enter);
  $('quitter').addEventListener('click', leave);
  $('son').addEventListener('click', () => sound(!sounding));
  $('volume').addEventListener('input', () => {
    if (!sounding) sound(true);
    master.gain.setTargetAtTime(loudness(), ctx.currentTime, 0.05);
  });
  $('clarte').addEventListener('input', () => stage.style.setProperty('--ombre', 1 - $('clarte').value));
  $('minuterie').addEventListener('change', setTimer);
  $('horloge').addEventListener('change', showTime);
  choices.forEach((one) => one.addEventListener('click', () => choose(one.dataset.scene, true)));

  ['mousemove', 'mousedown', 'touchstart'].forEach((type) => stage.addEventListener(type, rest, { passive: true }));
  ['mousedown', 'touchstart'].forEach((type) => stage.addEventListener(type, relight, { passive: true }));
  document.addEventListener('keydown', (event) => {
    if (!is('plein') && !stage.contains(event.target)) return;
    rest();
    relight();
    if (!is('plein')) return;
    if (event.key === 'Escape') leave();
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step || /^(INPUT|SELECT)$/.test(event.target.tagName)) return;
    choose(names[(names.indexOf(scene) + step + names.length) % names.length], true);
  });

  /* Un décor peut être demandé dans l'adresse : …/#rain. Ne pas changer ces noms, des liens les portent. */
  const asked = location.hash.slice(1);
  if (names.includes(asked)) choose(asked, !quiet);
  else if (!quiet) play();
})();
