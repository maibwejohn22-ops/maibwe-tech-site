/* Page à envoyer à un proche pour recommander une application (tools/amis/build.py). Les liens
   WhatsApp marchent sans ce fichier ; il ajoute « Autre application », « Copier » et la vidéo à
   mettre dans un statut. Rien n'est envoyé ni compté : « Merci ! » reste dans ce navigateur. */
(() => {
  'use strict';
  const $$ = (s, dans = document) => [...dans.querySelectorAll(s)];
  const CLE = 'amis';

  /* Une ligne qui a une date de fin (le cadeau du Nouvel An) disparaît ce jour-là, à l'heure de l'appareil. */
  for (const e of $$('[data-fin]')) if (Date.now() >= new Date(`${e.dataset.fin}T00:00`)) e.remove();

  let partis = [];
  try { partis = JSON.parse(localStorage.getItem(CLE)) || []; } catch { /* Stockage refusé par le navigateur. */ }
  const merci = (ligne) => {
    if (ligne.querySelector('.merci')) return;
    const mot = document.createElement('span');
    mot.className = 'merci';
    mot.textContent = document.querySelector('main').dataset.merci;
    ligne.querySelector('.pour').after(' ', mot);
  };
  const parti = (bouton) => {
    const ligne = bouton.closest('.qui li');
    merci(ligne);
    partis = [...new Set([...partis, ligne.dataset.cle])];
    try { localStorage.setItem(CLE, JSON.stringify(partis)); } catch { /* Idem. */ }
  };
  for (const ligne of $$('.qui li')) if (partis.includes(ligne.dataset.cle)) merci(ligne);

  /* Les boutons qui ont besoin de JavaScript n'apparaissent que si le navigateur sait les faire. */
  for (const b of $$('[data-action="partager"]')) b.hidden = !navigator.share;
  for (const b of $$('[data-action="copier"]')) b.hidden = !navigator.clipboard;

  document.addEventListener('click', async (e) => {
    const bouton = e.target.closest('.envoi a, .envoi button');
    if (!bouton) return;
    const texte = bouton.parentElement.dataset.texte;
    const action = bouton.dataset.action;
    if (!action) return parti(bouton); // Un lien s'ouvre tout seul.
    try {
      if (action === 'partager') {
        await navigator.share({ text: texte });
      } else {
        await navigator.clipboard.writeText(texte);
        const avant = bouton.textContent;
        bouton.textContent = bouton.dataset.copie;
        setTimeout(() => { bouton.textContent = avant; }, 2500);
      }
      parti(bouton);
    } catch { /* Partage refermé par la personne. */ }
  });

  /* L'image d'une vidéo devient la vidéo, avec ses boutons, au premier toucher. */
  for (const lien of $$('.voir')) {
    lien.addEventListener('click', (e) => {
      e.preventDefault();
      const v = document.createElement('video');
      Object.assign(v, { src: lien.href, controls: true, playsInline: true });
      v.setAttribute('aria-label', lien.getAttribute('aria-label'));
      lien.replaceWith(v);
      v.focus();
      v.play().catch(() => { /* La personne touche le bouton de lecture. */ });
    });
  }

  /* Vidéo pour un statut : un premier toucher la charge, un deuxième ouvre le menu de partage du
     téléphone. Il en faut deux : le navigateur n'ouvre ce menu que juste après un toucher, et la
     vidéo peut mettre du temps à arriver. */
  const essai = new File([''], 'video.mp4', { type: 'video/mp4' });
  const sait = !!navigator.canShare?.({ files: [essai] });
  for (const b of $$('[data-video]')) {
    b.hidden = !sait;
    let video = null;
    const debut = b.textContent;
    b.addEventListener('click', async () => {
      if (video) {
        try { await navigator.share({ files: [video], text: b.dataset.texte }); } catch { /* Refermé. */ }
        return;
      }
      b.disabled = true;
      b.textContent = b.dataset.attente;
      try {
        const r = await fetch(b.dataset.video);
        if (!r.ok) throw new Error(r.status);
        video = new File([await r.blob()], b.dataset.video.split('/').pop(), { type: 'video/mp4' });
        b.textContent = b.dataset.pret;
      } catch {
        b.textContent = debut; // Réseau coupé : le bouton redevient comme avant, on peut le toucher encore.
      }
      b.disabled = false;
    });
  }
})();
