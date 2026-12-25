/* La langue du téléphone, parmi celles de Zapio (« langues » : une entrée par langue), ou rien.
   Sert à l'affiche pour les invités et à la page que son code ouvre. */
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
