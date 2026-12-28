/* Sept soirs pour mieux dormir : un conseil et un son par soir, puis la nuit notée au matin. Tout
   reste sur l'appareil. Les textes des soirs viennent de la liste de la page, les sons de sons.js. */
(() => {
  'use strict';

  const { T, JOUR, remplir, reste, heure, duree, lire, ecrire, dates } = Heures;
  const $ = (id) => document.getElementById(id);
  const soirs = [...document.querySelectorAll('.etapes li')];
  const onglets = [...document.querySelectorAll('#semaine button')];
  const tuiles = [...document.querySelectorAll('[data-soir]')];
  const notes = [...document.querySelectorAll('[name="note"]')];
  const CLE = 'sept-soirs';
  const SOIRS = soirs.length;

  /* En navigation privée, certains navigateurs refusent le stockage : la page marche quand même. */
  let etat = { faits: [], nuits: {} };
  try {
    const garde = JSON.parse(localStorage.getItem(CLE));
    if (Array.isArray(garde?.faits) && garde.nuits) etat = garde;
  } catch { /* Voir plus haut. */ }
  function garder() {
    try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch { /* Voir plus haut. */ }
  }

  let ici = 1;

  /* ---------- Le soir choisi ---------- */
  function montrer(n) {
    ici = n;
    const soir = soirs[n - 1];
    const [numero, titre] = $('titre-soir').children;
    numero.textContent = remplir(T.soir, { n });
    titre.textContent = soir.querySelector('h3').textContent;
    $('texte-soir').textContent = soir.querySelector('p').textContent;
    $('action-soir').textContent = soir.querySelector('.ou').textContent;
    $('compter').hidden = n !== 1;
    $('fait').checked = etat.faits.includes(n);
    $('bonne-nuit').textContent = '';
    $('titre-matin').textContent = remplir(T.matin, { n });

    /* Quatre sons, celui du soir en premier, puis ceux qui jouent. Un son de l'application ne se
       montre que son soir. */
    const sien = tuiles[n - 1];
    const joue = (tuile) => Number(Boolean(tuile.querySelector('[aria-pressed="true"]')));
    const autres = tuiles.filter((tuile) => tuile !== sien && tuile.querySelector('button'))
      .sort((a, b) => joue(b) - joue(a)).slice(0, 3);
    tuiles.forEach((tuile) => {
      tuile.classList.toggle('choisi', tuile === sien);
      tuile.hidden = tuile !== sien && !autres.includes(tuile);
    });
    sien.parentElement.append(sien, ...autres);

    const nuit = etat.nuits[n] ?? etat.nuits[n - 1]; // La nuit d'avant évite de tout remplir.
    if (nuit) {
      ecrire($('coucher'), nuit.coucher);
      ecrire($('lever'), nuit.lever);
      $('endormir').value = nuit.endormir;
      $('eveil').value = etat.nuits[n] ? nuit.eveil : 0;
    }
    notes.forEach((note) => { note.checked = Number(note.value) === etat.nuits[n]?.note; });
    marquer();
  }

  function marquer() {
    onglets.forEach((bouton, i) => {
      if (i + 1 === ici) bouton.setAttribute('aria-current', 'step');
      else bouton.removeAttribute('aria-current');
      bouton.classList.toggle('fait', Boolean(etat.nuits[i + 1]) || etat.faits.includes(i + 1));
    });
  }

  /* ---------- L'agenda ---------- */
  const auLit = (nuit) => reste(nuit.lever - nuit.coucher);
  const dormi = (nuit) => auLit(nuit) - nuit.endormir - nuit.eveil;
  const notees = () => Object.entries(etat.nuits).map(([n, nuit]) => ({ n: Number(n), ...nuit })).sort((a, b) => a.n - b.n);

  /* Les nuits sur une même échelle : les heures partent de midi, pour qu'une nuit ne soit jamais
     coupée en deux, et l'échelle commence et finit à une heure juste. */
  function echelle(nuits) {
    const debuts = nuits.map((x) => reste(x.coucher - JOUR / 2));
    const debut = Math.floor(Math.min(...debuts) / 60) * 60;
    const fin = Math.ceil(Math.max(...nuits.map((x, i) => debuts[i] + auLit(x))) / 60) * 60;
    return { debut, fin, place: (minutes) => (minutes - debut) / (fin - debut) };
  }

  function bilan(nuits) {
    const moyenne = Math.round(nuits.reduce((somme, x) => somme + dormi(x), 0) / nuits.length);
    const levers = nuits.map((x) => reste(x.lever + JOUR / 2)).sort((a, b) => a - b); // Depuis midi, comme plus haut.
    const ecart = levers.at(-1) - levers[0];
    return {
      moyenne: remplir(T.moyenne, { d: duree(moyenne) }),
      regularite: nuits.length < 2 ? '' : remplir(T.regularite, {
        a: heure(levers[0] - JOUR / 2), b: heure(levers.at(-1) - JOUR / 2), m: duree(ecart),
      }),
    };
  }

  function agenda() {
    const nuits = notees();
    $('agenda-vide').hidden = nuits.length > 0;
    $('bilan-nuits').hidden = !nuits.length;
    if (!nuits.length) return;
    const { place } = echelle(nuits);
    const { moyenne, regularite } = bilan(nuits);
    $('moyenne').textContent = moyenne;
    $('regularite').textContent = regularite;
    $('nuits').replaceChildren(...nuits.map((x) => {
      const li = document.createElement('li');
      const b = document.createElement('b');
      b.textContent = remplir(T.nuit, { n: x.n });
      const barre = document.createElement('span');
      barre.className = 'barre';
      const i = document.createElement('i');
      const debut = reste(x.coucher - JOUR / 2);
      i.style.left = `${100 * place(debut)}%`;
      i.style.width = `${100 * (place(debut + auLit(x)) - place(debut))}%`;
      barre.append(i);
      const texte = document.createElement('small');
      texte.textContent = [`${heure(x.coucher)} – ${heure(x.lever)}`, duree(dormi(x)), ...(x.note ? [`${x.note}/5`] : [])].join(' · ');
      li.append(b, barre, texte);
      return li;
    }));
  }

  /* ---------- Gestes ---------- */
  onglets.forEach((bouton, i) => bouton.addEventListener('click', () => { $('notee').textContent = ''; montrer(i + 1); }));

  $('fait').addEventListener('change', (e) => {
    etat.faits = etat.faits.filter((n) => n !== ici);
    if (e.target.checked) etat.faits.push(ici);
    $('bonne-nuit').textContent = e.target.checked ? T.bonne_nuit : '';
    garder();
    marquer();
  });

  $('matin').addEventListener('submit', (e) => {
    e.preventDefault();
    const nuit = {
      coucher: lire($('coucher')), lever: lire($('lever')), endormir: Number($('endormir').value), eveil: Number($('eveil').value),
      note: Number(notes.find((note) => note.checked)?.value ?? 0),
    };
    if (dormi(nuit) <= 0 || auLit(nuit) > 16 * 60) {
      $('notee').textContent = T.impossible;
      return;
    }
    const n = ici;
    etat.nuits[n] = nuit;
    garder();
    agenda();
    montrer(Math.min(n + 1, SOIRS));
    $('notee').textContent = remplir(T.notee, { n, d: duree(dormi(nuit)) });
  });

  $('effacer').addEventListener('click', () => {
    if (!confirm(T.effacer_question)) return;
    etat = { faits: [], nuits: {} };
    garder();
    agenda();
    $('notee').textContent = '';
    montrer(1);
  });

  /* ---------- L'agenda en image, à garder ou à montrer ---------- */
  $('image').addEventListener('click', async () => {
    const nuits = notees();
    const { place, debut, fin } = echelle(nuits);
    const { moyenne, regularite } = bilan(nuits);
    const [L, H] = [1080, 460 + 112 * nuits.length + 150];
    const toile = document.createElement('canvas');
    toile.width = L;
    toile.height = H;
    const c = toile.getContext('2d');
    const police = (taille, gras = 700) => { c.font = `${gras} ${taille}px ${getComputedStyle(document.body).fontFamily}`; };
    /* Un texte plus large que sa place rapetisse. */
    const ecrireLigne = (texte, x, y, taille, couleur, largeur = L - 2 * 64, gras = 700) => {
      police(taille, gras);
      while (c.measureText(texte).width > largeur && taille > 18) police(--taille, gras);
      c.fillStyle = couleur;
      c.fillText(texte, x, y);
    };
    const fond = c.createLinearGradient(0, 0, 0, H);
    fond.addColorStop(0, '#0a0d2a');
    fond.addColorStop(0.8, '#20206a');
    fond.addColorStop(1, '#3b3a94');
    c.fillStyle = fond;
    c.fillRect(0, 0, L, H);
    ecrireLigne(T.image_titre, 64, 130, 76, '#ffffff', L - 128, 800);
    ecrireLigne(moyenne, 64, 206, 42, '#ffe6a3');
    ecrireLigne(regularite, 64, 260, 32, '#cdd3ff', L - 128, 500);

    const [x0, x1, haut] = [64, L - 64, 372];
    c.textAlign = 'center';
    for (let t = debut; t <= fin; t += 60) {
      const x = x0 + (x1 - x0) * place(t);
      const pair = ((t - debut) / 60) % 2 === 0;
      c.fillStyle = pair ? 'rgba(255, 255, 255, 0.28)' : 'rgba(255, 255, 255, 0.12)';
      c.fillRect(x, haut - 18, 2, 112 * nuits.length + 10);
      if (pair && x > x0 + 20 && x < x1 - 20) ecrireLigne(heure(t + JOUR / 2), x, haut - 34, 24, '#cdd3ff', 200, 500);
    }
    c.textAlign = 'left';
    nuits.forEach((x, i) => {
      const y = haut + 112 * i;
      const depart = reste(x.coucher - JOUR / 2);
      const [gauche, droite] = [depart, depart + auLit(x)].map((t) => x0 + (x1 - x0) * place(t));
      c.fillStyle = '#7f8cff';
      c.beginPath();
      if (c.roundRect) c.roundRect(gauche, y, droite - gauche, 76, 22);
      else c.rect(gauche, y, droite - gauche, 76);
      c.fill();
      ecrireLigne(`${x.n}. ${duree(dormi(x))}${x.note ? ` · ${x.note}/5` : ''}`, gauche + 26, y + 51, 36, '#0a0d2a', droite - gauche - 52, 800);
    });

    const icone = new Image();
    icone.src = T.icone;
    const pied = H - 118;
    try {
      await icone.decode();
      c.drawImage(icone, 64, pied, 72, 72);
    } catch { /* Sans l'icône, l'image reste utile. */ }
    ecrireLigne(T.site, 160, pied + 47, 32, '#ffffff', L - 224);

    const lien = document.createElement('a');
    lien.download = `${T.image_titre}.png`;
    lien.href = toile.toDataURL('image/png');
    lien.click();
  });

  /* ---------- Au départ : le premier soir dont la nuit n'est pas notée ---------- */
  $('rappel').href += `&dates=${dates(21 * 60)}`;
  agenda();
  montrer(Array.from({ length: SOIRS }, (_, i) => i + 1).find((n) => !etat.nuits[n]) ?? SOIRS);
})();
