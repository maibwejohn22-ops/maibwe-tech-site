"""White noise for babies: the five rules as a picture (Lunavo).

    python3 tools/applications/build.py --bebe    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

The bedroom shows the first three rules without a word: the phone two metres from the crib, its volume
low, thirty minutes on the timer. It serves the tall picture (1000 × 1500), to put up in the bedroom or
to send, and the wide one (1200 × 630) that goes with the link. The crib holds the baby on their back in a
sleeping bag, and nothing else. Texts: « regles » of the page « baby » in outils.json, es.json and pt.json.
"""
from __future__ import annotations

import math

from defis import TALL, WIDE, document, text
from imprimer import esc
from sommeil import MOON, NIGHT, PALE

NAVY, WOOD, SHADE, SKIN = "#12133d", "#c9a27c", "#a67f5b", "#e2b18f"


def number(n: int, x: float, y: float, r: float = 30) -> str:
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{MOON}"/>'
            f'<text x="{x}" y="{y + r * 0.37:.1f}" text-anchor="middle" font-size="{r * 1.1:.0f}" font-weight="800" fill="{NAVY}">{n}</text>')


def window(x: float, y: float) -> str:
    """The moon and a few stars."""
    stars = "".join(f'<circle cx="{x + a}" cy="{y + b}" r="{r}" fill="#fff"/>'
                    for a, b, r in ((26, 34, 3), (66, 62, 2.4), (34, 138, 2.8), (76, 116, 2.2), (166, 120, 3.2), (128, 150, 2.2)))
    return (f'<rect x="{x}" y="{y}" width="196" height="176" rx="14" fill="#1a1f55" stroke="#565ca0" stroke-width="9"/>{stars}'
            f'<path d="M{x + 146} {y + 17} a26 26 0 1 0 15 42 a22 22 0 1 1 -15 -42z" fill="{MOON}"/>'
            f'<path d="M{x + 98} {y} V{y + 176} M{x} {y + 88} H{x + 196}" stroke="#565ca0" stroke-width="7"/>')


def crib(x: float, floor: float) -> str:
    """x: its left side. The baby lies behind the bars."""
    w, top, bed = 430, floor - 250, floor - 104
    bars = "".join(f'<rect x="{x + 34 + i * 44}" y="{top + 58}" width="9" height="{floor - 40 - top - 58}" rx="4.5" fill="{WOOD}"/>' for i in range(9))
    line = 'fill="none" stroke-width="4" stroke-linecap="round"'
    face = (f'<circle r="41" fill="{SKIN}"/><path d="M-41 -4 a41 41 0 0 1 82 0 q-16 -23 -41 -23 t-41 23z" fill="#5a3a2a"/>'
            f'<path d="M-20 1 q6 6 12 0 M8 1 q6 6 12 0" stroke="#5a3a2a" {line}/><path d="M-6 17 q6 6 12 0" stroke="#a5583f" {line}/>')
    baby = (f'<path d="M{x + 142} {bed - 4} q4 -52 62 -52 h116 q58 0 58 52z" fill="#8f9bff"/>'
            f'<path d="M{x + 206} {bed - 55} q12 27 0 51" stroke="#6d79e6" {line}/>'
            f'<g transform="translate({x + 104} {bed - 41}) rotate(-62)">{face}</g>')
    posts = "".join(f'<rect x="{a}" y="{top}" width="26" height="{floor - top}" rx="12" fill="{WOOD}"/><circle cx="{a + 13}" cy="{top - 4}" r="17" fill="{WOOD}"/>'
                    for a in (x, x + w - 26))
    return (f'<rect x="{x + 14}" y="{bed - 4}" width="{w - 28}" height="38" rx="9" fill="#eef0ff"/>{baby}'
            f'<rect x="{x + 10}" y="{bed + 34}" width="{w - 20}" height="16" fill="{SHADE}"/>{bars}'
            f'<rect x="{x + 6}" y="{top + 40}" width="{w - 12}" height="20" rx="10" fill="{WOOD}"/>'
            f'<rect x="{x + 6}" y="{floor - 48}" width="{w - 12}" height="18" rx="9" fill="{WOOD}"/>{posts}')


