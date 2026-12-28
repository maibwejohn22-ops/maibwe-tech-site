"""The pictures of the online scanner (Pagelo): two photos of a homework, to try the scanner with, and
its posters.

    python3 tools/applications/build.py --scan    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

Nobody handed in this homework: it is drawn here, one pen stroke at a time, and only with figures, so that
it reads the same in every language. Texts of the posters: « affiche » in scan.json.
"""
from __future__ import annotations

import math
import random

from defis import TALL, document, text
from imprimer import esc

SIZE = (1200, 1600)
PAPER = (840, 1188)  # An A4 sheet, four points for a millimetre.
SQUARE = 20  # The squares of the exercise book, 5 mm.
PEN, RED = "#27438f", "#c23a43"

# Each sign: its width, then its strokes, in a box 10 wide and 20 high whose foot is the line.
SIGNS = {
    "0": (9, [[(5, 1), (1.6, 5), (1.4, 14), (4.6, 19), (7.6, 14), (7.8, 6), (5.4, 1.2)]]),
    "1": (7, [[(1.4, 5.6), (4.8, 1), (4.4, 19)]]),
    "2": (9, [[(1.4, 5), (4, 1), (7.4, 3.4), (6.6, 8.6), (1.2, 18.8), (8.4, 18.4)]]),
    "3": (9, [[(1.6, 2.6), (5, 1), (7.4, 4), (4, 9), (7.8, 13), (5.4, 18.8), (1.2, 17)]]),
    "4": (10, [[(6, 1), (1, 12.6), (9, 12.2)], [(6.6, 7.6), (6.2, 19.4)]]),
    "5": (9, [[(7.6, 1.4), (2.4, 1.4), (1.8, 9), (5.6, 8.2), (7.8, 13), (5.4, 18.4), (1.2, 17.6)]]),
    "6": (9, [[(6.6, 1), (2.4, 8), (1.6, 15), (4.6, 19), (7.8, 15), (6, 10.4), (1.9, 13)]]),
    "8": (9, [[(6.8, 3.6), (4, 1), (2, 4.6), (7.4, 13), (5, 19), (1.6, 15.4), (6.8, 6), (6.8, 3.6)]]),
    "9": (9, [[(7.4, 5), (4.4, 1), (1.6, 5.4), (4.4, 9.6), (7.4, 5), (6.6, 19)]]),
    "x": (10, [[(1.6, 9), (8, 18.8)], [(8.4, 9), (1.2, 19)]]),
    "y": (10, [[(1.6, 9), (4.8, 15.6)], [(8.6, 8.8), (2.4, 25)]]),
    "a": (10, [[(7.6, 10.4), (3.6, 9), (1.4, 14.4), (3.8, 18.8), (7.4, 14), (7.8, 9.4), (7.6, 16.8), (9.4, 18.6)]]),
    "b": (9, [[(2, 0.6), (1.8, 18.4), (5.6, 18.8), (7.8, 13.8), (5, 9.8), (1.9, 13)]]),
    "c": (9, [[(7.4, 10.6), (3.8, 9), (1.4, 14), (4, 18.8), (7.8, 17)]]),
    "√": (12, [[(0.6, 11.4), (3, 10), (5.4, 19), (10, 0.4)]]),
    "=": (11, [[(1.4, 10), (9, 9.6)], [(1.6, 14.4), (9.2, 14)]]),
    "+": (11, [[(5, 7), (5, 16.6)], [(0.8, 12), (9.4, 11.6)]]),
    "-": (10, [[(1, 12), (8.4, 11.6)]]),
    "?": (9, [[(1.6, 4.6), (4.6, 1), (7.6, 4.6), (4.6, 9.6), (4.4, 13.6)], [(4.4, 18.4), (4.5, 18.8)]]),
    ")": (7, [[(1.4, 0), (5, 9), (1.8, 20)]]),
    "²": (7, [[(1, 0), (3, -2.4), (5, -0.6), (0.8, 6), (5.6, 5.8)]]),
    " ": (8, []),
}


