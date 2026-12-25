/* L'affiche pour les invités : un code pour le Wi-Fi, un code pour la télécommande de la télé (Zapio).
   Tout se passe dans la page : le nom du réseau et le mot de passe ne sont ni envoyés ni gardés.
   Les codes viennent de qr.js. */
const Affiche = (() => {
  'use strict';

  const L = 1700; // Une feuille Lettre à 200 points par pouce. Elle tient aussi sur du A4.
  const H = 2200;
  const MARGE = 100;
  const [ENCRE, GRIS, PALE, TRAIT, ROUGE] = ['#14151f', '#4c5266', '#7b8298', '#d5d8e3', '#e8433f'];
  const POLICE = 'system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif';
  const CHASSE = 'ui-monospace, Menlo, Consolas, "Roboto Mono", "DejaVu Sans Mono", monospace'; // l, I, 1, 0 et O se distinguent.
  const DROITE = ['ar', 'he'];

  /* Ce que lit l'appareil photo d'un téléphone : https://github.com/zxing/zxing/wiki/Barcode-Contents */
  const proteger = (s) => s.replace(/[\\;,:"]/g, '\\$&');
  const wifi = (reseau, cle) => `WIFI:T:${cle ? 'WPA' : 'nopass'};S:${proteger(reseau)};${cle ? `P:${proteger(cle)};` : ''};`;

  function code(ctx, texte, x, y, cote) {
    const qr = qrcode(0, 'M');
    qr.addData(texte);
    qr.make();
    const n = qr.getModuleCount();
    const pas = Math.floor(cote / n); // Des carrés entiers : le code reste net une fois imprimé.
    const gauche = Math.round(x + (cote - pas * n) / 2); // Sur des pixels entiers aussi : sans trait clair entre deux lignes.
    const haut = Math.round(y + (cote - pas * n) / 2);
    ctx.fillStyle = ENCRE;
    for (let l = 0; l < n; l++) {
      for (let c = 0; c < n; c++) if (qr.isDark(l, c)) ctx.fillRect(gauche + c * pas, haut + l * pas, pas, pas);
    }
  }

  /* ---------- Les textes ---------- */

  /* Les morceaux entre lesquels on peut aller à la ligne. Le chinois, le japonais et le thaï n'ont pas d'espaces. */
  function morceaux(phrase, langue) {
    if (!/[\u0e00-\u0e7f\u3040-\u30ff\u4e00-\u9fff]/.test(phrase)) return phrase.match(/[^ ]+ */g) ?? [];
    const mots = Intl.Segmenter
      ? [...new Intl.Segmenter(langue, { granularity: 'word' }).segment(phrase)].map((m) => m.segment)
      : Array.from(phrase);
    return mots.reduce((suite, mot) => {
      if (suite.length && /^[\s、。，．：！？）」]/.test(mot)) suite[suite.length - 1] += mot;
      else suite.push(mot);
      return suite;
    }, []);
  }

  function couper(ctx, parts, largeur) {
    const lignes = [''];
    for (const mot of parts) {
      const ligne = lignes[lignes.length - 1];
      if (ligne && ctx.measureText((ligne + mot).trimEnd()).width > largeur) lignes.push(mot);
      else lignes[lignes.length - 1] += mot;
    }
    return lignes;
  }

  /* bloc : phrase, taille, et au besoin graisse, couleur, max (lignes), avant (espace), lettres (couper n'importe où). */
  function mesurer(ctx, bloc, largeur, echelle) {
    const { phrase, langue, graisse = 400, max = 2, police = POLICE, lettres } = bloc;
    const parts = lettres ? Array.from(phrase) : morceaux(phrase, langue);
    if (lettres) {
      /* Un nom ou un mot de passe se recopie mieux d'un seul tenant : un peu plus petit, plutôt que coupé. */
      ctx.font = `${graisse} ${bloc.taille * echelle}px ${police}`;
      const reduit = Math.min(1, largeur / ctx.measureText(phrase).width);
      if (reduit > 0.68) {
        const taille = bloc.taille * echelle * reduit;
        return { lignes: [phrase], taille, font: `${graisse} ${taille}px ${police}`, haut: taille * 1.24 };
      }
    }
    for (let taille = bloc.taille * echelle; ; taille -= 2) {
      ctx.font = `${graisse} ${taille}px ${police}`;
      let lignes = couper(ctx, parts, largeur);
      const tient = lignes.length <= max && lignes.every((x) => ctx.measureText(x.trimEnd()).width <= largeur);
      if (!tient && taille > bloc.taille * echelle * 0.4) continue;
      /* Des lignes de longueurs proches : pas de mot tout seul sur la dernière. */
      for (let l = largeur - 20; !lettres && lignes.length > 1 && l > largeur / 2; l -= 20) {
        const essai = couper(ctx, parts, l);
        if (essai.length > lignes.length || essai.some((x) => ctx.measureText(x.trimEnd()).width > l)) break;
        lignes = essai;
      }
      return { lignes, taille, font: ctx.font, haut: lignes.length * taille * 1.24 };
    }
  }

  /* Écrit les blocs l'un sous l'autre, au milieu de la hauteur, en les réduisant ensemble s'il le faut. */
  function colonne(ctx, blocs, x, y, largeur, hauteur, sens, milieu) {
    let mesures;
    let total;
    let echelle = 1;
    for (; ; echelle -= 0.05) {
      mesures = blocs.map((b) => mesurer(ctx, b, largeur - (b.retrait ?? 0), echelle));
      total = mesures.reduce((somme, m, i) => somme + m.haut + (i ? (blocs[i].avant ?? 0) * echelle : 0), 0);
      if (total <= hauteur || echelle < 0.5) break;
    }
    let bas = y + (hauteur - total) / 2;
    blocs.forEach((bloc, i) => {
      const { lignes, taille, font, haut } = mesures[i];
      if (i) bas += (bloc.avant ?? 0) * echelle;
      const retrait = bloc.retrait ?? 0;
      ctx.font = font;
      ctx.fillStyle = bloc.couleur ?? ENCRE;
      ctx.direction = bloc.lettres ? 'ltr' : sens;
      ctx.textAlign = milieu ? 'center' : sens === 'rtl' ? 'right' : 'left';
      ctx.textBaseline = 'alphabetic';
      const bord = milieu ? x + largeur / 2 : sens === 'rtl' ? x + largeur - retrait : x + retrait;
      lignes.forEach((ligne, n) => ctx.fillText(ligne.trimEnd(), bord, bas + taille * (0.95 + 1.24 * n)));
      bloc.apres?.(sens === 'rtl' ? x + largeur : x, bas + haut / 2);
      bas += haut;
    });
  }

  /* ---------- Les dessins ---------- */

  function cadre(ctx, x, y, l, h, rayon) {
    ctx.beginPath();
    ctx.moveTo(x + rayon, y);
    ctx.arcTo(x + l, y, x + l, y + h, rayon);
    ctx.arcTo(x + l, y + h, x, y + h, rayon);
    ctx.arcTo(x, y + h, x, y, rayon);
    ctx.arcTo(x, y, x + l, y, rayon);
    ctx.closePath();
  }

  function ondes(ctx, x, y, taille, couleur) {
    ctx.strokeStyle = ctx.fillStyle = couleur;
    ctx.lineWidth = taille * 0.11;
    ctx.lineCap = 'round';
    for (const r of [0.34, 0.62, 0.9]) {
      ctx.beginPath();
      ctx.arc(x, y, taille * r, -Math.PI * 0.75, -Math.PI * 0.25);
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.arc(x, y, taille * 0.1, 0, Math.PI * 2);
    ctx.fill();
  }

  function numero(ctx, n, x, y) {
    ctx.fillStyle = ROUGE;
    ctx.beginPath();
    ctx.arc(x, y, 52, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.font = `800 60px ${POLICE}`;
    ctx.direction = 'ltr';
    ctx.textAlign = 'center';
    ctx.fillText(n, x, y + 21);
  }

  /* n : son numéro. Sans numéro, elle est seule sur la feuille : le code en grand, les textes dessous. */
  function carte(ctx, { n, y, h, sens, dessiner, blocs }) {
    const largeur = L - 2 * MARGE;
    const cote = n ? 580 : 780;
    const droite = sens === 'rtl';
    cadre(ctx, MARGE, y, largeur, h, 60);
    ctx.fillStyle = '#fff';
    ctx.fill();
    ctx.strokeStyle = TRAIT;
    ctx.lineWidth = 5;
    ctx.stroke();
    if (!n) {
      dessiner((L - cote) / 2, y + 90, cote);
      colonne(ctx, blocs, MARGE + 90, y + cote + 120, largeur - 180, h - cote - 170, sens, true);
      return;
    }
    dessiner(droite ? L - MARGE - 90 - cote : MARGE + 90, y + (h - cote) / 2, cote);
    colonne(ctx, blocs, droite ? MARGE + 70 : MARGE + 90 + cote + 80, y + 50, largeur - cote - 240, h - 100, sens);
    numero(ctx, n, droite ? L - MARGE - 70 : MARGE + 70, y);
  }

  /* choix : langue, seconde (ou rien), reseau, cle, montrer, tele, exemple (rien n'est encore écrit).
     T : langues (les phrases), adresses (la page de chaque code), icone (celle de Zapio, déjà chargée). */
  function dessiner(toile, choix, T) {
    toile.width = L;
    toile.height = H;
    const ctx = toile.getContext('2d');
    const [t, s] = [T.langues[choix.langue], T.langues[choix.seconde]];
    const sens = DROITE.includes(choix.langue) ? 'rtl' : 'ltr';
    const [langue, autre] = [choix.langue, choix.seconde];
    const deux = (cle, premier, second) => [
      { phrase: t[cle], langue, ...premier },
      ...(s ? [{ phrase: s[cle], langue: autre, max: premier.max ?? 2, ...second }] : []),
    ];
    const etiquette = (cle, avant) => ({ phrase: s && s[cle] !== t[cle] ? `${t[cle]} · ${s[cle]}` : t[cle], langue, taille: 36, couleur: PALE, max: 1, avant });

    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, L, H);

    /* Le titre, au milieu. */
    const haut = s ? 330 : 310;
    ondes(ctx, L / 2, 166, 62, ROUGE);
    ctx.textAlign = 'center';
    ctx.direction = sens;
    const titre = mesurer(ctx, { phrase: t.bienvenue, langue, taille: 150, graisse: 800, max: 1 }, L - 2 * MARGE, 1);
    ctx.font = titre.font;
    ctx.fillStyle = ENCRE;
    ctx.fillText(t.bienvenue, L / 2, haut + 20);
    if (s) {
      ctx.direction = DROITE.includes(autre) ? 'rtl' : 'ltr';
      ctx.font = `500 62px ${POLICE}`;
      ctx.fillStyle = PALE;
      ctx.fillText(s.bienvenue, L / 2, haut + 112);
    }

    const debut = haut + (s ? 220 : 150);
    const h = choix.tele ? (H - debut - 80 - 180) / 2 : H - debut - 180;
    carte(ctx, {
      n: choix.tele ? 1 : 0, y: debut, h, sens,
      dessiner: (x, y, cote) => {
        if (!choix.exemple) return code(ctx, wifi(choix.reseau, choix.cle), x, y, cote);
        cadre(ctx, x + 30, y + 30, cote - 60, cote - 60, 40);
        ctx.setLineDash([22, 18]);
        ctx.stroke();
        ctx.setLineDash([]);
        ondes(ctx, x + cote / 2, y + cote * 0.64, cote / 3, TRAIT);
        return undefined;
      },
      blocs: [
        { phrase: 'Wi-Fi', langue, taille: 104, graisse: 800, max: 1 },
        ...deux('scan_wifi', { taille: 50, couleur: GRIS }, { taille: 40, couleur: PALE }),
        etiquette('reseau', 44),
        { phrase: choix.reseau, taille: 60, graisse: 700, police: CHASSE, lettres: true, max: 2 },
        ...(choix.cle && choix.montrer ? [etiquette('cle', 26), { phrase: choix.cle, taille: 60, graisse: 700, police: CHASSE, lettres: true, max: 3 }] : []),
      ],
    });
    if (choix.tele) {
      carte(ctx, {
        n: 2, y: debut + h + 80, h, sens,
        dessiner: (x, y, cote) => code(ctx, T.adresses[langue] ?? T.adresses.en, x, y, cote),
        blocs: [
          ...deux('telecommande', { taille: 78, graisse: 800 }, { taille: 46, graisse: 600, couleur: GRIS, avant: 6 }),
          ...deux('scan_tele', { taille: 48, couleur: GRIS, avant: 14, max: 3 }, { taille: 38, couleur: PALE, avant: 4 }),
          ...deux('accepter', { taille: 38, couleur: GRIS, avant: 24 }, { taille: 34, couleur: PALE, avant: 4 }),
          { phrase: t.gratuit, langue, taille: 34, couleur: GRIS, avant: 34, retrait: 96, max: 2,
            apres: (x, milieu) => T.icone && ctx.drawImage(T.icone, sens === 'rtl' ? x - 76 : x, milieu - 38, 76, 76) },
        ],
      });
    }

    ctx.direction = 'ltr';
    ctx.textAlign = 'center';
    ctx.font = `500 32px ${POLICE}`;
    ctx.fillStyle = PALE;
    ctx.fillText('johnmaibwe.com/zapio', L / 2, H - 62);
  }

  return { dessiner, wifi };
})();

/* ---------- La page : les réglages, l'aperçu, l'impression ---------- */
(() => {
  'use strict';

  const toile = document.getElementById('affiche');
  if (!toile) return;
  document.documentElement.classList.add('avec-affiche'); // Le navigateur n'imprime qu'elle : voir outils.css.
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($('textes').textContent);
  const champs = ['reseau', 'cle', 'langue', 'seconde', 'montrer', 'tele'].map($);
  const [reseau, cle, langue, seconde, montrer, tele] = champs;
  const boutons = [$('imprimer'), $('enregistrer')];
  const icone = new Image();

  /* Une langue sans page ici, comme l'allemand : l'affiche commence dans cette langue, avec celle de la page dessous. */
  const page = document.documentElement.lang.slice(0, 2);
  const sienne = langueDuTelephone(T.langues);
  if (sienne && !document.querySelector(`link[hreflang="${sienne}"]`)) {
    langue.value = sienne;
    if (sienne.slice(0, 2) !== page) seconde.value = page;
  }

  function dessiner() {
    const [nom, mot] = [reseau.value.trim(), cle.value.trim()];
    const long = new TextEncoder().encode(nom).length > 32; // La limite de la norme, en octets.
    const pret = Boolean(nom) && !long;
    Affiche.dessiner(toile, {
      langue: langue.value,
      seconde: seconde.value === langue.value ? '' : seconde.value,
      reseau: pret ? nom : T.exemple,
      cle: pret ? mot : '••••••••',
      montrer: montrer.checked,
      tele: tele.checked,
      exemple: !pret,
    }, { langues: T.langues, adresses: T.adresses, icone: icone.complete && icone.naturalWidth ? icone : null });
    for (const b of boutons) b.disabled = !pret;
    $('etat').textContent = long ? T.long : !nom ? T.vide : mot && mot.length < 8 ? T.court : T.pret;
  }

  $('imprimer').addEventListener('click', () => print());
  $('enregistrer').addEventListener('click', () => toile.toBlob((image) => {
    const lien = document.createElement('a');
    lien.href = URL.createObjectURL(image);
    lien.download = `${T.fichier}.png`;
    lien.click();
    setTimeout(() => URL.revokeObjectURL(lien.href), 60000);
  }));
  for (const champ of champs) champ.addEventListener(champ.type === 'text' ? 'input' : 'change', dessiner);
  icone.addEventListener('load', dessiner);
  icone.src = T.icone;
  dessiner();
})();
