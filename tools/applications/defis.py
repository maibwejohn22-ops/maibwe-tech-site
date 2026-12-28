"""The 31-day challenges (Pianova, Kleara): the calendar to print, on one page, and its two pictures.

    python3 tools/applications/build.py --defis    # needs Chrome (or CHROME=/path/to/chrome), segno and Pillow

The tall picture (1000 × 1500) shows the 31 days: to save, send or pin. The wide one (1200 × 630)
goes with the link in WhatsApp and on social networks. Texts: defis.json.
"""
from __future__ import annotations

import re

from imprimer import INK, PAPERS, esc

TALL, WIDE = (1000, 1500), (1200, 630)
RESET = f"""* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Inter, "Helvetica Neue", Arial, sans-serif; color: {INK}; overflow: hidden; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
ol {{ list-style: none; display: grid; }}
"""


def text(s: str) -> str:
    """French spaces: a line never starts with « ? », « : » or « » ». Nor does it end after a hyphen."""
    return esc(re.sub(r"(?<=\w)-(?=\w)", "\N{NON-BREAKING HYPHEN}", re.sub(r"(?<=«) | (?=[»:?!;])", "\N{NO-BREAK SPACE}", s)))


def document(lang: str, title: str, style: str, body: str) -> str:
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f'<meta name="author" content="Applications John Maibwe"><style>{RESET}{style}</style></head><body>{body}</body></html>')


def calendar(lang: str, common: dict, t: dict, paper: str, accent: str, icon: str, url: str) -> str:
    """One landscape page: a week per row, then the last three days, lines to write on and the address."""
    import segno
    w, h = PAPERS[paper]
    title, subtitle = t["affiche"]
    days = "".join(f'<li><p class="n"><b>{n}</b><i></i></p><h2>{text(day[0])}</h2><p>{text(day[1])}</p></li>'
                   for n, day in enumerate(t["jours"], 1))
    code = segno.make(url, error="m").svg_inline(border=0, dark=INK, omitsize=True)
    code = code.replace("<svg", f'<svg role="img" aria-label="{esc(url)}"', 1)
    style = f"""
@page {{ size: {w}mm {h}mm; margin: 0; }}
body {{ width: {w}mm; height: {h}mm; padding: 8mm 9mm 7mm; display: flex; flex-direction: column; gap: 4mm; font-size: 8.6pt; line-height: 1.24; }}
header {{ display: flex; align-items: center; gap: 4mm; }}
header img {{ width: 12mm; height: 12mm; border-radius: 2.7mm; }}
h1 {{ font-size: 19pt; line-height: 1.1; letter-spacing: -0.02em; }}
header p {{ font-size: 10.5pt; color: #4b5165; }}
header .lien {{ margin-left: auto; text-align: right; font-size: 8.5pt; }}
header .lien b {{ display: block; color: {INK}; }}
ol {{ flex: 1; min-height: 0; grid-template-columns: repeat(7, 1fr); grid-template-rows: repeat(5, 1fr); gap: 1.6mm; }}
li {{ min-height: 0; border: 0.3mm solid #c9cddb; border-radius: 2mm; padding: 1.5mm 1.8mm; overflow: hidden; }}
.n {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.7mm; }}
.n b {{ font-size: 12.5pt; line-height: 1; color: {accent}; }}
.n i {{ width: 4mm; height: 4mm; border: 0.35mm solid {INK}; border-radius: 1mm; }}
h2 {{ font-size: 9.2pt; line-height: 1.12; margin-bottom: 0.6mm; }}
li p {{ color: #333849; }}
.fin {{ grid-column: span 4; display: flex; gap: 6mm; align-items: center; border: 0; padding: 0 1mm 0 4mm; }}
.fin svg {{ width: 25mm; height: 25mm; flex: none; }}
.fin div {{ flex: 1; font-size: 9.5pt; }}
.fin span {{ display: flex; align-items: end; gap: 2mm; height: 6.6mm; }}
.fin span::after {{ content: ""; flex: 1; border-bottom: 0.3mm solid #8b91a3; }}
"""
    label, *lines = t["notes"]
    return document(lang, title, style,
                    f'<header><img src="{icon}" alt=""><div><h1>{text(title)}</h1><p>{text(subtitle)}</p></div>'
                    f'<p class="lien">{text(common["affiche"])}<b>{esc(url.split("//")[1].rstrip("/"))}</b></p></header>'
                    f'<ol>{days}<li class="fin"><div><b>{text(label)}</b>{"".join(f"<span>{text(x)}</span>" for x in lines)}</div>{code}</li></ol>')