def smooth(points: list[tuple[float, float]]) -> str:
    """A path that goes through every point without a corner (Catmull and Rom)."""
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    around = [points[0], *points, points[-1]]
    for (ax, ay), (bx, by), (cx, cy), (dx, dy) in zip(around, around[1:], around[2:], around[3:]):
        d += f"C{bx + (cx - ax) / 6:.1f} {by + (cy - ay) / 6:.1f} {cx - (dx - bx) / 6:.1f} {cy - (dy - by) / 6:.1f} {cx:.1f} {cy:.1f}"
    return d


class Hand:
    """Writes and draws on a sheet with a hand that trembles a little, always in the same way."""

    def __init__(self, seed: int) -> None:
        self.dice, self.marks = random.Random(seed), ""

    def stroke(self, points: list[tuple[float, float]], shake: float = 0.0, color: str = PEN, width: float = 3.4) -> None:
        at = [(x + self.dice.gauss(0, shake), y + self.dice.gauss(0, shake)) for x, y in points]
        self.marks += f'<path d="{smooth(at)}" stroke="{color}" stroke-width="{width}"/>'

    def write(self, words: str, x: float, line: int, size: float = 1.9, color: str = PEN) -> float:
        """« line »: the line of squares the words stand on. Returns where the next word can start."""
        for sign in words:
            wide, strokes = SIGNS[sign]
            rise, tall = self.dice.gauss(0, 0.8), size * self.dice.uniform(0.95, 1.05)
            for points in strokes:
                self.stroke([(x + size * px, line * SQUARE - (20 - py) * tall + rise) for px, py in points], 0.35, color)
            x += size * wide * self.dice.uniform(0.98, 1.08)
        return x

    def line(self, a: tuple[float, float], b: tuple[float, float], color: str = PEN, width: float = 3.0) -> None:
        self.stroke([(a[0] + (b[0] - a[0]) * n / 4, a[1] + (b[1] - a[1]) * n / 4) for n in range(5)], 0.7, color, width)

    def arrow(self, a: tuple[float, float], b: tuple[float, float]) -> None:
        self.line(a, b)
        way = math.atan2(b[1] - a[1], b[0] - a[0])
        for side in (-0.45, 0.45):
            self.line((b[0] - 17 * math.cos(way + side), b[1] - 17 * math.sin(way + side)), b)


def curve() -> str:
    """The first page: a table of values and the curve that goes with it."""
    hand, x0, y0, unit = Hand(4), 260, 41 * SQUARE, 4 * SQUARE
    hand.write("1)", 90, 8, color=RED)
    hand.write("y = x² - 4x + 3", 150, 8, 2.3)
    values = [(x, x * x - 4 * x + 3) for x in range(5)]
    for n, words in enumerate(["x", *(str(x) for x, _ in values)]):
        hand.write(words, 168 + 90 * n, 13)
    for n, words in enumerate(["y", *(str(y) for _, y in values)]):
        hand.write(words, (152 if words.startswith("-") else 168) + 90 * n, 16)
    hand.line((140, 14 * SQUARE), (690, 14 * SQUARE))
    hand.line((225, 11 * SQUARE), (225, 17 * SQUARE))
    hand.arrow((x0 - 70, y0), (x0 + 5.4 * unit, y0))
    hand.arrow((x0, y0 + 2.2 * unit), (x0, y0 - 4.6 * unit))
    for n in range(1, 5):
        hand.line((x0 + n * unit, y0 - 8), (x0 + n * unit, y0 + 8))
        hand.write(str(n), x0 + n * unit + {1: -30, 3: 14}.get(n, -7), 43, 1.2)  # Beside the curve, not on it.
        hand.line((x0 - 8, y0 - n * unit), (x0 + 8, y0 - n * unit))
        hand.write(str(n), x0 - 32, 41 - 4 * n, 1.2)
    hand.stroke([(x0 + x * unit, y0 - (x * x - 4 * x + 3) * unit) for x in [n / 5 for n in range(-1, 22)]], 0.5, RED, 4)
    for x, y in values:
        hand.marks += f'<circle cx="{x0 + x * unit}" cy="{y0 - y * unit}" r="6.5" fill="{PEN}" stroke="none"/>'
    hand.write("x = 1", 480, 52)
    hand.write("x = 3", 620, 52)
    hand.write("y = 0", 260, 52)
    return hand.marks


