/* Copie sûre d'une pièce d'identité, en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Le navigateur redresse les photos (feuille.js), cache les données et fait le PDF lui-même : rien n'est envoyé. Les
   textes viennent du bloc JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const LANG = document.documentElement.lang;
  const { PAPERS, ratioOf, perspective, through } = Feuille;

  const LONGEST = 2400; // Points gardés sur le grand côté d'une photo : assez pour la page, sans remplir la mémoire.
  const DPI = 250;
  const MARGIN = 12; // En millimètres, comme toutes les mesures de la page.
  const GAP = 14;
  const ROUND = 3.2; // L'arrondi des coins d'une carte.
  const BIGGER = 1.6; // Une carte agrandie se lit mieux, à l'écran comme sur papier.

  /** Recto et verso : { root, photo, corners, turn, hidden, flat }. Les quatre coins se suivent dans le sens des aiguilles
      d'une montre. Comme eux, ce qui est caché se mesure sur la photo : un coin déplacé ne découvre rien. */
  const sides = [...document.querySelectorAll('.cote')].map((root) => ({ root, corners: [], turn: 0, hidden: [] }));
  const find = (side, name) => side.root.querySelector(name);
  const ready = () => sides.filter((side) => side.photo);

  /* ---------- Redresser ---------- */
  /** Sa largeur et sa hauteur en millimètres, couché ou debout selon la photo. */
  function sizeOf(side) {
    const ratio = ratioOf(side);
    const kind = $('genre').value;
    const [long, short] = kind ? kind.split('x').map(Number) : [120, 120 * Math.min(ratio, 1 / ratio)];
    return ratio > 1 ? [long, short] : [short, long];
  }

  let chosen = false;
  /** Tant que la personne n'a rien choisi : le document de la liste qui a les proportions de la photo. */
  function guessKind() {
    if (chosen) return;
    const ratio = ratioOf(ready()[0]);
    const gap = ({ value }) => {
      const [long, short] = value.split('x');
      return Math.abs(Math.log(Math.min(ratio, 1 / ratio) * long / short));
    };
    const known = [...$('genre').options].filter((option) => option.value);
    const best = known.reduce((a, b) => (gap(b) < gap(a) - 0.01 ? b : a));
    $('genre').value = gap(best) < 0.12 ? best.value : '';
  }

  /** La carte vue de face. */
  function flatten(side, width) {
    const [w, h] = sizeOf(side);
    const height = Math.round((width * h) / w);
    const { ctx: paper, out } = Feuille.flatten(side, width, height);
    brighten(out.data);
    paper.putImageData(out, 0, 0);
    // Les données cachées sont recouvertes dans l'image elle-même : il n'y a plus rien à retrouver dessous.
    const { back } = perspective(side);
    paper.fillStyle = '#101218';
    for (const box of side.hidden) {
      paper.beginPath();
      for (const { x, y } of box.map((p) => through(back, p.x, p.y))) paper.lineTo(x * width, y * height);
      paper.fill();
    }
    return paper.canvas;
  }

  /** Rend une photo sombre aussi claire qu'un scan. Passe en gris si la case est cochée. */
  function brighten(data) {
    const gray = $('gris').checked;
    const counts = new Uint32Array(256);
    const light = (i) => 0.3 * data[i] + 0.59 * data[i + 1] + 0.11 * data[i + 2];
    for (let i = 0; i < data.length; i += 16) counts[Math.round(light(i))]++;
    const level = (share) => {
      let left = (share * data.length) / 16;
      return counts.findIndex((n) => (left -= n) <= 0);
    };
    const dark = level(0.01);
    const gain = Math.min(1.8, Math.max(1, 238 / Math.max(1, level(0.98) - dark)));
    const lift = Math.min(dark, 40);
    for (let i = 0; i < data.length; i += 4) {
      const flat = gray ? light(i) : 0;
      for (let n = 0; n < 3; n++) data[i + n] = ((gray ? flat : data[i + n]) - lift) * gain + 6;
    }
  }

  /* ---------- La page ---------- */
  function drawPage(canvas, dpi, final) {
    const mm = dpi / 25.4;
    const [paperWidth, paperHeight] = PAPERS[$('papier').value];
    canvas.width = Math.round(paperWidth * mm);
    canvas.height = Math.round(paperHeight * mm);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    const shown = ready();
    if (!shown.length) return;

    const sizes = shown.map(sizeOf);
    const inRow = sizes.length > 1 && sizes.every(([w, h]) => h > w); // Deux cartes debout tiennent côte à côte.
    const sum = (n) => sizes.reduce((total, size) => total + size[n], 0);
    const most = (n) => Math.max(...sizes.map((size) => size[n]));
    const gaps = GAP * (sizes.length - 1);
    const [across, down] = inRow ? [sum(0), most(1)] : [most(0), sum(1)];
    const zoom = Math.min(
      $('taille').value === 'reelle' ? 1 : BIGGER,
      (paperWidth - 2 * MARGIN - (inRow ? gaps : 0)) / across,
      (paperHeight - 2 * MARGIN - (inRow ? 0 : gaps)) / down,
    );
    let x = (paperWidth - across * zoom - (inRow ? gaps : 0)) / 2;
    let y = (paperHeight - down * zoom - (inRow ? 0 : gaps)) / 2;
    shown.forEach((side, i) => {
      const [w, h] = sizes[i].map((size) => size * zoom);
      const box = [(inRow ? x : (paperWidth - w) / 2) * mm, y * mm, w * mm, h * mm];
      const picture = final ? flatten(side, Math.round(w * mm)) : side.flat;
      ctx.save();
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(...box, ROUND * zoom * mm);
      else ctx.rect(...box);
      ctx.clip();
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(picture, ...box);
      ctx.restore();
      ctx.strokeStyle = '#b9bfcc';
      ctx.lineWidth = 0.2 * mm;
      ctx.stroke();
      if (inRow) x += w + GAP;
      else y += h + GAP;
    });
    const words = $('filigrane').value.trim();
    if (words) watermark(ctx, mm, `${words} · ${today()}`);
  }

  const today = () => new Date().toLocaleDateString(LANG, { day: 'numeric', month: 'long', year: 'numeric' });

  /** Des lignes qui ondulent sur toute la page, mot par mot : un filigrane droit et régulier s'efface plus facilement. */
  function watermark(ctx, mm, text) {
    const { width, height } = ctx.canvas;
    const words = `${text}     `.match(/\S+\s*/g);
    if (/[\u0590-\u08ff]/.test(text)) words.reverse(); // Arabe, hébreu : le premier mot est à droite.
    ctx.save();
    ctx.font = `700 ${4.6 * mm}px system-ui, sans-serif`;
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 0.5 * mm;
    ctx.translate(width / 2, height / 2);
    ctx.rotate(-0.5);
    const half = Math.hypot(width, height) / 2;
    const wide = words.map((word) => ctx.measureText(word).width);
    const wave = (x, line) => 2.4 * mm * Math.sin(x / (17 * mm) + 1.7 * line);
    for (let line = 0, y = -half; y < half; line++, y += 15 * mm) {
      for (let x = -half - (line % 3) * 21 * mm, n = 0; x < half; x += wide[n % words.length], n++) {
        const word = n % words.length;
        ctx.save();
        ctx.translate(x, y + wave(x, line));
        ctx.rotate(Math.atan2(wave(x + wide[word], line) - wave(x, line), wide[word]));
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.3)';
        ctx.fillStyle = `rgba(150, 20, 60, ${0.36 + 0.08 * Math.sin(n + line)})`;
        ctx.strokeText(words[word], 0, 0);
        ctx.fillText(words[word], 0, 0);
        ctx.restore();
      }
    }
    ctx.restore();
  }

  async function finish(type) {
    const canvas = document.createElement('canvas');
    drawPage(canvas, DPI, true);
    const { width, height } = canvas;
    const jpeg = await Feuille.jpegOf(canvas, 0.9);
    const blob = type === 'pdf' ? Feuille.pdf([{ jpeg, width, height, paper: PAPERS[$('papier').value] }]) : jpeg;
    const day = new Date().toLocaleDateString('sv'); // 2026-12-25
    return new File([blob], `${T.fichier}-${day}.${type}`, { type: blob.type });
  }

  /* ---------- Montrer ---------- */
  let waiting = 0;
  /** Redessine une seule fois par image de l'écran, même quand un doigt bouge vite. */
  function refresh(...changed) {
    for (const side of changed) side.flat = undefined;
    cancelAnimationFrame(waiting);
    waiting = requestAnimationFrame(() => {
      for (const side of ready()) showSide(side);
      const page = $('page');
      drawPage(page, (25.4 * page.clientWidth * Math.min(2, devicePixelRatio)) / PAPERS[$('papier').value][0], false);
    });
  }

  function showSide(side) {
    Feuille.show(side.root, side);
    const flat = find(side, '.plat');
    side.flat ??= flatten(side, side.moving ? 420 : 900);
    flat.width = side.flat.width;
    flat.height = side.flat.height;
    const ctx = flat.getContext('2d');
    ctx.drawImage(side.flat, 0, 0);
    if (side.drawing) {
      const [x0, y0, x1, y1] = boxOf(side.drawing);
      ctx.fillStyle = 'rgba(16, 18, 24, 0.8)';
      ctx.fillRect(x0 * flat.width, y0 * flat.height, (x1 - x0) * flat.width, (y1 - y0) * flat.height);
    }
    find(side, '.montrer').hidden = !side.hidden.length;
  }

  const boxOf = ([a, b]) => [Math.min(a.x, b.x), Math.min(a.y, b.y), Math.max(a.x, b.x), Math.max(a.y, b.y)];

  /** Un message, juste sous ce que la personne vient de toucher. */
  function say(message, place) {
    place.after($('etat'));
    $('etat').textContent = message;
  }

  /* ---------- Choisir une photo ---------- */
  async function open(side, file) {
    const photo = await Feuille.read(file, LONGEST);
    say(photo ? '' : T.illisible, find(side, '.reglages'));
    if (!photo) return;
    side.photo = photo;
    side.turn = 0;
    side.hidden = [];
    side.corners = Feuille.find(photo) ?? Feuille.around(photo, 0.1);
    Feuille.show(side.root, side, true);
    find(side, '.atelier').hidden = false;
    side.root.querySelectorAll('.premier').forEach((button) => button.classList.remove('premier'));
    $('exemple').hidden = true;
    $('reste').hidden = false;
    guessKind();
    refresh(side);
  }

  for (const side of sides) {
    const input = find(side, 'input');
    find(side, '.choisir').addEventListener('click', () => {
      input.removeAttribute('capture');
      input.click();
    });
    find(side, '.photographier').addEventListener('click', () => {
      input.setAttribute('capture', 'environment'); // Ouvre l'appareil photo au lieu de la galerie.
      input.click();
    });
    input.addEventListener('change', () => {
      if (input.files[0]) open(side, input.files[0]);
      input.value = ''; // Pour pouvoir choisir encore la même.
    });
    side.root.addEventListener('dragover', (event) => event.preventDefault());
    side.root.addEventListener('drop', (event) => {
      event.preventDefault();
      if (event.dataTransfer.files[0]) open(side, event.dataTransfer.files[0]);
    });

    Feuille.handles(side.root, () => side, (moving) => {
      side.moving = moving;
      if (!moving) guessKind();
      refresh(side);
    });

    find(side, '.tourner').addEventListener('click', () => {
      side.turn = (side.turn + 1) % 4;
      refresh(side);
    });

    /* ---------- Cacher ---------- */
    const flat = find(side, '.plat');
    const at = (event) => {
      const box = flat.getBoundingClientRect();
      const inside = (n) => Math.min(1, Math.max(0, n));
      return { x: inside((event.clientX - box.left) / box.width), y: inside((event.clientY - box.top) / box.height) };
    };
    flat.addEventListener('pointerdown', (event) => {
      flat.setPointerCapture(event.pointerId);
      side.drawing = [at(event), at(event)];
    });
    flat.addEventListener('pointermove', (event) => {
      if (!side.drawing) return;
      side.drawing[1] = at(event);
      refresh();
    });
    flat.addEventListener('pointerup', () => {
      if (!side.drawing) return;
      const [x0, y0, x1, y1] = boxOf(side.drawing);
      side.drawing = undefined;
      const { there } = perspective(side);
      if (x1 - x0 > 0.015 && y1 - y0 > 0.015) side.hidden.push([[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => through(there, x, y)));
      refresh(side);
    });
    flat.addEventListener('pointercancel', () => {
      side.drawing = undefined;
      refresh();
    });
    find(side, '.montrer').addEventListener('click', () => {
      side.hidden.pop();
      refresh(side);
    });
  }

  /* ---------- Réglages et enregistrement ---------- */
  $('papier').value = Feuille.usual;
  $('genre').addEventListener('input', () => {
    chosen = true;
    refresh(...ready());
  });
  for (const name of ['taille', 'papier', 'filigrane']) $(name).addEventListener('input', () => refresh());
  $('gris').addEventListener('change', () => refresh(...ready()));
  addEventListener('resize', () => refresh());

  function save(file) {
    Feuille.save(file);
    say(T.enregistre, $('fin'));
  }
  $('pdf').addEventListener('click', async () => save(await finish('pdf')));
  $('image').addEventListener('click', async () => save(await finish('jpg')));

  $('envoyer').hidden = !Feuille.canSend;
  $('envoyer').addEventListener('click', async () => {
    const file = await finish('pdf');
    if (!(await Feuille.send(file))) save(file);
  });

  $('exemple').addEventListener('click', async () => {
    $('filigrane').value = T.exemple;
    await Promise.all(sides.map(async (side, i) => {
      const answer = await fetch(`/assets/outils/copie/${['recto', 'verso'][i]}.jpg`);
      await open(side, await answer.blob());
    }));
  });
})();
