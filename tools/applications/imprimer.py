"""Printable piano keyboard of Pianova: a four-page PDF per language and paper size.

    python3 tools/applications/build.py --pdf    # needs Chrome (or CHROME=/path/to/chrome),
                                                 # pdftoppm (poppler), segno and Pillow

Pages 1 and 2 hold three octaves at the size of a real piano, from F to F: no black key is cut in
half, and page 1 alone has every note of the four free songs, written on page 3. Page 4 is a
worksheet. Every length below is in millimetres. Texts: clavier.json.
"""
from __future__ import annotations

import html
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

PAPERS = {"lettre": (279.4, 215.9), "a4": (297.0, 210.0)}  # landscape
WHITE, LENGTH = 23.5, 150.0  # a white key of a real piano
BLACK, SHORT = 13.7, 95.0    # a black key
SHIFT = {"C": -1.5, "D": 1.5, "F": -2.0, "G": 0.0, "A": 2.0}  # black keys are not centred between the white ones
INK = "#1d2130"

STYLE = f"""
@page {{ size: %(w)smm %(h)smm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font: 10pt/1.35 Inter, "Helvetica Neue", Arial, sans-serif; color: {INK}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
section {{ position: relative; width: %(w)smm; height: %(h)smm; overflow: hidden; break-after: page; }}
section:last-child {{ break-after: auto; }}
section > * {{ position: absolute; }}
svg {{ display: block; }}
text {{ font-family: Inter, "Helvetica Neue", Arial, sans-serif; }}
h1 {{ font-size: 18pt; line-height: 1.15; letter-spacing: -0.01em; }}
h2 {{ font-size: 12pt; line-height: 1.2; margin-bottom: 1.6mm; }}
a {{ color: inherit; text-decoration: none; }}
.pied {{ left: %(m)smm; right: %(m)smm; bottom: 7mm; display: flex; justify-content: space-between; font-size: 8.5pt; color: #4b5165; }}
.pied a {{ font-weight: 700; color: {INK}; }}
.code {{ text-align: center; font-size: 7.5pt; line-height: 1.25; width: 40mm; }}
.code svg {{ width: 18mm; height: 18mm; margin: 0 auto 1mm; }}
.airs {{ display: flex; gap: 10mm; }}
.airs > div {{ flex: 1 1 0; display: grid; gap: 6mm; align-content: start; }}
.airs p {{ margin-bottom: 1.3mm; line-height: 1.25; }}
.airs span {{ display: block; font-size: 8.5pt; color: #4b5165; }}
.airs b {{ font-size: 10.5pt; word-spacing: 0.12em; }}
.ligne {{ display: flex; gap: 2mm; }}
.ligne span {{ border-bottom: 0.3mm solid #8b91a3; margin-right: 6mm; }}
.ligne span:last-child {{ margin-right: 0; }}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def keyboard(first: int, count: int, white: float, height: float, names: list[str], label: str, accent: str = "",
             middle: str = "", only: str = "", blank: bool = False) -> str:
    """count white keys from the first one (0 is the C below middle C), drawn to scale as an SVG.
    accent: colour of the ring around middle C; middle: its caption; only: write this name alone;
    blank: a line to write on."""
    scale, short = white / WHITE, height * SHORT / LENGTH
    size = 7.4 * min(scale * 1.15, 1)
    whites, blacks, texts = [], [], []
    for i in range(first, first + count):
        x, name = (i - first) * white, names[i % 7]
        whites.append(f'<path d="M{x:.2f} 0v{height - 2 * scale:.2f}q0 {2 * scale:.2f} {2 * scale:.2f} {2 * scale:.2f}'
                      f'h{white - 4 * scale:.2f}q{2 * scale:.2f} 0 {2 * scale:.2f} {-2 * scale:.2f}V0"/>')
        cx, base = x + white / 2, height - 11 * scale
        if only and name != only:
            name = ""
        if blank and not name:
            texts.append(f'<path d="M{cx - 0.34 * white:.2f} {base + 1:.2f}h{0.68 * white:.2f}" stroke="#8b91a3" stroke-width=".25"/>')
        if name:
            texts.append(f'<text x="{cx:.2f}" y="{base:.2f}" font-size="{size:.2f}" font-weight="700" fill="{INK}" text-anchor="middle">{name}</text>')
        if accent and i == 7:
            texts.append(f'<circle cx="{cx:.2f}" cy="{base - size * 0.36:.2f}" r="{size * 1.12:.2f}" fill="none" stroke="{accent}" stroke-width="{0.9 * scale:.2f}"/>')
        if middle and i == 7:
            texts.append(f'<text x="{cx:.2f}" y="{base - size * 1.9:.2f}" font-size="2.8" fill="{INK}" text-anchor="middle">{esc(middle)}</text>')
    for i in range(first, first + count - 1):
        letter = "CDEFGAB"[i % 7]
        if letter in "EB":
            continue
        cx, w = (i + 1 - first) * white + SHIFT[letter] * scale, BLACK * scale
        blacks.append(f'<path d="M{cx - w / 2:.2f} 0v{short - 1.6 * scale:.2f}q0 {1.6 * scale:.2f} {1.6 * scale:.2f} {1.6 * scale:.2f}'
                      f'h{w - 3.2 * scale:.2f}q{1.6 * scale:.2f} 0 {1.6 * scale:.2f} {-1.6 * scale:.2f}V0z"/>')
        if white == WHITE:
            texts += [f'<text x="{cx:.2f}" y="{short - dy:.2f}" font-size="3.9" font-weight="600" fill="#fff" text-anchor="middle">'
                      f'{names[note % 7]}{sign}</text>' for sign, note, dy in (("♯", i, 14), ("♭", i + 1, 8.6))]
    width = count * white
    return (f'<svg role="img" aria-label="{esc(label)}" width="{width + 0.4:.2f}mm" height="{height + 0.4:.2f}mm" viewBox="-0.2 -0.2 {width + 0.4:.2f} {height + 0.4:.2f}">'
            f'<g fill="#fff" stroke="{INK}" stroke-width="{max(0.35 * scale, 0.22):.2f}">{"".join(whites)}<path d="M0 0h{width:.2f}"/></g>'
            f'<g fill="{INK}">{"".join(blacks)}</g>{"".join(texts)}</svg>')


def code(url: str, caption: str) -> str:
    import segno
    svg = segno.make(url, error="m").svg_inline(border=0, dark=INK, omitsize=True)
    svg = svg.replace("<svg", f'<svg role="img" aria-label="{esc(caption)}"', 1)
    return f'<div class="code">{svg}<b>{esc(caption)}</b><br><a href="{url}">{url.split("//")[1]}</a></div>'


def songs(pages: list[dict], text_of) -> str:
    """Two columns of songs. Lines that repeat are written once, followed by « × 2 »."""
    blocks = {}
    for p in pages:
        lines = []
        notes = text_of(p["id"])
        for words, line in zip(p.get("paroles") or [""] * len(notes), notes):
            if lines and lines[-1][:2] == [words, line]:
                lines[-1][2] += 1
            else:
                lines.append([words, line, 1])
        lang = f' lang="{p["paroles_langue"]}"' if "paroles_langue" in p else ""
        blocks[p["id"]] = f'<div><h2>{esc(p["nom"])}</h2>' + "".join(
            "<p>" + (f"<span{lang}>{esc(words)}</span>" if words else "") + f"<b>{esc(line)}</b>" + (f" × {n}" if n > 1 else "") + "</p>"
            for words, line, n in lines) + "</div>"
    return "".join(f"<div>{blocks[a]}{blocks[b]}</div>" for a, b in (("jacques", "mary"), ("twinkle", "ode")))


def sheets(lang: str, t: dict, paper: str, names: list[str], accent: str, pages: list[dict], text_of,
           help_text: str, app: str, tool: str) -> str:
    """The HTML of the four pages. app, tool: addresses of the app page and of the online piano."""
    w, h = PAPERS[paper]
    half = 11 * WHITE
    x = (w - half) / 2
    f = t["feuille"]
    foot = (f'<p class="pied"><span>{esc(f["pied"])} : <a href="{app}">{app.split("//")[1].rstrip("/")}</a></span>'
            f'<span>{esc(f["copies"])}</span></p>')
    if lang[:2] != "fr":  # French alone puts a space before the colon.
        foot = foot.replace(" : <a", ": <a")
    ruler = (f'<svg role="img" aria-label="{esc(f["controle"])}" width="50.4mm" height="4mm" viewBox="-0.2 0 50.4 4">'
             f'<path d="M0 0v4M50 0v4M0 2h50" stroke="{INK}" stroke-width=".4" fill="none"/></svg>')
    both = f'{f["titre"]}: {", ".join(names)}'
    out = []
    for n, first in ((1, 3), (2, 14)):
        out.append(f'<section><h1 style="left:{x:.2f}mm;top:10mm">{esc(f["titre"])}</h1>'
                   f'<p style="left:{x:.2f}mm;top:18.5mm;font-weight:700">{esc(f["numero"].format(n=n))}</p>')
        if n == 1:
            steps = "<br>".join(f"{i}. {esc(step)}" for i, step in enumerate(f["etapes"], 1))
            out.append(f'<p style="left:{x:.2f}mm;top:24mm;width:150mm">{steps}</p>'
                       f'<div style="left:{x + 158:.2f}mm;top:20mm;width:56mm;font-size:8.5pt">{ruler}<p style="margin-top:1mm">{esc(f["controle"])}</p></div>'
                       f'<div style="right:{x:.2f}mm;top:7mm">{code(tool, f["entendre"])}</div>')
        else:
            out.append(f'<p style="left:{x - 5.2:.2f}mm;top:{42 + LENGTH / 2:.2f}mm;font-size:8pt;transform:translate(-50%,-50%) rotate(-90deg);white-space:nowrap">{esc(f["couper"])}</p>'
                       f'<svg style="left:{x - 0.2:.2f}mm;top:36mm" width=".4mm" height="162mm" viewBox="0 0 .4 162"><path d="M.2 0v5.6M.2 156.4v5.6" stroke="{INK}" stroke-width=".35" stroke-dasharray="1.6 1.2"/></svg>')
        out.append(f'<div style="left:{x - 0.2:.2f}mm;top:42mm">'
                   + keyboard(first, 11, WHITE, LENGTH, names, both, accent, f["milieu"]) + f"</div>{foot}</section>")
    out.append(f'<section><h1 style="left:12mm;top:10mm">{esc(f["airs"])}</h1>'
               f'<p style="left:12mm;right:12mm;top:19mm;color:#4b5165">{esc(help_text)} {esc(f["cercle"])}</p>'
               f'<div style="left:12mm;top:29mm">{keyboard(4, 11, 15, 46, names, both, accent)}</div>'
               f'<div style="right:12mm;top:29mm">{code(tool, f["entendre"])}</div>'
               f'<div class="airs" style="left:12mm;right:12mm;top:84mm">{songs(pages, text_of)}</div>{foot}</section>')
    key = (w - 30) / 15
    out.append(f'<section><h1 style="left:15mm;top:10mm">{esc(f["exercice"])}</h1>'
               f'<p style="left:15mm;top:19mm;color:#4b5165">{esc(f["aide"])}</p>'
               f'<p class="ligne" style="right:15mm;top:12mm">{esc(f["nom"])}<span style="width:52mm"></span>{esc(f["date"])}<span style="width:28mm"></span></p>'
               f'<div style="left:15mm;top:30mm">{keyboard(7, 15, key, 74, names, f["exercice"], only=names[0], blank=True)}</div>'
               f'<div style="left:15mm;top:114mm">{keyboard(7, 15, key, 74, [""] * 7, f["exercice"], blank=True)}</div>{foot}</section>')
    style = STYLE % {"w": w, "h": h, "m": 12}
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(t["titre"].split(" | ")[0])}</title>'
            f'<meta name="author" content="Applications John Maibwe"><style>{style}</style></head><body>{"".join(out)}</body></html>')


def chrome() -> str:
    found = os.environ.get("CHROME") or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome"))), "")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not found and not Path(mac).exists():
        raise SystemExit("Chrome not found: set CHROME=/path/to/chrome")
    return found or mac


def print_pdf(page: str, target: Path) -> None:
    """Chrome keeps the sizes written in millimetres."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "feuilles.html"
        source.write_text(page, encoding="utf-8")
        subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={folder}/profil", f"--print-to-pdf={target}", source.as_uri()],
                       check=True, capture_output=True, timeout=60)


def picture(pdf: Path, number: int, target: Path) -> None:
    """A picture of one page, for the web page."""
    from PIL import Image
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["pdftoppm", "-png", "-r", "72", "-f", str(number), "-l", str(number), "-singlefile", str(pdf), f"{folder}/page"], check=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        Image.open(f"{folder}/page.png").convert("RGB").save(target, quality=82)