def triangle() -> str:
    """The second page: a triangle with a right angle, and the length of its longest side."""
    hand = Hand(9)
    hand.write("2)", 90, 8, color=RED)
    hand.write("a = 3", 150, 8, 2.3)
    hand.write("b = 4", 330, 8, 2.3)
    hand.write("c = ?", 510, 8, 2.3)
    a, b, c = (240, 30 * SQUARE), (240, 15 * SQUARE), (640, 30 * SQUARE)
    for one, two in ((a, b), (a, c)):
        hand.line(one, two, width=3.6)
    hand.line(b, c, RED, 3.6)
    hand.line((262, 30 * SQUARE), (262, 30 * SQUARE - 22))
    hand.line((262, 30 * SQUARE - 22), (240, 30 * SQUARE - 22))
    hand.write("a", 200, 23)
    hand.write("b", 430, 33)
    hand.write("c", 460, 21, color=RED)
    hand.write("c² = a² + b²", 150, 38, 2.2)
    hand.write("c² = 9 + 16", 150, 42, 2.2)
    hand.write("c² = 25", 150, 46, 2.2)
    start = hand.write("c = √25 = ", 150, 51, 2.2)
    end = hand.write("5", start, 51, 2.2)
    hand.line((start - 6, 52 * SQUARE), (end + 4, 52 * SQUARE - 3), RED)
    return hand.marks


SHEETS = {1: curve, 2: triangle}
TILT = {1: "rotateX(13deg) rotateY(5deg) rotateZ(-5deg)", 2: "rotateX(9deg) rotateY(-7deg) rotateZ(6deg)"}
DRAWN = f"""
.page {{ position: relative; width: {PAPER[0]}px; height: {PAPER[1]}px; background-color: #fdfcf7;
  background-image: linear-gradient(90deg, #0000 {4 * SQUARE}px, #e58f97 {4 * SQUARE}px {4 * SQUARE + 2}px, #0000 {4 * SQUARE + 2}px),
    repeating-linear-gradient(#0000 0 {SQUARE - 1}px, #a9c0dd {SQUARE - 1}px {SQUARE}px), repeating-linear-gradient(90deg, #0000 0 {SQUARE - 1}px, #a9c0dd {SQUARE - 1}px {SQUARE}px); }}
.page svg {{ position: absolute; inset: 0; width: 100%; height: 100%; fill: none; stroke-linecap: round; stroke-linejoin: round; }}
"""
WOOD = "repeating-linear-gradient(93deg, #0000 0 210px, #0004 210px 214px), repeating-linear-gradient(91deg, #0000 0 17px, #0001 17px 19px), linear-gradient(115deg, #8f6040, #64402a)"


def sheet(n: int) -> str:
    return f'<div class="page"><svg viewBox="0 0 {PAPER[0]} {PAPER[1]}">{SHEETS[n]()}</svg></div>'


def photo(n: int) -> str:
    """The sheet on a wooden table, seen at an angle, with the shadow of the person who holds the phone."""
    style = f"""
body {{ width: {SIZE[0]}px; height: {SIZE[1]}px; display: grid; place-items: center; perspective: 1500px; background: {WOOD}; }}
body::after {{ content: ""; position: absolute; inset: 0;
  background: linear-gradient({200 if n == 1 else 155}deg, #0000 52%, #1a120a66 60% 100%), radial-gradient(circle at 25% 12%, #fff1 0, #0000 45%, #0004 100%); }}
.page {{ transform: scale(1.06) {TILT[n]}; box-shadow: 0 14px 26px #0007, 0 1px 3px #0006; }}
"""
    return document("en", f"Homework, page {n}", DRAWN + style, sheet(n))


