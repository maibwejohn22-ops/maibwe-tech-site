"""The picture that goes with the link of a clean-up (Kleara): the freed space, in big.

    python3 tools/applications/build.py --libere    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

One picture per step and per language, because an app like WhatsApp only shows files. The words stay in
the middle: some apps cut the sides off to make a square. Texts: libere.json.
"""
from __future__ import annotations

import math
import random

from defis import WIDE, document, text

CONFETTI = ("#ffffff", "#ffd166", "#ff8fa3", "#8ff0d0", "#c7b8ff")
WORDS = (250, 60, 950, 600)  # left, top, right, bottom: no confetti on the words


def confetti() -> str:
    """The same shower of paper on every picture, as at the end of a clean-up in the app."""
    draw, places, pieces = random.Random(4), [], ""
    while len(places) < 42:
        x, y, size = draw.uniform(0, WIDE[0] - 30), draw.uniform(0, WIDE[1] - 30), draw.uniform(15, 32)
        if WORDS[0] - size < x < WORDS[2] and WORDS[1] - size < y < WORDS[3] or any(math.dist(p, (x, y)) < 62 for p in places):
            continue
        places.append((x, y))
        pieces += (f'<i style="left:{x:.0f}px;top:{y:.0f}px;width:{size:.0f}px;height:{size * 0.6:.0f}px;'
                   f'background:{draw.choice(CONFETTI)};transform:rotate({draw.uniform(0, 180):.0f}deg)"></i>')
    return pieces


def wide(lang: str, title: str, amount: str, question: str, icon: str) -> str:
    """title: « Plus de {n} libérés », or a title without a number."""
    before, _, after = title.partition("{n}")
    words = f"<p>{text(before)}</p><b>{text(amount)}</b><p>{text(after)}</p>" if after else f'<p class="seul">{text(title)}</p>'
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; color: #fff; text-align: center; background: linear-gradient(135deg, #6f4cff, #4f5cf2 48%, #1488b4); }}
i {{ position: absolute; border-radius: 3px; opacity: 0.9; }}
main {{ height: 496px; padding-top: 34px; display: flex; flex-direction: column; justify-content: center; line-height: 1; font-weight: 800; }}
main p {{ font-size: 66px; letter-spacing: -0.02em; }}
main b {{ font-size: {224 if len(amount) < 6 else 168}px; letter-spacing: -0.03em; margin: 2px 0 18px; white-space: nowrap; }}
main .seul {{ font-size: 124px; line-height: 1.04; padding: 0 {WORDS[0]}px; text-wrap: balance; }}
footer {{ height: 134px; padding-bottom: 38px; display: flex; align-items: center; justify-content: center; gap: 22px; font-size: 42px; font-weight: 700; }}
footer img {{ width: 84px; height: 84px; border-radius: 19px; }}
"""
    return document(lang, question, style, f'{confetti()}<main>{words}</main><footer><img src="{icon}" alt="">{text(question)}</footer>')
