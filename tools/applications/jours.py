"""« 88 days, 88 keys » (Pianova): an online piano that gains one key a day from January 1 to March 29.

    python3 tools/applications/build.py --jours    # needs Chrome (or CHROME=/path/to/chrome), segno and Pillow

The key, the tune and the texts of each day are in jours.json. This file checks them and draws the
small plan of the page, the keyboard to colour in (one PDF per paper size) and its two pictures:
the tall one (1000 × 1500) to pin, the wide one (1200 × 630) that goes with the link.

Everything is made for 2027. Piano Day is the 88th day of the year: March 29, or March 28 in a leap
year such as 2028. For another year, change the dates in jours.json and in jours.js.
"""
from __future__ import annotations

from datetime import date, timedelta

from defis import TALL, WIDE, document, text
from imprimer import INK, PAPERS, esc

START = date(2027, 1, 1)
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
WHITES = 52
PAPER = "#fffdf8"


def midi(note: str) -> int:
    """« Fs4 » (s: sharp) is 66, middle C is 60."""
    return 12 * (int(note[-1]) + 1) + STEPS[note[0]] + (note[1] == "s")


def black(key: int) -> bool:
    return key % 12 not in STEPS.values()


def white(key: int) -> int:
    """Rank of a white key, or of the one just before a black key. The lowest of the piano is 0."""
    octave, step = divmod(key, 12)
    return 7 * octave + sum(s <= step for s in STEPS.values()) - 13


def tunes(days: list[dict], songs: dict) -> list[tuple[int, str]]:
    """Tempo and notes of each day. A tune uses the new key, and only keys that are already open."""
    keys, found = [midi(day["touche"]) for day in days], []
    if sorted(keys) != list(range(21, 109)):
        raise SystemExit("jours.json: each key of the piano must have one day")
    for n, day in enumerate(days, 1):
        song = songs[day["morceau"]] if "morceau" in day else day
        used = {midi(token.partition(":")[0]) for token in song["notes"].split() if token != "|"}
        if not {keys[n - 1]} <= used <= set(keys[:n]):
            raise SystemExit(f"jours.json: day {n} does not use its key, or uses a key that is still closed")
        found.append((song["bpm"], song["notes"]))
    return found


def when(n: int, t: dict) -> tuple[str, str]:
    """Date of a day: for computers, then as people of that language write it."""
    d = START + timedelta(n - 1)
    return d.isoformat(), t["date"][d.day > 1].format(j=d.day, mois=t["mois"][d.month - 1])


def plan(days: list[dict]) -> str:
    """The whole piano in miniature. jours.js colours the keys and moves the frame."""
    keys = ["", ""]
    for n, day in enumerate(days, 1):
        key = midi(day["touche"])
        x = 10 * white(key)
        keys[black(key)] += (f'<rect class="noire" data-jour="{n}" x="{x + 7}" width="6" height="31"/>' if black(key)
                             else f'<rect data-jour="{n}" x="{x}" width="9" height="50"/>')
    return (f'<svg id="plan" viewBox="0 0 {10 * WHITES} 50" preserveAspectRatio="none" role="img" aria-labelledby="compte">'
            f'{keys[0]}{keys[1]}<rect id="fenetre" y="0" width="0" height="50"/></svg>')


def colour(key: int) -> str:
    return f"hsl({(key - 60) * 17 % 360} 78% 74%)"


def row(days: list[dict], first: int, count: int, unit: float, height: float, coloured: int = 0, size: float = 0.42,
        line: float = 0.03) -> str:
    """count white keys, unit wide, with the number of the day on every key. coloured: how many days are
    coloured in. size: height of the numbers; at 0, a picture without numbers, where the other keys are
    still to come. Never start or stop between two white keys that share a black one."""
    parts = ["", ""]
    for n, day in enumerate(days, 1):
        key = midi(day["touche"])
        x = (white(key) - first) * unit
        if not 0 <= x < count * unit - (unit if black(key) else 0) + 0.01:
            continue
        done, ghost = n <= coloured, not size and n > coloured
        w, h = (0.6 * unit, 0.62 * height) if black(key) else (unit, height)
        left = x + (0.7 * unit if black(key) else 0)
        fill = "none" if ghost else INK if black(key) and not size else colour(key) if done else "#dfe2ec" if black(key) else "#fff"
        edge = f'stroke="#cfc8b8" stroke-dasharray="{0.12 * unit:.2f}"' if ghost else f'stroke="{INK}"'
        radius = f"{0.1 * unit:.2f}"
        shape = (f'<path d="M{left:.2f} 0h{w:.2f}v{h - 0.1 * unit:.2f}q0 {radius} -{radius} {radius}h-{w - 0.2 * unit:.2f}'
                 f'q-{radius} 0 -{radius} -{radius}z" fill="{fill}" {edge} stroke-width="{line * unit:.2f}"/>')
        number = "" if not size else (f'<text x="{left + w / 2:.2f}" y="{h - 0.32 * unit:.2f}" font-size="{(0.8 if black(key) else 1) * size * unit:.2f}" '
                                   f'font-weight="700" text-anchor="middle" fill="{INK}">{n}</text>')
        parts[black(key)] += shape + number
    edge = line * unit
    return (f'<svg viewBox="{-edge:.2f} {-edge:.2f} {count * unit + 2 * edge:.2f} {height + 2 * edge:.2f}" role="img" aria-hidden="true">'
            f'{parts[0]}{parts[1]}</svg>')


