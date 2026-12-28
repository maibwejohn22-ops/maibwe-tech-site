"""Vertical pictures (1000 × 1500): one sheet per song, with every note in colour, and one poster for
each thing to print or to send (the paper keyboard, the piano cards).

    python3 tools/applications/build.py --notes    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

Each song page shows its own sheet, to save, print or pin. Google Images and Pinterest prefer this
shape. The notes come from outils.json, the words around them from TEXTS and POSTERS below.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from imprimer import INK, SHIFT, chrome, esc

W, H = 1000, 1500
MARGIN = 60
# One colour per note. White letters can be read on all of them but the yellow one.
COLOURS = dict(C="#cf2f3d", D="#d05f00", E="#f7bd16", F="#2c8a3a", G="#008089", A="#3157c4", B="#8a37ad")
TEXTS = {
    "fr": dict(top="Piano facile", sub="Notes en do ré mi, main droite", middle="do du milieu", long="Pastille longue : on tient la note.",
               short="Petite pastille : plus vite.", low="grave", high="aigu", twice="2 fois", play="En ligne, la touche à jouer s’allume",
               alt="Notes faciles de « {} » au piano, en do ré mi : le clavier en couleurs et toutes les notes, ligne par ligne"),
    "en": dict(top="Easy piano", sub="Letter notes, right hand", middle="middle C", long="Long shape: hold the note.",
               short="Small shape: play it faster.", low="low", high="high", twice="twice", play="Online, the next key lights up",
               alt="{} easy piano notes with letters: a colour-coded keyboard and every note, line by line"),
    "es": dict(top="Piano fácil", sub="Notas en do re mi, mano derecha", middle="do central", long="Forma larga: mantén la nota.",
               short="Forma pequeña: más rápido.", low="grave", high="agudo", twice="2 veces", play="En línea, la tecla que toca se ilumina",
               alt="Notas fáciles de {} en piano, en do re mi: el teclado en colores y todas las notas, línea por línea"),
    "pt": dict(top="Piano fácil", sub="Notas em dó ré mi, mão direita", middle="dó central", long="Forma longa: segure a nota.",
               short="Forma pequena: mais rápido.", low="grave", high="agudo", twice="2 vezes", play="Online, a tecla da vez acende",
               alt="Notas fáceis de {} no piano, em dó ré mi: o teclado em cores e todas as notas, linha por linha"),
}
POSTERS = {
    "clavier": {
        "fr": dict(top="À imprimer", title="Clavier de piano à imprimer", sub="PDF gratuit, avec le nom des notes",
                   points=["Trois octaves à la taille d’un vrai piano", "Quatre airs faciles à jouer", "Une feuille d’exercice pour la classe"]),
        "en": dict(top="Printable", title="Printable piano keyboard", sub="Free PDF with note names",
                   points=["Three octaves, the size of a real piano", "Four easy songs to play", "A worksheet for the classroom"]),
        "es": dict(top="Para imprimir", title="Teclado de piano para imprimir", sub="PDF gratis, con el nombre de las notas",
                   points=["Tres octavas del tamaño de un piano real", "Cuatro canciones fáciles", "Una hoja de ejercicios para la clase"]),
        "pt": dict(top="Para imprimir", title="Teclado de piano para imprimir", sub="PDF grátis, com o nome das notas",
                   points=["Três oitavas do tamanho de um piano real", "Quatro músicas fáceis", "Uma folha de exercícios para a aula"]),
    },
    "anniversaire": {
        "fr": dict(top="Carte musicale gratuite", title="Carte d’anniversaire au piano", sub="Avec le prénom de la personne",
                   points=["Écrire le prénom", "Choisir un message", "Envoyer le lien par WhatsApp : la carte joue « Joyeux anniversaire »"]),
        "en": dict(top="Free musical card", title="Piano birthday card", sub="With their name on it",
                   points=["Type the name", "Pick a message", "Send the link on WhatsApp: the card plays Happy Birthday"]),
        "es": dict(top="Tarjeta musical gratis", title="Tarjeta de cumpleaños con piano", sub="Con el nombre de la persona",
                   points=["Escribe el nombre", "Elige un mensaje", "Envía el enlace por WhatsApp: la tarjeta toca «Cumpleaños feliz»"]),
        "pt": dict(top="Cartão musical grátis", title="Cartão de aniversário no piano", sub="Com o nome da pessoa",
                   points=["Escreva o nome", "Escolha uma mensagem", "Envie o link pelo WhatsApp: o cartão toca “Parabéns pra você”"]),
    },
    "nouvel-an": {
        "fr": dict(top="Carte musicale gratuite", title="Carte de bonne année au piano", sub="Avec le prénom de la personne",
                   points=["Écrire le prénom", "Choisir un message", "Envoyer le lien par WhatsApp : la carte s’ouvre en musique"]),
        "en": dict(top="Free musical card", title="Piano New Year card", sub="With their name on it",
                   points=["Type the name", "Pick a message", "Send the link on WhatsApp: the card opens with music"]),
        "es": dict(top="Tarjeta musical gratis", title="Tarjeta de Año Nuevo con piano", sub="Con el nombre de la persona",
                   points=["Escribe el nombre", "Elige un mensaje", "Envía el enlace por WhatsApp: la tarjeta se abre con música"]),
        "pt": dict(top="Cartão musical grátis", title="Cartão de Ano Novo no piano", sub="Com o nome da pessoa",
                   points=["Escreva o nome", "Escolha uma mensagem", "Envie o link pelo WhatsApp: o cartão abre com música"]),
    },
}
FREE = {"fr": "Gratuit, sans compte", "en": "Free, no account needed", "es": "Gratis y sin cuenta", "pt": "Grátis e sem conta"}
STYLE = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ width: {W}px; height: {H}px; overflow: hidden; padding: 58px {MARGIN}px 46px; display: flex; flex-direction: column; background: #fffdf8;
  color: {INK}; font-family: Inter, "Helvetica Neue", Arial, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.top {{ font-size: 30px; font-weight: 700; color: ACCENT; }}
h1 {{ line-height: 1.04; letter-spacing: -0.025em; font-weight: 800; margin-top: 8px; text-wrap: balance; }}
.sub {{ font-size: 34px; margin-top: 12px; color: #4b5165; }}
.piano {{ margin: 34px 0 30px; }}
.piano svg {{ display: block; }}
ol {{ list-style: none; flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: space-between; gap: 16px; }}
li p {{ font-size: 27px; line-height: 1.2; color: #4b5165; margin-bottom: 8px; }}
.row {{ display: flex; align-items: center; gap: 0.16em; }}
.row b {{ position: relative; flex: none; width: calc(var(--w) * 1em); height: calc(min(var(--w), 1) * 1em); display: flex; align-items: center; justify-content: center;
  color: #fff; background: var(--c); border-radius: 999px; }}
.row b span {{ font-size: calc(min(var(--w), 1) * var(--l) * 1em); }}
.row b.black {{ background: {INK}; border: 0.06em solid var(--c); }}
.row .run {{ position: relative; display: flex; align-items: center; gap: 0.16em; }}
.row .run b + b ~ i {{ border-top: 3px solid #b9bdca; padding-top: 4px; }}
.row i {{ position: absolute; left: 0; right: 0; top: 104%; text-align: center; font: 600 20px/1 Inter, Arial, sans-serif; color: #4b5165; }}
li.beside {{ display: flex; align-items: center; gap: 30px; }}
li.beside .row {{ flex: none; }}
li.beside p {{ order: 1; flex: 1; min-width: 330px; margin: 0; font-size: 26px; text-wrap: balance; }}
.row em {{ font: 700 27px/1 Inter, Arial, sans-serif; margin-left: 14px; white-space: nowrap; }}
.key {{ font-size: 25px; color: #4b5165; margin-top: 26px; }}
.foot {{ display: flex; align-items: center; gap: 24px; margin-top: 24px; padding-top: 24px; border-top: 3px solid #e6e0d2; }}
.foot img {{ width: 92px; height: 92px; border-radius: 21px; }}
.foot span {{ font-size: 29px; line-height: 1.3; }}
.foot strong {{ display: block; font-size: 35px; letter-spacing: -0.01em; }}
.photos {{ flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; }}
.photos img {{ display: block; width: 100%; border-radius: 26px; box-shadow: 0 18px 50px rgb(29 33 48 / .28); }}
.photos.papier {{ position: relative; }}
.photos.papier img {{ position: absolute; width: 720px; border-radius: 4px; }}
.photos.papier img:first-child {{ transform: translate(66px, -64px) rotate(5deg); }}
.photos.papier img:last-child {{ transform: translate(-46px, 40px) rotate(-4deg); }}
.points {{ flex: none; display: grid; gap: 20px; font-size: 36px; line-height: 1.25; font-weight: 600; }}
.points li {{ display: grid; grid-template-columns: 54px 1fr; gap: 20px; align-items: start; }}
.points i {{ display: grid; place-items: center; height: 50px; width: 50px; margin-top: -2px; border-radius: 50%; background: ACCENT; color: #fff; font: 700 27px/1 Inter, Arial, sans-serif; }}
"""
# The notes are as large as the page allows: their size is the font size of the list.
FIT = """<script>
const list = document.querySelector('ol');
const tooBig = () => list.scrollHeight > list.clientHeight || [...list.querySelectorAll('.row, .beside')].some((r) => r.scrollWidth > r.clientWidth);
for (let size = 104; size > 20 && (list.style.fontSize = size + 'px') && tooBig(); size--);
</script>"""


