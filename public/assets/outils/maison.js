/* La page qui s'ouvre quand on scanne le code de Zapio : sur l'affiche des invités (#a), ou sur le
   téléphone d'une autre personne de la maison (#t). Elle parle la langue du téléphone qui la reçoit.
   Les autres visites, moteurs de recherche compris, gardent la langue de l'adresse. */
(() => {
  'use strict';

  if (/iPhone|iPad/.test(navigator.userAgent)) document.getElementById('iphone').classList.add('ici');

  const origine = { '#a': 'affiche', '#t': 'telephone' }[location.hash];
  if (!origine) return;
  const textes = JSON.parse(document.getElementById('textes').textContent);
  const page = document.documentElement.lang.slice(0, 2);

  /* Sans mots dans sa langue : l'anglais pour un invité ; à la maison, la langue de la première personne. */
  const langue = langueDuTelephone(textes.langues) ?? (origine === 'affiche' ? 'en' : page);
  if (!parlerLaLangue(langue, textes)) return;
  if (langue !== page) document.title = textes.langues[langue].titre;

  /* D'où viennent les installations : les statistiques de Google Play séparent l'affiche et l'application. */
  for (const a of document.querySelectorAll('a[href*="zapio-maison"]')) a.href = a.href.replaceAll('zapio-maison', `zapio-${origine}`);
})();
