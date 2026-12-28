/* Un air joué au piano en ligne, écrit dans un lien (pages créées par tools/applications/build.py). Sans dépendance ni
   suivi. Ce qui suit le « # » d'un lien reste dans le navigateur : l'air n'est jamais envoyé au site. Chaque note tient
   en trois signes, des lettres et des chiffres seulement : les messageries coupent les liens aux autres signes. */
const Airs = (() => {
  'use strict';

  const SIGNS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';
  const MOST = 400; // Notes, soit un lien d'environ 1 200 signes.
  const LOWEST = 21; // Première des 88 touches.
  /* Attente depuis la note d'avant : de 10 en 10 ms jusqu'à 0,2 s, puis 4 % de plus à chaque pas, jusqu'à 5 s. */
  const WAITS = Array.from({ length: 104 }, (_, i) => (i <= 20 ? 10 * i : 200 * 25 ** ((i - 20) / 83)));
  /* Durée de la note : de 0,05 s à 6 s. */
  const LENGTHS = Array.from({ length: 26 }, (_, i) => 50 * 120 ** (i / 25));
  const CODES = 88 * WAITS.length * LENGTHS.length; // Un peu moins que 62 × 62 × 62.

  const nearest = (list, value) => list.reduce((best, x, i) => (Math.abs(x - value) < Math.abs(list[best] - value) ? i : best), 0);
  /* Dernier signe du lien : il dit si le lien est arrivé entier. */
  const check = (codes) => SIGNS[codes.reduce((sum, code, i) => (sum + code * (i + 1)) % 61, 0)];

  /* notes : { midi, at, length }, dans l'ordre, en millisecondes. Un silence plus long que « longest » est raccourci. */
  function encode(notes, longest = 5000) {
    let before = notes[0].at;
    let late = 0; // Ce que les arrondis ont fait perdre ou gagner, rattrapé à la note suivante.
    const codes = notes.slice(0, MOST).map(({ midi, at, length }) => {
      const wait = Math.min(at - before, longest) + late;
      const step = nearest(WAITS, wait);
      late = wait - WAITS[step];
      before = at;
      return ((midi - LOWEST) * WAITS.length + step) * LENGTHS.length + nearest(LENGTHS, length);
    });
    return codes.map((code) => SIGNS[Math.floor(code / 3844)] + SIGNS[Math.floor(code / 62) % 62] + SIGNS[code % 62]).join('') + check(codes);
  }

  /* Les notes du lien, ou null si le lien est coupé ou abîmé. */
  function decode(text) {
    if (!/^[0-9A-Za-z]+$/.test(text) || text.length < 4 || text.length > 3 * MOST + 1 || text.length % 3 !== 1) return null;
    const codes = text.slice(0, -1).match(/.../g).map((three) => [...three].reduce((code, sign) => code * 62 + SIGNS.indexOf(sign), 0));
    if (check(codes) !== text.at(-1) || codes.some((code) => code >= CODES)) return null;
    let at = 0;
    const notes = codes.map((code) => {
      const step = Math.floor(code / LENGTHS.length);
      at += WAITS[step % WAITS.length];
      return { midi: LOWEST + Math.floor(step / WAITS.length), at, length: LENGTHS[code % LENGTHS.length] };
    });
    /* Une corde frappée de nouveau arrête sa note d'avant. */
    notes.forEach((note, i) => {
      const again = notes.slice(i + 1).find((next) => next.midi === note.midi);
      if (again) note.length = Math.min(note.length, Math.max(again.at - note.at, 50));
    });
    return notes;
  }

  /* Ce que la personne joue sur le clavier de la page. piano.js annonce chaque touche enfoncée ou relâchée. */
  function recorder(keyboard) {
    const held = new Map();
    let notes = null; // null : on n'enregistre pas.
    keyboard.addEventListener('note', ({ detail: { midi, on } }) => {
      if (on && notes && notes.length < MOST) {
        const note = { midi, at: performance.now(), length: 0 };
        held.set(midi, note);
        notes.push(note);
      } else if (!on && held.has(midi)) {
        const note = held.get(midi);
        note.length = performance.now() - note.at;
        held.delete(midi);
      }
    });
    return {
      start() {
        held.clear();
        notes = [];
      },
      /* Une note encore tenue sonne au moins une seconde. */
      stop() {
        const taken = notes ?? [];
        held.forEach((note) => { note.length = Math.max(performance.now() - note.at, 1000); });
        held.clear();
        notes = null;
        return taken;
      },
      get full() { return notes?.length === MOST; },
      get count() { return notes?.length ?? 0; },
    };
  }

  /* Pages des morceaux : un morceau joué jusqu'au bout s'envoie tel que la personne vient de le jouer, sans ses
     longues hésitations. */
  document.addEventListener('DOMContentLoaded', () => {
    const send = document.getElementById('envoyer');
    if (!send) return;
    const keyboard = document.getElementById('clavier');
    const page = send.href;
    keyboard.addEventListener('note', ({ detail: { on, step } }) => { if (on && step === 0) take.start(); }); // Avant celui de take.
    const take = recorder(keyboard);
    keyboard.addEventListener('fini', () => { send.href = `${page}#essai&air=${encode(take.stop(), 1500)}`; });
  });

  return { encode, decode, recorder, MOST };
})();
