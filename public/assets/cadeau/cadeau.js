/* Page du cadeau du Nouvel An : les jours qui restent, puis le mot de la fin. Le dernier jour est
   celui des applications (src/gift.ts) : le 10 janvier 2027 au soir, à l'heure de l'appareil. */
(() => {
  'use strict';
  const jours = Math.ceil((new Date(2027, 0, 11) - Date.now()) / 864e5);
  if (jours > 0) {
    const reste = document.querySelector('.reste');
    reste.textContent = jours > 1 ? reste.dataset.reste.replace('{n}', jours) : reste.dataset.dernier;
    reste.hidden = false;
    document.querySelector('.iphone').hidden = !/iPhone|iPad/.test(navigator.userAgent);
  } else {
    document.documentElement.classList.add('fini');
    for (const e of document.querySelectorAll('[data-fini]')) e.textContent = e.dataset.fini;
  }
})();
