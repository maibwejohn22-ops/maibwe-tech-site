/* Scanner en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi. Le navigateur trouve les
   feuilles sur les photos et les redresse (feuille.js), blanchit le papier et fait le PDF lui-même : rien n'est envoyé.
   Les textes viennent du bloc JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const LANG = document.documentElement.lang;
  const tool = document.querySelector('.scan');

  const LONGEST = 3000; // Points gardés sur le grand côté d'une photo.
  const DPI = 200;
  const MARGIN = 10; // En millimètres, autour d'un papier qui n'a pas les proportions de la page.
  const NEAR = 0.09; // Une feuille mesurée sur une photo tombe à 9 % près : A4 et Lettre remplissent la même page.
  const TRIM = 0.004; // Part enlevée à chaque bord : un filet de table y reste souvent.
  const SMALL = 360; // Points du petit côté d'un aperçu.

  /** Les pages, dans l'ordre : { file, corners, quarters, whole, ratio, raw, item }. « corners » se mesure sur la photo déjà
      tournée de « quarters » quarts de tour. « whole » : la photo entière, sans feuille trouvée. « raw » : la feuille
      redressée, en petit. Une seule grande photo est ouverte à la fois : un téléphone n'a pas la mémoire de trente. */
  const pages = [];
  let removed; // La dernière page retirée, { page, place }, pour la remettre.
  let made; // Le PDF, tant que rien n'a changé.
  let own = false; // Vrai dès que la personne a mis ses photos, et pas seulement l'exemple.
  let busy = false;

  /** « etat » parle des photos, en haut ; « suivi » parle du PDF, près de ses boutons. */
  const say = (message, place = 'etat') => { $(place).textContent = message; };
  const fill = (text, ...values) => values.reduce((sum, value) => sum.replace('{}', value), text);
  /** Laisse le navigateur dessiner ce qui vient de changer. */
  const pause = () => new Promise((done) => { setTimeout(done, 0); });

  /* ---------- Le papier ---------- */
  /** Le plus grand (Math.max) ou le plus petit voisin de chaque case, à « reach » cases de distance. */
  function neighbours(map, cols, rows, reach, pick) {
    const across = new Float32Array(map.length);
    const out = new Float32Array(map.length);
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        let best = map[y * cols + x];
        for (let k = Math.max(0, x - reach); k <= Math.min(cols - 1, x + reach); k++) best = pick(best, map[y * cols + k]);
        across[y * cols + x] = best;
      }
    }
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        let best = across[y * cols + x];
        for (let k = Math.max(0, y - reach); k <= Math.min(rows - 1, y + reach); k++) best = pick(best, across[k * cols + x]);
        out[y * cols + x] = best;
      }
    }
    return out;
  }

  function blur(map, cols, rows) {
    const out = new Float32Array(map.length);
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        let sum = 0;
        let count = 0;
        for (let v = Math.max(0, y - 2); v <= Math.min(rows - 1, y + 2); v++) {
          for (let u = Math.max(0, x - 2); u <= Math.min(cols - 1, x + 2); u++) {
            sum += map[v * cols + u];
            count++;
          }
        }
        out[y * cols + x] = sum / count;
      }
    }
    return out;
  }

  /** La couleur du papier, case par case : ce qu'il y a de plus clair, sans les textes ni les dessins posés dessus. */
  function paperOf({ data, width, height }) {
    const step = Math.max(4, Math.round(Math.max(width, height) / 90));
    const cols = Math.ceil(width / step);
    const rows = Math.ceil(height / step);
    const light = (i) => (77 * data[i] + 151 * data[i + 1] + 28 * data[i + 2]) >> 10; // De 0 à 63.
    const skip = Math.max(1, Math.floor(step / 10));
    const maps = [0, 1, 2].map(() => new Float32Array(cols * rows));
    const counts = new Uint16Array(64);
    for (let row = 0; row < rows; row++) {
      for (let col = 0; col < cols; col++) {
        counts.fill(0);
        let total = 0;
        const each = (use) => {
          for (let y = row * step; y < Math.min(height, (row + 1) * step); y += skip) {
            for (let x = col * step; x < Math.min(width, (col + 1) * step); x += skip) use(4 * (y * width + x));
          }
        };
        each((i) => {
          counts[light(i)]++;
          total++;
        });
        let level = 63;
        for (let left = 0.25 * total; level > 0 && (left -= counts[level]) > 0;) level--;
        const sum = [0, 0, 0];
        let found = 0;
        each((i) => {
          if (light(i) < level) return;
          for (let c = 0; c < 3; c++) sum[c] += data[i + c];
          found++;
        });
        for (let c = 0; c < 3; c++) maps[c][row * cols + col] = sum[c] / found;
      }
    }
    const closed = (map, reach) => neighbours(neighbours(map, cols, rows, reach, Math.max), cols, rows, reach, Math.min);
    const near = maps.map((map) => closed(map, 4));
    const far = maps.map((map) => closed(map, 16)); // Une grande photo imprimée reste foncée : elle n'est pas du papier à l'ombre.
    // Une ombre baisse les trois couleurs pareil. Quand une seule baisse, c'est une image en couleurs, qui garde les siennes.
    const level = near[0].map((_, i) => Math.max(...near.map((map, c) => map[i] / Math.max(1, far[c][i]))));
    const smooth = near.map((map, c) => blur(blur(map.map((value, i) => Math.max(8, value, Math.max(0.5, 0.9 * level[i]) * far[c][i])), cols, rows), cols, rows));
    return { step, cols, rows, maps: smooth };
  }

  /** « blanc » : le papier redevient blanc partout, même sous une ombre, car chaque point est divisé par la couleur du papier
      autour de lui. « gris » : pareil, sans couleurs. « photo » : rien ne change. */
  function clean(image, look) {
    if (look === 'photo') return;
    const { data, width, height } = image;
    const { step, cols, rows, maps } = paperOf(image);
    const [dark, white] = look === 'gris' ? [0.2, 0.88] : [0.1, 0.92];
    const curve = Uint8ClampedArray.from({ length: 256 }, (_, n) => 255 * Math.min(1, Math.max(0, (n / 255 - dark) / (white - dark))) ** 1.3);
    const place = (n, count) => {
      const at = Math.min(count - 1, Math.max(0, (n + 0.5) / step - 0.5));
      const first = Math.min(count - 2, Math.floor(at));
      return count < 2 ? [0, 0] : [first, at - first];
    };
    const columns = Array.from({ length: width }, (_, x) => place(x, cols));
    const next = cols < 2 ? 0 : 1;
    const paper = [0, 0, 0];
    for (let y = 0, i = 0; y < height; y++) {
      const [row, down] = place(y, rows);
      const below = rows < 2 ? 0 : cols;
      for (let x = 0; x < width; x++, i += 4) {
        const [col, across] = columns[x];
        const j = row * cols + col;
        for (let c = 0; c < 3; c++) {
          const map = maps[c];
          const top = map[j] + across * (map[j + next] - map[j]);
          const bottom = map[j + below] + across * (map[j + below + next] - map[j + below]);
          paper[c] = Math.min(255, (255 * data[i + c]) / (top + down * (bottom - top)));
        }
        if (look === 'gris') paper.fill(0.3 * paper[0] + 0.59 * paper[1] + 0.11 * paper[2]);
        for (let c = 0; c < 3; c++) data[i + c] = curve[Math.round(paper[c])];
      }
    }
  }

  /* ---------- Une page ---------- */
  const format = () => Feuille.PAPERS[$('papier').value];

  /** La page du PDF et la place du papier dessus, en millimètres. Une feuille ordinaire remplit la page ; un reçu ou une
      photo garde ses proportions, avec une marge. */
  function layout({ ratio, whole }) {
    const [short, long] = format();
    const paper = ratio > 1 ? [long, short] : [short, long];
    if (!whole && Math.abs(Math.log((ratio * paper[1]) / paper[0])) < NEAR) return { paper, box: [0, 0, ...paper] };
    const height = Math.min(paper[1] - 2 * MARGIN, (paper[0] - 2 * MARGIN) / ratio);
    const width = ratio * height;
    return { paper, box: [(paper[0] - width) / 2, (paper[1] - height) / 2, width, height] };
  }

  /** Dessine la page finie. « sheet(width, height) » donne la feuille redressée, à ces dimensions en points. */
  function draw(canvas, page, mm, sheet) {
    const { paper, box } = layout(page);
    [canvas.width, canvas.height] = paper.map((size) => Math.round(size * mm));
    const [x, y, width, height] = box.map((size) => Math.round(size * mm));
    const { ctx, out } = sheet(width, height);
    clean(out, $('rendu').value);
    ctx.putImageData(out, 0, 0);
    const to = canvas.getContext('2d');
    to.fillStyle = '#fff';
    to.fillRect(0, 0, canvas.width, canvas.height);
    to.imageSmoothingQuality = 'high';
    to.drawImage(ctx.canvas, x, y, width, height);
    ctx.canvas.width = 0; // Rend la mémoire tout de suite : Safari attend trop longtemps.
    return paper;
  }

  const open = (page) => Feuille.read(page.file, LONGEST, page.quarters);
  /** La feuille vue de face, sur « width » sur « height » points. */
  const flat = ({ corners, whole }, photo, width, height) => Feuille.flatten({ photo, corners, turn: 0 }, width, height, whole ? 0 : TRIM);

  /** Mesure la feuille, la garde en petit et redessine son aperçu. */
  function measure(page, photo) {
    page.ratio = Feuille.ratioOf({ photo, corners: page.corners, turn: 0 });
    const [width, height] = page.ratio > 1 ? [SMALL * page.ratio, SMALL] : [SMALL, SMALL / page.ratio];
    page.raw = flat(page, photo, Math.round(width), Math.round(height)).out;
    preview(page);
  }

  function preview(page) {
    const { raw } = page;
    draw(page.item.querySelector('canvas'), page, SMALL / format()[0], () => ({
      ctx: Feuille.canvasOf(raw.width, raw.height),
      out: new ImageData(new Uint8ClampedArray(raw.data), raw.width, raw.height),
    }));
  }

  /** Le PDF n'est plus à jour. */
  function changed() {
    made = undefined;
    say('', 'suivi');
    $('pret').hidden = true;
    $('creer').hidden = false;
    $('finir').hidden = !pages.length;
    $('exemple').hidden = pages.length > 0;
    pages.forEach(({ item, whole }, i) => {
      item.classList.toggle('entiere', whole);
      const name = (action) => fill(T[action], i + 1);
      item.querySelector('strong').textContent = i + 1;
      for (const action of ['voir', 'avancer', 'reculer', 'retirer']) item.querySelector(`.${action}`).setAttribute('aria-label', name(action));
      item.querySelector('.avancer').disabled = i === 0;
      item.querySelector('.reculer').disabled = i === pages.length - 1;
    });
  }

  /** Un travail à la fois : les boutons attendent. */
  async function work(task) {
    if (busy) return;
    busy = true;
    tool.classList.add('occupe');
    try {
      await task();
    } finally {
      busy = false;
      tool.classList.remove('occupe');
    }
  }

  /* ---------- Ajouter, ranger, retirer ---------- */
  const add = (files) => work(async () => {
    removed = undefined;
    $('remettre').hidden = true;
    let unread = 0;
    for (const [i, file] of files.entries()) {
      say(files.length > 1 ? fill(T.lecture, i + 1, files.length) : T.une);
      await pause();
      const page = { file, quarters: 0, item: $('modele').content.firstElementChild.cloneNode(true) };
      const photo = await open(page);
      if (!photo) {
        unread++;
        continue;
      }
      const found = Feuille.find(photo, true);
      page.corners = found ?? Feuille.around(photo, 0);
      page.whole = !found;
      pages.push(page);
      $('pages').append(page.item);
      changed();
      measure(page, photo);
      photo.canvas.width = 0;
    }
    const missed = pages.flatMap(({ whole }, i) => (whole ? [i + 1] : []));
    say(unread ? T.illisible : missed.length ? fill(T.entiere, missed.join(', ')) : '');
  });

  /** Remet les aperçus dans l'ordre des pages. */
  function arrange() {
    $('pages').append(...pages.map(({ item }) => item));
    changed();
  }

  function move(page, by) {
    const from = pages.indexOf(page);
    pages.splice(from, 1);
    pages.splice(from + by, 0, page);
    arrange();
  }

  function remove(page) {
    removed = { page, place: pages.indexOf(page) };
    pages.splice(removed.place, 1);
    page.item.remove();
    changed();
    say(T.retiree);
    $('remettre').hidden = false;
  }

  $('remettre').addEventListener('click', () => {
    const { page, place } = removed;
    pages.splice(place, 0, page);
    arrange();
    $('remettre').hidden = true;
    say('');
    page.item.querySelector('.retirer').focus();
  });

  $('pages').addEventListener('click', ({ target }) => {
    const button = target.closest('button');
    const page = pages.find(({ item }) => item.contains(target));
    if (busy || !button || !page) return;
    if (button.classList.contains('voir')) edit(page);
    else if (button.classList.contains('retirer')) remove(page);
    else {
      move(page, button.classList.contains('avancer') ? -1 : 1);
      if (button.disabled) page.item.querySelector('.voir').focus();
      else button.focus();
    }
  });

  /* ---------- Ajuster les bords ---------- */
  const dialog = $('retouche');
  let editing; // { page, photo } pendant la retouche.
  let waiting = 0;

  /** Ce que feuille.js montre et déplace : la page ouverte. */
  const sheet = {
    get photo() { return editing.photo; },
    get corners() { return editing.page.corners; },
    set corners(value) { editing.page.corners = value; },
  };

  /** Montre la photo assez petite pour que les boutons restent à l'écran. */
  function showPhoto() {
    dialog.querySelector('.photo').style.width = `min(100%, ${(62 * sheet.photo.width) / sheet.photo.height}vh)`;
    Feuille.show(dialog, sheet, true);
  }

  const edit = (page) => work(async () => {
    const photo = await open(page);
    if (!photo) {
      say(T.illisible);
      return;
    }
    editing = { page, photo };
    dialog.showModal();
    showPhoto();
  });

  /** Redessine l'aperçu une seule fois par image de l'écran, même quand un doigt bouge vite. */
  function adjust(moving) {
    Feuille.show(dialog, sheet);
    cancelAnimationFrame(waiting);
    if (!moving) waiting = requestAnimationFrame(() => measure(editing.page, editing.photo));
  }

  Feuille.handles(dialog, () => sheet, (moving) => {
    editing.page.whole = false;
    adjust(moving);
  });
  dialog.querySelector('.tourner').addEventListener('click', () => work(async () => {
    const { page, photo } = editing;
    page.quarters = (page.quarters + 1) % 4;
    const turned = await open(page);
    // Le coin en bas à gauche passe en haut à gauche.
    page.corners = page.corners.map((_, i) => page.corners[(i + 3) % 4]).map(({ x, y }) => ({ x: photo.height - y, y: x }));
    photo.canvas.width = 0;
    editing.photo = turned;
    showPhoto();
    measure(page, turned);
  }));
  dialog.querySelector('.entiere').addEventListener('click', () => {
    editing.page.whole = true;
    sheet.corners = Feuille.around(sheet.photo, 0);
    adjust();
  });
  dialog.querySelector('.fermer').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    const { page, photo } = editing;
    cancelAnimationFrame(waiting);
    measure(page, photo);
    photo.canvas.width = 0;
    say('');
    changed();
    page.item.querySelector('.voir').focus();
  });

  /* ---------- Le PDF ---------- */
  const create = () => work(async () => {
    const done = [];
    const canvas = document.createElement('canvas');
    for (const [i, page] of pages.entries()) {
      say(fill(T.page, i + 1, pages.length), 'suivi');
      await pause();
      const photo = await open(page);
      if (!photo) { // La photo a été effacée du téléphone entre-temps.
        say(T.illisible, 'suivi');
        return;
      }
      const paper = draw(canvas, page, DPI / 25.4, (width, height) => flat(page, photo, width, height));
      photo.canvas.width = 0;
      done.push({ jpeg: await Feuille.jpegOf(canvas, 0.82), width: canvas.width, height: canvas.height, paper });
    }
    canvas.width = 0;
    made = Feuille.pdf(done);
    const size = (made.size / 1e6).toLocaleString(LANG, { maximumFractionDigits: 1, minimumFractionDigits: 1 });
    say(done.length > 1 ? fill(T.pretes, done.length, size) : fill(T.prete, size), 'suivi');
    $('creer').hidden = true;
    $('pret').hidden = false;
    $(Feuille.canSend ? 'envoyer' : 'pdf').focus();
  });

  function file() {
    const name = $('nom').value.trim().replace(/\.pdf$/i, '').replace(/[\\/:*?"<>|]+/g, '-') || T.fichier;
    return new File([made], `${name}.pdf`, { type: 'application/pdf' });
  }
  const save = () => {
    Feuille.save(file());
    say(T.enregistre, 'suivi');
  };
  $('creer').addEventListener('click', create);
  $('pdf').addEventListener('click', save);
  $('envoyer').hidden = !Feuille.canSend;
  $('envoyer').addEventListener('click', async () => { if (!(await Feuille.send(file()))) save(); });

  /* ---------- Choisir les photos ---------- */
  function choose(files) {
    if (!files.length) return;
    own = true;
    add(files);
  }
  const input = $('photos');
  $('choisir').addEventListener('click', () => {
    input.multiple = true;
    input.removeAttribute('capture');
    input.click();
  });
  $('photographier').addEventListener('click', () => {
    input.multiple = false;
    input.setAttribute('capture', 'environment'); // Ouvre l'appareil photo au lieu de la galerie.
    input.click();
  });
  input.addEventListener('change', () => {
    const files = [...input.files];
    input.value = ''; // Pour pouvoir choisir encore la même.
    choose(files);
  });
  tool.addEventListener('dragover', (event) => event.preventDefault());
  tool.addEventListener('drop', (event) => {
    event.preventDefault();
    choose([...event.dataTransfer.files].filter(({ type }) => type.startsWith('image/')));
  });
  $('exemple').addEventListener('click', async () => {
    const answers = await Promise.all([1, 2].map((n) => fetch(`/assets/outils/scan/devoir-${n}.jpg`)));
    add(await Promise.all(answers.map((answer) => answer.blob())));
  });

  /* ---------- Réglages ---------- */
  $('papier').value = Feuille.usual;
  $('nom').value = `${T.fichier}-${new Date().toLocaleDateString('sv')}`; // 2026-12-28
  for (const name of ['papier', 'rendu']) {
    $(name).addEventListener('input', () => {
      changed();
      pages.forEach(preview);
    });
  }
  // Fermer l'onglet par erreur ferait perdre les pages.
  addEventListener('beforeunload', (event) => { if (own && pages.length && !made) event.preventDefault(); });
})();
