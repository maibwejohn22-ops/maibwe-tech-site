/* Heures et durées des pages sur le sommeil, en minutes et comme on les écrit dans la langue de la
   page : « 21 h 45 », « 9:45 pm ». Sert à coucher.js et à soirs.js. */
const Heures = (() => {
  'use strict';

  const T = JSON.parse(document.getElementById('textes').textContent);
  const JOUR = 1440;
  const deux = (n) => String(n).padStart(2, '0');

  /* « {n} soirs » → « 7 soirs » : même façon d'écrire que dans tools/applications/build.py. */
  const remplir = (phrase, mots) => phrase.replace(/\{(\w+)\}/g, (_, mot) => mots[mot]);
  const reste = (minutes) => ((minutes % JOUR) + JOUR) % JOUR;
  const uni = (texte) => texte.replace(/ /g, '\u00a0'); // Jamais « 8 » en fin de ligne et « h 35 » à la suivante.

  function heure(minutes) {
    const h = Math.floor(reste(minutes) / 60);
    const m = reste(minutes) % 60;
    return uni(remplir(T.heure[m ? 0 : 1], { h, m: deux(m), k: h % 12 || 12, p: h < 12 ? 'am' : 'pm' }));
  }

  function duree(minutes) {
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return uni(remplir(T.duree[!h ? 3 : m ? 0 : h > 1 ? 1 : 2], { h, m: h ? deux(m) : m }));
  }

  /* Un champ d'heure, en minutes depuis minuit ; null s'il est vide. */
  function lire(champ) {
    const [h, m] = champ.value.split(':').map(Number);
    return champ.value ? h * 60 + m : null;
  }
  function ecrire(champ, minutes) {
    champ.value = `${deux(Math.floor(reste(minutes) / 60))}:${deux(reste(minutes) % 60)}`;
  }

  const maintenant = () => { const d = new Date(); return d.getHours() * 60 + d.getMinutes(); };

  /* Un rappel dans Google Agenda commence ce soir, ou demain si l'heure est passée. */
  function dates(minutes) {
    const d = new Date();
    const debut = new Date(d.getFullYear(), d.getMonth(), d.getDate() + (reste(minutes) <= maintenant() ? 1 : 0), 0, reste(minutes));
    const ecrit = (x) => `${x.getFullYear()}${deux(x.getMonth() + 1)}${deux(x.getDate())}T${deux(x.getHours())}${deux(x.getMinutes())}00`;
    return `${ecrit(debut)}/${ecrit(new Date(debut.getTime() + 10 * 60 * 1000))}`;
  }

  return { T, JOUR, remplir, reste, heure, duree, lire, ecrire, maintenant, dates };
})();
