/* La page qui s'ouvre quand on scanne le code de Zapio : sur l'affiche des invités (#a), ou sur le
   téléphone d'une autre personne de la maison (#t). Elle parle la langue du téléphone qui la reçoit.
   Les autres visites, moteurs de recherche compris, gardent la langue de l'adresse. */
(() => {
  'use strict';

  if (/iPhone|iPad/.test(navigator.userAgent)) document.getElementById('iphone').classList.add('ici');

  const origine = { '#a': 'affiche', '#t': 'telephone' }[location.hash];
  if (!origine) return;
  const { langues, adresses } = JSON.parse(document.getElementById('textes').textContent);
  const page = document.documentElement.lang.slice(0, 2);

  function choisir() {
    for (const l of navigator.languages ?? [navigator.language]) {
      const [nom] = l.split('-');
      const code = {
        zh: /Hant|TW|HK|MO/.test(l) ? 'zh-Hant' : 'zh-Hans', no: 'nb', nn: 'nb', iw: 'he', in: 'id',
      }[nom] ?? (langues[l] ? l : nom);
      if (langues[code]) return code;
    }
    return origine === 'affiche' ? 'en' : page; // À la maison, on parle la langue de la première personne.
  }

  const langue = choisir();
  const base = langue.slice(0, 2); // « es-ES » et « pt-PT » ont leurs mots, mais la page de « es » et de « pt ».
  if (adresses[base] && base !== page) {
    location.replace(adresses[base] + location.hash); // Toute la page existe dans cette langue.
    return;
  }

  /* D'où viennent les installations : les statistiques de Google Play séparent l'affiche et l'application. */
  for (const a of document.querySelectorAll('a[href*="zapio-maison"]')) a.href = a.href.replaceAll('zapio-maison', `zapio-${origine}`);

  if (langue === page) return;
  const recu = document.getElementById('recu');
  recu.lang = langue;
  recu.dir = ['ar', 'he'].includes(langue) ? 'rtl' : 'ltr';
  for (const e of recu.querySelectorAll('[data-t]')) e.textContent = langues[langue][e.dataset.t];
  document.title = langues[langue].titre;
  if (base !== page) for (const e of document.querySelectorAll('[data-ailleurs]')) e.hidden = true; // Le reste n'existe qu'en quatre langues.
})();
