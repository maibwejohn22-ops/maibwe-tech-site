/* Cartes jouées au piano (pages créées par tools/cartes/build.py). Sans dépendance ni suivi.
   Les prénoms sont écrits dans le lien, après le « # » : le navigateur ne les envoie jamais au site.
   Ce fichier est chargé dans <head> : la personne qui reçoit une carte voit la carte tout de suite,
   pas la page qui sert à en créer une. */
(() => {
  'use strict';

  /* ---------- Le lien : #to=Marie&from=John&wish=2 ---------- */
  /* Un prénom, pas un message : ni chiffre, ni adresse, 30 signes au plus. */
  const clean = (name) => [...(name ?? '').normalize('NFC')
    .replace(/[^\p{L}\p{M}\p{Extended_Pictographic}\p{Emoji_Modifier}\p{Regional_Indicator}\u200D\uFE0F\s'’&-]/gu, '')
    .replace(/\s+/g, ' ').trim()].slice(0, 30).join('');
  const read = () => {
    const link = new URLSearchParams(location.hash.slice(1));
    return link.has('wish') ? { to: clean(link.get('to')), from: clean(link.get('from')), wish: Number(link.get('wish')) } : null;
  };

  const page = document.documentElement;
  let card = read();
  let received = card !== null; // Sinon, la carte affichée est celle que l'on prépare.
  page.classList.toggle('carte-ouverte', received);

  document.addEventListener('readystatechange', () => {
    const $ = (id) => document.getElementById(id);
    const T = JSON.parse($('textes').textContent);
    const box = $('carte');
    const keyboard = $('clavier');

    /* ---------- L'air : « C5:1.5 E3+G3 R | … » : notes, puis durée en temps ; « R » est un silence ---------- */
    const STEPS = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
    const midiOf = (note) => 12 * (Number(note.at(-1)) + 1) + STEPS[note[0]] + (note[1] === '#' ? 1 : 0);
    const parse = (hand) => {
      let at = 0;
      return hand.replaceAll('| ', '').split(' ').flatMap((token) => {
        const [names, beats = '1'] = token.split(':');
        const length = (Number(beats) * 60) / T.air.bpm;
        const chord = names === 'R' ? [] : names.split('+').map((note) => ({ midi: midiOf(note), at, length }));
        at += length;
        return chord;
      });
    };
    const melody = parse(T.air.droite);
    const bass = parse(T.air.gauche);
    const last = melody.at(-1);
    const end = last.at + last.length;

    /* ---------- Son : les enregistrements du piano en ligne, un tous les six demi-tons ---------- */
    const SAMPLES = { 48: 'c3', 54: 'fs3', 60: 'c4', 66: 'fs4', 72: 'c5', 78: 'fs5' };
    const buffers = new Map();
    const playing = new Set();
    let loading = null;
    let ctx = null;
    let out = null;

    function load() {
      const decoder = new OfflineAudioContext(1, 1, 44100);
      loading ??= Promise.all(Object.entries(SAMPLES).map(async ([midi, name]) => {
        const answer = await fetch(`/assets/outils/piano/${name}.mp3`);
        if (!answer.ok) throw new Error(answer.status);
        buffers.set(Number(midi), await decoder.decodeAudioData(await answer.arrayBuffer()));
      })).catch(() => { loading = null; }); // Sera redemandé la prochaine fois.
      return loading;
    }

    /* À appeler pendant que l'on touche l'écran : le navigateur refuse le son à un autre moment. */
    function wake() {
      if (!ctx) {
        if (navigator.audioSession) navigator.audioSession.type = 'playback'; // iPhone : jouer aussi en mode silencieux.
        ctx = new AudioContext();
        out = ctx.createDynamicsCompressor();
        out.connect(ctx.destination);
      }
      return ctx.state === 'running' ? null : ctx.resume();
    }

    function sound(midi, at, length, volume) {
      const sample = [...buffers.keys()].sort((a, b) => Math.abs(a - midi) - Math.abs(b - midi))[0];
      if (sample === undefined) return;
      const source = new AudioBufferSourceNode(ctx, { buffer: buffers.get(sample), playbackRate: 2 ** ((midi - sample) / 12) });
      const gain = new GainNode(ctx, { gain: volume });
      source.connect(gain).connect(out);
      source.start(at);
      gain.gain.setTargetAtTime(0, at + length, 0.15);
      source.stop(at + length + 1.2);
      playing.add(source);
      source.onended = () => playing.delete(source);
    }

    /* ---------- Feu d'artifice, ballons ou cœurs : chaque note en lance un, depuis sa touche ---------- */
    const sky = $('ciel');
    const pen = sky.getContext('2d');
    const calm = matchMedia('(prefers-reduced-motion: reduce)');
    const COLORS = {
      fusees: ['#ffd98a', '#ff7eae', '#8fd0ff', '#fff3d6', '#c3a1ff', '#ffb067'],
      ballons: ['#ff5f8f', '#ffb454', '#ffe27a', '#6fd6a8', '#64b5ff', '#b592ff'],
      coeurs: ['#ff5f8f', '#ffc2d4', '#ff7a6b', '#ffd98a', '#ff8fb1'],
    }[T.envol];
    const HEART = new Path2D('M0 .95C-1.35 .1-1.05-.85-.5-.85-.22-.85 0-.68 0-.42 0-.68 .22-.85 .5-.85 1.05-.85 1.35 .1 0 .95z');
    let things = [];
    let before = 0;

    function launch(midi, strong) {
      if (calm.matches) return;
      const key = keyOf(midi).getBoundingClientRect();
      const x = key.left + key.width / 2;
      const y = keyboard.getBoundingClientRect().top;
      const color = COLORS[midi % COLORS.length];
      if (things.length === 0) requestAnimationFrame((now) => { before = now; draw(now); });
      if (T.envol === 'fusees') things.push({ draw: rocket, x, y, from: y, to: y * (0.12 + Math.random() * 0.4), color, strong, time: 0 });
      else things.push({ draw: T.envol === 'coeurs' ? heart : balloon, x, y, color, size: strong ? 26 : 19, speed: 70 + Math.random() * 45, time: Math.random() * 6 });
    }

    function rocket(it, dt) {
      it.time += dt / 0.5;
      const y = it.from + (it.to - it.from) * (1 - (1 - Math.min(it.time, 1)) ** 2);
      line(it.x, y, it.x, y + 26, it.color, 3, 0.8);
      if (it.time < 1) return true;
      const count = it.strong ? 64 : 40;
      for (let i = 0; i < count; i++) {
        const angle = (i / count) * 2 * Math.PI;
        const speed = (it.strong ? 330 : 230) * Math.sqrt(0.15 + Math.random() * 0.85); // Une boule, pas un anneau.
        things.push({ draw: spark, x: it.x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, color: i % 4 ? it.color : '#ffffff', life: 1 });
      }
      return false;
    }

    function spark(it, dt) {
      it.life -= dt / 1.3;
      it.vx *= 1 - 1.7 * dt;
      it.vy = it.vy * (1 - 1.7 * dt) + 70 * dt;
      it.x += it.vx * dt;
      it.y += it.vy * dt;
      if (it.life > 0) line(it.x, it.y, it.x - it.vx * 0.09, it.y - it.vy * 0.09, it.color, 2.6, it.life);
      return it.life > 0;
    }

    function balloon(it, dt) {
      it.time += dt;
      it.y -= it.speed * dt;
      const x = it.x + Math.sin(it.time * 1.4) * 9;
      const foot = it.y + it.size * 1.25;
      line(x, foot, it.x, foot + 34, '#ffffff', 1, 0.45);
      pen.globalAlpha = 0.92;
      pen.fillStyle = it.color;
      pen.beginPath();
      pen.ellipse(x, it.y, it.size, it.size * 1.2, 0, 0, 2 * Math.PI);
      pen.fill();
      pen.globalAlpha = 0.45;
      pen.fillStyle = '#ffffff';
      pen.beginPath();
      pen.ellipse(x - it.size * 0.35, it.y - it.size * 0.45, it.size * 0.18, it.size * 0.3, 0.5, 0, 2 * Math.PI);
      pen.fill();
      return foot + 34 > 0;
    }

    function heart(it, dt) {
      it.time += dt;
      it.y -= it.speed * dt;
      pen.save();
      pen.translate(it.x + Math.sin(it.time * 1.4) * 9, it.y);
      pen.rotate(Math.sin(it.time * 1.1) * 0.25);
      pen.scale(it.size, it.size);
      pen.globalAlpha = 0.92;
      pen.fillStyle = it.color;
      pen.fill(HEART);
      pen.restore();
      return it.y + it.size > 0;
    }

    function line(x1, y1, x2, y2, color, width, alpha) {
      pen.globalAlpha = alpha;
      pen.strokeStyle = color;
      pen.lineWidth = width;
      pen.beginPath();
      pen.moveTo(x1, y1);
      pen.lineTo(x2, y2);
      pen.stroke();
    }

    function draw(now) {
      const dt = Math.min(0.05, (now - before) / 1000);
      before = now;
      pen.clearRect(0, 0, innerWidth, innerHeight);
      const alive = things;
      things = [];
      things.push(...alive.filter((it) => it.draw(it, dt)));
      if (things.length > 0) requestAnimationFrame(draw);
    }

    function fit() {
      const ratio = Math.min(devicePixelRatio, 2);
      sky.width = innerWidth * ratio;
      sky.height = innerHeight * ratio;
      pen.scale(ratio, ratio);
      pen.lineCap = 'round';
    }

    /* ---------- Clavier : juste les touches de la mélodie ---------- */
    const NAMES = T.notes; // Do Ré Mi… ou C D E…
    const keyOf = (midi) => keyboard.querySelector(`[data-midi="${midi}"]`);
    const isWhite = (midi) => Object.values(STEPS).includes(midi % 12);

    {
      const midis = melody.map((note) => note.midi);
      let whites = 0;
      for (let midi = Math.min(...midis); midi <= Math.max(...midis); midi++) {
        const key = document.createElement('button');
        key.type = 'button';
        key.dataset.midi = midi;
        key.className = isWhite(midi) ? 'blanche' : 'noire';
        if (isWhite(midi)) {
          whites++;
          const name = NAMES[Object.values(STEPS).indexOf(midi % 12)];
          key.append(Object.assign(document.createElement('span'), { textContent: name }));
        } else {
          key.style.setProperty('--i', whites);
          key.tabIndex = -1;
          key.setAttribute('aria-label', '♯');
        }
        keyboard.append(key);
      }
      keyboard.style.setProperty('--n', whites);
    }

    /* ---------- La carte ---------- */
    const CUES = [['formule', 0], ['nom', 0.06], ['souhait', 0.36], ['signature', 0.66]]; // Quand chaque ligne apparaît.
    let run = 0; // Change quand la musique repart ou s'arrête.
    let turn = -1; // Note à jouer, une fois la musique finie.

    const say = (text) => { $('consigne').textContent = text; };
    const fill = (text) => text.replace('{annee}', () => year).replace('{nom}', () => card.to).replace('{air}', () => T.nom_air);
    const today = new Date();
    const year = today.getFullYear() + (today.getMonth() >= 9 ? 1 : 0); // Dès octobre, on souhaite l'année suivante.

    function show() {
      const [first, second] = card.to ? T.formule_nom : [T.formule, ''];
      $('formule').textContent = fill(first);
      $('nom').textContent = fill(second);
      $('souhait').textContent = T.messages[card.wish - 1] ?? T.messages[0];
      $('signature').textContent = card.from;
      $('pour').textContent = card.to ? T.carte_pour : T.carte;
      $('pour_nom').textContent = card.to;
      $('signe').textContent = card.from && T.signe.replace('{nom}', () => card.from);
      box.dataset.vue = received ? 'recue' : 'essai';
      box.dataset.etat = 'fermee';
      page.classList.add('carte-ouverte');
      box.scrollTop = 0;
      fit();
      load();
    }

    function stop() {
      run++;
      turn = -1;
      playing.forEach((source) => source.stop());
      keyboard.querySelectorAll('.jouee, .suivante').forEach((key) => key.classList.remove('jouee', 'suivante'));
      CUES.forEach(([id]) => $(id).classList.remove('vue'));
      say('');
    }

    async function play() {
      stop();
      const mine = run;
      const woken = wake();
      box.dataset.etat = 'musique';
      const late = setTimeout(say, 600, T.attente);
      await Promise.race([Promise.all([woken, load()]), new Promise((done) => { setTimeout(done, 8000); })]);
      clearTimeout(late);
      if (run !== mine) return;
      say('');
      /* Sans son (vieux navigateur, réseau coupé), la carte se joue quand même. */
      const clock = ctx.state === 'running' ? () => ctx.currentTime : () => performance.now() / 1000;
      const start = clock() + 0.3;
      if (ctx.state === 'running') {
        melody.forEach((note) => sound(note.midi, start + note.at, note.length, 0.9));
        bass.forEach((note) => sound(note.midi, start + note.at, note.length + 0.5, 0.38)); // La pédale tient les graves.
      }
      let next = 0;
      const step = () => {
        if (run !== mine) return;
        const now = clock() - start;
        CUES.forEach(([id, part]) => { if (now >= part * end) $(id).classList.add('vue'); });
        for (; next < melody.length && melody[next].at <= now; next++) {
          const { midi, length } = melody[next];
          hit(midi, length * 850);
          launch(midi, length > 1);
        }
        if (now < end + 0.6) requestAnimationFrame(step);
        else yourTurn();
      };
      step();
    }

    function hit(midi, time) {
      const key = keyOf(midi);
      key.classList.add('jouee');
      clearTimeout(key.timer);
      key.timer = setTimeout(() => key.classList.remove('jouee'), time);
    }

    /* ---------- À la personne de jouer : la touche s'allume et attend ---------- */
    function yourTurn() {
      box.dataset.etat = 'jeu';
      turn = 0;
      say(T.jouez);
      light();
    }

    function light() {
      keyboard.querySelector('.suivante')?.classList.remove('suivante');
      if (turn < melody.length) keyOf(melody[turn].midi).classList.add('suivante');
    }

    function press(midi) {
      if (turn < 0) return; // La carte joue encore.
      wake();
      sound(midi, 0, 1.2, 0.9);
      hit(midi, 180);
      if (turn >= melody.length || midi !== melody[turn].midi) return;
      launch(midi, turn === melody.length - 1);
      turn++;
      light();
      if (turn === melody.length) say(fill(T.bravo));
    }

    keyboard.addEventListener('pointerdown', (e) => {
      const key = e.target.closest('[data-midi]');
      if (key) press(Number(key.dataset.midi));
    });
    keyboard.addEventListener('pointerup', () => { if (turn >= 0) wake(); });
    keyboard.addEventListener('click', (e) => { // Clavier de l'ordinateur ou lecteur d'écran.
      const key = e.detail === 0 && e.target.closest('[data-midi]');
      if (key) press(Number(key.dataset.midi));
    });

    /* ---------- Préparer et envoyer ---------- */
    function refresh() {
      const to = clean($('a').value);
      const from = clean($('de').value);
      const wish = $('message').selectedIndex + 1;
      card = { to, from, wish };
      const link = new URLSearchParams(Object.entries(card).filter(([, value]) => value));
      const address = `${location.pathname}#${link}`;
      const text = to ? fill(T.partage_nom) : T.partage;
      document.querySelectorAll('.whatsapp').forEach((it) => {
        it.href = `https://wa.me/?text=${encodeURIComponent(`${text} ${location.origin}${address}`)}`;
      });
      document.querySelectorAll('[data-partager]').forEach((it) => Object.assign(it.dataset, { partager: text, adresse: address })); // page.js
    }

    function close() {
      stop();
      page.classList.remove('carte-ouverte');
      if (received) { // La personne qui a reçu la carte devient celle qui envoie.
        received = false;
        history.replaceState(null, '', location.pathname);
        $('de').value = card.to;
        refresh();
        $('a').focus();
      }
    }

    $('creer').addEventListener('input', refresh);
    $('creer').addEventListener('submit', (e) => {
      e.preventDefault();
      refresh();
      history.pushState(null, ''); // Le bouton « Retour » du téléphone ferme la carte.
      show();
      play();
    });
    addEventListener('popstate', () => { if (!received) close(); });
    $('fermer').addEventListener('click', () => (received ? close() : history.back()));
    $('mon_tour').addEventListener('click', close);
    $('ouvrir').addEventListener('click', play);
    $('revoir').addEventListener('click', play);
    addEventListener('resize', fit);
    addEventListener('hashchange', () => { if (read()) location.reload(); }); // Une autre carte, ouverte dans le même onglet.
    document.addEventListener('visibilitychange', () => { // La carte s'arrête quand on change d'application.
      if (ctx && document.hidden) ctx.suspend();
      else if (ctx) ctx.resume();
    });

    if (received) show();
    else refresh();
  }, { once: true });
})();
