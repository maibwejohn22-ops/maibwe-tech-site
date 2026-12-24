/* Défi de 31 jours : les cases cochées restent sur l'appareil, et le rappel s'ouvre dans Google
   Agenda à la bonne date. Rien n'est envoyé. */
(() => {
  'use strict';

  const t = JSON.parse(document.getElementById('textes').textContent);
  const cases = [...document.querySelectorAll('.jours input')];
  const [avance, etat, suite, effacer, rappel] = ['avance', 'etat', 'suite', 'effacer', 'rappel'].map((id) => document.getElementById(id));
  const cle = `defi-${t.app}`;

  /* En navigation privée, certains navigateurs refusent le stockage : les cases marchent quand même. */
  function lire() {
    try { return JSON.parse(localStorage.getItem(cle)) || []; } catch { return []; }
  }
  function garder() {
    try { localStorage.setItem(cle, JSON.stringify(cases.flatMap((c, i) => (c.checked ? [i + 1] : [])))); } catch { /* Voir plus haut. */ }
  }

  function montrer() {
    const faits = cases.filter((c) => c.checked).length;
    const prochain = cases.findIndex((c) => !c.checked) + 1;
    avance.value = faits;
    etat.textContent = !faits ? t.debut : !prochain ? t.fini : faits === 1 ? t.avance_un : t.avance.replace('{n}', faits);
    suite.hidden = !faits || !prochain;
    suite.href = `#jour-${prochain}`;
    suite.textContent = t.suite.replace('{n}', prochain);
    effacer.hidden = !faits;
  }

  const faits = lire();
  cases.forEach((c, i) => { c.checked = faits.includes(i + 1); });
  montrer();

  document.addEventListener('change', (e) => {
    if (!cases.includes(e.target)) return;
    garder();
    montrer();
  });
  effacer.addEventListener('click', () => {
    if (!confirm(t.effacer_question)) return;
    cases.forEach((c) => { c.checked = false; });
    garder();
    montrer();
  });

  /* Le rappel commence le 1er janvier dans les derniers jours de décembre, demain sinon ; à 19 h, à
     l'heure de l'appareil, et la personne peut changer l'heure dans son agenda. */
  const jour = new Date();
  const debut = jour.getMonth() === 11 && jour.getDate() > 20
    ? new Date(jour.getFullYear() + 1, 0, 1, 19)
    : new Date(jour.getFullYear(), jour.getMonth(), jour.getDate() + 1, 19);
  const date = (d) => [d.getFullYear(), d.getMonth() + 1, d.getDate(), 'T', d.getHours(), d.getMinutes(), 0]
    .map((x) => String(x).padStart(x === 'T' ? 1 : 2, '0')).join('');
  rappel.href += `&dates=${date(debut)}/${date(new Date(debut.getTime() + 10 * 60 * 1000))}`;
})();