def tokens(line: str) -> list[tuple[str, float]]:
    return [(note, float(beats or 1)) for note, _, beats in (t.partition(":") for t in line.split())]


def white(note: str) -> int:
    """Its place among the white keys, counted from middle C (a black key: the white one on its left)."""
    return "CDEFGAB".index(note[0]) + 7 * (int(note[-1]) - 4)


def rows(notes: str, words: list[str]) -> list[list]:
    """[words, notes, times]: long lines are cut in the middle of their beats, repeats are written once."""
    out: list[list] = []
    for text, line in zip(words, notes.split(" | ")):
        parts, half = [tokens(line)], sum(b for _, b in tokens(line)) / 2
        if len(parts[0]) > 10:
            beats, cut = 0.0, 0
            while beats < half:
                beats += parts[0][cut][1]
                cut += 1
            parts = [parts[0][:cut], parts[0][cut:]]
        if len(parts) == 1 and out and out[-1][:2] == [text, parts[0]]:
            out[-1][2] += 1
        else:
            out += [[text if i == 0 else "", part, 1] for i, part in enumerate(parts)]
    return out


def keyboard(used: set[str], names: dict, marks: dict, middle: str) -> str:
    """The keys of the song and middle C, with a coloured dot on each key to play."""
    first = min(0, *(white(n) for n in used))
    last = max(7, *(white(n) + ("s" in n) for n in used))
    count, width, height = last - first + 1, W - 2 * MARGIN, 250
    key, short = width / count, height * 0.54  # short enough to leave room for « low » above a dot
    r = min(key * 0.4, 34)
    keys, black, dots = [], [], []

    def dot(note: str, cx: float, cy: float, r: float) -> None:
        ring = f' stroke="{COLOURS[note[0]]}" stroke-width="5"' if "s" in note else ""
        fill, ink = (INK, "#fff") if "s" in note else (COLOURS[note[0]], INK if note[0] == "E" else "#fff")
        text = names[note[0]] + ("♯" if "s" in note else "")
        dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{ring}/><text x="{cx:.1f}" y="{cy + r * 0.27:.1f}" '
                    f'font-size="{r * (0.76 if len(text) > 2 else 0.88 if len(text) == 2 else 1.1):.1f}" font-weight="700" fill="{ink}" text-anchor="middle">{text}</text>')
        if note in marks:
            dots.append(f'<text x="{cx:.1f}" y="{cy - r - 9:.1f}" font-size="{min(key * 0.25, 21):.1f}" font-weight="600" fill="{INK}" text-anchor="middle">{marks[note]}</text>')

    for i in range(count):
        x, w = i * key, first + i
        letter = "CDEFGAB"[w % 7]
        note = f"{letter}{4 + w // 7}"
        keys.append(f'<path d="M{x:.1f} 0v{height - 10}q0 10 10 10h{key - 20:.1f}q10 0 10-10V0z"/>')
        if note in used:
            dot(note, x + key / 2, height - r - 14, r)
        if i < count - 1 and letter not in "EB":
            sharp, b = f"{letter}s{note[-1]}", key * 0.58
            cx = x + key + SHIFT[letter] / 23.5 * key
            black.append(f'<path d="M{cx - b / 2:.1f} 0v{short - 7:.1f}q0 7 7 7h{b - 14:.1f}q7 0 7-7V0z"/>')
            if sharp in used:
                dot(sharp, cx, short - r - 6, min(r, b * 0.56))
    at = (0 - first) * key + key / 2
    return (f'<svg width="{width + 4}" height="{height + 44}" viewBox="-2 -2 {width + 4} {height + 44}"><g fill="#fff" stroke="{INK}" stroke-width="3">{"".join(keys)}</g>'
            f'<g fill="{INK}">{"".join(black)}</g>{"".join(dots)}<path d="M{at:.1f} {height + 5}l-8 11h16z" fill="{INK}"/>'
            f'<text x="{max(at, 74):.1f}" y="{height + 38}" font-size="22" fill="{INK}" text-anchor="middle">{esc(middle)}</text></svg>')


