/* Photos en double, en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Le navigateur lit et compare les photos lui-même : rien n'est envoyé. Les textes viennent du bloc
   JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const LANG = document.documentElement.lang;

  const SIDE = 128; // Les photos sont comparées en gris, réduites à 128 × 128 points.
  const SQUARE = 8; // Les détails se comparent carré par carré : deux pages de texte ne diffèrent que par là.
  const SAME = 0.88; // Ressemblance, de −1 à 1, à partir de laquelle un carré montre la même chose.
  const PLAIN = 6; // Un carré plus uni que cela ne dit rien (le contraste de la photo entière vaut 32).
  const SOFT = 16; // En 16 × 16, deux photos prises d'affilée se ressemblent encore, même si l'appareil a bougé.
  const ALIKE = 0.85;
  const BURST = 10 * 60 * 1000;
  const CELLS = 8;
  const CLOSE = 24; // Bits différents entre deux empreintes, sur 112 : au-delà, inutile de regarder de plus près.
  const TINT = 12; // Écart moyen de couleur, de 0 à 255 : une version en noir et blanc n'est pas une copie.
  const READERS = Math.min(3, navigator.hardwareConcurrency || 1); // Une grande photo ouverte pèse lourd en mémoire.
  const onComputer = matchMedia('(pointer: fine)').matches;

  /** Photos lues : { file, path, root, folder, points, soft, print, tint, group, choice, copy }. */
  let photos = [];
  const known = new Set(); // Le même dossier choisi deux fois ne donne pas de fausses copies.
  const paper = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  paper.canvas.width = paper.canvas.height = SIDE;

  /* ---------- Comparer ---------- */
  /** Tout ce qui sert à comparer une photo : ses points gris, les mêmes en plus flou, son empreinte et ses couleurs. */
  async function measure(file) {
    const picture = await createImageBitmap(file, { resizeWidth: 2 * SIDE, resizeHeight: 2 * SIDE, resizeQuality: 'medium' });
    paper.drawImage(picture, 0, 0, SIDE, SIDE);
    picture.close();
    const { data } = paper.getImageData(0, 0, SIDE, SIDE);
    const each = (value) => Float32Array.from({ length: SIDE * SIDE }, (_, i) => value(data[4 * i], data[4 * i + 1], data[4 * i + 2]));
    const points = evenOut(each((red, green, blue) => 0.3 * red + 0.59 * green + 0.11 * blue));
    const tint = [each((red, green) => red - green), each((_, green, blue) => blue - green)].map((colors) => blur(colors, CELLS));
    return { points, soft: blur(points, SOFT), print: printOf(blur(points, CELLS)), tint };
  }

  /** Ramène les gris à la même clarté et au même contraste : une copie plus claire donne les mêmes points. */
  function evenOut(gray) {
    const mean = gray.reduce((sum, x) => sum + x) / gray.length;
    const contrast = Math.sqrt(gray.reduce((sum, x) => sum + (x - mean) ** 2, 0) / gray.length);
    // Une photo toute noire ne ressemble à rien : ses points restent à zéro.
    return Int8Array.from(gray, (x) => (contrast < 2 ? 0 : Math.max(-127, Math.min(127, (32 * (x - mean)) / contrast))));
  }

  /** Les mêmes points en plus flou : la moyenne de chaque carré. */
  function blur(points, side) {
    const cells = new Float32Array(side * side);
    const step = SIDE / side;
    points.forEach((x, i) => {
      cells[Math.floor(i / SIDE / step) * side + Math.floor((i % SIDE) / step)] += x / step ** 2;
    });
    return cells;
  }

  /** L'empreinte : un bit par paire de cases voisines, 1 si la seconde est plus claire. */
  function printOf(cells) {
    const print = new Uint32Array(4);
    let bit = 0;
    const compare = (a, b) => {
      if (cells[a] < cells[b]) print[bit >> 5] |= 1 << (bit & 31);
      bit++;
    };
    for (let y = 0; y < CELLS; y++) {
      for (let x = 0; x < CELLS; x++) {
        const here = y * CELLS + x;
        if (x + 1 < CELLS) compare(here, here + 1);
        if (y + 1 < CELLS) compare(here, here + CELLS);
      }
    }
    return print;
  }

  function ones(n) {
    n -= (n >>> 1) & 0x55555555;
    n = (n & 0x33333333) + ((n >>> 2) & 0x33333333);
    return Math.imul((n + (n >>> 4)) & 0x0f0f0f0f, 0x01010101) >>> 24;
  }

  const distance = (a, b) => ones(a[0] ^ b[0]) + ones(a[1] ^ b[1]) + ones(a[2] ^ b[2]) + ones(a[3] ^ b[3]);

  /** Ressemblance d'un carré des deux photos, de −1 à 1 ; rien s'il est uni dans les deux. */
  function likeness(a, b, side, start, width) {
    let sumA = 0;
    let sumB = 0;
    let ab = 0;
    let aa = 0;
    let bb = 0;
    for (let row = start; row < start + width * side; row += side) {
      for (let i = row; i < row + width; i++) {
        sumA += a[i];
        sumB += b[i];
        ab += a[i] * b[i];
        aa += a[i] * a[i];
        bb += b[i] * b[i];
      }
    }
    const n = width * width;
    aa -= (sumA * sumA) / n;
    bb -= (sumB * sumB) / n;
    if (Math.max(aa, bb) < n * PLAIN * PLAIN) return undefined;
    return (ab - (sumA * sumB) / n) / Math.sqrt(aa * bb) || 0;
  }

  /** Part des carrés qui montrent la même chose. À 1, c'est la même photo, réduite ou compressée. */
  function sameness(a, b) {
    let same = 0;
    let seen = 0;
    for (let y = 0; y < SIDE; y += SQUARE) {
      for (let x = 0; x < SIDE; x += SQUARE) {
        const square = likeness(a.points, b.points, SIDE, y * SIDE + x, SQUARE);
        if (square === undefined) continue;
        seen++;
        if (square >= SAME) same++;
      }
    }
    return seen > 2 ? same / seen : 0; // Deux murs blancs ne sont pas la même photo.
  }

  /** Écart de couleur entre deux photos, en moyenne. */
  function tintGap(a, b) {
    let gap = 0;
    a.tint.forEach((cells, i) => cells.forEach((x, j) => { gap += Math.abs(x - b.tint[i][j]); }));
    return gap / (2 * CELLS * CELLS);
  }

  const alike = (a, b) => distance(a.print, b.print) <= CLOSE
    && likeness(a.soft, b.soft, SOFT, 0, SOFT) >= ALIKE
    && ((Math.abs(a.file.lastModified - b.file.lastModified) < BURST && tintGap(a, b) < TINT) || sameness(a, b) > 0.8);

  /** Range la photo avec celles qui lui ressemblent, et réunit leurs groupes. */
  function place(photo) {
    photo.group = [photo];
    for (const other of photos) {
      if (other.group === photo.group || !alike(photo, other)) continue;
      photo.group.push(...other.group);
      for (const member of other.group) member.group = photo.group;
    }
    photos.push(photo);
  }

  /* ---------- Lire les photos ---------- */
  async function read(source) {
    place({ ...source, ...await measure(source.file) });
  }

  /** Toutes les photos d'un dossier et de ses sous-dossiers. */
  async function* walk(folder, root = folder, path = folder.name) {
    for await (const entry of folder.values()) {
      if (entry.kind === 'file') {
        yield { file: await entry.getFile(), root, folder, path: `${path}/${entry.name}` };
      } else if (entry.name !== T.a_part) {
        yield* walk(entry, root, `${path}/${entry.name}`);
      }
    }
  }

  async function look(sources) {
    $('choix').inert = true;
    $('resultat').hidden = true;
    $('avance').hidden = false;
    $('avance').removeAttribute('value');
    $('etat').textContent = T.cherche;

    const queue = [];
    for await (const source of sources) {
      const { name, size, type, lastModified } = source.file;
      const key = [source.path, size, lastModified].join('|');
      if (known.has(key) || !(/^image\/(?!svg)/.test(type) || /\.hei[cf]$/i.test(name))) continue;
      known.add(key);
      queue.push(source);
    }

    let done = 0;
    let unread = 0;
    const next = queue.values(); // Les lecteurs se partagent la même file.
    await Promise.all(Array.from({ length: READERS }, async () => {
      for (const source of next) {
        await read(source).catch(() => unread++);
        $('avance').value = ++done / queue.length;
        $('etat').textContent = T.lit.replace('{n}', number(done)).replace('{total}', number(queue.length));
      }
    }));
    $('avance').hidden = true;
    $('choix').inert = false;
    show();
    $('etat').textContent = `${photos.length ? count(T.lues, photos.length) : T.rien} ${unread ? count(T.illisibles, unread) : ''}`;
  }

  /* ---------- Montrer ---------- */
  const number = (n) => n.toLocaleString(LANG);
  const count = (texts, n) => texts[n === 1 ? 0 : 1].replace('{n}', number(n));
  const weight = (bytes) => (bytes < 1e6
    ? Math.ceil(bytes / 1000).toLocaleString(LANG, { style: 'unit', unit: 'kilobyte' })
    : (bytes / 1e6).toLocaleString(LANG, { style: 'unit', unit: 'megabyte', maximumFractionDigits: bytes < 1e7 ? 1 : 0 }));
  const isExtra = (photo) => photo.choice ?? photo.copy;
  const extras = () => photos.filter((photo) => photo.group.length > 1 && isExtra(photo));

  /** Une vignette se dessine seulement quand elle arrive à l'écran. */
  const painter = new IntersectionObserver((entries) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      painter.unobserve(target);
      createImageBitmap(target.file, { resizeWidth: 320, resizeQuality: 'medium' }).then((picture) => {
        target.width = picture.width;
        target.height = picture.height;
        target.getContext('2d').drawImage(picture, 0, 0);
        picture.close();
      }, () => {});
    }
  }, { rootMargin: '400px' });

  function element(name, text, ...children) {
    const made = document.createElement(name);
    if (text) made.textContent = text;
    made.append(...children);
    return made;
  }

  function tile(photo) {
    const image = element('canvas');
    const mark = element('strong');
    const name = photo.path.split('/').slice(-2).join('/'); // Avec son dossier : les copies portent souvent le même nom.
    const button = element('button', '', image, mark, element('small', `${name} · ${weight(photo.file.size)}`));
    const update = () => {
      button.setAttribute('aria-pressed', isExtra(photo));
      mark.textContent = isExtra(photo) ? T.en_trop : T.a_garder;
      total();
    };
    button.type = 'button';
    button.title = photo.path;
    button.addEventListener('click', () => {
      photo.choice = !isExtra(photo);
      update();
    });
    image.file = photo.file;
    painter.observe(image);
    update();
    return button;
  }

  function total() {
    const list = extras();
    const size = list.reduce((sum, photo) => sum + photo.file.size, 0);
    $('bilan').textContent = list.length ? `${count(T.trouvees, list.length)} · ${weight(size)}` : T.aucune;
    $('copier').hidden = !list.length;
    $('ranger').hidden = !(onComputer && list.some((photo) => photo.root));
  }

  function show() {
    const groups = [...new Set(photos.map((photo) => photo.group))].filter((group) => group.length > 1);
    for (const group of groups) {
      // Le plus gros fichier est presque toujours l'original, et « photo.jpg » passe avant « photo (1).jpg ».
      group.sort((a, b) => b.file.size - a.file.size || a.path.length - b.path.length);
      const kept = [];
      for (const photo of group) {
        photo.copy = kept.some((bigger) => sameness(photo, bigger) === 1 && tintGap(photo, bigger) < TINT);
        if (!photo.copy) kept.push(photo);
      }
    }
    const hasCopies = (group) => group.some((photo) => photo.copy);
    const label = (group) => {
      if (!hasCopies(group)) return T.proches;
      return group.filter((photo) => !photo.copy).length > 1 ? T.melange : T.copies;
    };
    groups.sort((a, b) => hasCopies(b) - hasCopies(a) || b[0].file.size - a[0].file.size);

    painter.disconnect();
    $('groupes').replaceChildren(...groups.map((group) => element('li', '',
      element('p', label(group)),
      element('div', '', ...group.map(tile)))));
    $('resultat').hidden = !photos.length;
    total();
  }

  /* ---------- Mettre à part, sur un ordinateur ---------- */
  const digest = async (file) => new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer())).join();

  /** Copie la photo dans le dossier à part, relit la copie, et n'enlève l'original qu'ensuite. */
  async function setAside({ file, folder }, aside) {
    const [, stem, end] = file.name.match(/^(.*?)(\.[^.]*)?$/s);
    let name = file.name;
    for (let i = 2; aside.names.has(name.toLowerCase()); i++) name = `${stem} (${i})${end ?? ''}`;
    aside.names.add(name.toLowerCase());
    const copy = await aside.folder.getFileHandle(name, { create: true });
    const stream = await copy.createWritable();
    await stream.write(file);
    await stream.close();
    if (await digest(await copy.getFile()) !== await digest(file)) throw new Error('bad copy');
    await folder.removeEntry(file.name);
  }

  async function openAside(root) {
    if (await root.requestPermission({ mode: 'readwrite' }) !== 'granted') throw new Error('not allowed');
    const aside = { folder: await root.getDirectoryHandle(T.a_part, { create: true }), names: new Set() };
    for await (const name of aside.folder.keys()) aside.names.add(name.toLowerCase());
    return aside;
  }

  $('ranger').addEventListener('click', async () => {
    const list = extras().filter((photo) => photo.root);
    const asides = new Map(); // dossier choisi → son dossier à part
    const moved = new Set();
    $('ranger').disabled = true;
    for (const photo of list) {
      if (!asides.has(photo.root)) asides.set(photo.root, await openAside(photo.root).catch(() => null));
      const aside = asides.get(photo.root);
      // En cas d'échec, l'original est resté à sa place.
      if (aside) await setAside(photo, aside).then(() => moved.add(photo), () => {});
    }
    $('ranger').disabled = false;
    photos = photos.filter((photo) => !moved.has(photo));
    for (const photo of photos) photo.group = photo.group.filter((member) => !moved.has(member));
    show();
    const left = list.length - moved.size;
    $('etat').textContent = `${moved.size ? count(T.rangees, moved.size) : ''} ${left ? count(T.restees, left) : ''}`;
  });

  /* ---------- Boutons ---------- */
  const listed = (files) => Array.from(files, (file) => ({ file, path: file.webkitRelativePath || file.name }));

  async function* dropped(handles) {
    for (const handle of await Promise.all(handles)) {
      if (handle.kind === 'directory') yield* walk(handle);
      else yield { file: await handle.getFile(), path: handle.name };
    }
  }

  $('dossier').addEventListener('click', async () => {
    if (!window.showDirectoryPicker) return $('dossier-entree').click();
    const folder = await showDirectoryPicker({ id: 'photos', startIn: 'pictures' }).catch(() => null); // Fenêtre refermée.
    if (folder) look(walk(folder));
  });
  $('fichiers').addEventListener('click', () => $('fichiers-entree').click());
  for (const input of [$('dossier-entree'), $('fichiers-entree')]) {
    input.addEventListener('change', () => {
      const chosen = listed(input.files);
      input.value = ''; // Pour pouvoir choisir encore les mêmes.
      look(chosen);
    });
  }
  const box = document.querySelector('.photos');
  box.addEventListener('dragover', (event) => event.preventDefault());
  box.addEventListener('drop', (event) => {
    event.preventDefault();
    const { items, files } = event.dataTransfer;
    const handles = [...items].filter((item) => item.kind === 'file' && item.getAsFileSystemHandle).map((item) => item.getAsFileSystemHandle());
    if (!$('choix').inert) look(handles.length ? dropped(handles) : listed(files));
  });
  $('copier').addEventListener('click', async () => {
    await navigator.clipboard.writeText(extras().map((photo) => photo.path).join('\n'));
    $('etat').textContent = T.copie;
  });
})();