def colouring(lang: str, t: dict, days: list[dict], paper: str, icon: str, url: str) -> str:
    """One landscape page: the piano cut in two halves, a number on every key, and the dates of the months."""
    import segno
    w, h = PAPERS[paper]
    title, subtitle = t["affiche"]
    code = segno.make(url, error="m").svg_inline(border=0, dark=INK, omitsize=True)
    code = code.replace("<svg", f'<svg role="img" aria-label="{esc(url)}"', 1)
    halves = "".join(row(days, first, 26, 10, 66) for first in (0, 26))
    months = "".join(f"<li>{text(x)}</li>" for x in t["liste"])
    style = f"""
@page {{ size: {w}mm {h}mm; margin: 0; }}
body {{ width: {w}mm; height: {h}mm; padding: 9mm 10mm 8mm; display: flex; flex-direction: column; gap: 5mm; }}
header {{ display: flex; align-items: center; gap: 4mm; }}
header img {{ width: 14mm; height: 14mm; border-radius: 3mm; }}
h1 {{ font-size: 21pt; line-height: 1.1; letter-spacing: -0.02em; }}
header p {{ font-size: 11pt; color: #4b5165; }}
header .nom {{ margin-left: auto; align-self: end; font-size: 11pt; color: {INK}; white-space: nowrap; }}
main {{ flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: space-between; gap: 5mm; }}
main svg {{ display: block; width: 100%; flex: 1; min-height: 0; }}
footer {{ display: flex; align-items: center; gap: 5mm; font-size: 9.5pt; color: #4b5165; }}
footer ul {{ list-style: none; }}
footer p {{ margin-left: auto; text-align: right; }}
footer b {{ display: block; color: {INK}; font-size: 10.5pt; }}
footer svg {{ width: 17mm; height: 17mm; flex: none; }}
"""
    return document(lang, title, style,
                    f'<header><img src="{icon}" alt=""><div><h1>{text(title)}</h1><p>{text(subtitle)}</p></div>'
                    f'<p class="nom">{text(t["prenom"])} ______________________</p></header><main>{halves}</main>'
                    f'<footer><ul>{months}</ul><p>{text(t["affiche_pied"])}<b>{esc(url.split("//")[1].rstrip("/"))}</b></p>{code}</footer>')


def tall(lang: str, t: dict, days: list[dict], icon: str, site: str) -> str:
    """The piano on four rows, the first keys already coloured in."""
    title, subtitle = t["affiche"]
    rows = "".join(row(days, first, count, 65, 236, coloured=22, size=0.38, line=0.035) for first, count in ((0, 12), (12, 14), (26, 14), (40, 12)))
    style = f"""
body {{ width: {TALL[0]}px; height: {TALL[1]}px; padding: 52px 42px 40px; display: flex; flex-direction: column; background: {PAPER}; }}
h1 {{ font-size: 92px; line-height: 1; letter-spacing: -0.035em; font-weight: 800; }}
.sub {{ font-size: 34px; line-height: 1.25; margin: 16px 0 26px; color: #4b5165; text-wrap: balance; }}
main {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; }}
main svg {{ display: block; height: 240px; margin: 0 auto; }}
footer {{ display: flex; align-items: center; gap: 22px; margin-top: 26px; font-size: 27px; line-height: 1.3; color: #4b5165; }}
footer img {{ width: 84px; height: 84px; border-radius: 19px; }}
footer strong {{ display: block; font-size: 30px; letter-spacing: -0.01em; color: {INK}; }}
"""
    return document(lang, title, style, f'<h1>{text(title)}</h1><p class="sub">{text(subtitle)}</p><main>{rows}</main>'
                                        f'<footer><img src="{icon}" alt=""><p>{text(t["affiche_pied"])}<strong>{esc(site)}</strong></p></footer>')


def wide(lang: str, t: dict, days: list[dict], icon: str, site: str) -> str:
    """The title above the whole piano: the first keys in colour, the others still to come."""
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; padding: 48px 44px 0; display: flex; flex-direction: column; justify-content: space-between; background: {PAPER}; }}
header {{ display: flex; align-items: center; gap: 30px; }}
header img {{ width: 118px; height: 118px; border-radius: 27px; }}
h1 {{ font-size: 88px; line-height: 1; letter-spacing: -0.035em; font-weight: 800; }}
p {{ font-size: 36px; line-height: 1.28; color: #4b5165; text-wrap: balance; }}
strong {{ color: {INK}; }}
svg {{ display: block; width: 1200px; margin: 0 -44px; }}
"""
    return document(lang, t["h1"], style, f'<header><img src="{icon}" alt=""><h1>{text(t["h1"])}</h1></header>'
                                          f'<p>{text(t["intro"])} <strong>{esc(site.split("/")[0])}</strong></p>'
                                          f'{row(days, 0, WHITES, 23, 250, coloured=37, size=0, line=0.06)}')