def sheet(lang: str, t: dict, title: str, notes: str, words: list[str], names: list[str], low: list[str], accent: str, icon: str, site: str) -> str:
    letters = dict(zip("CDEFGAB", names))
    lines = rows(notes, words)
    used = {n for _, line, _ in lines for n, _ in line}
    marks = {n: t["low"] for n in used if n in low or n[-1] == "3"} | ({"G5": t["high"]} if "G5" in used else {})
    every = [b for _, line, _ in lines for _, b in line]
    beat = max(set(every), key=every.count)
    # Many lines: the words stand beside the notes, not above them, so that the notes stay large.
    beside = ' class="beside"' if len(lines) > 6 and all(text for text, _, _ in lines) else ""
    out = []
    for text, line, times in lines:
        chips = []
        for note, b in line:
            sharp = "s" in note
            name = letters[note[0]] + "♯" * sharp
            wide = 1.75 if b >= 2 * beat else 0.8 if b <= beat / 2 else 1  # long, short or usual
            letter = {1: 0.54, 2: 0.42, 3: 0.37}.get(len(name), 0.33)
            ink = f";color:{INK}" if note[0] == "E" and not sharp else ""
            chip = f'<b{" class=black" if sharp else ""} style="--w:{wide};--l:{letter};--c:{COLOURS[note[0]]}{ink}"><span>{name}</span></b>'
            mark = marks.get(note, "")
            if chips and mark and chips[-1][0] == mark:  # Neighbours share one mark.
                chips[-1][1] += chip
            else:
                chips.append([mark, chip])
        row = "".join(f'<span class="run">{notes}<i>{mark}</i></span>' if mark else notes for mark, notes in chips)
        again = f"<em>{esc(t['twice'])}</em>" if times > 1 else ""
        space = ' style="padding-bottom:32px"' if any(mark for mark, _ in chips) else ""
        out.append(f"<li{beside}{space}>" + (f"<p>{esc(text)}</p>" if text else "") + f'<div class="row">{row}{again}</div></li>')
    legend = " ".join([t["long"]] * any(b >= 2 * beat for b in every) + [t["short"]] * any(b <= beat / 2 for b in every))
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(title)}</title><style>{STYLE.replace("ACCENT", accent)}</style></head><body>'
            f'<p class="top">{esc(t["top"])}</p><h1 style="font-size:{82 if len(title) <= 20 else 70}px">{esc(title)}</h1><p class="sub">{esc(t["sub"])}</p>'
            f'<div class="piano">{keyboard(used, letters, marks, t["middle"])}</div><ol>{"".join(out)}</ol><p class="key">{esc(legend)}</p>'
            f'<div class="foot"><img src="{icon}" alt=""><span>{esc(t["play"])}<strong>{esc(site)}</strong></span></div>{FIT}</body></html>')


