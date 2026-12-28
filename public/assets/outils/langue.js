/* La langue du téléphone, parmi celles d'une application (« langues » : une entrée par langue), ou rien.
   Sert à l'affiche pour les invités et aux pages qu'un code ou un message ouvre. */
const langueDuTelephone = (langues) => {
  'use strict';

  for (const l of navigator.languages ?? [navigator.language]) {
    const [nom] = l.split('-');
    const code = {
      zh: /Hant|TW|HK|MO/.test(l) ? 'zh-Hant' : 'zh-Hans', no: 'nb', nn: 'nb', iw: 'he', in: 'id',
    }[nom] ?? (langues[l] ? l : nom);
    if (langues[code]) return code;
  }
  return undefined;
};

/* Met la page reçue dans cette langue. Si toute la page existe dans cette langue, elle s'ouvre à la
   place, et la réponse est « false ». Sinon, seul change ce qui a des mots dans « langues » (data-t) ;
   le reste (data-ailleurs), qui n'existe qu'en quatre langues, disparaît. */
const parlerLaLangue = (langue, textes) => {
  'use strict';

  const { langues, adresses } = textes;
  const page = document.documentElement.lang.slice(0, 2);
  const base = langue.slice(0, 2); // « es-ES » et « pt-PT » ont leurs mots, mais la page de « es » et de « pt ».
  if (adresses[base] && base !== page) {
    location.replace(adresses[base] + location.hash);
    return false;
  }
  if (langue === page) return true;
  const recu = document.getElementById('recu');
  recu.lang = langue;
  recu.dir = ['ar', 'he'].includes(langue) ? 'rtl' : 'ltr';
  for (const e of recu.querySelectorAll('[data-t]')) e.textContent = langues[langue][e.dataset.t];
  if (base !== page) for (const e of document.querySelectorAll('[data-ailleurs]')) e.hidden = true;
  return true;
};
