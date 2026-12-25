/* À quelle heure se coucher : l'heure du lever, moins le sommeil conseillé à cet âge, moins le temps
   pour s'endormir. Rien n'est envoyé : le calcul se partage dans l'adresse, après le « # ». */
(() => {
  'use strict';

  const { T, JOUR, remplir, reste, heure, duree, lire, ecrire, maintenant, dates } = Heures;
  const $ = (id) => document.getElementById(id);
  const ages = [...document.querySelectorAll('[name="age"]')];
  const [lever, endormir, sieste, actuel, but] = ['lever', 'endormir', 'sieste', 'actuel', 'but'].map($);
  const rappel = $('rappel').href;
  const ADULTE = T.ages.length - 2; // Le seul âge où les spécialistes ne donnent qu'un minimum.

  const age = () => ages.findIndex((a) => a.checked);
  const dort = (n) => n < T.siestes.length; // Les plus petits font la sieste, et elle compte dans le total.
  /* Le sommeil qu'il reste à trouver la nuit, pour un total de tant d'heures. */
  const nuit = (heures) => heures * 60 - (dort(age()) ? Number(sieste.value) : 0);
  const extinction = (heures) => reveil - Number(endormir.value) - nuit(heures);

  let reveil = null; // L'heure du lever, en minutes.
  let butChoisi = false; // L'heure visée suit le calcul tant que personne ne l'a changée.

  function ligne(heures, max, premiere) {
    const li = document.createElement('li');
    const b = document.createElement('b');
    b.textContent = heure(extinction(heures));
    const barre = document.createElement('span');
    barre.className = 'barre';
    const i = document.createElement('i');
    i.style.left = `${100 - (100 * heures) / max}%`;
    i.style.width = `${(100 * heures) / max}%`;
    barre.append(i);
    const texte = document.createElement('small');
    texte.textContent = remplir(T.sommeil, { d: duree(heures * 60) }) + (premiere ? `, ${T.minimum}` : '');
    li.append(b, barre, texte);
    return li;
  }

  function calculer() {
    const n = age();
    $('choix-sieste').hidden = !dort(n);
    reveil = lire(lever);
    if (reveil === null) return;
    const [min, max] = T.ages[n];
    const limite = extinction(min);
    $('heure').textContent = heure(limite);
    const phrase = n === ADULTE ? T.conseil_adulte : dort(n) && Number(sieste.value) ? T.conseil_sieste : T.conseil;
    $('conseil').textContent = remplir(phrase, { d: duree(min * 60), a: min, b: max });
    const heures = Array.from({ length: max - min + 1 }, (_, i) => min + i);
    $('nuits').replaceChildren(...heures.map((h) => ligne(h, max, h === min)));
    $('rappel').href = `${rappel}&dates=${dates(limite - 45)}`;
    $('envoyer').dataset.adresse = `${T.adresse}#a${n}-${lever.value.replace(':', '')}-${endormir.value}-${dort(n) ? sieste.value : 0}`;
    $('maintenant').textContent = '';
    if (!butChoisi) ecrire(but, limite);
    etaler();
  }

  $('eteindre').addEventListener('click', () => {
    if (reveil === null) return;
    const t = maintenant();
    const [min, max] = T.ages[age()];
    const dormi = reste(reveil - t) - Number(endormir.value);
    const manque = nuit(min) - dormi;
    $('maintenant').textContent = dormi > nuit(max) + 120
      ? remplir(T.trop_tot, { t: heure(t) })
      : `${remplir(T.maintenant, { t: heure(t), d: duree(Math.max(dormi, 0)), l: heure(reveil) })} ${
        manque > 0 ? remplir(T.manque, { m: duree(Math.min(manque, nuit(min))) }) : T.assez}`;
  });

  /* ---------- 15 minutes de moins chaque soir ---------- */
  function etaler() {
    const depart = lire(actuel);
    const fin = lire(but);
    if (depart === null || fin === null) return;
    const ecart = reste(depart - fin);
    const soirs = ecart > JOUR / 2 ? 0 : Math.ceil(ecart / 15);
    $('plan').textContent = !soirs ? T.deja : soirs === 1 ? T.plan_un : remplir(T.plan, { n: soirs });
    const jour = new Intl.DateTimeFormat(document.documentElement.lang, { weekday: 'long', day: 'numeric', month: 'long' });
    const d = new Date();
    $('etapes').replaceChildren(...Array.from({ length: soirs }, (_, i) => {
      const li = document.createElement('li');
      const b = document.createElement('b');
      b.textContent = heure(i === soirs - 1 ? fin : depart - 15 * (i + 1));
      li.append(b, jour.format(new Date(d.getFullYear(), d.getMonth(), d.getDate() + i)));
      return li;
    }));
  }

  /* ---------- Le calcul reçu dans l'adresse ---------- */
  const recu = location.hash.match(/^#a([0-5])-([01]\d|2[0-3])([0-5]\d)-(\d{1,2})-(\d{1,3})$/);
  if (recu) {
    ages[recu[1]].checked = true;
    lever.value = `${recu[2]}:${recu[3]}`;
    endormir.value = recu[4];
    sieste.value = recu[5];
    if (!endormir.value) endormir.value = '15';
    if (!sieste.value) sieste.value = '0';
  }

  ages.forEach((a, n) => a.addEventListener('change', () => {
    if (dort(n)) sieste.value = T.siestes[n];
    calculer();
  }));
  for (const champ of [lever, endormir, sieste]) champ.addEventListener('change', calculer);
  but.addEventListener('change', () => { butChoisi = true; etaler(); });
  actuel.addEventListener('change', etaler);
  calculer();
})();
