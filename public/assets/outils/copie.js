/* Copie sûre d'une pièce d'identité, en ligne (pages créées par tools/applications/build.py). Sans dépendance ni suivi.
   Le navigateur redresse les photos, cache les données et fait le PDF lui-même : rien n'est envoyé. Les textes viennent
   du bloc JSON #textes de la page. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const LANG = document.documentElement.lang;

  const LONGEST = 2400; // Points gardés sur le grand côté d'une photo : assez pour la page, sans remplir la mémoire.
  const DPI = 250;
  const MARGIN = 12; // En millimètres, comme toutes les mesures de la page.
  const GAP = 14;
  const PAPERS = { a4: [210, 297], lettre: [215.9, 279.4] };
  const LETTER = ['BZ', 'CA', 'CL', 'CO', 'CR', 'GT', 'MX', 'NI', 'PA', 'PH', 'PR', 'SV', 'US', 'VE']; // Liste d'Unicode (CLDR).
  const ROUND = 3.2; // L'arrondi des coins d'une carte.
  const BIGGER = 1.6; // Une carte agrandie se lit mieux, à l'écran comme sur papier.
  const LENS = 0.75; // Un téléphone sans zoom voit à peu près sous cet angle : distance focale sur grand côté de la photo.

  /** Recto et verso : { root, photo, corners, turn, hidden, flat }. Les quatre coins se suivent dans le sens des aiguilles
      d'une montre. Comme eux, ce qui est caché se mesure sur la photo : un coin déplacé ne découvre rien. */
  const sides = [...document.querySelectorAll('.cote')].map((root) => ({ root, corners: [], turn: 0, hidden: [] }));
  const find = (side, name) => side.root.querySelector(name);
  const ready = () => sides.filter((side) => side.photo);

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
    for (let y = 1; y < height - 1; y++) {
      for (let x = 1; x < width - 1; x++) {
        const i = y * width + x;
        for (let n = 4 * i; n < 4 * i + 3; n++) {
          const up = n - 4 * width;
          const down = n + 4 * width;
          const across = data[up + 4] + 2 * data[n + 4] + data[down + 4] - data[up - 4] - 2 * data[n - 4] - data[down - 4];
          const along = data[down - 4] + 2 * data[down] + data[down + 4] - data[up - 4] - 2 * data[up] - data[up + 4];
          const strength = Math.hypot(across, along);
          if (strength > force[i]) [gx[i], gy[i], force[i]] = [across, along, strength];
        }
      }
    }
    return { width, height, scale, gx, gy, force };
  }

  /** Les droites qui suivent le plus de contours (transformée de Hough) : x cos(angle) + y sin(angle) = far. Un bord est
      partout plus clair, ou partout plus foncé, que la table : sur un carrelage, les votes contraires s'annulent. */
  function straightLines({ width, height, gx, gy, force }, count) {
    const STEP = Math.PI / 180;
    const reach = Math.ceil(Math.hypot(width, height));
    const votes = new Float32Array(180 * 2 * reach);
    for (let i = 0; i < force.length; i++) {
      if (force[i] < FAINT) continue;
      const angle = Math.round(Math.atan2(gy[i], gx[i]) / STEP) + 360;
      for (let turn = angle - 2; turn <= angle + 2; turn++) {
        const t = turn % 180;
        const far = (i % width) * Math.cos(t * STEP) + Math.floor(i / width) * Math.sin(t * STEP);
        const vote = Math.min(1, force[i] / CLEAR);
        votes[t * 2 * reach + Math.round(far) + reach] += turn % 360 < 180 ? vote : -vote;
      }
    }
    const lines = [];
    while (lines.length < count) {
      let best = 0;
      for (let i = 1; i < votes.length; i++) if (Math.abs(votes[i]) > Math.abs(votes[best])) best = i;
      if (Math.abs(votes[best]) < 12) break;
      const angle = Math.floor(best / (2 * reach));
      const far = (best % (2 * reach)) - reach;
      lines.push({ angle: angle * STEP, far });
      for (let t = angle - 4; t <= angle + 4; t++) { // Les voisines suivent le même bord.
        const [near, row] = t < 0 || t > 179 ? [-far, (t + 180) % 180] : [far, t];
        votes.fill(0, row * 2 * reach + Math.max(0, near + reach - 5), row * 2 * reach + Math.min(2 * reach, near + reach + 6));
      }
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

  /** Les quatre coins du document, ou rien : le grand quadrilatère dont les quatre côtés suivent un contour. */
  function findCard(photo) {
    const small = contours(photo, 360);
    const { width, height, gx, gy, force, scale } = small;
    const lines = straightLines(small, 40);
    const points = lines.map((a) => lines.map((b) => crossing(a, b)));
    const slant = (a, b) => Math.abs(Math.sin(a.angle - b.angle));
    const pairs = lines.flatMap((a, i) => lines.flatMap((b, j) => (j > i && slant(a, b) < 0.45 ? [[i, j]] : [])));
    const seen = new Map();
    /** Quelle part de la droite (a, b) suit un contour, entre deux endroits comptés de 0 (a) à 1 (b). */
    const along = (a, b, from, to) => {
      const long = distance(a, b);
      const nx = (a.y - b.y) / long;
      const ny = (b.x - a.x) / long;
      const count = Math.ceil((to - from) * 32);
      let sum = 0;
      for (let n = 0; n < count; n++) {
        const share = from + ((to - from) * (n + 0.5)) / count;
        let best = 0;
        let sign = 1;
        for (let t = -2; t <= 2; t++) {
          const x = Math.round(a.x + share * (b.x - a.x) + t * nx);
          const y = Math.round(a.y + share * (b.y - a.y) + t * ny);
          if (x < 0 || y < 0 || x >= width || y >= height) continue;
          const i = y * width + x;
          const facing = gx[i] * nx + gy[i] * ny;
          const value = Math.min(1, 0.4 + Math.abs(facing) / CLEAR);
          if (Math.abs(facing) > Math.max(FAINT, 0.9 * force[i]) && value > best) [best, sign] = [value, Math.sign(facing)];
        }
        sum += sign * best;
      }
      return Math.abs(sum) / count;
    };
    /** Un bon côté suit un contour d'un coin à l'autre (sauf aux coins, souvent ronds) et s'arrête là : une planche
        ou un carreau continue plus loin. */
    const follows = (a, b, key) => {
      if (!seen.has(key)) {
        seen.set(key, along(a, b, 0.08, 0.92) * (1 - 0.7 * Math.max(along(a, b, -0.2, -0.05), along(a, b, 1.05, 1.2))));
      }
      return seen.get(key);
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
        if (large < 0.25 || large < best) continue;
        const sides = [follows(shape[0], shape[1], `${j}:${i}:${k}`), follows(shape[1], shape[2], `${k}:${j}:${l}`),
          follows(shape[2], shape[3], `${l}:${k}:${i}`), follows(shape[3], shape[0], `${i}:${l}:${j}`)];
        const score = large * (sides[0] * sides[1] * sides[2] * sides[3]) ** 0.25 * Math.min(1, 2 * Math.min(...sides));
        if (score > best) [best, found] = [score, shape];
      }
    }
    if (!found) return undefined;

    // Dans le sens des aiguilles d'une montre, à partir du coin en haut à gauche.
    if (cross(...found) < 0) found.reverse();
    const first = found.indexOf(found.reduce((a, b) => (b.x + b.y < a.x + a.y ? b : a)));
    let corners = [0, 1, 2, 3].map((i) => ({ x: (found[(first + i) % 4].x + 0.5) / scale, y: (found[(first + i) % 4].y + 0.5) / scale }));
    for (let pass = 0; pass < 2; pass++) {
      const edges = corners.map((a, i) => settle(photo.pixels, a, corners[(i + 1) % 4]));
      corners = corners.map((p, i) => {
        const exact = meet(edges.at(i - 1), edges[i]);
        return exact && distance(p, exact) < 0.03 * Math.max(photo.width, photo.height) ? exact : p;
      });
    }
    return corners;
  }

  /** Recale un côté sur la photo entière, à 40 endroits. En venant du document, on s'arrête au premier grand changement
      de couleur : le suivant est souvent la fin de son ombre. */
  function settle({ data, width, height }, a, b) {
    const long = distance(a, b);
    const ux = (b.x - a.x) / long;
    const uy = (b.y - a.y) / long;
    const reach = Math.round(0.018 * Math.max(width, height));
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
  function canvasOf(width, height) {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    return canvas.getContext('2d', { willReadFrequently: true });
  }

  /** Les coins dans l'ordre de la carte redressée : en haut à gauche, en haut à droite, en bas à droite, en bas à gauche. */
  const ordered = ({ corners, turn }) => corners.map((_, i) => corners[(i + 4 - turn) % 4]);

  /** Largeur sur hauteur du vrai document, sans l'effet de la perspective (Zhang et He, « Whiteboard scanning »). */
  function ratioOf(side) {
    const [a, b, c, d] = ordered(side);
    const { width, height } = side.photo;
    const lens = LENS * Math.max(width, height);
    const edge = (p, k) => Math.hypot((k * (p.x - width / 2) - a.x + width / 2) / lens, (k * (p.y - height / 2) - a.y + height / 2) / lens, k - 1);
    return edge(b, cross(a, c, d) / cross(b, c, d)) / edge(d, cross(a, c, b) / cross(d, c, b));
  }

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

  /** Où la perspective a mis chaque point de la carte sur la photo (« there »), et le chemin inverse (« back »). Un point
      de la carte va de 0 à 1, dans les deux sens. */
  function perspective(side) {
    const [a, b, c, d] = ordered(side);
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

  /** La carte vue de face. */
  function flatten(side, width) {
    const { there: m, back } = perspective(side);
    const [w, h] = sizeOf(side);
    const height = Math.round((width * h) / w);
    const { data, width: W, height: H } = side.photo.pixels;
    const paper = canvasOf(width, height);
    const out = paper.createImageData(width, height);
    const to = out.data;
    // Une carte plus fine sur la photo que sur la page : on fait la moyenne de plusieurs points, sinon le texte scintille.
    const [a, b] = ordered(side);
    const samples = Math.min(4, Math.max(1, Math.round(distance(a, b) / width)));
    const parts = samples * samples;
    for (let y = 0, i = 0; y < height; y++) {
      for (let x = 0; x < width; x++, i += 4) {
        let red = 0;
        let green = 0;
        let blue = 0;
        for (let s = 0; s < parts; s++) {
          const u = (x + ((s % samples) + 0.5) / samples) / width;
          const v = (y + (Math.floor(s / samples) + 0.5) / samples) / height;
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
    brighten(to);
    paper.putImageData(out, 0, 0);
    // Les données cachées sont recouvertes dans l'image elle-même : il n'y a plus rien à retrouver dessous.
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

  /** Un PDF d'une seule page, qui ne contient que l'image. */
  function pdfOf(jpeg, width, height) {
    const [w, h] = PAPERS[$('papier').value].map((size) => ((size * 72) / 25.4).toFixed(2));
    const place = `q ${w} 0 0 ${h} 0 0 cm /P Do Q`;
    const objects = [
      ['<< /Type /Catalog /Pages 2 0 R >>'],
      ['<< /Type /Pages /Kids [3 0 R] /Count 1 >>'],
      [`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${w} ${h}] /Resources << /XObject << /P 4 0 R >> >> /Contents 5 0 R >>`],
      [`<< /Type /XObject /Subtype /Image /Width ${width} /Height ${height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.size} >>\nstream\n`, jpeg, '\nendstream'],
      [`<< /Length ${place.length} >>\nstream\n${place}\nendstream`],
    ];
    const parts = ['%PDF-1.4\n'];
    const starts = [];
    const length = () => new Blob(parts).size;
    objects.forEach((object, i) => {
      starts.push(length());
      parts.push(`${i + 1} 0 obj\n`, ...object, '\nendobj\n');
    });
    const table = length();
    parts.push(`xref\n0 ${objects.length + 1}\n0000000000 65535 f \n${starts.map((n) => `${String(n).padStart(10, '0')} 00000 n \n`).join('')}`,
      `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${table}\n%%EOF\n`);
    return new Blob(parts, { type: 'application/pdf' });
  }

  async function finish(type) {
    const canvas = document.createElement('canvas');
    drawPage(canvas, DPI, true);
    const jpeg = await new Promise((done) => { canvas.toBlob(done, 'image/jpeg', 0.9); });
    const blob = type === 'pdf' ? pdfOf(jpeg, canvas.width, canvas.height) : jpeg;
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
    const { photo, corners } = side;
    const percent = corners.map(({ x, y }) => [(100 * x) / photo.width, (100 * y) / photo.height]);
    find(side, 'path').setAttribute('d', `M0 0H100V100H0Z M${percent.map((p) => p.join(' ')).join('L')}Z`);
    side.root.querySelectorAll('.coin').forEach((button, i) => {
      [button.style.left, button.style.top] = percent[i].map((n) => `${n}%`);
    });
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
    const picture = await createImageBitmap(file).catch(() => null);
    say(picture ? '' : T.illisible, find(side, '.reglages'));
    if (!picture) return;
    const scale = Math.min(1, LONGEST / Math.max(picture.width, picture.height));
    const ctx = canvasOf(Math.round(picture.width * scale), Math.round(picture.height * scale));
    const { canvas } = ctx;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(picture, 0, 0, canvas.width, canvas.height);
    picture.close();
    side.photo = { canvas, width: canvas.width, height: canvas.height, pixels: ctx.getImageData(0, 0, canvas.width, canvas.height) };
    side.turn = 0;
    side.hidden = [];
    const found = findCard(side.photo);
    side.corners = found ?? [[0.1, 0.1], [0.9, 0.1], [0.9, 0.9], [0.1, 0.9]].map(([x, y]) => ({ x: x * canvas.width, y: y * canvas.height }));

    const view = find(side, '.vue');
    view.width = Math.min(1000, canvas.width);
    view.height = Math.round((view.width * canvas.height) / canvas.width);
    view.getContext('2d').drawImage(canvas, 0, 0, view.width, view.height);
    find(side, '.atelier').hidden = false;
    side.root.querySelectorAll('.premier').forEach((button) => button.classList.remove('premier'));
    $('exemple').hidden = true;
    $('reste').hidden = false;
    guessKind();
    refresh(side);
  }

  /* ---------- Les coins ---------- */
  /** Un coin ne passe pas de l'autre côté de la carte. */
  function moveCorner(side, i, x, y) {
    const next = side.corners.map((p, j) => (j === i ? {
      x: Math.min(side.photo.width, Math.max(0, x)),
      y: Math.min(side.photo.height, Math.max(0, y)),
    } : p));
    const least = 0.002 * side.photo.width * side.photo.height;
    if (next.every((p, j) => cross(p, next[(j + 1) % 4], next[(j + 2) % 4]) > least)) side.corners = next;
    refresh(side);
  }

  /** Le doigt cache le coin : une loupe le montre à côté. */
  function magnify(side, i) {
    const lens = find(side, '.loupe');
    lens.hidden = i === undefined;
    if (lens.hidden) return;
    const { x, y } = side.corners[i];
    const reach = side.photo.width / 14;
    const ctx = lens.getContext('2d');
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, lens.width, lens.height);
    ctx.drawImage(side.photo.canvas, x - reach, y - reach, 2 * reach, 2 * reach, 0, 0, lens.width, lens.height);
    const middle = lens.width / 2;
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(middle, 0);
    ctx.lineTo(middle, lens.height);
    ctx.moveTo(0, middle);
    ctx.lineTo(lens.width, middle);
    ctx.stroke();
    lens.classList.toggle('a-droite', x < side.photo.width / 2);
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

    side.root.querySelectorAll('.coin').forEach((button, i) => {
      let grip; // Où le doigt a pris le rond : le coin ne saute pas dessous.
      const follow = (event) => {
        const box = find(side, '.vue').getBoundingClientRect();
        moveCorner(side, i, ((event.clientX - grip.x - box.left) / box.width) * side.photo.width,
          ((event.clientY - grip.y - box.top) / box.height) * side.photo.height);
        magnify(side, i);
      };
      const release = () => {
        side.moving = false;
        magnify(side);
        guessKind();
        refresh(side);
      };
      button.addEventListener('pointerdown', (event) => {
        button.setPointerCapture(event.pointerId);
        const box = button.getBoundingClientRect();
        grip = { x: event.clientX - box.left - box.width / 2, y: event.clientY - box.top - box.height / 2 };
        side.moving = true;
        magnify(side, i);
      });
      button.addEventListener('pointermove', (event) => { if (side.moving) follow(event); });
      button.addEventListener('pointerup', release);
      button.addEventListener('pointercancel', release);
      button.addEventListener('keydown', (event) => {
        const [x, y] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key] ?? [];
        if (x === undefined) return;
        event.preventDefault();
        const step = (event.shiftKey ? 0.03 : 0.004) * side.photo.width;
        moveCorner(side, i, side.corners[i].x + x * step, side.corners[i].y + y * step);
      });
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
  $('papier').value = LETTER.includes((navigator.language.match(/-([A-Z]{2})$/) ?? [])[1]) ? 'lettre' : 'a4';
  $('genre').addEventListener('input', () => {
    chosen = true;
    refresh(...ready());
  });
  for (const name of ['taille', 'papier', 'filigrane']) $(name).addEventListener('input', () => refresh());
  $('gris').addEventListener('change', () => refresh(...ready()));
  addEventListener('resize', () => refresh());

  function save(file) {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = file.name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    say(T.enregistre, $('fin'));
  }
  $('pdf').addEventListener('click', async () => save(await finish('pdf')));
  $('image').addEventListener('click', async () => save(await finish('jpg')));

  // Sur un téléphone, la copie part directement vers la messagerie choisie.
  const probe = new File(['%PDF'], 'a.pdf', { type: 'application/pdf' });
  $('envoyer').hidden = !(matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [probe] }));
  $('envoyer').addEventListener('click', async () => {
    const file = await finish('pdf');
    await navigator.share({ files: [file] }).catch((error) => { if (error.name !== 'AbortError') save(file); });
  });

  $('exemple').addEventListener('click', async () => {
    $('filigrane').value = T.exemple;
    await Promise.all(sides.map(async (side, i) => {
      const answer = await fetch(`/assets/outils/copie/${['recto', 'verso'][i]}.jpg`);
      await open(side, await answer.blob());
    }));
  });
})();