def poster(lang: str, words: list[str], accent: str, icon: str, site: str, size: tuple[int, int]) -> str:
    """The photo of a sheet becomes a white page, beside (WIDE, the picture that goes with the link) or
    above (TALL, to save or to pin) what the scanner does."""
    title, *points, foot = words
    tall = size == TALL
    big = 1 if tall else 0.62
    style = f"""
body {{ width: {size[0]}px; height: {size[1]}px; padding: {"64px 70px 56px" if tall else "0 60px 0 66px"}; display: flex; align-items: center; color: #fff;
  flex-direction: {"column" if tall else "row"}; gap: {"40px" if tall else "36px"}; background: linear-gradient(150deg, {accent}, #17153f 75%); }}
.texte {{ {"display: contents" if tall else "flex: 1"}; }}
h1 {{ font-size: {82 if tall else 54}px; line-height: 1.06; letter-spacing: -0.025em; font-weight: 800; text-wrap: balance; {"text-align: center" if tall else "margin: 20px 0 22px"}; }}
.texte img {{ width: 84px; height: 84px; border-radius: 19px; border: 2px solid #fff3; {"display: none" if tall else ""} }}
ol {{ gap: {"18px" if tall else "10px"}; font-size: {42 if tall else 29}px; line-height: 1.25; font-weight: 600; {"order: 2; align-self: start; margin-left: 40px" if tall else ""}; }}
ol li::before {{ content: "✓"; margin-right: 16px; color: #ffd76a; }}
.texte strong {{ font-size: {33 if tall else 22}px; line-height: 1.35; white-space: nowrap; font-weight: 600; color: #d9d8ff; {"order: 3; margin-top: auto; text-align: center" if tall else "display: block; margin-top: 22px"}; }}
.avant {{ position: relative; flex: none; width: {860 * big}px; height: {760 * big}px; {"order: 1" if tall else ""}; }}
.photo, .net {{ position: absolute; border-radius: {18 * big}px; overflow: hidden; box-shadow: 0 24px 60px #0009; }}
.photo {{ left: 0; top: {30 * big}px; width: {420 * big}px; height: {560 * big}px; background: {WOOD}; display: grid; place-items: center; perspective: 800px; }}
.photo::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(200deg, #0000 50%, #1a120a77 60% 100%); }}
.net {{ right: 0; bottom: 0; width: {PAPER[0] * 0.55 * big}px; height: {PAPER[1] * 0.55 * big}px; border-radius: {8 * big}px; background: #fff; }}
.page {{ flex: none; transform-origin: 50% 50%; }}
.photo .page {{ transform: translateY({-16 * big}px) scale({0.35 * big}) rotateX(16deg) rotateY(6deg) rotateZ(-7deg); margin: -600px; box-shadow: 0 20px 40px #0008; }}
.net .page {{ transform-origin: 0 0; transform: scale({0.55 * big}); background-color: #fff; }}
.fleche {{ position: absolute; left: {330 * big}px; top: {-8 * big}px; width: {190 * big}px; height: {110 * big}px; fill: none; stroke: #ffd76a; stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }}
"""
    return document(lang, title, DRAWN + style,
                    f'<div class="texte"><img src="{icon}" alt=""><h1>{text(title)}</h1><ol>{"".join(f"<li>{text(x)}</li>" for x in points)}</ol>'
                    f'<strong>{text(foot)}<br>{esc(site)}</strong></div>'
                    f'<div class="avant"><div class="photo">{sheet(1)}</div><div class="net">{sheet(1)}</div>'
                    '<svg class="fleche" viewBox="0 0 190 110"><path d="M8 34C60 4 128 14 160 84M132 66L161 90L176 56"/></svg></div>')
