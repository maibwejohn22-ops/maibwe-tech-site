/* Piano en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Les textes et les morceaux viennent du bloc JSON #textes de la page. Sur la page des 88 jours,
   jours.js donne les touches ouvertes et l'air du jour (événement « jour »). Les touches que la personne
   joue sont annoncées à airs.js, qui peut les enregistrer (événement « note »). */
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
  const isBlack = (m) => !WHITES.includes(m % 12);
  /* Première et dernière touche blanche à montrer pour voir ces notes, touches noires comprises. */
  const span = (midis) => {
    const highest = Math.max(...midis);
    return [midiToWhite(Math.min(...midis)), midiToWhite(highest) + (isBlack(highest) ? 1 : 0)];
  };
  let [lowest, highest] = span([48, 84]); // Du do 3 au do 6.
  let opened = null; // Page des 88 jours : les seules touches qui jouent.
  const isOpen = (midi) => !opened || opened.has(midi);

  /* « C4 Ds4 D4:2 | … » : note (s : dièse), puis durée en temps (1 si elle n'est pas écrite) ; « | » finit une ligne. */
  const parse = (src) => src.replaceAll('| ', '').split(' ').map((token) => {
    const [name, beats = '1'] = token.split(':');
    const sharp = name[1] === 's' ? 1 : 0;
    return { midi: 12 * (Number(name.at(-1)) + 1) + NAMES.letters.indexOf(name[0]) + sharp, beats: Number(beats) };
  });
  const SONGS = Object.fromEntries(Object.entries(T.morceaux).map(([id, song]) => [id, { ...song, notes: parse(song.notes) }]));

  /* ---------- Son : un enregistrement tous les six demi-tons, accordé entre deux ---------- */
  const SAMPLES = {
    21: 'a0', 24: 'c1', 30: 'fs1', 36: 'c2', 42: 'fs2', 48: 'c3', 54: 'fs3', 60: 'c4', 66: 'fs4',
    72: 'c5', 78: 'fs5', 84: 'c6', 90: 'fs6', 96: 'c7', 102: 'fs7', 108: 'c8',
  };
  const NO_DAMPER = 91; // Sur un vrai piano, les cordes les plus courtes sonnent jusqu'au bout.
  const decoder = new OfflineAudioContext(1, 1, 44100);
  const buffers = new Map();
  const loading = new Map();
  const voices = new Map();
  let ctx = null;
  let out = null;

  const closest = (list, midi) => list.reduce((a, b) => (Math.abs(b - midi) < Math.abs(a - midi) ? b : a));
  const samplesFor = (midis) => [...new Set(midis.map((midi) => closest(Object.keys(SAMPLES).map(Number), midi)))];

  async function fetchSample(midi) {
    try {
      const answer = await fetch(`/assets/outils/piano/${SAMPLES[midi]}.mp3`);
      if (!answer.ok) throw new Error(answer.status);
      buffers.set(midi, await decoder.decodeAudioData(await answer.arrayBuffer()));
    } catch {
      loading.delete(midi); // Sera redemandé au prochain appui.
    }
  }

  function load(midi) {
    if (!loading.has(midi)) loading.set(midi, fetchSample(midi));
    return loading.get(midi);
  }

  /* Les enregistrements des notes à jouer, puis des touches à l'écran, à partir du milieu. Avant le
     premier appui, trois suffisent. */
  function prepare() {
    const shown = [...keyboard.querySelectorAll('[data-midi]')].map((button) => Number(button.dataset.midi));
    const middle = (Math.min(...shown) + Math.max(...shown)) / 2;
    shown.sort((a, b) => Math.abs(a - middle) - Math.abs(b - middle));
    const needed = samplesFor([...(lesson ? lesson.song.notes.map((n) => n.midi) : []), ...shown]);
    (ctx ? needed : needed.slice(0, 3)).forEach(load);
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
    prepare();
  }

  function noteOn(midi) {
    noteOff(midi);
    if (buffers.size === 0) return;
    const sample = closest([...buffers.keys()], midi);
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
    if (midi >= NO_DAMPER) return;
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
    count = Math.min(highest - lowest + 1, Math.max(8, Math.floor(width / (width < 600 ? 34 : 46))));
    if (lesson) {
      const [low, high] = span(lesson.song.notes.map((n) => n.midi));
      const needed = high - low + 1;
      count = Math.max(count, opened ? Math.min(needed, Math.floor(width / 24)) : needed);
      place(lesson.at);
    }
    shift(0);
  }

  /* Le morceau entier s'il tient à l'écran, sinon les prochaines notes qui tiennent ensemble. */
  function place(at) {
    const midis = lesson.song.notes.map((n) => n.midi);
    let [low, high] = span(midis);
    if (high - low >= count) {
      const start = Math.min(at, midis.length - 1);
      let end = start + 1;
      [low, high] = span(midis.slice(start, end));
      while (end < midis.length) {
        const [a, b] = span(midis.slice(start, ++end));
        if (b - a >= count) break;
        [low, high] = [a, b];
      }
    }
    first = low - Math.floor((count - (high - low + 1)) / 2);
  }

  function shift(whites) {
    first = Math.max(lowest, Math.min(first + whites, highest - count + 1));
    draw();
  }

  /* Morceau plus large que l'écran : le clavier avance quand la note à jouer n'y est pas. */
  function follow(at) {
    const note = lesson?.song.notes[at];
    if (!note || keyOf(note.midi)) return;
    place(at);
    shift(0);
  }

  function key(midi, black) {
    if (!isOpen(midi)) return Object.assign(document.createElement('i'), { className: 'fermee' });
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
      if (i < count - 1 && whiteToMidi(first + i + 1) - midi === 2 && isOpen(midi + 1)) {
        const black = key(midi + 1, true);
        black.style.setProperty('--i', i + 1);
        keyboard.append(black);
      }
    }
    const still = Boolean(lesson) && !opened;
    $('grave').disabled = still || first <= lowest;
    $('aigu').disabled = still || first + count > highest;
    showNext();
    prepare();
    keyboard.dispatchEvent(new CustomEvent('vue', { detail: { first, count } }));
  }

  const keyOf = (midi) => keyboard.querySelector(`[data-midi="${midi}"]`);

  /* ---------- Jouer : doigts, souris, clavier de l'ordinateur ---------- */
  const held = new Map(); // doigt ou touche → note
  let advanced = false; // Une bonne note vient d'être jouée.

  function press(id, midi) {
    if (held.get(id) === midi) return;
    release(id);
    if (midi === null || !isOpen(midi)) return;
    held.set(id, midi);
    noteOn(midi);
    keyOf(midi)?.classList.add('appui');
    tell(midi, true);
    played(midi);
  }

  /* step : combien de notes du morceau étaient déjà jouées. Sans morceau : undefined. */
  const tell = (midi, on) => keyboard.dispatchEvent(new CustomEvent('note', { detail: { midi, on, step: lesson?.at } }));

  function release(id) {
    const midi = held.get(id);
    if (midi === undefined) return;
    held.delete(id);
    if ([...held.values()].includes(midi)) return;
    noteOff(midi);
    tell(midi, false);
    keyOf(midi)?.classList.remove('appui');
    if (advanced && held.size === 0) {
      advanced = false;
      follow(lesson?.at);
    }
  }

  const under = (e) => {
    const midi = document.elementFromPoint(e.clientX, e.clientY)?.closest('#clavier [data-midi]')?.dataset.midi;
    return midi === undefined ? null : Number(midi);
  };
  keyboard.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    const midi = under(e);
    stopDemo();
    wake();
    press(e.pointerId, midi);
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
  const share = document.querySelector('.partage [data-partager]');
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
    if ($('morceau')) $('morceau').value = lesson ? id : '';
    $('lecon').hidden = !lesson;
    if (share) share.dataset.adresse = lesson?.song.adresse ?? ''; // Partager la page du morceau choisi.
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
    advanced = true;
    showNext();
    if (lesson.at === lesson.song.notes.length) {
      $('resultat').textContent = lesson.errors === 0 ? T.parfait : lesson.errors === 1 ? T.erreur : T.erreurs.replace('{n}', lesson.errors);
      $('bravo').hidden = false;
      $('bravo').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      keyboard.dispatchEvent(new CustomEvent('fini'));
    }
  }

  function stopDemo() {
    if (!demo) return;
    clearTimeout(demo.timer);
    noteOff(demo.midi);
    keyOf(demo.midi)?.classList.remove('appui');
    demo = null;
    $('ecouter').textContent = T.ecouter;
    follow(lesson.at);
    showNext();
  }

  async function listen() {
    if (demo) return stopDemo();
    wake();
    const { notes, bpm } = lesson.song;
    const running = {};
    demo = running;
    $('ecouter').textContent = T.arreter;
    showNext();
    /* Connexion lente : attendre un peu les enregistrements de ce morceau. */
    const ready = Promise.all(samplesFor(notes.map((n) => n.midi)).map(load));
    await Promise.race([ready, new Promise((resolve) => { setTimeout(resolve, 1500); })]);
    if (demo !== running) return;
    const step = (i) => {
      if (demo.midi !== undefined) {
        noteOff(demo.midi);
        keyOf(demo.midi)?.classList.remove('appui');
      }
      if (i === notes.length) return stopDemo();
      demo.midi = notes[i].midi;
      follow(i);
      noteOn(demo.midi);
      keyOf(demo.midi)?.classList.add('appui');
      demo.timer = setTimeout(step, (notes[i].beats * 60000) / bpm, i + 1);
    };
    step(0);
  }

  /* ---------- Boutons ---------- */
  $('grave').addEventListener('click', () => shift(-7));
  $('aigu').addEventListener('click', () => shift(7));
  $('noms').addEventListener('change', (e) => { labels = e.target.value; draw(); });
  $('morceau')?.addEventListener('change', (e) => open(e.target.value));
  $('ecouter').addEventListener('click', listen);
  $('recommencer').addEventListener('click', () => open(lesson.id));
  $('rejouer').addEventListener('click', () => open(lesson.id));

  /* Page des 88 jours. */
  keyboard.addEventListener('jour', ({ detail }) => {
    opened = new Set(detail.touches);
    [lowest, highest] = span(detail.touches);
    SONGS.jour = { notes: parse(detail.notes), bpm: detail.bpm };
    open('jour');
  });
  keyboard.addEventListener('voir', ({ detail }) => {
    stopDemo();
    first = detail - Math.floor(count / 2);
    shift(0);
  });

  new ResizeObserver(() => { if (held.size === 0) fit(); }).observe(keyboard.parentElement);
  if ('morceau' in T) open(T.morceau);
})();
