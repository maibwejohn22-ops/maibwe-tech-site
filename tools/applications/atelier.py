"""The 30-minute workshop (Kleara): a group cleans up its phones together.

    python3 tools/applications/build.py --atelier    # needs Chrome (or CHROME=/path/to/chrome), segno and Pillow

Draws the three pages to print (a poster to fill in, the handout, the sheet of the person who runs
the session), the code that leads to the page, and its two pictures: the tall one (1000 × 1500) to
pin, the wide one (1200 × 630) that goes with the link. Texts and minutes: atelier.json.
"""
from __future__ import annotations

from pathlib import Path

from defis import TALL, WIDE, document, text
from imprimer import INK, PAPERS, esc

GREY, SOFT, PAPER = "#4b5165", "#f1eefc", "#fffdf8"
PHOTOS = ("#6a4cff", "#ffb84d", "#3fb68b", "#ff7a70", "#4aa3ff", "#d86bd1")


def clock(minutes: int) -> str:
    return f"{minutes // 60}:{minutes % 60:02d}"


def code(url: str) -> str:
    """Drawn with the least detail: phones read it from farther away."""
    import segno
    svg = segno.make(url, error="l").svg_inline(border=0, dark=INK, omitsize=True)
    return svg.replace("<svg", f'<svg role="img" aria-label="{esc(url)}"', 1)


def code_file(url: str, target: Path) -> None:
    """The code shown beside the timer: dark on white, with its quiet zone, or phones cannot read it."""
    import segno
    target.parent.mkdir(parents=True, exist_ok=True)
    segno.make(url, error="m").save(str(target), border=3, dark=INK, light="#fff", omitsize=True, xmldecl=False)


