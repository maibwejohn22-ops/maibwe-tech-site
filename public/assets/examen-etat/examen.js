/* Compte à rebours de l'Examen d'État, image pour un statut et semaine de révision
   (tools/examen-etat/build.py). Tout est calculé et dessiné sur l'appareil : rien n'est envoyé ni
   compté. Les choix restent dans ce navigateur. */
(() => {
  'use strict';
  const $ = (s, dans = document) => dans.querySelector(s);
  const $$ = (s, dans = document) => [...dans.querySelectorAll(s)];
  const D = JSON.parse($('#donnees').textContent);
  const CLE = 'examen-etat';
  const JOURS = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'];
  const MOIS = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
  const compte = $('.compte');
  const plan = $('.plan');
  const majuscule = (t) => t[0].toUpperCase() + t.slice(1);
  const el = (balise, texte, classe) => {
    const e = document.createElement(balise);
    if (texte) e.textContent = texte;
    if (classe) e.className = classe;
    return e;
  };

  /* Les jours sont des numéros, comptés en temps universel : aucun changement d'heure ne les décale.
     Le jour d'aujourd'hui est celui de l'appareil. */
  const numero = (iso) => Date.parse(`${iso}T00:00Z`) / 864e5;
  const aujourdhui = () => { const d = new Date(); return Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5; };
  const semaineDe = (n) => (n + 3) % 7; // 0 = lundi : le jour numéro 0 (1er janvier 1970) était un jeudi.
  const court = (n) => { const d = new Date(n * 864e5); return `${d.getUTCDate() === 1 ? '1er' : d.getUTCDate()} ${MOIS[d.getUTCMonth()]}`; };
  const epreuves = D.epreuves.map((e) => ({ ...e, debut: numero(e.debut), fin: numero(e.fin) }));
  const session = epreuves[epreuves.length - 1];

  /* Où en est une épreuve, en mots. */
  const moment = (e) => {
    const n = e.debut - aujourdhui();
    if (n > 1) return { n, grand: `${n}`, suite: `jours ${e.avant}, ${e.texte}`, reste: `J-${n}` };
    if (n === 1) return { n, grand: 'Demain', suite: `${e.court}, ${e.texte}`, reste: 'demain' };
    if (aujourdhui() > e.fin) return { n, fini: true, reste: 'terminé' };
    return { n, grand: n ? 'En ce moment' : 'Aujourd’hui', suite: `${e.court}, ${e.texte}`, reste: 'en ce moment' };
  };

  let garde = {};
  try { garde = JSON.parse(localStorage.getItem(CLE)) || {}; } catch { /* Stockage refusé par le navigateur. */ }
  const garder = (plus) => {
    Object.assign(garde, plus);
    try { localStorage.setItem(CLE, JSON.stringify(garde)); } catch { /* Idem. */ }
  };

  /* ---------- Dessins ---------- */

  const TITRE = 'Titres, system-ui, sans-serif';
  const TEXTE = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  const police = document.fonts ? document.fonts.load('800 80px Titres', 'J-172 é').catch(() => { /* La police du téléphone suffit. */ }) : Promise.resolve();
  const icone = new Image();
  const iconeArrivee = new Promise((r) => { icone.onload = r; icone.onerror = r; });
  icone.src = '/assets/examen-etat/campus.webp';

  const toileBleue = (l, h) => {
    const toile = document.createElement('canvas');
    toile.width = l;
    toile.height = h;
    const c = toile.getContext('2d');
    const f = c.createLinearGradient(0, 0, l * 0.4, h);
    f.addColorStop(0, '#2447e4');
    f.addColorStop(1, '#13299a');
    c.fillStyle = f;
    c.fillRect(0, 0, l, h);
    c.fillStyle = 'rgba(255, 255, 255, 0.055)';
    for (let x = 20; x < l; x += 77) c.fillRect(x, 0, 2, h);
    for (let y = 20; y < h; y += 77) c.fillRect(0, y, l, 2);
    c.textBaseline = 'alphabetic';
    return c;
  };
  const boite = (c, x, y, l, h, r, couleur) => {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + l, y, x + l, y + h, r);
    c.arcTo(x + l, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + l, y, r);
    c.closePath();
    c.fillStyle = couleur;
    c.fill();
  };
  /* Écrit une ligne, plus petite s'il le faut pour tenir dans la largeur. Rend la taille choisie. */
  const ligne = (c, texte, x, y, largeur, taille, couleur, famille = TITRE, graisse = 800) => {
    let t = taille;
    do { c.font = `${graisse} ${t}px ${famille}`; t -= 2; } while (c.measureText(texte).width > largeur && t > 14);
    c.fillStyle = couleur;
    c.fillText(texte, x, y);
    return t + 2;
  };
  /* Coupe un texte entre les mots, à la plus grande taille qui tient dans la boîte, puis resserre
     les lignes tant que leur nombre ne change pas : pas de mot seul à la fin. */
  const plier = (c, texte, largeur, hauteur, taille, famille = TITRE, graisse = 800) => {
    const couper = (max) => {
      const lignes = [''];
      for (const mot of texte.split(' ')) {
        const avec = `${lignes[lignes.length - 1]} ${mot}`.trim();
        if (c.measureText(avec).width <= max || !lignes[lignes.length - 1]) lignes[lignes.length - 1] = avec;
        else lignes.push(mot);
      }
      return lignes;
    };
    const tient = (lignes) => lignes.every((l) => c.measureText(l).width <= largeur);
    for (let t = taille; ; t -= 2) {
      c.font = `${graisse} ${t}px ${famille}`;
      let lignes = couper(largeur);
      if (t > 20 && !(lignes.length * t * 1.16 <= hauteur && tient(lignes))) continue;
      for (let max = largeur - 20; max > 100; max -= 20) {
        const autres = couper(max);
        if (autres.length > lignes.length || !tient(autres)) break;
        lignes = autres;
      }
      return { lignes, t };
    }
  };
  const signer = (c, y, phrase) => {
    if (icone.naturalWidth) {
      c.save();
      boite(c, 70, y, 116, 116, 27, '#fff');
      c.clip();
      c.drawImage(icone, 70, y, 116, 116);
      c.restore();
    }
    ligne(c, phrase, 214, y + 42, 796, 33, '#dfe6ff', TEXTE, 600);
    ligne(c, D.adresse, 212, y + 101, 796, 56, '#fff');
  };

  /* Image pour un statut. WhatsApp pose ses boutons en haut et en bas : rien d'utile à moins de
     240 points du haut ni de 200 points du bas. */
  const imageStatut = (e, nom) => {
    const m = moment(e);
    const c = toileBleue(1080, 1920);
    ligne(c, `Examen d’État ${D.annee}`, 70, 322, 940, 84, '#fff');
    boite(c, 70, 376, 940, 384, 44, '#ffd24a');
    c.textAlign = 'center';
    const grand = m.n > 0 ? `J-${m.n}` : 'Jour J';
    const t = ligne(c, grand, 540, 0, 850, 372, 'transparent');
    ligne(c, grand, 540, 568 + t * 0.355, 850, t, '#0b1020');
    c.textAlign = 'left';
    ligne(c, m.n > 0 ? e.avant : e.court, 70, 860, 940, 74, '#fff');
    ligne(c, `${majuscule(e.texte)} ${D.annee}`, 70, 926, 940, 41, '#dfe6ff', TEXTE, 600);
    let y = 990;
    if (nom) {
      boite(c, 70, y, 940, 104, 28, 'rgba(255, 255, 255, 0.16)');
      ligne(c, nom, 104, y + 69, 872, 50, '#fff');
      y += 130;
    }
    const h = 1500 - y;
    boite(c, 70, y, 940, h, 36, '#f8faff');
    const texte = m.n > 1 ? D.conseils[aujourdhui() % D.conseils.length] : m.n === 1 ? D.veille : D.jour;
    ligne(c, m.n > 1 ? 'Le conseil du jour' : 'Dernier conseil', 114, y + 72, 850, 34, '#2447e4', TEXTE, 700);
    const p = plier(c, texte, 852, h - 130, 78);
    c.fillStyle = '#0b1020';
    const haut = y + 88 + (h - 118 - p.lignes.length * p.t * 1.16) / 2;
    p.lignes.forEach((l, i) => c.fillText(l, 112, haut + p.t * (0.92 + i * 1.16)));
    signer(c, 1556, 'Ton compte à rebours, gratuit :');
    return c.canvas;
  };

  /* Image de la semaine de révision, à envoyer dans un groupe. */
  const imageSemaine = (semaine, difficiles) => {
    const c = toileBleue(1080, 1350);
    ligne(c, 'Ma semaine de révision', 70, 142, 940, 88, '#fff');
    const m = moment(session);
    ligne(c, `Examen d’État ${D.annee}${m.n > 0 ? ` · J-${m.n}` : ''}`, 70, 204, 940, 42, '#ffd24a', TEXTE, 700);
    boite(c, 50, 244, 980, 916, 34, '#f8faff');
    const h = 896 / semaine.length;
    semaine.forEach(({ jour, matieres }, i) => {
      const y = 254 + i * h;
      if (i) { c.fillStyle = '#e3e8f8'; c.fillRect(50, y, 980, 2); }
      ligne(c, majuscule(JOURS[jour]), 88, y + h / 2 + 15, 218, 42, '#2447e4');
      const p = plier(c, matieres.map((x) => x.replace(/ /g, '\u00a0')).join('  '), 660, h - 22, 40, TEXTE, 700);
      p.lignes.forEach((l, k) => {
        let x = 326;
        const base = y + h / 2 + p.t * (0.36 + (k - (p.lignes.length - 1) / 2) * 1.3);
        for (const nom of l.split(' ').filter(Boolean)) {
          const large = c.measureText(nom).width;
          if (difficiles.includes(nom.replace(/\u00a0/g, ' '))) boite(c, x - 9, base - p.t * 0.92, large + 18, p.t * 1.24, 9, '#ffd24a');
          c.fillStyle = '#0b1020';
          c.fillText(nom, x, base);
          x += large + 34;
        }
      });
    });
    signer(c, 1196, 'Fais la tienne, c’est gratuit :');
    return c.canvas;
  };

  const fichier = async (toile, nom) => {
    const blob = await new Promise((r) => toile.toBlob(r, 'image/jpeg', 0.9));
    return blob && new File([blob], `${nom}.jpg`, { type: 'image/jpeg' });
  };
  const enregistrer = (f, note) => {
    const lien = el('a');
    lien.href = URL.createObjectURL(f);
    lien.download = f.name;
    document.body.append(lien);
    lien.click();
    lien.remove();
    setTimeout(() => URL.revokeObjectURL(lien.href), 60000);
    note.textContent = 'Image enregistrée. Vous ne la trouvez pas\u00a0? Gardez le doigt appuyé sur l’image de cette page, ou ouvrez la page dans Chrome ou Safari.';
  };
  /* Le menu de partage n'est utile que sur un téléphone, et seulement s'il accepte une image. */
  const essai = new File([''], 'image.jpg', { type: 'image/jpeg' });
  const sait = matchMedia('(pointer: coarse)').matches && !!navigator.canShare && navigator.canShare({ files: [essai] });
  const partager = async (f, texte, note) => {
    try { await navigator.share({ files: [f], text: texte }); }
    catch (e) { if (e.name !== 'AbortError') enregistrer(f, note); } // AbortError : menu refermé par la personne.
  };

  /* ---------- Compte à rebours ---------- */

  const apercu = $('.apercu');
  const nom = $('[name="nom"]');
  const choisie = () => epreuves.find((e) => e.cle === $('[name="epreuve"]:checked').value);
  const texteStatut = () => {
    const m = moment(choisie());
    return `${m.n > 0 ? `J-${m.n} ${choisie().avant}` : `C’est maintenant : ${choisie().court}`}. Le compte à rebours et une semaine de révision, gratuits : https://${D.adresse}`;
  };
  let image = null;
  let tour = 0;
  const dessiner = async () => {
    const mien = ++tour;
    await Promise.all([police, iconeArrivee]);
    if (mien !== tour) return;
    const e = choisie();
    const m = moment(e);
    const toile = imageStatut(e, nom.value.trim());
    apercu.src = toile.toDataURL('image/jpeg', 0.9);
    apercu.alt = `Image du jour : ${m.n > 0 ? `J-${m.n}, ${e.avant}` : `jour J, ${e.court}`}`;
    const f = await fichier(toile, `examen-etat-${m.n > 0 ? `j-${m.n}` : 'jour-j'}`);
    if (mien === tour) image = f;
  };
  const compter = () => {
    for (const e of epreuves) {
      const m = moment(e);
      const rangee = $(`[data-epreuve="${e.cle}"]`);
      const reste = $('.reste', rangee);
      reste.textContent = m.reste;
      reste.hidden = false;
      rangee.classList.toggle('fini', !!m.fini);
      $(`[name="epreuve"][value="${e.cle}"]`).disabled = !!m.fini;
    }
    const suivante = epreuves.find((e) => !moment(e).fini);
    compte.hidden = !suivante;
    const sansJs = $('.sans-js');
    sansJs.hidden = !!suivante;
    if (!suivante) {
      sansJs.textContent = `L’Examen d’État ${D.annee} est terminé. Bravo pour ce long travail\u00a0! La suite\u00a0: choisir où étudier, un peu plus bas.`;
      return;
    }
    if (moment(choisie()).fini) $(`[name="epreuve"][value="${suivante.cle}"]`).checked = true;
    const m = moment(choisie());
    const grand = $('.nombre b');
    grand.textContent = m.grand;
    grand.className = m.n > 1 ? '' : 'mot';
    $('.nombre span').textContent = m.suite;
    dessiner();
  };

  /* ---------- Semaine de révision ---------- */

  const cochees = (n) => $$(`[name="${n}"]:checked`, plan).map((i) => i.value);
  const puce = (type, n, valeur, coche) => {
    const l = el('label');
    const i = el('input');
    Object.assign(i, { type, name: n, value: valeur, checked: coche });
    l.append(i, el('span', valeur));
    return l;
  };

  /* Chaque matière passe au moins une fois s'il y a la place, les difficiles deux fois plus souvent,
     et jamais deux fois dans la même journée. */
  const repartir = (matieres, difficiles, jours, parJour) => {
    const poids = (m) => (difficiles.includes(m) ? 2 : 1);
    const prises = [...matieres].sort((a, b) => poids(b) - poids(a)).slice(0, jours.length * parJour);
    const fois = new Map(prises.map((m) => [m, 1]));
    for (let libres = jours.length * parJour - prises.length; libres > 0; libres--) {
      const m = prises.filter((x) => fois.get(x) < jours.length).sort((a, b) => fois.get(a) / poids(a) - fois.get(b) / poids(b))[0];
      if (!m) break;
      fois.set(m, fois.get(m) + 1);
    }
    /* Les jours les moins chargés ; parmi eux, les plus régulièrement espacés (la somme des carrés
       des écarts est la plus petite quand les écarts sont égaux). */
    const semaine = jours.map((jour) => ({ jour, matieres: [] }));
    const groupes = (jrs, n) => (n ? jrs.flatMap((j, i) => groupes(jrs.slice(i + 1), n - 1).map((g) => [j, ...g])) : [[]]);
    const charge = (g) => g.reduce((t, d) => t + d.matieres.length, 0);
    const serre = (g) => g.reduce((t, d, i) => t + ((g[(i + 1) % g.length].jour - d.jour + 7) % 7 || 7) ** 2, 0);
    for (const m of [...prises].sort((a, b) => fois.get(b) - fois.get(a))) {
      const [bon] = groupes(semaine, fois.get(m)).sort((a, b) => charge(a) - charge(b) || serre(a) - serre(b));
      bon.forEach((d) => d.matieres.push(m));
    }
    for (const d of semaine) d.matieres.sort((a, b) => poids(b) - poids(a) || matieres.indexOf(a) - matieres.indexOf(b));
    return { semaine, oubliees: matieres.filter((m) => !prises.includes(m)) };
  };

  let actuelle = null;
  const enListe = (t) => (t.length > 1 ? `${t.slice(0, -1).join(', ')} et ${t[t.length - 1]}` : t[0]);
  const planifier = () => {
    const matieres = cochees('matiere');
    const choix = $('[data-difficiles]');
    const difficiles = cochees('difficile').filter((m) => matieres.includes(m));
    /* Les puces « difficiles » suivent les matières choisies ; on ne redessine que si elles changent. */
    if ($$('input', choix).map((i) => i.value).join('|') !== matieres.join('|')) {
      $$('label', choix).forEach((l) => l.remove());
      choix.append(...matieres.map((m) => puce('checkbox', 'difficile', m, difficiles.includes(m))));
    }
    choix.hidden = matieres.length < 2;
    const jours = cochees('jour').map(Number);
    const parJour = Number(cochees('parjour')[0]);
    garder({ matieres, difficiles, jours, parJour });
    const pret = matieres.length > 0 && jours.length > 0;
    const { semaine, oubliees } = repartir(matieres, difficiles, jours, parJour);
    actuelle = pret ? { semaine, difficiles } : null;
    $$('.resultat button').forEach((b) => { b.disabled = !pret; });
    for (const corps of $$('.jours tbody')) {
      corps.replaceChildren(...(pret ? semaine : []).map((d) => {
        const r = el('tr');
        const t = el('th', majuscule(JOURS[d.jour]));
        t.scope = 'row';
        const c = el('td');
        for (const m of d.matieres) c.append(el('span', m, difficiles.includes(m) ? 'dur' : ''), ' ');
        r.append(t, c);
        return r;
      }));
    }

    /* Combien de séances d'ici à la session ordinaire, aujourd'hui compris. */
    const seances = new Map();
    for (let n = aujourdhui(); n < session.debut; n++) {
      const d = semaine.find((x) => x.jour === semaineDe(n));
      if (d) for (const m of d.matieres) seances.set(m, (seances.get(m) || 0) + 1);
    }
    const total = [...seances.values()].reduce((a, b) => a + b, 0);
    const detail = [...seances].sort((a, b) => b[1] - a[1]).map(([m, n]) => `${m} ${n}`).join(', ');
    $('.total').textContent = !pret ? 'Choisissez au moins une matière et un jour.'
      : [oubliees.length ? `Pas de place pour ${enListe(oubliees)}\u00a0: ajoutez un jour, ou une matière par jour.` : '',
        total > 1 ? `D’ici à la session ordinaire, cela fait ${total} séances\u00a0: ${detail}.` : ''].filter(Boolean).join(' ');
    feuille(jours);
  };

  /* Les semaines à cocher de la feuille : depuis cette semaine, ou la prochaine à partir du jeudi. */
  const feuille = (jours) => {
    const n = aujourdhui();
    const s = semaineDe(n);
    const cases = [];
    for (let lundi = n - s + (s > 2 ? 7 : 0); lundi <= session.debut && cases.length < 27; lundi += 7) {
      const li = el('li');
      li.append(el('b', court(lundi)));
      if (lundi + 6 < session.debut) li.append(...jours.map((j) => el('i', JOURS[j][0].toUpperCase())));
      const dates = epreuves.filter((e) => e.debut >= lundi && e.debut < lundi + 7).map((e) => e.court);
      if (dates.length) li.append(el('span', dates.length > 2 ? `${dates[0]}, oraux` : dates.join(', ')));
      cases.push(li);
    }
    $('.cases').replaceChildren(...cases);
  };

  const ajouter = () => {
    const champ = $('#autre-matiere');
    const m = majuscule(champ.value.trim().replace(/\s+/g, ' ') || ' ');
    champ.value = '';
    if (m === ' ') return;
    const deja = $$('[name="matiere"]', plan).find((i) => i.value.toLowerCase() === m.toLowerCase());
    if (deja) deja.checked = true;
    else $('[name="matiere"]', plan).closest('fieldset').append(puce('checkbox', 'matiere', m, true));
    planifier();
  };

  /* ---------- Départ ---------- */

  const remettre = (n, valeurs) => { for (const i of $$(`[name="${n}"]`)) i.checked = valeurs.includes(i.value); };
  if (epreuves.some((e) => e.cle === garde.epreuve)) remettre('epreuve', [garde.epreuve]);
  if (garde.nom) nom.value = garde.nom;
  if (Array.isArray(garde.matieres) && garde.matieres.length) {
    const connues = $$('[name="matiere"]', plan).map((i) => i.value);
    const liste = $('[name="matiere"]', plan).closest('fieldset');
    liste.append(...garde.matieres.filter((m) => !connues.includes(m)).map((m) => puce('checkbox', 'matiere', m, true)));
    remettre('matiere', garde.matieres);
    $('[data-difficiles]').append(...garde.matieres.map((m) => puce('checkbox', 'difficile', m, garde.difficiles.includes(m))));
    remettre('jour', garde.jours.map(String));
    remettre('parjour', [String(garde.parJour)]);
  }

  compte.addEventListener('change', (ev) => { if (ev.target.name === 'epreuve') { garder({ epreuve: ev.target.value }); compter(); } });
  let attente = 0;
  nom.addEventListener('input', () => { clearTimeout(attente); attente = setTimeout(() => { garder({ nom: nom.value.trim() }); dessiner(); }, 250); });
  for (const f of [compte, $('.reglages')]) f.addEventListener('submit', (ev) => ev.preventDefault());
  $('.reglages').addEventListener('change', (ev) => { if (ev.target.name) planifier(); });
  $('#autre-matiere').addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); ajouter(); } });

  const bouton = $('[data-action="statut"]');
  bouton.hidden = !sait;
  if (!sait) {
    $('[data-action="enregistrer"]').className = 'btn vert';
    $('[data-action="semaine"]').textContent = 'Enregistrer l’image de ma semaine';
  }
  document.addEventListener('click', async (ev) => {
    const b = ev.target.closest('button');
    if (!b) return;
    const note = $('.note', b.closest('.statut, .resultat') || document);
    if (b.dataset.action === 'statut' && image) partager(image, texteStatut(), note);
    if (b.dataset.action === 'enregistrer' && image) enregistrer(image, note);
    if (b.dataset.action === 'ajouter') ajouter();
    if (b.dataset.action === 'semaine' && actuelle) {
      await Promise.all([police, iconeArrivee]);
      const f = await fichier(imageSemaine(actuelle.semaine, actuelle.difficiles), 'ma-semaine-de-revision');
      if (sait) partager(f, `Ma semaine de révision pour l’Examen d’État ${D.annee}. Fais la tienne, gratuite : https://${D.adresse}`, note);
      else enregistrer(f, note);
    }
    if (b.dataset.imprimer) {
      document.body.dataset.papier = b.dataset.imprimer;
      window.print();
    }
  });
  for (const b of $$('[data-imprimer]')) b.hidden = typeof window.print !== 'function';

  let jourAffiche = aujourdhui();
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && jourAffiche !== aujourdhui()) { jourAffiche = aujourdhui(); compter(); planifier(); }
  });
  plan.hidden = aujourdhui() >= session.debut;
  compter();
  planifier();
})();
