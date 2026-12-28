/* Trouver et redresser un papier photographié, puis en faire un PDF : ce que partagent copie.js et scan.js. Sans
   dépendance ni suivi, tout se passe dans le navigateur.
   Une feuille : { photo, corners, turn }. Ses quatre coins se suivent dans le sens des aiguilles d'une montre et se
   mesurent en points de la photo ; « turn » compte les quarts de tour. */
const Feuille = (() => {
  'use strict';
  const LENS = 0.75; // Un téléphone sans zoom voit à peu près sous cet angle : distance focale sur grand côté de la photo.
  const LETTER = ['BZ', 'CA', 'CL', 'CO', 'CR', 'GT', 'MX', 'NI', 'PA', 'PH', 'PR', 'SV', 'US', 'VE']; // Liste d'Unicode (CLDR).
  const PAPERS = { a4: [210, 297], lettre: [215.9, 279.4] }; // En millimètres.
  const CARDS = [[54, 85.6], [88, 125]]; // Une carte et un passeport.
  /** Le papier du pays de la personne. */
  const usual = LETTER.includes((navigator.language.match(/-([A-Z]{2})$/) ?? [])[1]) ? 'lettre' : 'a4';

  function canvasOf(width, height) {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    return canvas.getContext('2d', { willReadFrequently: true });
  }

  /** La photo d'un fichier, réduite à « longest » points sur son grand côté et tournée de « quarters » quarts de tour, ou
      rien si le navigateur ne sait pas la lire. */
  async function read(file, longest, quarters = 0) {
    const picture = await createImageBitmap(file).catch(() => null);
    if (!picture) return undefined;
    const scale = Math.min(1, longest / Math.max(picture.width, picture.height));
    const [wide, high] = [picture.width, picture.height].map((size) => Math.round(size * scale));
    const ctx = quarters % 2 ? canvasOf(high, wide) : canvasOf(wide, high);
    const { canvas } = ctx;
    const { width, height } = canvas;
    ctx.imageSmoothingQuality = 'high';
    ctx.translate(width / 2, height / 2);
    ctx.rotate((quarters * Math.PI) / 2);
    ctx.drawImage(picture, -wide / 2, -high / 2, wide, high);
    ctx.resetTransform();
    picture.close();
    return { canvas, width, height, pixels: ctx.getImageData(0, 0, width, height) };
  }

  /** Les quatre coins de la photo elle-même, avec une marge comptée de 0 à 1. */
  const around = ({ width, height }, margin) => [[0, 0], [1, 0], [1, 1], [0, 1]]
    .map(([x, y]) => ({ x: (margin + x * (1 - 2 * margin)) * width, y: (margin + y * (1 - 2 * margin)) * height }));

  /* ---------- Trouver le document sur la photo ---------- */
  const FAINT = 26; // Un contour à peine visible.
  const CLEAR = 130; // Un contour bien net.

  const cross = (a, b, c) => (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
  const distance = (a, b) => Math.hypot(b.x - a.x, b.y - a.y);

  /** Où la couleur change, et dans quel sens (filtre de Sobel), sur la photo réduite. */
  function contours(photo, longest) {
    const scale = longest / Math.max(photo.width, photo.height);
    const width = Math.round(photo.width * scale);
    const height = Math.round(photo.height * scale);
    const small = canvasOf(width, height);
    small.imageSmoothingQuality = 'high';
    small.drawImage(photo.canvas, 0, 0, width, height);
    const { data } = small.getImageData(0, 0, width, height);
    const gx = new Float32Array(width * height);
    const gy = new Float32Array(width * height);
    const force = new Float32Array(width * height);
    const channel = new Uint8Array(width * height); // La couleur, rouge, verte ou bleue, qui change le plus.
    for (let y = 1; y < height - 1; y++) {
      for (let x = 1; x < width - 1; x++) {
        const i = y * width + x;
        for (let c = 0; c < 3; c++) {
          const n = 4 * i + c;
          const up = n - 4 * width;
          const down = n + 4 * width;
          const across = data[up + 4] + 2 * data[n + 4] + data[down + 4] - data[up - 4] - 2 * data[n - 4] - data[down - 4];
          const along = data[down - 4] + 2 * data[down] + data[down + 4] - data[up - 4] - 2 * data[up] - data[up + 4];
          const strength = Math.hypot(across, along);
          if (strength > force[i]) [gx[i], gy[i], force[i], channel[i]] = [across, along, strength, c];
        }
      }
    }
    return { width, height, scale, data, gx, gy, force, channel };
  }

  /** Les droites qui suivent le plus de contours (transformée de Hough) : x cos(angle) + y sin(angle) = far. Un bord est
      partout plus clair, ou partout plus foncé, que la table, dans chacune des trois couleurs : sur un carrelage, les
      votes contraires s'annulent. */
  function straightLines({ width, height, gx, gy, force, channel }, count) {
    const STEP = Math.PI / 180;
    const reach = Math.ceil(Math.hypot(width, height));
    const votes = new Float32Array(3 * 180 * 2 * reach);
    const angles = new Int16Array(force.length).fill(-1); // La direction de chaque contour qui n'a pas encore sa droite.
    /** Un point vote pour les droites qui passent par lui dans sa direction ; « way » : -1 pour reprendre son vote. */
    const vote = (i, way) => {
      const value = way * Math.min(1, force[i] / CLEAR);
      for (let turn = angles[i] - 2; turn <= angles[i] + 2; turn++) {
        const t = turn % 180;
        const far = (i % width) * Math.cos(t * STEP) + Math.floor(i / width) * Math.sin(t * STEP);
        votes[3 * (t * 2 * reach + Math.round(far) + reach) + channel[i]] += turn % 360 < 180 ? value : -value;
      }
    };
    for (let i = 0; i < force.length; i++) {
      if (force[i] < FAINT) continue;
      angles[i] = Math.round(Math.atan2(gy[i], gx[i]) / STEP) + 360;
      vote(i, 1);
    }
    const lines = [];
    while (lines.length < count) {
      let best = 0;
      let most = 0;
      for (let i = 0; i < votes.length; i += 3) {
        const sum = Math.abs(votes[i]) + Math.abs(votes[i + 1]) + Math.abs(votes[i + 2]);
        if (sum > most) [best, most] = [i / 3, sum];
      }
      if (most < 12) break;
      const turn = Math.floor(best / (2 * reach));
      const [angle, far] = [turn * STEP, (best % (2 * reach)) - reach];
      lines.push({ angle, far });
      // Les points de cette droite ont trouvé la leur : une autre toute proche, comme un cadre près du bord, garde les siens.
      const [cos, sin] = [Math.cos(angle), Math.sin(angle)];
      const flat = Math.abs(sin) > Math.abs(cos);
      for (let n = 0; n < (flat ? width : height); n++) {
        const middle = Math.round(flat ? (far - n * cos) / sin : (far - n * sin) / cos);
        for (let m = Math.max(0, middle - 2); m <= Math.min((flat ? height : width) - 1, middle + 2); m++) {
          const i = flat ? m * width + n : n * width + m;
          const away = Math.abs(((angles[i] - turn + 90) % 180) - 90);
          if (angles[i] < 0 || away > 12) continue;
          vote(i, -1);
          angles[i] = -1;
        }
      }
      votes.fill(0, 3 * best, 3 * best + 3);
    }
    return lines;
  }

  function crossing(a, b) {
    const whole = Math.sin(b.angle - a.angle);
    return {
      x: (a.far * Math.sin(b.angle) - b.far * Math.sin(a.angle)) / whole,
      y: (b.far * Math.cos(a.angle) - a.far * Math.cos(b.angle)) / whole,
    };
  }

  /** Les quatre coins du document, ou rien : le grand quadrilatère dont les quatre côtés suivent un contour. « page » : une
      feuille imprimée, où un cadre ou un tableau suit aussi un contour, mais avec le même papier des deux côtés. */
  function find(photo, page = false) {
    const small = contours(photo, page ? 480 : 360); // Assez grand pour séparer le bord d'une feuille du cadre imprimé tout près.
    const { width, height, data, gx, gy, force, channel, scale } = small;
    const lines = straightLines(small, 40);
    const points = lines.map((a) => lines.map((b) => crossing(a, b)));
    const slant = (a, b) => Math.abs(Math.sin(a.angle - b.angle));
    const pairs = lines.flatMap((a, i) => lines.flatMap((b, j) => (j > i && slant(a, b) < 0.55 ? [[i, j]] : [])));
    const seen = new Map();
    /** Quelle part de la droite (a, b) suit un contour, entre deux endroits comptés de 0 (a) à 1 (b). */
    const along = (a, b, from, to) => {
      const long = distance(a, b);
      const nx = (a.y - b.y) / long;
      const ny = (b.x - a.x) / long;
      const count = Math.ceil((to - from) * 32);
      const sums = [0, 0, 0];
      for (let n = 0; n < count; n++) {
        const share = from + ((to - from) * (n + 0.5)) / count;
        let best = 0;
        let place = 0;
        for (let t = -2; t <= 2; t++) {
          const x = Math.round(a.x + share * (b.x - a.x) + t * nx);
          const y = Math.round(a.y + share * (b.y - a.y) + t * ny);
          if (x < 0 || y < 0 || x >= width || y >= height) continue;
          const i = y * width + x;
          const facing = gx[i] * nx + gy[i] * ny;
          const value = Math.min(1, 0.4 + Math.abs(facing) / CLEAR);
          if (Math.abs(facing) > Math.max(FAINT, 0.9 * force[i]) && value > best) [best, place] = [value, i];
        }
        sums[channel[place]] += Math.sign(gx[place] * nx + gy[place] * ny) * best;
      }
      return sums.reduce((sum, value) => sum + Math.abs(value), 0) / count;
    };
    /** De 0,3 (la même couleur des deux côtés) à 1. Entre deux lettres, on garde le point le plus clair. */
    const apart = (a, b) => {
      const long = distance(a, b);
      const nx = (a.y - b.y) / long;
      const ny = (b.x - a.x) / long;
      let sum = 0;
      let count = 0;
      for (let n = 0; n < 24; n++) {
        const share = 0.08 + (0.84 * (n + 0.5)) / 24;
        const [one, two] = [-1, 1].map((way) => [0, 1, 2].map((c) => Math.max(...[3, 4, 5].map((t) => {
          const x = Math.round(a.x + share * (b.x - a.x) + way * t * nx);
          const y = Math.round(a.y + share * (b.y - a.y) + way * t * ny);
          return x < 0 || y < 0 || x >= width || y >= height ? -1 : data[4 * (y * width + x) + c];
        }))));
        if (one[0] < 0 || two[0] < 0) continue; // Au bord de la photo, on ne sait pas.
        sum += Math.max(...one.map((value, c) => Math.abs(value - two[c])));
        count++;
      }
      return count ? Math.min(1, Math.max(0.3, (sum / count - 4) / 16)) : 1;
    };
    /** Un bon côté suit un contour d'un coin à l'autre (sauf aux coins, souvent ronds) et s'arrête là : une planche
        ou un carreau continue plus loin. */
    const follows = (a, b, key) => {
      if (!seen.has(key)) {
        seen.set(key, along(a, b, 0.08, 0.92) * (1 - 0.7 * Math.max(along(a, b, -0.2, -0.05), along(a, b, 1.05, 1.2))) * (page ? apart(a, b) : 1));
      }
      return seen.get(key);
    };

    /** De 1 à 1,15 : entre deux quadrilatères presque aussi bons, on prend celui qui a les proportions d'un vrai document. */
    const likely = (shape) => {
      const ratio = proportions(shape, small);
      const off = (page ? Object.values(PAPERS) : CARDS).map(([short, long]) => Math.abs(Math.log((Math.min(ratio, 1 / ratio) * long) / short)));
      return 1 + 0.15 * Math.max(0, 1 - Math.min(...off) / 0.08);
    };

    let found;
    let best = 0.2;
    const inside = ({ x, y }) => x > -2 && y > -2 && x < width + 2 && y < height + 2;
    for (const [i, k] of pairs) {
      for (const [j, l] of pairs) {
        if (j < i || slant(lines[i], lines[j]) < 0.75) continue; // Chaque quadrilatère, une seule fois.
        const shape = [points[i][j], points[j][k], points[k][l], points[l][i]];
        if (!shape.every(inside)) continue;
        const size = Math.abs(cross(shape[0], shape[1], shape[2])) + Math.abs(cross(shape[0], shape[2], shape[3]));
        const large = Math.sqrt(size / (2 * width * height));
        if (large < 0.25 || 1.15 * large < best) continue;
        const sides = [follows(shape[0], shape[1], `${j}:${i}:${k}`), follows(shape[1], shape[2], `${k}:${j}:${l}`),
          follows(shape[2], shape[3], `${l}:${k}:${i}`), follows(shape[3], shape[0], `${i}:${l}:${j}`)];
        const score = large * (sides[0] * sides[1] * sides[2] * sides[3]) ** 0.25 * Math.min(1, 2 * Math.min(...sides));
        if (1.15 * score > best && score * likely(shape) > best) [best, found] = [score * likely(shape), shape];
      }
    }
    if (!found) return undefined;

    // Dans le sens des aiguilles d'une montre, à partir du coin en haut à gauche.
    if (cross(...found) < 0) found.reverse();
    const first = found.indexOf(found.reduce((a, b) => (b.x + b.y < a.x + a.y ? b : a)));
    let corners = [0, 1, 2, 3].map((i) => ({ x: (found[(first + i) % 4].x + 0.5) / scale, y: (found[(first + i) % 4].y + 0.5) / scale }));
    for (let pass = 0; pass < 2; pass++) {
      const edges = corners.map((a, i) => settle(photo.pixels, a, corners[(i + 1) % 4], page ? 0.007 : 0.018));
      corners = corners.map((p, i) => {
        const exact = meet(edges.at(i - 1), edges[i]);
        return exact && distance(p, exact) < 0.03 * Math.max(photo.width, photo.height) ? exact : p;
      });
    }
    return corners;
  }

  /** Recale un côté sur la photo entière, à 40 endroits. En venant du document, on s'arrête au premier grand changement
      de couleur : le suivant est souvent la fin de son ombre. */
  function settle({ data, width, height }, a, b, share) {
    const long = distance(a, b);
    const ux = (b.x - a.x) / long;
    const uy = (b.y - a.y) / long;
    const reach = Math.round(share * Math.max(width, height));
    const WIDE = 4;
    const points = [];
    for (let n = 0; n < 40; n++) {
      const start = (0.1 + (0.8 * n) / 39) * long;
      const colors = [];
      for (let t = -reach - WIDE; t <= reach + WIDE; t++) {
        const sum = [0, 0, 0];
        for (let along = start - 4; along <= start + 4; along += 2) {
          const x = Math.min(width - 1, Math.max(0, Math.round(a.x + ux * along - uy * t)));
          const y = Math.min(height - 1, Math.max(0, Math.round(a.y + uy * along + ux * t)));
          for (let c = 0; c < 3; c++) sum[c] += data[4 * (y * width + x) + c];
        }
        colors.push(sum);
      }
      const changes = colors.map((_, t) => (t < WIDE || t >= colors.length - WIDE ? 0 : Math.max(...[0, 1, 2].map((c) => {
        let change = 0;
        for (let k = 1; k <= WIDE; k++) change += colors[t + k][c] - colors[t - k][c];
        return Math.abs(change);
      }))));
      const enough = 0.6 * Math.max(...changes);
      let place = changes.length - 1;
      while (changes[place] < enough || changes[place - 1] > changes[place]) place--;
      place -= reach + WIDE;
      points.push({ x: a.x + ux * start - uy * place, y: a.y + uy * start + ux * place });
    }
    // Un reflet ou une lettre toute proche trompe quelques endroits : on garde les deux tiers les mieux alignés.
    let line = straight(points);
    for (let pass = 0; pass < 3; pass++) {
      const off = (p) => Math.abs(cross(line[0], line[1], p));
      line = straight([...points].sort((p, q) => off(p) - off(q)).slice(0, 27));
    }
    return line;
  }

  /** La droite qui passe au mieux entre des points. */
  function straight(points) {
    const x = points.reduce((sum, p) => sum + p.x, 0) / points.length;
    const y = points.reduce((sum, p) => sum + p.y, 0) / points.length;
    let xx = 0;
    let xy = 0;
    let yy = 0;
    for (const p of points) {
      xx += (p.x - x) ** 2;
      xy += (p.x - x) * (p.y - y);
      yy += (p.y - y) ** 2;
    }
    const angle = Math.atan2(2 * xy, xx - yy) / 2;
    return [{ x, y }, { x: x + Math.cos(angle), y: y + Math.sin(angle) }];
  }

  function meet([a, b], [c, d]) {
    const whole = (b.x - a.x) * (d.y - c.y) - (b.y - a.y) * (d.x - c.x);
    if (Math.abs(whole) < 1e-6) return undefined;
    const t = ((c.x - a.x) * (d.y - c.y) - (c.y - a.y) * (d.x - c.x)) / whole;
    return { x: a.x + t * (b.x - a.x), y: a.y + t * (b.y - a.y) };
  }

  /* ---------- Redresser ---------- */
  /** Les coins dans l'ordre de l'image redressée : en haut à gauche, en haut à droite, en bas à droite, en bas à gauche. */
  const ordered = ({ corners, turn }) => corners.map((_, i) => corners[(i + 4 - turn) % 4]);

  /** Largeur sur hauteur du vrai document, sans l'effet de la perspective (Zhang et He, « Whiteboard scanning »). */
  const ratioOf = (sheet) => proportions(ordered(sheet), sheet.photo);

  function proportions([a, b, c, d], { width, height }) {
    const lens = LENS * Math.max(width, height);
    const edge = (p, k) => Math.hypot((k * (p.x - width / 2) - a.x + width / 2) / lens, (k * (p.y - height / 2) - a.y + height / 2) / lens, k - 1);
    return edge(b, cross(a, c, d) / cross(b, c, d)) / edge(d, cross(a, c, b) / cross(d, c, b));
  }

  /** Où la perspective a mis chaque point du papier sur la photo (« there »), et le chemin inverse (« back »). Un point
      de la carte va de 0 à 1, dans les deux sens. */
  function perspective(sheet) {
    const [a, b, c, d] = ordered(sheet);
    const dx1 = b.x - c.x;
    const dx2 = d.x - c.x;
    const dx3 = a.x - b.x + c.x - d.x;
    const dy1 = b.y - c.y;
    const dy2 = d.y - c.y;
    const dy3 = a.y - b.y + c.y - d.y;
    const whole = dx1 * dy2 - dx2 * dy1;
    const g = (dx3 * dy2 - dx2 * dy3) / whole;
    const k = (dx1 * dy3 - dx3 * dy1) / whole;
    const there = [b.x - a.x + g * b.x, d.x - a.x + k * d.x, a.x, b.y - a.y + g * b.y, d.y - a.y + k * d.y, a.y, g, k, 1];
    const [p, q, r, s, t, u] = there;
    const back = [t - u * k, r * k - q, q * u - r * t, u * g - s, p - r * g, r * s - p * u, s * k - t * g, q * g - p * k, p * t - q * s];
    return { there, back };
  }
  const through = (m, x, y) => {
    const far = m[6] * x + m[7] * y + m[8];
    return { x: (m[0] * x + m[1] * y + m[2]) / far, y: (m[3] * x + m[4] * y + m[5]) / far };
  };

  /** Le papier vu de face, sur une toile neuve de « width » sur « height » points. « trim » enlève un peu de chaque bord. */
  function flatten(sheet, width, height, trim = 0) {
    const { there: m } = perspective(sheet);
    const { data, width: W, height: H } = sheet.photo.pixels;
    const ctx = canvasOf(width, height);
    const out = ctx.createImageData(width, height);
    const to = out.data;
    // Un papier plus fin sur la page que sur la photo : on fait la moyenne de plusieurs points, sinon le texte scintille.
    const [a, b] = ordered(sheet);
    const samples = Math.min(4, Math.max(1, Math.round(distance(a, b) / width)));
    const parts = samples * samples;
    for (let y = 0, i = 0; y < height; y++) {
      for (let x = 0; x < width; x++, i += 4) {
        let red = 0;
        let green = 0;
        let blue = 0;
        for (let s = 0; s < parts; s++) {
          const u = trim + ((1 - 2 * trim) * (x + ((s % samples) + 0.5) / samples)) / width;
          const v = trim + ((1 - 2 * trim) * (y + (Math.floor(s / samples) + 0.5) / samples)) / height;
          const far = m[6] * u + m[7] * v + 1;
          const px = Math.min(W - 1.001, Math.max(0, (m[0] * u + m[1] * v + m[2]) / far - 0.5));
          const py = Math.min(H - 1.001, Math.max(0, (m[3] * u + m[4] * v + m[5]) / far - 0.5));
          const left = Math.floor(px);
          const top = Math.floor(py);
          const fx = px - left;
          const fy = py - top;
          const j = 4 * (top * W + left);
          const mix = (n) => (data[j + n] * (1 - fx) + data[j + 4 + n] * fx) * (1 - fy) + (data[j + 4 * W + n] * (1 - fx) + data[j + 4 * W + 4 + n] * fx) * fy;
          red += mix(0);
          green += mix(1);
          blue += mix(2);
        }
        to[i] = red / parts;
        to[i + 1] = green / parts;
        to[i + 2] = blue / parts;
        to[i + 3] = 255;
      }
    }
    return { ctx, out };
  }

  /* ---------- Les coins ---------- */
  /** Montre la photo dans « .vue », et la place des quatre coins par-dessus. */
  function show(root, { photo, corners }, photoChanged) {
    if (photoChanged) {
      const view = root.querySelector('.vue');
      view.width = Math.min(1000, photo.width);
      view.height = Math.round((view.width * photo.height) / photo.width);
      view.getContext('2d').drawImage(photo.canvas, 0, 0, view.width, view.height);
    }
    const percent = corners.map(({ x, y }) => [(100 * x) / photo.width, (100 * y) / photo.height]);
    root.querySelector('path').setAttribute('d', `M0 0H100V100H0Z M${percent.map((p) => p.join(' ')).join('L')}Z`);
    root.querySelectorAll('.coin').forEach((button, i) => {
      [button.style.left, button.style.top] = percent[i].map((n) => `${n}%`);
    });
  }

  /** Le doigt cache le coin : une loupe le montre à côté. */
  function magnify(root, { photo, corners }, i) {
    const lens = root.querySelector('.loupe');
    lens.hidden = i === undefined;
    if (lens.hidden) return;
    const { x, y } = corners[i];
    const reach = photo.width / 14;
    const ctx = lens.getContext('2d');
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, lens.width, lens.height);
    ctx.drawImage(photo.canvas, x - reach, y - reach, 2 * reach, 2 * reach, 0, 0, lens.width, lens.height);
    const middle = lens.width / 2;
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(middle, 0);
    ctx.lineTo(middle, lens.height);
    ctx.moveTo(0, middle);
    ctx.lineTo(lens.width, middle);
    ctx.stroke();
    lens.classList.toggle('a-droite', x < photo.width / 2);
  }

  /** Les quatre ronds se déplacent au doigt, à la souris ou aux flèches. « current » donne la feuille montrée ; « moved »
      est appelé à chaque pas, avec vrai tant que le doigt bouge encore. */
  function handles(root, current, moved) {
    /** Un coin ne passe pas de l'autre côté du papier. */
    const move = (i, x, y, still) => {
      const sheet = current();
      const { width, height } = sheet.photo;
      const next = sheet.corners.map((p, j) => (j === i ? { x: Math.min(width, Math.max(0, x)), y: Math.min(height, Math.max(0, y)) } : p));
      const least = 0.002 * width * height;
      if (next.every((p, j) => cross(p, next[(j + 1) % 4], next[(j + 2) % 4]) > least)) sheet.corners = next;
      moved(still);
    };
    root.querySelectorAll('.coin').forEach((button, i) => {
      let grip; // Où le doigt a pris le rond : le coin ne saute pas dessous.
      const release = () => {
        if (!grip) return;
        grip = undefined;
        magnify(root, current());
        moved(false);
      };
      button.addEventListener('pointerdown', (event) => {
        button.setPointerCapture(event.pointerId);
        const box = button.getBoundingClientRect();
        grip = { x: event.clientX - box.left - box.width / 2, y: event.clientY - box.top - box.height / 2 };
        magnify(root, current(), i);
      });
      button.addEventListener('pointermove', (event) => {
        if (!grip) return;
        const box = root.querySelector('.vue').getBoundingClientRect();
        const { width, height } = current().photo;
        move(i, ((event.clientX - grip.x - box.left) / box.width) * width, ((event.clientY - grip.y - box.top) / box.height) * height, true);
        magnify(root, current(), i);
      });
      button.addEventListener('pointerup', release);
      button.addEventListener('pointercancel', release);
      button.addEventListener('keydown', (event) => {
        const [x, y] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key] ?? [];
        if (x === undefined) return;
        event.preventDefault();
        const { photo, corners } = current();
        const step = (event.shiftKey ? 0.03 : 0.004) * photo.width;
        move(i, corners[i].x + x * step, corners[i].y + y * step, false);
      });
    });
  }

  /* ---------- Le fichier ---------- */
  const jpegOf = (canvas, quality) => new Promise((done) => { canvas.toBlob(done, 'image/jpeg', quality); });

  /** Un PDF où chaque page ne contient qu'une image : { jpeg, width, height, paper }, « paper » en millimètres. */
  function pdf(pages) {
    const objects = [
      ['<< /Type /Catalog /Pages 2 0 R >>'],
      [`<< /Type /Pages /Kids [${pages.map((_, i) => `${3 * i + 3} 0 R`).join(' ')}] /Count ${pages.length} >>`],
    ];
    pages.forEach(({ jpeg, width, height, paper }, i) => {
      const [w, h] = paper.map((size) => ((size * 72) / 25.4).toFixed(2));
      const place = `q ${w} 0 0 ${h} 0 0 cm /P Do Q`;
      objects.push(
        [`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${w} ${h}] /Resources << /XObject << /P ${3 * i + 4} 0 R >> >> /Contents ${3 * i + 5} 0 R >>`],
        [`<< /Type /XObject /Subtype /Image /Width ${width} /Height ${height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.size} >>\nstream\n`, jpeg, '\nendstream'],
        [`<< /Length ${place.length} >>\nstream\n${place}\nendstream`],
      );
    });
    const parts = [];
    const starts = [];
    let length = 0;
    const add = (...pieces) => {
      for (const piece of pieces) {
        parts.push(piece);
        length += piece.size ?? piece.length; // Tout ce qui n'est pas une image s'écrit avec des lettres simples.
      }
    };
    add('%PDF-1.4\n');
    objects.forEach((object, i) => {
      starts.push(length);
      add(`${i + 1} 0 obj\n`, ...object, '\nendobj\n');
    });
    const table = length;
    add(`xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${starts.map((n) => `${String(n).padStart(10, '0')} 00000 n \n`).join('')}`,
      `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${table}\n%%EOF\n`);
    return new Blob(parts, { type: 'application/pdf' });
  }

  function save(file) {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = file.name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  }

  // Sur un téléphone, le fichier part directement vers la messagerie choisie.
  const probe = new File(['%PDF'], 'a.pdf', { type: 'application/pdf' });
  const canSend = matchMedia('(pointer: coarse)').matches && Boolean(navigator.canShare?.({ files: [probe] }));
  /** Vrai si l'envoi s'est ouvert, même si la personne a changé d'avis ensuite. */
  const send = (file) => navigator.share({ files: [file] }).then(() => true, (error) => error.name === 'AbortError');

  return { PAPERS, usual, canvasOf, read, around, find, ratioOf, perspective, through, flatten, show, handles, jpegOf, pdf, save, canSend, send };
})();
