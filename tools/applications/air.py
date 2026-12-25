"""Pictures of the page that records a tune and sends it by a link (Pianova).

    python3 tools/applications/build.py --air    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

The wide one (1200 × 630) goes with the link: it speaks to the person who receives a tune. The tall
one (1000 × 1500) is to pin: it speaks to the person who will record one. Both are drawn like the
scene that the page shows while a tune plays (public/assets/outils/air.js). Texts: air.json.
"""
from __future__ import annotations

from defis import TALL, WIDE, document, text
from imprimer import esc

COLORS = ("#ff5a63", "#ff7a4d", "#ff9a3d", "#ffb83a", "#ffd83d", "#5ed674", "#3ed2a6", "#2fcfd9", "#4eb0f2", "#6f96ff", "#9a86ff", "#c27cff")
WHITES = (0, 2, 4, 5, 7, 9, 11)
NIGHT = "radial-gradient(120% 85% at 60% 105%, #33205f 0%, #161a44 45%, #070914 100%)"
# Key (middle C is 60), start and length in seconds. At 0, the note touches its key.
WIDE_TUNE = ((48, -0.6, 1.3), (55, -0.3, 1.1), (60, 0.5, 0.6), (64, -0.1, 0.4), (67, 0.75, 0.35),
             (76, -0.25, 0.65), (79, 0.6, 0.4), (84, 1.1, 0.5), (72, 1.35, 0.35), (81, 1.75, 0.35), (76, 1.95, 0.35), (79, 2.25, 0.6),
             (74, 2.45, 0.4), (83, 2.95, 0.5), (77, 3.0, 0.35), (72, 3.2, 0.75), (80, 3.65, 0.3), (76, 3.8, 0.6), (84, 3.75, 0.6))
TALL_TUNE = ((60, -0.5, 1.2), (67, -0.2, 0.6), (76, -0.3, 0.75), (64, 0.55, 0.4), (72, 0.7, 0.45), (79, 0.75, 0.6), (69, 1.0, 0.45),
             (83, 1.2, 0.5), (74, 1.4, 0.4), (62, 1.3, 0.6), (66, 1.65, 0.4), (81, 1.8, 0.35))


def scene(width: int, height: int, tall: int, first: int, whites: int, second: float, tune: tuple) -> str:
    """The keyboard and the notes that fall on it. second: how many pixels a note falls in one second."""
    size, top = width / whites, height - tall
    keys, rank = {}, 0
    for midi in range(first, first + whites // 7 * 12 + 12):
        white = midi % 12 in WHITES
        if rank >= whites:
            break
        keys[midi] = (white, rank * size, size) if white else (white, (rank - 0.3) * size, 0.6 * size)
        rank += white
    lit = {midi for midi, at, length in tune if at <= 0 < at + length}
    falling = ""
    for midi, at, length in tune:
        white, x, wide = keys[midi]
        thick = wide * (0.72 if white else 1)
        left, foot, head = x + (wide - thick) / 2, min(top, top - at * second), top - (at + length) * second
        box = f'x="{left:.1f}" y="{head:.1f}" width="{thick:.1f}" height="{foot - head:.1f}" rx="10"'
        falling += (f'<rect {box} fill="{COLORS[midi % 12]}" filter="url(#halo)" opacity="0.75"/><rect {box} fill="{COLORS[midi % 12]}"/>'
                    f'<rect x="{left + thick * 0.18:.1f}" y="{head + 6:.1f}" width="{thick * 0.15:.1f}" height="{foot - head - 12:.1f}" rx="4" fill="#fff" opacity="0.45"/>')
    drawn = ["", ""]
    for midi, (white, x, wide) in keys.items():
        fill = f"url(#n{midi % 12})" if midi in lit else "url(#blanche)" if white else "url(#noire)"
        drawn[not white] += f'<rect x="{x + 1:.1f}" y="{top - 8}" width="{wide - 2:.1f}" height="{(tall if white else tall * 0.61) + 8:.0f}" rx="8" fill="{fill}"/>'
    glow = "".join(f'<ellipse cx="{keys[m][1] + keys[m][2] / 2:.1f}" cy="{top}" rx="{size * 1.7:.0f}" ry="{size * 0.9:.0f}" fill="{COLORS[m % 12]}" filter="url(#large)" opacity="0.6"/>'
                   for m in sorted(lit))
    shades = "".join(f'<linearGradient id="n{i}" x2="0" y2="1"><stop stop-color="{c}"/><stop offset="1" stop-color="{"#fff" if i in WHITES else c}"/></linearGradient>'
                     for i, c in enumerate(COLORS))
    return f"""<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" aria-hidden="true"><defs>{shades}
<linearGradient id="blanche" x2="0" y2="1"><stop stop-color="#d9deea"/><stop offset="0.4" stop-color="#fff"/></linearGradient>
<linearGradient id="noire" x2="0" y2="1"><stop stop-color="#454b5e"/><stop offset="1" stop-color="#0c0e15"/></linearGradient>
<filter id="halo" x="-100%" y="-60%" width="300%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>
<filter id="large" x="-100%" y="-150%" width="300%" height="400%"><feGaussianBlur stdDeviation="22"/></filter></defs>
{falling}{glow}{drawn[0]}{drawn[1]}</svg>"""


def style(size: tuple[int, int], font: str) -> str:
    return f"""
@font-face {{ font-family: P; src: url("{font}"); }}
body {{ position: relative; width: {size[0]}px; height: {size[1]}px; background: {NIGHT}; color: #fff; }}
body > svg {{ position: absolute; left: 0; bottom: 0; }}
h1 {{ font: 700 84px/1.08 P; text-wrap: balance; color: #ffe3a6; }}"""


def wide(lang: str, t: dict, font: str) -> str:
    w, h = WIDE
    return document(lang, t["apercu"], style(WIDE, font) + """
div { position: absolute; left: 58px; top: 0; width: 700px; height: 372px; display: flex; flex-direction: column; justify-content: center; }
p { margin-top: 18px; font-size: 34px; font-weight: 600; line-height: 1.25; color: #e8e3f6; text-wrap: balance; }
""", f'{scene(w, h, 150, 48, 22, 112, WIDE_TUNE)}<div><h1>{text(t["apercu"])}</h1><p>{text(t["apercu_image"])}</p></div>')


def tall(lang: str, t: dict, font: str, icon: str, site: str) -> str:
    w, h = TALL
    steps = "".join(f"<li><b>{n}</b>{text(x)}</li>" for n, x in enumerate(t["affiche"], 1))
    return document(lang, t["h1"], style(TALL, font) + """
main { position: absolute; left: 60px; right: 60px; top: 62px; }
h1 { font-size: 104px; }
ol { gap: 16px; margin-top: 34px; }
li { display: flex; align-items: center; gap: 20px; font-size: 36px; font-weight: 600; line-height: 1.2; }
li b { flex: none; width: 58px; height: 58px; border-radius: 50%; display: grid; place-items: center; background: #d6336c; }
footer { position: absolute; left: 0; right: 0; bottom: 0; height: 132px; padding: 0 60px; display: flex; align-items: center; gap: 22px; background: #070914; font-size: 32px; font-weight: 700; }
footer img { width: 84px; height: 84px; border-radius: 19px; }
body > svg { bottom: 132px; }
""", f'{scene(w, 860, 230, 60, 14, 196, TALL_TUNE)}<main><h1>{text(t["h1"])}</h1><ol>{steps}</ol></main>'
     f'<footer><img src="{icon}" alt=""><p>{esc(site)}</p></footer>')