def poster(lang: str, t: dict, pictures: list[str], accent: str, icon: str, foot: str, site: str) -> str:
    """One picture as it is, or two sheets of paper lying one on the other. A tick or a number starts each point."""
    paper = len(pictures) > 1
    # French spaces: a line never starts with « : » or « » ».
    texts = [re.sub(r"(?<=«) | (?=[»:])", "\u00a0", text) for text in t["points"]]
    points = "".join(f"<li><i>{'✓' if paper else n}</i><span>{esc(text)}</span></li>" for n, text in enumerate(texts, 1))
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(t["title"])}</title><style>{STYLE.replace("ACCENT", accent)}</style></head><body>'
            f'<p class="top">{esc(t["top"])}</p><h1 style="font-size:88px">{esc(t["title"])}</h1><p class="sub">{esc(t["sub"])}</p>'
            f'<div class="photos{" papier" if paper else ""}">{"".join(f"""<img src="{src}" alt="">""" for src in pictures)}</div><ul class="points" style="list-style:none">{points}</ul>'
            f'<div class="foot"><img src="{icon}" alt=""><span>{esc(foot)}<strong>{esc(site)}</strong></span></div></body></html>')


def picture(page: str, target: Path, size: tuple[int, int] = (W, H)) -> None:
    """Photograph the page with Chrome, twice as large, then reduce it."""
    from PIL import Image
    w, h = size
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        source, shot = Path(folder) / "feuille.html", Path(folder) / "feuille.png"
        source.write_text(page, encoding="utf-8")
        # The window is taller than the page: Chrome keeps a strip of it for itself.
        subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={folder}/profil",
                        f"--window-size={w},{h + 200}", "--force-device-scale-factor=2", f"--screenshot={shot}", source.as_uri()],
                       check=True, capture_output=True, timeout=60)
        im = Image.open(shot).convert("RGB").crop((0, 0, 2 * w, 2 * h)).resize(size, Image.LANCZOS)
        im.save(target, quality=86, optimize=True, progressive=True)