def corner(x: float, floor: float) -> str:
    """The chest of drawers, the phone with its screen off, its low volume and its timer."""
    top = floor - 178
    drawers = "".join(f'<rect x="{x + 16}" y="{top + 30 + 68 * i}" width="228" height="56" rx="8" fill="{SHADE}"/>'
                      f'<rect x="{x + 108}" y="{top + 54 + 68 * i}" width="44" height="8" rx="4" fill="#6f5139"/>' for i in range(2))
    phone = (f'<rect x="{x + 42}" y="{top - 122}" width="64" height="122" rx="12" fill="#0b0d22" stroke="#7d84c9" stroke-width="5"/>'
             f'<path d="M{x + 26} {top - 80} q-13 19 0 38" fill="none" stroke="{MOON}" stroke-width="7" stroke-linecap="round"/>'
             f'<path d="M{x + 8} {top - 96} q-24 35 0 70 M{x - 11} {top - 112} q-35 51 0 102" fill="none" stroke="#fff" stroke-opacity="0.16" stroke-width="7" stroke-linecap="round"/>')
    cx, cy, r = x + 188, top - 62, 44
    a = math.pi / 2  # 30 minutes: half of the dial, from noon to six o'clock
    clock = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#262b66" stroke="{MOON}" stroke-width="6"/>'
             f'<path d="M{cx} {cy} V{cy - r + 9} A{r - 9} {r - 9} 0 0 1 {cx + (r - 9) * math.cos(a):.1f} {cy + (r - 9) * math.sin(a):.1f}z" fill="{MOON}"/>')
    return (f'<rect x="{x}" y="{top}" width="260" height="178" rx="12" fill="{WOOD}"/>{drawers}'
            f'<rect x="{x - 10}" y="{top - 4}" width="280" height="20" rx="8" fill="#ddb892"/>{phone}{clock}'
            f'<text x="{cx}" y="{cy - r - 18}" text-anchor="middle" font-size="31" font-weight="800" fill="#fff">30 min</text>')


def room(width: int, height: int) -> str:
    """1120 × 420, the crib on the left and the phone on the right."""
    floor = 396
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 1120 420" font-family="Inter, Arial, sans-serif" aria-hidden="true">'
            f'<path d="M0 {floor} H1120" stroke="#6a70b8" stroke-width="5" stroke-linecap="round"/>{window(520, 6)}{crib(14, floor)}{corner(836, floor)}'
            f'<path d="M474 {floor - 54} H808 M492 {floor - 70} L474 {floor - 54} L492 {floor - 38} M790 {floor - 70} L808 {floor - 54} L790 {floor - 38}" '
            f'fill="none" stroke="{MOON}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="586" y="{floor - 86}" width="112" height="62" rx="31" fill="{NAVY}"/>'
            f'<text x="642" y="{floor - 41}" text-anchor="middle" font-size="38" font-weight="800" fill="#fff">2 m</text>'
            f'{number(1, 642, floor - 116)}{number(2, 812, 74)}{number(3, 1024, 32)}</svg>')


def wide(lang: str, title: str, icon: str, site: str) -> str:
    return document(lang, title, f"""
body {{ position: relative; width: {WIDE[0]}px; height: {WIDE[1]}px; background: {NIGHT}; color: #fff; }}
header {{ display: flex; align-items: center; gap: 24px; padding: 30px 40px 0; }}
img {{ width: 92px; height: 92px; border-radius: 21px; }}
h1 {{ font-size: 62px; line-height: 1.05; letter-spacing: -0.03em; }}
p {{ margin-top: 6px; font-size: 25px; font-weight: 700; color: {PALE}; }}
svg {{ position: absolute; left: 40px; top: 176px; }}
""", f'<header><img src="{icon}" alt=""><div><h1>{text(title)}</h1><p>{esc(site)}</p></div></header>{room(1120, 420)}')


def tall(lang: str, title: str, rules: list[list[str]], icon: str, site: str) -> str:
    items = "".join(f"<li><b>{n}</b><div><h2>{text(name)}</h2><p>{text(rule)}</p></div></li>" for n, (name, rule) in enumerate(rules, 1))
    return document(lang, title, f"""
body {{ position: relative; width: {TALL[0]}px; height: {TALL[1]}px; background: {NIGHT}; color: #fff; }}
main {{ padding: 48px 50px 0; }}
h1 {{ font-size: 70px; line-height: 1.04; letter-spacing: -0.03em; text-wrap: balance; }}
svg {{ display: block; margin: 26px 0 28px; }}
ol {{ gap: 13px; }}
li {{ display: grid; grid-template-columns: 62px 1fr; gap: 22px; align-items: center; padding: 14px 24px 14px 20px; border-radius: 24px; background: rgba(255, 255, 255, 0.1); }}
li b {{ display: grid; place-items: center; width: 62px; height: 62px; border-radius: 50%; background: {MOON}; color: {NAVY}; font-size: 34px; }}
h2 {{ font-size: 34px; line-height: 1.15; letter-spacing: -0.015em; }}
li p {{ margin-top: 4px; font-size: 26px; line-height: 1.28; color: {PALE}; text-wrap: pretty; }}
footer {{ position: absolute; left: 50px; right: 50px; bottom: 34px; display: flex; align-items: center; gap: 20px; font-size: 30px; font-weight: 700; }}
footer img {{ width: 76px; height: 76px; border-radius: 17px; }}
""", f'<main><h1>{text(title)}</h1>{room(900, 338)}<ol>{items}</ol></main><footer><img src="{icon}" alt="">{esc(site)}</footer>')
