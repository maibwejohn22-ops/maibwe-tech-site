/* La page que Kleara envoie avec « Partager mon résultat ». Son adresse dit la place libérée, arrondie
   vers le bas : c'est ce que montre l'aperçu du lien. L'application ajoute après le « # », en mégaoctets,
   le nombre qu'elle vient d'afficher. La page l'écrit, et parle la langue du téléphone qui la reçoit. */
(() => {
  'use strict';

  if (/iPhone|iPad/.test(navigator.userAgent)) {
    const note = document.getElementById('iphone');
    note.classList.add('ici');
    document.querySelector('#recu .btn').before(note, document.getElementById('en-ligne'));
  }

  const textes = JSON.parse(document.getElementById('textes').textContent);
  const mega = Number(/^#([1-9]\d*)$/.exec(location.hash)?.[1]);
  if (!(mega >= textes.de && mega <= textes.avant)) return; // Pas de nombre, ou pas celui de cette adresse.
  const langue = langueDuTelephone(textes.langues) ?? document.documentElement.lang.slice(0, 2);
  if (!parlerLaLangue(langue, textes)) return;

  /* « 2,3 Go libérés ! », avec les mots et l'arrondi de l'application. */
  const { fini, unites } = textes.langues[langue];
  const giga = mega >= 1000;
  const chiffres = giga ? 1 : 0;
  const nombre = new Intl.NumberFormat(langue, { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres }).format(giga ? mega / 1000 : mega);
  const place = document.createElement('b');
  place.textContent = `${nombre}\u00a0${unites[Number(giga)]}`;
  const [avant, apres] = fini.split('{size}');
  document.getElementById('h1').replaceChildren(avant, place, apres);
  document.title = `${fini.replace('{size}', place.textContent)} Kleara`;
})();