def phone(kept: tuple[int, ...] = ()) -> str:
    """A phone full of photos. kept: the only ones left after the session, the others leave room."""
    tiles = ""
    for n in range(24):
        x, y = 14 + 23 * (n % 4), 26 + 23 * (n // 4)
        colour = PHOTOS[(5 * n + n // 4) % len(PHOTOS)]
        shape = (f'fill="none" stroke="#cbc5e6" stroke-width="1.2" stroke-dasharray="3 2.4"' if kept and n not in kept
                 else f'fill="{colour}"')
        tiles += f'<rect x="{x}" y="{y}" width="20" height="20" rx="4" {shape}/>'
    return (f'<svg viewBox="0 0 117 190" aria-hidden="true"><rect x="2" y="2" width="113" height="186" rx="17" fill="#fff" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="44" y="10" width="29" height="6" rx="3" fill="{INK}"/>{tiles}</svg>')


KEPT = (1, 6, 8, 15, 18, 21)


def kit(lang: str, t: dict, minutes: list[int], paper: str, accent: str, icon: str, url: str, store: str) -> str:
    """Three portrait pages: the poster, the handout and the sheet of the person who runs the session."""
    h, w = PAPERS[paper]
    site = esc(url.split("//")[1].rstrip("/"))
    unit = t["unites"][0]
    title, subtitle = t["affiche"]
    fields = "".join(f"<p><b>{text(x)}</b><i></i></p>" for x in t["affiche_champs"])
    points = "".join(f"<li>{text(x)}</li>" for x in t["affiche_points"])
    boxes = "".join(f"<p>{text(x)}<b>{unit}</b></p>" for x in t["fiche_cases"])
    steps = "".join(
        f'<li><i></i><div><h2>{n}. {text(x["titre"])}</h2><p>{text(x["texte"])}</p></div>'
        f'<div class="ou"><p><b>Android</b> {text(x["android"])}</p><p><b>iPhone</b> {text(x["iphone"])}</p></div></li>'
        for n, x in enumerate(t["etapes"], 1))
    before, jobs = t["feuille_avant"]
    during, note = t["feuille_pendant"]
    after, unit_note, phones, total = t["feuille_apres"]
    schedule = "".join(f"<tr><td>{clock(sum(minutes[:n]))}</td><td>{text(x['titre'])}</td><td>{minutes[n]} min</td></tr>"
                       for n, x in enumerate(t["etapes"]))
    schedule += f"<tr><td>{clock(sum(minutes))}</td><td>{text(t['bilan'])}</td><td></td></tr>"
    results = "".join(f"<li>{n}</li>" for n in range(1, 41))
    style = f"""
@page {{ size: {w}mm {h}mm; margin: 0; }}
body {{ overflow: visible; }}
section {{ position: relative; width: {w}mm; height: {h}mm; overflow: hidden; break-after: page; display: flex; flex-direction: column; padding: 12mm 13mm 10mm; }}
section:last-child {{ break-after: auto; }}
ul, ol {{ list-style: none; }}
footer {{ margin-top: auto; display: flex; align-items: center; gap: 4mm; font-size: 9.5pt; line-height: 1.3; color: {GREY}; }}
footer img {{ width: 13mm; height: 13mm; border-radius: 3mm; }}
footer p {{ flex: 1; }}
footer b {{ display: block; color: {INK}; }}
.code {{ text-align: center; font-size: 8.5pt; font-weight: 700; color: {INK}; }}
.code svg {{ display: block; margin: 0 auto 1.2mm; }}

.affiche {{ padding: 0 0 10mm; }}
.affiche header {{ background: {accent}; color: #fff; padding: 15mm 15mm 12mm; }}
.affiche h1 {{ font-size: {46 if len(title) < 27 else 41}pt; line-height: 1.02; letter-spacing: -0.03em; font-weight: 800; text-wrap: balance; }}
.affiche header p {{ font-size: 21pt; font-weight: 600; margin-top: 5mm; }}
.affiche main {{ flex: 1; display: flex; flex-direction: column; justify-content: space-evenly; }}
.dessin {{ display: flex; align-items: center; justify-content: center; gap: 9mm; }}
.dessin svg {{ height: 80mm; }}
.dessin b {{ font-size: 40pt; color: {accent}; }}
.affiche ul {{ display: grid; gap: 2mm; margin: 0 auto; font-size: 16.5pt; font-weight: 600; }}
.affiche li::before {{ content: "✓"; color: {accent}; font-weight: 800; margin-right: 3.5mm; }}
.champs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm 8mm; margin: 0 15mm; font-size: 15pt; }}
.champs p {{ display: flex; align-items: end; gap: 3mm; height: 11mm; }}
.champs p:last-child {{ grid-column: span 2; }}
.champs i {{ flex: 1; border-bottom: 0.45mm solid {INK}; }}
.affiche footer {{ padding: 0 15mm; font-size: 11pt; }}
.affiche .code svg {{ width: 27mm; height: 27mm; }}

.fiche h1, .feuille h1 {{ font-size: 21pt; line-height: 1.1; letter-spacing: -0.02em; }}
.cases {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin: 5mm 0 3mm; }}
.cases p {{ background: {SOFT}; border-radius: 3mm; padding: 2.6mm 3.5mm; height: 19mm; font-size: 10pt; font-weight: 600; display: flex; flex-direction: column; justify-content: space-between; }}
.cases b {{ align-self: end; font-size: 12pt; }}
.cases p:last-child {{ background: {accent}; color: #fff; }}
.fiche ol {{ flex: 1; display: grid; align-content: space-evenly; }}
.fiche li {{ display: grid; grid-template-columns: 6.5mm 1fr 72mm; gap: 0 3.5mm; padding: 2.4mm 0; border-top: 0.3mm solid #d9dce7; }}
.fiche li i {{ width: 5.6mm; height: 5.6mm; border: 0.45mm solid {INK}; border-radius: 1.3mm; }}
.fiche h2 {{ font-size: 12pt; line-height: 1.2; }}
.fiche li p {{ font-size: 9.6pt; line-height: 1.32; color: #333849; margin-top: 0.8mm; }}
.fiche .ou p {{ font-size: 8.7pt; line-height: 1.3; }}
.fiche .ou b {{ color: {accent}; }}
.fiche footer {{ margin-top: 3mm; }}
.fiche .code svg, .feuille .code svg {{ width: 19mm; height: 19mm; }}

.feuille main {{ display: grid; grid-template-columns: 92mm 1fr; gap: 0 9mm; margin-top: 6mm; }}
.feuille h2 {{ font-size: 13pt; margin: 0 0 2mm; }}
.feuille .avant li {{ font-size: 10.5pt; padding: 1.3mm 0; display: flex; gap: 2.6mm; line-height: 1.25; }}
.feuille .avant li::before {{ content: ""; flex: none; width: 4mm; height: 4mm; border: 0.4mm solid {INK}; border-radius: 1mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 10pt; }}
td {{ border-top: 0.3mm solid #d9dce7; padding: 2mm 0; vertical-align: top; line-height: 1.25; }}
td:first-child {{ width: 12mm; font-weight: 700; color: {accent}; }}
td:last-child {{ text-align: right; white-space: nowrap; color: {GREY}; padding-left: 2mm; }}
.note {{ font-size: 9pt; color: {GREY}; margin-bottom: 2.5mm; line-height: 1.3; }}
.lignes {{ display: grid; }}
.lignes i {{ height: 8.6mm; border-bottom: 0.3mm solid #b9bfd0; }}
.resultats ol {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.6mm; }}
.resultats li {{ height: 14.2mm; border: 0.3mm solid #b9bfd0; border-radius: 1.6mm; padding: 1mm 1.4mm; font-size: 7.5pt; color: {GREY}; }}
.somme {{ display: grid; grid-template-columns: 1fr 1.5fr; gap: 4mm; margin-top: 4mm; }}
.somme p {{ background: {SOFT}; border-radius: 3mm; height: 18mm; padding: 2.4mm 3mm; font-size: 10pt; font-weight: 700; display: flex; justify-content: space-between; }}
.somme b {{ align-self: end; }}
"""
    foot = f'<footer><img src="{icon}" alt=""><p>{text(t["affiche_pied"])}<b>{site}</b></p>'
    page_code = f'<div class="code">{code(url + "#fiche")}{text(t["affiche_code"])}</div>'
    body = f"""
<section class="affiche"><header><h1>{text(title)}</h1><p>{text(subtitle)}</p></header>
<main><div class="dessin">{phone()}<b>→</b>{phone(KEPT)}</div><ul>{points}</ul><div class="champs">{fields}</div></main>
{foot}{page_code}</footer></section>
<section class="fiche"><h1>{text(t["fiche_papier"])}</h1><div class="cases">{boxes}</div><ol>{steps}</ol>
<footer><p><b>{text(t["fiche_pied"])}</b>{site}</p>{page_code}<div class="code">{code(store)}{text(t["fiche_kleara"])}</div></footer></section>
<section class="feuille"><h1>{text(t["feuille"])}</h1><main>
<div><div class="avant"><h2>{text(before)}</h2><ul>{"".join(f"<li>{text(x)}</li>" for x in jobs)}</ul></div>
<h2 style="margin-top:7mm">{text(during)}</h2><p class="note">{text(note)}</p><table>{schedule}</table>
<h2 style="margin-top:7mm">{text(t["feuille_notes"])}</h2><div class="lignes">{"<i></i>" * 6}</div></div>
<div class="resultats"><h2>{text(after)}</h2><p class="note">{text(unit_note)}</p><ol>{results}</ol>
<div class="somme"><p>{text(phones)}</p><p>{text(total)}<b>{unit}</b></p></div></div></main>
<footer><p>{text(t["feuille_annonce"])}<b>{site}</b></p>{page_code}</footer></section>"""
    return document(lang, title, style, body)


def tall(lang: str, t: dict, minutes: list[int], accent: str, icon: str, site: str) -> str:
    """The eight steps and their minutes, between a full phone and a lighter one."""
    steps = "".join(f'<li><b>{n}</b><span>{text(x["titre"])}</span><i>{minutes[n - 1]} min</i></li>' for n, x in enumerate(t["etapes"], 1))
    style = f"""
body {{ width: {TALL[0]}px; height: {TALL[1]}px; padding: 54px 52px 44px; display: flex; flex-direction: column; background: {PAPER}; }}
header {{ display: flex; align-items: center; gap: 34px; }}
h1 {{ flex: 1; font-size: 68px; line-height: 1.04; letter-spacing: -0.03em; font-weight: 800; text-wrap: balance; }}
header svg {{ height: 236px; }}
ol {{ flex: 1; min-height: 0; margin: 34px 0 30px; align-content: space-between; }}
li {{ display: flex; align-items: center; gap: 22px; padding: 17px 24px 17px 18px; background: #fff; border: 2px solid #e3dfd3; border-radius: 22px; font-size: 35px; font-weight: 700; line-height: 1.14; }}
li b {{ flex: none; display: grid; place-items: center; width: 62px; height: 62px; border-radius: 50%; background: {accent}; color: #fff; font-size: 34px; }}
li span {{ flex: 1; }}
li i {{ flex: none; font-style: normal; font-size: 29px; font-weight: 600; color: {GREY}; }}
footer {{ display: flex; align-items: center; gap: 22px; font-size: 27px; line-height: 1.3; color: {GREY}; }}
footer img {{ width: 84px; height: 84px; border-radius: 19px; }}
footer strong {{ display: block; font-size: 31px; letter-spacing: -0.01em; color: {INK}; }}
"""
    return document(lang, t["h1"], style, f'<header><h1>{text(t["h1"])}</h1>{phone(KEPT)}</header><ol>{steps}</ol>'
                                          f'<footer><img src="{icon}" alt=""><p>{text(t["affiche_pied"])}<strong>{esc(site)}</strong></p></footer>')


def wide(lang: str, t: dict, accent: str, icon: str, site: str) -> str:
    """The title beside the two phones."""
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; padding: 0 56px; display: flex; align-items: center; gap: 44px; background: {PAPER}; }}
div {{ flex: 1; }}
img {{ width: 96px; height: 96px; border-radius: 22px; }}
h1 {{ font-size: 64px; line-height: 1.05; letter-spacing: -0.03em; font-weight: 800; margin: 24px 0 18px; text-wrap: balance; }}
strong {{ font-size: 27px; color: {GREY}; }}
svg {{ flex: none; height: 400px; }}
b {{ flex: none; font-size: 62px; color: {accent}; margin: 0 -18px; }}
"""
    return document(lang, t["h1"], style, f'<div><img src="{icon}" alt=""><h1>{text(t["h1"])}</h1><strong>{esc(site)}</strong></div>'
                                          f'{phone()}<b>→</b>{phone(KEPT)}')
