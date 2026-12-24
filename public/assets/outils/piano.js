/* Piano en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Les textes et les morceaux viennent du bloc JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const keyboard = $('clavier');

  /* ---------- Notes ---------- */
  const WHITES = [0, 2, 4, 5, 7, 9, 11];
  /* Sept noms, puis la touche noire de droite : « Do », « Do♯ »… pas après mi ni si. */
  const twelve = (seven) => seven.split(' ').flatMap((name, i) => (i === 2 || i === 6 ? [name] : [name, `${name}♯`]));
  const NAMES = { solfege: twelve(T.solfege), letters: twelve('C D E F G A B') };
  /* Une touche blanche est comptée depuis le do 0 : do 4 (do du milieu) = 28. */
  const whiteToMidi = (w) => 12 * (Math.floor(w / 7) + 1) + WHITES[w % 7];
  const midiToWhite = (m) => 7 * (Math.floor(m / 12) - 1) + WHITES.findLastIndex((s) => s <= m % 12);
  const LOWEST = midiToWhite(48); // do 3
  const HIGHEST = midiToWhite(84); // do 6

  /* « C4 Ds4 D4:2 | … » : note (s : dièse), puis durée en temps (1 si elle n'est pas écrite) ; « | » finit une ligne. */
  const parse = (src) => src.replaceAll('| ', '').split(' ').map((token) => {
    const [name, beats = '1'] = token.split(':');
    const sharp = name[1] === 's' ? 1 : 0;
    return { midi: 12 * (Number(name.at(-1)) + 1) + NAMES.letters.indexOf(name[0]) + sharp, beats: Number(beats) };
  });
  const SONGS = Object.fromEntries(Object.entries(T.morceaux).map(([id, song]) => [id, { ...song, notes: parse(song.notes) }]));

  /* ---------- Son : un enregistrement tous les six demi-tons, accordé entre deux ---------- */
  const SAMPLES = { 48: 'c3', 54: 'fs3', 60: 'c4', 66: 'fs4', 72: 'c5', 78: 'fs5', 84: 'c6' };
  const decoder = new OfflineAudioContext(1, 1, 44100);
  const buffers = new Map();
  const loading = new Set();
  const voices = new Map();
  let ctx = null;
  let out = null;

  async function load(midi) {
    if (loading.has(midi)) return;
    loading.add(midi);
    try {
      const answer = await fetch(`/assets/outils/piano/${SAMPLES[midi]}.mp3`);
      if (!answer.ok) throw new Error(answer.status);
      buffers.set(midi, await decoder.decodeAudioData(await answer.arrayBuffer()));
    } catch {
      loading.delete(midi); // Sera redemandé au prochain appui.
    }
  }

  /* Sur un téléphone, le navigateur n'autorise le son qu'au moment où le doigt se lève. */
  function wake() {
    if (!ctx) {
      if (navigator.audioSession) navigator.audioSession.type = 'playback'; // iPhone : jouer aussi en mode silencieux.
      ctx = new AudioContext({ latencyHint: 'interactive' });
      out = ctx.createDynamicsCompressor();
      out.connect(ctx.destination);
    }
    if (ctx.state !== 'running') ctx.resume();
    Object.keys(SAMPLES).forEach((midi) => load(Number(midi)));
  }

  function noteOn(midi) {
    noteOff(midi);
    const sample = [...buffers.keys()].sort((a, b) => Math.abs(a - midi) - Math.abs(b - midi))[0];
    if (sample === undefined) return;
    const source = ctx.createBufferSource();
    source.buffer = buffers.get(sample);
    source.playbackRate.value = 2 ** ((midi - sample) / 12);
    const gain = ctx.createGain();
    gain.gain.value = 0.85;
    source.connect(gain).connect(out);
    source.start();
    voices.set(midi, { source, gain, start: ctx.currentTime });
  }

  function noteOff(midi) {
    const voice = voices.get(midi);
    if (!voice) return;
    voices.delete(midi);
    const end = Math.max(ctx.currentTime, voice.start + 0.25);
    voice.gain.gain.setTargetAtTime(0, end, 0.12);
    voice.source.stop(end + 1);
  }

  /* ---------- Clavier à l'écran ---------- */
  let first = midiToWhite(60);
  let count = 14;
  let labels = T.notes;

  function fit() {
    const width = keyboard.clientWidth;
    count = Math.max(8, Math.min(HIGHEST - LOWEST + 1, Math.floor(width / (width < 600 ? 34 : 46))));
    if (lesson) {
      const midis = lesson.song.notes.map((n) => n.midi);
      const low = midiToWhite(Math.min(...midis));
      const needed = midiToWhite(Math.max(...midis)) - low + 1;
      count = Math.max(count, needed);
      first = low - Math.floor((count - needed) / 2);
    }
    first = Math.max(LOWEST, Math.min(first, HIGHEST - count + 1));
    draw();
  }

  function key(midi, black) {
    const button = document.createElement('button');
    button.type = 'button';
    button.tabIndex = -1; // On joue avec les lettres du clavier, pas en passant de touche en touche.
    button.dataset.midi = midi;
    button.className = black ? 'noire' : 'blanche';
    button.setAttribute('aria-label', `${NAMES[labels === 'none' ? T.notes : labels][midi % 12]} ${Math.floor(midi / 12) - 1}`);
    if (labels !== 'none' && !black) button.append(Object.assign(document.createElement('span'), { textContent: NAMES[labels][midi % 12] }));
    return button;
  }

  function draw() {
    keyboard.replaceChildren();
    keyboard.style.setProperty('--n', count);
    for (let i = 0; i < count; i++) {
      const midi = whiteToMidi(first + i);
      keyboard.append(key(midi, false));
      if (i < count - 1 && whiteToMidi(first + i + 1) - midi === 2) {
        const black = key(midi + 1, true);
        black.style.setProperty('--i', i + 1);
        keyboard.append(black);
      }
    }
    $('grave').disabled = Boolean(lesson) || first <= LOWEST;
    $('aigu').disabled = Boolean(lesson) || first + count > HIGHEST;
    showNext();
  }

  const keyOf = (midi) => keyboard.querySelector(`[data-midi="${midi}"]`);

  /* ---------- Jouer : doigts, souris, clavier de l'ordinateur ---------- */
  const held = new Map(); // doigt ou touche → note

  function press(id, midi) {
    if (held.get(id) === midi) return;
    release(id);
    if (midi === null) return;
    held.set(id, midi);
    noteOn(midi);
    keyOf(midi)?.classList.add('appui');
    played(midi);
  }

  function release(id) {
    const midi = held.get(id);
    if (midi === undefined) return;
    held.delete(id);
    if ([...held.values()].includes(midi)) return;
    noteOff(midi);
    keyOf(midi)?.classList.remove('appui');
  }

  const under = (e) => {
    const midi = document.elementFromPoint(e.clientX, e.clientY)?.closest('#clavier [data-midi]')?.dataset.midi;
    return midi === undefined ? null : Number(midi);
  };
  keyboard.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    stopDemo();
    wake();
    press(e.pointerId, under(e));
    /* Le doigt peut glisser d'une touche à l'autre. */
    e.target.releasePointerCapture?.(e.pointerId);
  });
  addEventListener('pointermove', (e) => {
    if (held.has(e.pointerId)) {
      const midi = under(e);
      if (midi !== null) press(e.pointerId, midi);
    }
  });
  for (const type of ['pointerup', 'pointercancel']) {
    addEventListener(type, (e) => {
      if (!held.has(e.pointerId)) return;
      wake();
      release(e.pointerId);
    });
  }
  /* Lecteur d'écran : il active la touche sans doigt ni souris. */
  keyboard.addEventListener('click', (e) => {
    const midi = e.detail === 0 && e.target.closest('[data-midi]')?.dataset.midi;
    if (!midi) return;
    stopDemo();
    wake();
    press('click', Number(midi));
    setTimeout(() => release('click'), 350);
  });

  const COMPUTER = ['KeyA', 'KeyW', 'KeyS', 'KeyE', 'KeyD', 'KeyF', 'KeyT', 'KeyG', 'KeyY', 'KeyH', 'KeyU', 'KeyJ', 'KeyK', 'KeyO', 'KeyL', 'KeyP', 'Semicolon', 'Quote'];
  addEventListener('keydown', (e) => {
    const step = COMPUTER.indexOf(e.code);
    if (step < 0 || e.repeat || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('select, input')) return;
    stopDemo();
    wake();
    press(e.code, 60 + step);
  });
  addEventListener('keyup', (e) => release(e.code));
  addEventListener('blur', () => [...held.keys()].forEach(release));

  /* ---------- Apprendre un morceau : la touche à jouer s'allume et attend ---------- */
  const share = document.querySelector('[data-partager]');
  let lesson = null;
  let demo = null;

  function showNext() {
    keyboard.querySelector('.suivante')?.classList.remove('suivante');
    if (lesson && !demo && lesson.at < lesson.song.notes.length) keyOf(lesson.song.notes[lesson.at].midi)?.classList.add('suivante');
    $('avance').value = lesson ? lesson.at / lesson.song.notes.length : 0;
  }

  function open(id) {
    stopDemo();
    lesson = SONGS[id] ? { id, song: SONGS[id], at: 0, errors: 0 } : null;
    $('morceau').value = lesson ? id : '';
    $('lecon').hidden = !lesson;
    share.dataset.adresse = lesson ? lesson.song.adresse : ''; // Partager la page du morceau choisi.
    $('bravo').hidden = true;
    fit();
  }

  function played(midi) {
    if (!lesson || demo || lesson.at >= lesson.song.notes.length) return;
    if (midi !== lesson.song.notes[lesson.at].midi) {
      lesson.errors++;
      return;
    }
    lesson.at++;
    showNext();
    if (lesson.at === lesson.song.notes.length) {
      $('resultat').textContent = lesson.errors === 0 ? T.parfait : lesson.errors === 1 ? T.erreur : T.erreurs.replace('{n}', lesson.errors);
      $('bravo').hidden = false;
      $('bravo').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  }

  function stopDemo() {
    if (!demo) return;
    clearTimeout(demo.timer);
    noteOff(demo.midi);
    keyOf(demo.midi)?.classList.remove('appui');
    demo = null;
    $('ecouter').textContent = T.ecouter;
    showNext();
  }

  function listen() {
    if (demo) return stopDemo();
    wake();
    const { notes, bpm } = lesson.song;
    demo = {};
    $('ecouter').textContent = T.arreter;
    showNext();
    const step = (i) => {
      if (demo.midi !== undefined) {
        noteOff(demo.midi);
        keyOf(demo.midi)?.classList.remove('appui');
      }
      if (i === notes.length) return stopDemo();
      demo.midi = notes[i].midi;
      noteOn(demo.midi);
      keyOf(demo.midi)?.classList.add('appui');
      demo.timer = setTimeout(step, (notes[i].beats * 60000) / bpm, i + 1);
    };
    step(0);
  }

  /* ---------- Boutons ---------- */
  $('grave').addEventListener('click', () => { first -= 7; fit(); });
  $('aigu').addEventListener('click', () => { first += 7; fit(); });
  $('noms').addEventListener('change', (e) => { labels = e.target.value; draw(); });
  $('morceau').addEventListener('change', (e) => open(e.target.value));
  $('ecouter').addEventListener('click', listen);
  $('recommencer').addEventListener('click', () => open(lesson.id));
  $('rejouer').addEventListener('click', () => open(lesson.id));

  new ResizeObserver(() => { if (held.size === 0) fit(); }).observe(keyboard.parentElement);
  open(T.morceau);
  [60, 66, 72].forEach(load);
})();
