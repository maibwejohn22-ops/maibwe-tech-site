/* Un air joué au piano, à enregistrer puis à envoyer par un lien (pages créées par tools/applications/build.py). Sans
   dépendance ni suivi. Chargé dans <head> après airs.js : la personne qui reçoit un air voit l'air tout de suite, pas
   la page qui sert à en enregistrer un. */
(() => {
  'use strict';

  /* ---------- Le lien : #air=…&de=Marie. Avec « essai », l'air vient d'une page de morceau, pas encore envoyé. ---------- */
  /* Un prénom, pas un message : ni chiffre, ni adresse, 30 signes au plus. */
  const clean = (name) => [...(name ?? '').normalize('NFC')
    .replace(/[^\p{L}\p{M}\p{Extended_Pictographic}\p{Emoji_Modifier}\p{Regional_Indicator}\u200D\uFE0F\s'’&-]/gu, '')
    .replace(/\s+/g, ' ').trim()].slice(0, 30).join('');
  const link = new URLSearchParams(location.hash.slice(1));
  const page = document.documentElement;
  let received = link.has('air') && !link.has('essai');
  let from = clean(link.get('de'));
  let notes = link.has('air') ? Airs.decode(link.get('air')) : null; // null : aucun air, ou lien abîmé.
  page.classList.toggle('carte-ouverte', received);

  document.addEventListener('readystatechange', () => {
    const $ = (id) => document.getElementById(id);
    const T = JSON.parse($('textes').textContent);
    const box = $('air');

    /* ---------- Son : les enregistrements du piano en ligne, un tous les six demi-tons ---------- */
    const SAMPLES = {
      21: 'a0', 24: 'c1', 30: 'fs1', 36: 'c2', 42: 'fs2', 48: 'c3', 54: 'fs3', 60: 'c4', 66: 'fs4',
      72: 'c5', 78: 'fs5', 84: 'c6', 90: 'fs6', 96: 'c7', 102: 'fs7', 108: 'c8',
    };
    const NO_DAMPER = 91; // Sur un vrai piano, les cordes les plus courtes sonnent jusqu'au bout.
    const buffers = new Map();
    const playing = new Set();
    let ctx = null;
    let out = null;

    const sampleOf = (midi) => Object.keys(SAMPLES).map(Number).reduce((a, b) => (Math.abs(b - midi) < Math.abs(a - midi) ? b : a));

    function load() {
      const decoder = new OfflineAudioContext(1, 1, 44100);
      return Promise.all([...new Set(notes.map((note) => sampleOf(note.midi)))].filter((midi) => !buffers.has(midi)).map(async (midi) => {
        const answer = await fetch(`/assets/outils/piano/${SAMPLES[midi]}.mp3`);
        if (answer.ok) buffers.set(midi, await decoder.decodeAudioData(await answer.arrayBuffer()));
      })).catch(() => {}); // Sera redemandé la prochaine fois.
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

    function sound({ midi, at, length }, start) {
      const sample = sampleOf(midi);
      if (!buffers.has(sample)) return;
      const source = new AudioBufferSourceNode(ctx, { buffer: buffers.get(sample), playbackRate: 2 ** ((midi - sample) / 12) });
      const gain = new GainNode(ctx, { gain: 0.85 });
      source.connect(gain).connect(out);
      source.start(start + at / 1000);
      if (midi < NO_DAMPER) {
        const end = start + (at + Math.max(length, 250)) / 1000;
        gain.gain.setTargetAtTime(0, end, 0.12);
        source.stop(end + 1);
      }
      playing.add(source);
      source.onended = () => playing.delete(source);
    }

    /* ---------- La scène : chaque note tombe sur sa touche, puis la touche s'allume ---------- */
    const FALL = 2200; // Une note met 2,2 s à descendre du haut de l'écran.
    const COLORS = ['#ff5a63', '#ff7a4d', '#ff9a3d', '#ffb83a', '#ffd83d', '#5ed674', '#3ed2a6', '#2fcfd9', '#4eb0f2', '#6f96ff', '#9a86ff', '#c27cff'];
    const WHITES = [0, 2, 4, 5, 7, 9, 11];
    const isWhite = (midi) => WHITES.includes(midi % 12);
    const calm = matchMedia('(prefers-reduced-motion: reduce)');
    const canvas = $('toile');
    let view = null; // Taille du dessin et place de chaque touche.
    let sparks = [];

    /* Assez de touches pour l'air, deux octaves au moins, centrées sur lui. */
    function layout(width, height) {
      const midis = notes.map((note) => note.midi);
      let low = Math.min(...midis);
      let high = Math.max(...midis);
      if (!isWhite(low)) low--;
      if (!isWhite(high)) high++;
      const count = () => { let n = 0; for (let midi = low; midi <= high; midi++) n += isWhite(midi); return n; };
      const wanted = Math.max(15, Math.min(29, Math.floor(width / 44)));
      const down = () => { do low--; while (!isWhite(low)); };
      const up = () => { do high++; while (!isWhite(high)); };
      while (count() < wanted) {
        if (high < 108) up();
        if (count() < wanted && low > 21) down();
      }
      const total = count();
      const size = width / total;
      const tall = Math.min(height * 0.34, Math.max(96, size * 4.6));
      const keys = new Map();
      let whites = 0;
      for (let midi = low; midi <= high; midi++) {
        const white = isWhite(midi);
        keys.set(midi, white ? { white, x: whites * size, width: size } : { white, x: (whites - 0.3) * size, width: size * 0.6 });
        whites += white;
      }
      return { width, height, keys, size, top: height - tall, tall, names: size >= 20 };
    }

    function round(pen, x, y, width, height, radius) {
      const r = Math.max(0, Math.min(radius, width / 2, height / 2));
      pen.beginPath();
      pen.moveTo(x + r, y);
      pen.arcTo(x + width, y, x + width, y + height, r);
      pen.arcTo(x + width, y + height, x, y + height, r);
      pen.arcTo(x, y + height, x, y, r);
      pen.arcTo(x, y, x + width, y, r);
      pen.closePath();
    }

    /* La scène à l'instant « now », en millisecondes depuis la première note. */
    function paint(pen, { width, height, keys, size, top, tall, names }, now) {
      pen.clearRect(0, 0, width, height);
      const speed = top / FALL;
      const down = notes.filter((note) => note.at <= now && now < note.at + Math.max(note.length, 140));

      pen.strokeStyle = 'rgba(255, 255, 255, 0.07)';
      pen.lineWidth = 1;
      keys.forEach((key, midi) => {
        if (midi % 12 && midi % 12 !== 5) return;
        pen.beginPath();
        pen.moveTo(key.x, 0);
        pen.lineTo(key.x, top);
        pen.stroke();
      });

      if (!calm.matches) {
        notes.forEach(({ midi, at, length }) => {
          const foot = Math.min(top, top - (at - now) * speed);
          const head = top - (at + Math.max(length, 90) - now) * speed;
          if (foot <= 0 || head >= top) return;
          const key = keys.get(midi);
          const thick = key.white ? key.width * 0.72 : key.width;
          const x = key.x + (key.width - thick) / 2;
          const color = COLORS[midi % 12];
          pen.fillStyle = color;
          pen.globalAlpha = 0.2;
          round(pen, x - 5, head - 5, thick + 10, foot - head + 10, 13);
          pen.fill();
          pen.globalAlpha = 1;
          round(pen, x, head, thick, foot - head, 8);
          pen.fill();
          pen.fillStyle = 'rgba(255, 255, 255, 0.4)';
          round(pen, x + thick * 0.18, head + 5, thick * 0.15, foot - head - 10, 4);
          pen.fill();
        });
      }

      /* Les touches, les blanches d'abord. */
      for (const white of [true, false]) {
        keys.forEach((key, midi) => {
          if (key.white !== white) return;
          const lit = down.some((note) => note.midi === midi);
          const long = white ? tall : tall * 0.61;
          const x = white ? key.x + 0.75 : key.x;
          const wide = white ? key.width - 1.5 : key.width;
          const shade = pen.createLinearGradient(0, top, 0, top + long);
          if (lit) shade.addColorStop(0, COLORS[midi % 12]);
          else shade.addColorStop(0, white ? '#dfe3ee' : '#454b5e');
          shade.addColorStop(1, lit ? (white ? '#fff' : COLORS[midi % 12]) : white ? '#fff' : '#0c0e15');
          pen.fillStyle = shade;
          round(pen, x, top - 6, wide, long + 6, Math.min(7, size * 0.18));
          pen.fill();
          if (lit && white && names) {
            pen.fillStyle = '#1c2236';
            pen.font = `700 ${Math.min(17, size * 0.46)}px system-ui, sans-serif`;
            pen.textAlign = 'center';
            pen.fillText(T.touches[WHITES.indexOf(midi % 12)], key.x + key.width / 2, top + tall - 12);
          }
        });
      }

      /* La lumière sur les touches jouées, et des étincelles. */
      pen.globalCompositeOperation = 'lighter';
      down.forEach(({ midi, at }) => {
        const key = keys.get(midi);
        const x = key.x + key.width / 2;
        const force = Math.max(0.3, 1 - (now - at) / 500);
        const reach = Math.max(26, size * 1.6) * (0.8 + 0.5 * force);
        const light = pen.createRadialGradient(x, top, 0, x, top, reach);
        light.addColorStop(0, COLORS[midi % 12]);
        light.addColorStop(1, 'rgba(0, 0, 0, 0)');
        pen.globalAlpha = force;
        pen.fillStyle = light;
        pen.fillRect(x - reach, top - reach, 2 * reach, reach);
      });
      sparks.forEach(({ x, y, color, life }) => {
        pen.globalAlpha = life;
        pen.fillStyle = color;
        pen.fillRect(x * width - 1.5, top - y, 3, 3);
      });
      pen.globalAlpha = 1;
      pen.globalCompositeOperation = 'source-over';
    }

    function spark(midi) {
      if (calm.matches || sparks.length > 160) return;
      const key = view.keys.get(midi);
      for (let i = 0; i < 9; i++) {
        sparks.push({
          x: (key.x + key.width * Math.random()) / view.width, y: 4, color: COLORS[midi % 12], life: 1,
          across: (Math.random() - 0.5) * 0.16, up: 110 + Math.random() * 190,
        });
      }
    }

    function fly(seconds) {
      sparks = sparks.filter((it) => {
        it.life -= seconds / 0.7;
        it.x += it.across * seconds;
        it.y += it.up * seconds;
        it.up -= 320 * seconds;
        return it.life > 0;
      });
    }

    /* ---------- La lecture ---------- */
    let run = 0; // Change quand la musique repart ou s'arrête.
    let instant = -1200; // Avant la lecture, les premières notes attendent au-dessus des touches.
    const end = () => Math.max(...notes.map((note) => note.at + note.length));

    function fit() {
      const { clientWidth, clientHeight } = canvas;
      if (!notes || !clientWidth || !clientHeight) return;
      const ratio = Math.min(devicePixelRatio, 2);
      canvas.width = clientWidth * ratio;
      canvas.height = clientHeight * ratio;
      canvas.getContext('2d').scale(ratio, ratio);
      view = layout(clientWidth, clientHeight);
      paint(canvas.getContext('2d'), view, instant);
    }

    function stop() {
      run++;
      playing.forEach((source) => source.stop());
      sparks = [];
      instant = -1200;
    }

    async function play() {
      stop();
      const mine = run;
      const woken = wake();
      box.dataset.etat = 'musique';
      const late = setTimeout(() => { $('attente').hidden = false; }, 600);
      await Promise.race([Promise.all([woken, load()]), new Promise((done) => { setTimeout(done, 8000); })]);
      clearTimeout(late);
      $('attente').hidden = true;
      if (run !== mine) return;
      /* Sans son (vieux navigateur, réseau coupé), l'air se joue quand même. */
      const audible = ctx.state === 'running';
      const clock = audible ? () => ctx.currentTime : () => performance.now() / 1000;
      const start = clock() + 1.5;
      if (audible) notes.forEach((note) => sound(note, start));
      const last = end();
      let next = 0;
      let before = clock();
      const step = () => {
        if (run !== mine) return;
        const now = clock();
        instant = (now - start) * 1000;
        for (; next < notes.length && notes[next].at <= instant; next++) spark(notes[next].midi);
        fly(Math.min(0.05, now - before));
        before = now;
        paint(canvas.getContext('2d'), view, instant);
        if (instant < last + 900) requestAnimationFrame(step);
        else finished();
      };
      step();
    }

    function finished() {
      box.dataset.etat = 'jeu';
      sparks = [];
      requestAnimationFrame(fit); // Les boutons prennent un peu de place.
    }

    /* ---------- L'air reçu, ou l'essai avant l'envoi ---------- */
    function show() {
      $('pour_nom').textContent = notes ? from : '';
      $('pour').textContent = !notes ? T.abime : from ? T.pour_nom : T.pour;
      $('duree').textContent = notes ? T.duree.replace('{s}', Math.ceil(end() / 1000)) : '';
      $('ouvrir').textContent = notes ? T.ecouter_air : T.jouer;
      box.dataset.vue = received ? 'recue' : 'essai';
      box.dataset.etat = 'fermee';
      page.classList.add('carte-ouverte');
      box.scrollTop = 0;
      instant = -1200;
      fit();
      if (notes) load();
    }

    function close() {
      stop();
      page.classList.remove('carte-ouverte');
      if (!received) return;
      /* La personne qui a reçu un air devient celle qui joue. */
      received = false;
      history.replaceState(null, '', location.pathname);
      notes = null;
      from = '';
      $('enregistrer').focus();
    }

    /* ---------- Enregistrer ---------- */
    const take = Airs.recorder($('clavier'));
    const LIMIT = 180000; // Trois minutes.
    let clock = 0;
    let begun = 0;

    const time = (ms) => `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, '0')}`;

    function tick() {
      if (take.count > 0) begun ||= performance.now();
      const spent = begun ? performance.now() - begun : 0;
      $('temps').textContent = time(spent);
      if (take.full || spent > LIMIT) finish();
    }

    function begin() {
      if (!$('lecon').hidden) $('recommencer').click(); // Le morceau choisi repart du début.
      take.start();
      begun = 0;
      $('envoi').hidden = true;
      $('prise').classList.add('marche');
      $('enregistrer').textContent = T.terminer;
      $('etat').textContent = T.jouez; // Reste là jusqu'à la fin : le clavier ne doit pas bouger sous les doigts.
      tick();
      clock = setInterval(tick, 250);
    }

    function finish() {
      if (!clock) return;
      clearInterval(clock);
      clock = 0;
      const taken = take.stop();
      $('prise').classList.remove('marche');
      $('temps').textContent = '';
      $('enregistrer').textContent = T.enregistrer;
      $('etat').textContent = taken.length ? '' : T.rien;
      if (taken.length) ready(Airs.decode(Airs.encode(taken, $('lecon').hidden ? undefined : 1500))); // Morceau à apprendre : sans les longues hésitations.
    }

    /* L'air est prêt : le lien change avec le prénom. */
    function ready(tune) {
      notes = tune;
      $('bilan').textContent = T.bilan.replace('{s}', Math.ceil(end() / 1000));
      $('envoi').hidden = false;
      $('enregistrer').textContent = T.recommencer;
      refresh();
      $('envoi').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      load();
    }

    function refresh() {
      from = clean($('de').value);
      const address = `${location.pathname}#${new URLSearchParams({ air: Airs.encode(notes), ...(from && { de: from }) })}`;
      document.querySelectorAll('.whatsapp').forEach((it) => {
        it.href = `https://wa.me/?text=${encodeURIComponent(`${T.partage} ${location.origin}${address}`)}`;
      });
      document.querySelectorAll('[data-partager]').forEach((it) => Object.assign(it.dataset, { partager: T.partage, adresse: address })); // page.js
    }

    $('enregistrer').addEventListener('click', () => (clock ? finish() : begin()));
    $('clavier').addEventListener('fini', () => { if (clock) setTimeout(finish, 1200); }); // Fin du morceau choisi.
    $('envoi').addEventListener('input', refresh);
    $('envoi').addEventListener('submit', (e) => {
      e.preventDefault();
      refresh();
      history.pushState(null, ''); // Le bouton « Retour » du téléphone ferme l'essai.
      show();
      play();
    });
    addEventListener('popstate', () => { if (!received && page.classList.contains('carte-ouverte')) close(); });
    $('fermer').addEventListener('click', () => (received ? close() : history.back()));
    $('mon_tour').addEventListener('click', close);
    $('ouvrir').addEventListener('click', () => (notes ? play() : close()));
    $('revoir').addEventListener('click', play);
    new ResizeObserver(fit).observe(canvas);
    addEventListener('hashchange', () => { if (location.hash.includes('air=')) location.reload(); }); // Un autre air, dans le même onglet.
    addEventListener('keydown', (e) => { // Le piano de la page ne joue pas derrière l'air.
      if (!page.classList.contains('carte-ouverte')) return;
      e.stopPropagation();
      if (e.key === 'Escape') $('fermer').click();
    }, { capture: true });
    document.addEventListener('visibilitychange', () => { // L'air s'arrête quand on change d'application.
      if (ctx && document.hidden) ctx.suspend();
      else if (ctx) ctx.resume();
    });

    if (received) show();
    else if (notes) ready(notes);
  }, { once: true });
})();