def tall(lang: str, common: dict, t: dict, accent: str, icon: str, site: str) -> str:
    """The 31 days with their short names, four per row."""
    title, subtitle = t["affiche"]
    days = "".join(f"<li><b>{n}</b><span>{text(day[0])}</span></li>" for n, day in enumerate(t["jours"], 1))
    style = f"""
body {{ width: {TALL[0]}px; height: {TALL[1]}px; padding: 50px 46px 42px; display: flex; flex-direction: column; background: #fffdf8; }}
h1 {{ font-size: {76 if len(title) < 24 else 62}px; line-height: 1.04; letter-spacing: -0.025em; font-weight: 800; text-wrap: balance; }}
.sub {{ font-size: 33px; margin: 10px 0 26px; color: #4b5165; }}
ol {{ flex: 1; min-height: 0; grid-template-columns: repeat(4, 1fr); grid-template-rows: repeat(8, 1fr); gap: 12px; }}
li {{ min-width: 0; min-height: 0; overflow: hidden; background: #fff; border: 2px solid #e3dfd3; border-radius: 16px; padding: 11px 13px; }}
li b {{ display: block; font-size: 33px; line-height: 1.05; color: {accent}; }}
li span {{ display: block; font-size: 24px; line-height: 1.17; font-weight: 600; margin-top: 4px; text-wrap: balance; }}
li.app {{ background: none; border: 0; display: grid; place-items: center; }}
li.app img {{ width: 104px; height: 104px; border-radius: 24px; }}
.foot {{ margin-top: 24px; font-size: 27px; line-height: 1.3; color: #4b5165; }}
.foot strong {{ display: block; font-size: 32px; letter-spacing: -0.01em; color: {INK}; }}
"""
    return document(lang, title, style, f'<h1>{text(title)}</h1><p class="sub">{text(subtitle)}</p><ol>{days}<li class="app"><img src="{icon}" alt=""></li></ol>'
                                        f'<p class="foot">{text(common["affiche"])}<strong>{esc(site)}</strong></p>')


def wide(lang: str, common: dict, t: dict, accent: str, icon: str, site: str) -> str:
    """The title beside a small calendar whose first days are ticked."""
    title, subtitle = t["affiche"]
    done = 5
    days = "".join(f'<li{" class=fait" if n <= done else ""}>{"✓" if n <= done else n}</li>' for n in range(1, 32))
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; padding: 0 60px; display: flex; align-items: center; gap: 56px; background: #fffdf8; }}
div {{ flex: 1; }}
img {{ width: 92px; height: 92px; border-radius: 21px; }}
h1 {{ font-size: {72 if len(title) < 24 else 58}px; line-height: 1.05; letter-spacing: -0.025em; font-weight: 800; margin: 22px 0 14px; text-wrap: balance; }}
p {{ font-size: 32px; line-height: 1.3; color: #4b5165; text-wrap: balance; }}
strong {{ display: block; margin-top: 16px; font-size: 25px; color: {INK}; }}
ol {{ flex: none; grid-template-columns: repeat(7, 68px); grid-auto-rows: 68px; gap: 10px; }}
li {{ display: grid; place-items: center; font-size: 29px; font-weight: 700; background: #fff; border: 2px solid #ddd8ca; border-radius: 15px; color: #4b5165; }}
.fait {{ background: {accent}; border-color: {accent}; color: #fff; font-size: 34px; }}
"""
    return document(lang, title, style, f'<div><img src="{icon}" alt=""><h1>{text(title)}</h1><p>{text(subtitle)}</p><strong>{esc(site.split("/")[0])}</strong></div><ol>{days}</ol>')
