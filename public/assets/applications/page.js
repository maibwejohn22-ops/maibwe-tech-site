/* Ce que les pages des applications font en plus du HTML : installer l'application sans quitter
   la page, et partager la page. Sans dépendance ni suivi. */
(() => {
  'use strict';

  /* Quand Chrome (Android) tient la fenêtre d'installation de Google Play prête, le bouton
     « Google Play » l'ouvre par-dessus la page ; sinon, le lien mène à la fiche. Chrome ne
     prévient que si la page déclare l'application (lien « manifest »). */
  let invite = null;
  addEventListener('beforeinstallprompt', (e) => {
    if (e.platforms?.includes('play')) invite = e;
  });
  addEventListener('appinstalled', () => { invite = null; });
  document.addEventListener('click', (e) => {
    const link = e.target.closest('a[href^="https://play.google.com/store/apps/details"]');
    if (!link || !invite) return;
    e.preventDefault();
    const event = invite;
    invite = null; // La fenêtre ne peut s'ouvrir qu'une fois.
    event.prompt().catch(() => location.assign(link.href));
  });

  /* Bouton « Partager » : le menu du téléphone, ou une copie du lien. */
  document.addEventListener('click', async (e) => {
    const button = e.target.closest('[data-partager]');
    if (!button) return;
    const text = button.dataset.partager;
    const url = new URL(button.dataset.adresse || location.pathname, location.origin).href;
    try {
      if (navigator.share) {
        await navigator.share({ text, url });
      } else {
        await navigator.clipboard.writeText(`${text} ${url}`);
        button.textContent = button.dataset.copie;
      }
    } catch { /* Partage refermé par la personne. */ }
  });

  /* Cadeau du Nouvel An (tools/cadeau/) : un bandeau en haut des pages des quatre applications,
     jusqu'au 10 janvier 2027 au soir, à l'heure de l'appareil. À retirer ensuite. */
  const app = location.pathname.match(/\/(pianova|lunavo|zapio|kleara)\//)?.[1];
  if (app && new Date() < new Date(2027, 0, 11)) {
    document.querySelectorAll('.cadeau').forEach((phrase) => { phrase.hidden = false; }); // Cartes au piano.
    const [page, texte] = {
      fr: ['/cadeau/', 'Cadeau du Nouvel An\u00a0: {app} Pro est gratuit jusqu’au 10 janvier'],
      en: ['/en/gift/', 'New Year gift: {app} Pro is free until January 10'],
      es: ['/es/regalo/', 'Regalo de Año Nuevo: {app} Pro gratis hasta el 10 de enero'],
      pt: ['/pt/presente/', 'Presente de Ano Novo: {app} Pro grátis até 10 de janeiro'],
    }[document.documentElement.lang.slice(0, 2)] ?? [];
    if (!page) return; // La page du cadeau n'existe pas dans cette langue.
    const bandeau = document.createElement('a');
    bandeau.className = 'bandeau';
    bandeau.href = page;
    bandeau.textContent = texte.replace('{app}', app[0].toUpperCase() + app.slice(1));
    bandeau.style.cssText = 'display:block;padding:12px 16px;text-align:center;text-wrap:balance;line-height:1.35;font-weight:700;color:#16301f;background:#ffe09a';
    document.querySelector('.top')?.before(bandeau);
  }
})();
