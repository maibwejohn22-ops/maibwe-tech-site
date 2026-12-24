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
})();
