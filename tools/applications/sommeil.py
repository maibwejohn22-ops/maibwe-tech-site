"""Bedtimes by age and the seven evenings (Lunavo): what to print, and the pictures to share.

    python3 tools/applications/build.py --sommeil    # needs Chrome (or CHROME=/path/to/chrome), segno and Pillow

Draws the bedtime chart with room for the names of the family, the sleep diary (the seven evenings to
tick, then two weeks to fill in), and for each page a tall picture (1000 × 1500) to pin and a wide one
(1200 × 630) that goes with the link. Texts, ages, wake-up times and sounds: sommeil.json.
"""
from __future__ import annotations

from atelier import GREY, SOFT, code
from defis import TALL, WIDE, document, text
from imprimer import INK, PAPERS, esc

ASLEEP = 15  # Minutes to fall asleep, in the chart and at first in the calculator.
NIGHT, MOON, PALE = "linear-gradient(#0a0d2a, #20206a 78%, #3b3a94)", "#ffe6a3", "#cdd3ff"


def hour(minutes: int, patterns: list[str]) -> str:
    """A time of day as people write it: « 21 h 45 », « 9:45 pm »."""
    h, m = divmod(minutes % 1440, 60)
    return patterns[0 if m else 1].format(h=h, m=f"{m:02d}", k=h % 12 or 12, p="am" if h < 12 else "pm")


def bedtimes(wake: int, hours: list[int]) -> list[int]:
    """The earliest and the latest lights out that leave the recommended hours of sleep."""
    low, high = hours
    return [wake - ASLEEP - 60 * high, wake - ASLEEP - 60 * low]


def rows(t: dict, ages: list, wakes: list[int]) -> list[tuple[str, list[tuple[str, str]]]]:
    """The chart, from 3 years: (wake-up time, (earliest, latest) for each age). Adults have no earliest."""
    adult = len(ages) - 2
    return [(hour(w, t["heure"]), [("" if n == adult else hour(a, t["heure"]), hour(b, t["heure"]))
                                   for n, (a, b) in enumerate(bedtimes(w, x) for x in ages) if n]) for w in wakes]


def cell(t: dict, first: str, last: str) -> str:
    """« 18 h 45 » above « à 21 h 45 », or « avant » above « 23 h 45 » for adults."""
    pieces = t["coucher"]["de_a" if first else "avant"]
    return " ".join(f'<span class="uni">{text(x.format(a=first, b=last))}</span>' for x in pieces)


def sky(size: int, count: int = 13) -> str:
    """A crescent moon among a few stars, in the corner where no text goes. The stars follow a fixed
    rule, so the pictures never change without a reason."""
    stars = "".join(f'<circle cx="{(n * 37) % 100}" cy="{(n * n * 29 + n * 7) % 100}" r="{0.5 + n % 3 * 0.35:.2f}" fill="#fff" opacity="{0.45 + n % 4 * 0.15:.2f}"/>'
                    for n in range(1, count + 1))
    return (f'<svg class="ciel" viewBox="0 0 100 100" width="{size}" height="{size}" aria-hidden="true">{stars}'
            f'<path d="M50 20a30 30 0 1 0 30 30a23.4 23.4 0 0 1-30-30z" fill="{MOON}"/></svg>')


def chart(lang: str, t: dict, ages: list, wakes: list[int], paper: str, accent: str, icon: str, url: str) -> str:
    """One portrait page for the fridge: the chart, then the bedtimes of the house to write down."""
    h, w = PAPERS[paper]
    c, site = t["coucher"], esc(url.split("//")[1].rstrip("/"))
    head = "".join(f"<th>{text(x)}</th>" for x in [c["colonne"], *c["ages"][1:]])
    body = "".join(f"<tr><th>{text(wake)}</th>" + "".join(f"<td>{cell(t, *x)}</td>" for x in times) + "</tr>"
                   for wake, times in rows(t, ages, wakes))
    names = "".join(f"<th>{text(x)}</th>" for x in c["champs"])
    style = f"""
@page {{ size: {w}mm {h}mm; margin: 0; }}
body {{ width: {w}mm; height: {h}mm; display: flex; flex-direction: column; }}
header {{ background: {accent}; color: #fff; padding: 12mm 14mm 10mm; }}
h1 {{ font-size: 31pt; line-height: 1.05; letter-spacing: -0.03em; font-weight: 800; text-wrap: balance; }}
header p {{ font-size: 11.5pt; line-height: 1.4; margin-top: 4mm; }}
main {{ flex: 1; padding: 8mm 14mm 0; display: flex; flex-direction: column; justify-content: space-between; }}
table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
th, td {{ text-align: center; vertical-align: middle; line-height: 1.25; }}
.tableau thead th {{ font-size: 11pt; padding: 0 1mm 3mm; color: {accent}; }}
.tableau tbody th {{ font-size: 15pt; background: {SOFT}; }}
.tableau td {{ font-size: 11.5pt; font-weight: 600; height: {16.5 if h > 290 else 14.2}mm; }}
.tableau tbody tr {{ border-top: 0.3mm solid #d9dce7; }}
.uni {{ display: block; white-space: nowrap; }}
.note {{ font-size: 9.5pt; line-height: 1.4; color: {GREY}; margin: 3mm 0 0; }}
h2 {{ font-size: 17pt; letter-spacing: -0.02em; margin: 6mm 0 1mm; }}
.maison th {{ text-align: left; font-size: 9.5pt; color: {GREY}; font-weight: 600; padding: 1mm 0 0; }}
.maison th:first-child {{ width: 50%; }}
.maison td {{ height: {10.5 if h > 290 else 9.5}mm; border-bottom: 0.4mm solid {INK}; }}
footer {{ display: flex; align-items: center; gap: 4mm; padding: 6mm 14mm 10mm; font-size: 10pt; line-height: 1.35; color: {GREY}; }}
footer img {{ width: 14mm; height: 14mm; border-radius: 3.2mm; }}
footer p {{ flex: 1; }}
footer b {{ display: block; color: {INK}; }}
footer svg {{ width: 21mm; height: 21mm; }}
"""
    return document(lang, c["tableau"], style, f"""<header><h1>{text(c["tableau"])}</h1><p>{text(c["tableau_texte"])}</p></header>
<main><div><table class="tableau"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table><p class="note">{text(c["tableau_note"])}</p></div>
<div><h2>{text(c["chez_nous"])}</h2><table class="maison"><thead><tr>{names}</tr></thead><tbody>{"<tr><td></td><td></td><td></td></tr>" * 4}</tbody></table></div></main>
<footer><img src="{icon}" alt=""><p>{text(c["pied"])}<b>{site}</b></p>{code(url)}</footer>""")


def diary(lang: str, t: dict, sounds: list[str], paper: str, accent: str, icon: str, url: str) -> str:
    """Two portrait pages: the seven evenings to tick, with the hours of each night, then two blank weeks."""
    h, w = PAPERS[paper]
    s, site = t["soirs"], esc(url.split("//")[1].rstrip("/"))
    p = s["papier"]
    clock = [f"{x % 12 or 12}{'pm' if x == 18 else 'am' if x == 0 else ''}" if lang == "en" else str(x)
             for x in [(18 + n) % 24 for n in range(24)]]
    ruler = '<div class="regle">' + "".join(f"<i>{x if n % 2 == 0 else ''}</i>" for n, x in enumerate(clock)) + "</div>"
    grid = '<div class="grille">' + "<i></i>" * 24 + "</div>"
    legend = "".join(f"<li><b>{text(a)}</b> {text(b)}</li>" for a, b in p["legende"])
    colon, scale = " :" if lang.startswith("fr") else ":", '<span class="uni">1-5</span>'
    evenings = "".join(
        f'<li><p><b>{n}</b><strong>{text(x["court"])}</strong><small>{text(p["son"] + colon)} {text(sound)}</small><u></u></p>'
        f'<div class="ligne">{grid}<em></em></div><div class="ligne sous">{ruler}<b>{text(p["nuit"])} {scale}</b></div></li>' for n, (x, sound) in enumerate(zip(s["etapes"], sounds), 1))
    nights = f'<li class="ligne"><span></span>{grid}<em></em><em></em></li>' * 14
    style = f"""
@page {{ size: {w}mm {h}mm; margin: 0; }}
body {{ overflow: visible; }}
section {{ width: {w}mm; height: {h}mm; overflow: hidden; break-after: page; display: flex; flex-direction: column; padding: 11mm 12mm 9mm; }}
section:last-child {{ break-after: auto; }}
h1 {{ font-size: 24pt; line-height: 1.08; letter-spacing: -0.025em; }}
.aide {{ font-size: 10pt; line-height: 1.4; color: {GREY}; margin-top: 2mm; }}
.legende {{ list-style: none; display: flex; flex-wrap: wrap; gap: 1mm 6mm; margin: 3.5mm 0 4mm; padding: 2.4mm 4mm; background: {SOFT}; border-radius: 3mm; font-size: 9.5pt; }}
.legende b {{ color: {accent}; font-size: 11pt; }}
.ligne {{ display: grid; }}
.semaines .ligne {{ align-items: end; }}
.soirs .ligne {{ grid-template-columns: 1fr 18mm; gap: 3mm; }}
.semaines .ligne {{ grid-template-columns: 20mm 1fr 14mm 14mm; gap: 2.4mm; }}
.grille, .regle {{ display: grid; grid-template-columns: repeat(24, 1fr); }}
.grille {{ height: 9mm; border: 0.35mm solid #8b91a3; border-radius: 1mm; }}
.grille i {{ border-left: 0.2mm solid #c9cddb; }}
.grille i:first-child {{ border: 0; }}
.grille i:nth-child(7) {{ border-left: 0.5mm solid {accent}; }}
.regle i {{ font-style: normal; font-size: 7.5pt; line-height: 1; color: {GREY}; transform: translateX(-45%); text-align: center; white-space: nowrap; }}
.regle i:first-child {{ transform: none; text-align: left; }}
.entete {{ font-size: 8pt; font-weight: 700; color: {GREY}; margin-bottom: 1mm; }}
.entete > b {{ text-align: center; line-height: 1.1; }}
.sous {{ margin-top: 1mm; font-size: 7.5pt; line-height: 1; color: {GREY}; }}
.sous b {{ text-align: center; font-weight: 600; }}
.uni {{ white-space: nowrap; }}
.ligne em {{ height: 9mm; border: 0.35mm solid #8b91a3; border-radius: 1.6mm; }}
ol {{ flex: 1; align-content: space-between; }}
.soirs li p {{ display: flex; align-items: center; gap: 2.6mm; margin-bottom: 1.4mm; }}
.soirs li p b {{ flex: none; display: grid; place-items: center; width: 6.6mm; height: 6.6mm; border-radius: 50%; background: {accent}; color: #fff; font-size: 10pt; }}
.soirs li strong {{ font-size: 11.5pt; }}
.soirs li small {{ margin-left: auto; font-size: 9pt; color: {GREY}; }}
.soirs li u {{ flex: none; width: 5.6mm; height: 5.6mm; border: 0.45mm solid {INK}; border-radius: 1.3mm; }}
.semaines span {{ height: 9mm; border-bottom: 0.35mm solid #8b91a3; }}
h2 {{ font-size: 11pt; margin: 5mm 0 0; }}
.trait {{ height: 7.5mm; border-bottom: 0.35mm solid #8b91a3; }}
footer {{ display: flex; align-items: center; gap: 4mm; margin-top: 5mm; font-size: 9.5pt; line-height: 1.35; color: {GREY}; }}
footer img {{ width: 12mm; height: 12mm; border-radius: 2.8mm; }}
footer p {{ flex: 1; }}
footer b {{ display: block; color: {INK}; }}
footer svg {{ width: 18mm; height: 18mm; }}
"""
    foot = f'<footer><img src="{icon}" alt=""><p>{text(p["pied"])}<b>{site}</b></p>{code(url)}</footer>'
    return document(lang, p["titre"], style, f"""
<section><h1>{text(p["titre"])}</h1><p class="aide">{text(p["aide"])}</p><ul class="legende">{legend}</ul>
<ol class="soirs">{evenings}</ol>
<h2>{text(p["garder"])}</h2><div class="trait"></div><div class="trait"></div>{foot}</section>
<section><h1>{text(p["agenda"])}</h1><p class="aide">{text(p["agenda_aide"])}</p><ul class="legende">{legend}</ul>
<div class="semaines"><div class="ligne entete"><b>{text(p["date"])}</b>{ruler}<b>{text(p["nuit"])} {scale}</b><b>{text(p["jour"])} {scale}</b></div></div>
<ol class="semaines">{nights}</ol>
<h2>{text(p["remarques"])}</h2><div class="trait"></div><div class="trait"></div><div class="trait"></div>{foot}</section>""")


POSTER = f"""
body {{ width: {TALL[0]}px; height: {TALL[1]}px; padding: 62px 50px 44px; display: flex; flex-direction: column; background: {NIGHT}; color: #fff; }}
.ciel {{ position: absolute; top: 22px; left: 758px; }}
h1 {{ font-size: 70px; line-height: 1.04; letter-spacing: -0.03em; font-weight: 800; text-wrap: balance; }}
footer {{ display: flex; align-items: center; gap: 22px; font-size: 27px; line-height: 1.3; color: {PALE}; }}
footer img {{ width: 84px; height: 84px; border-radius: 19px; }}
footer strong {{ display: block; font-size: 31px; letter-spacing: -0.01em; color: #fff; }}
"""


def chart_tall(lang: str, t: dict, ages: list, wakes: list[int], icon: str, site: str) -> str:
    """The chart at night, the picture parents send to each other."""
    c = t["coucher"]
    head = "".join(f"<th>{text(x)}</th>" for x in [c["colonne"], *c["ages"][1:]])
    body = "".join(f"<tr><th>{text(wake)}</th>" + "".join(f"<td>{cell(t, *x)}</td>" for x in times) + "</tr>"
                   for wake, times in rows(t, ages, wakes))
    style = POSTER + f"""
h1 {{ max-width: 730px; font-size: 66px; }}
table {{ flex: 1; width: 100%; margin: 40px 0 26px; border-spacing: 7px; table-layout: fixed; }}
th, td {{ text-align: center; vertical-align: middle; border-radius: 16px; }}
thead th {{ font-size: 25px; line-height: 1.15; color: {MOON}; padding-bottom: 8px; }}
tbody th {{ font-size: 32px; background: {MOON}; color: #1b1b4a; letter-spacing: -0.02em; white-space: nowrap; }}
td {{ font-size: {23 if lang == "en" else 25}px; line-height: 1.35; font-weight: 600; background: rgba(255, 255, 255, 0.1); }}
.uni {{ display: block; white-space: nowrap; }}
main p {{ font-size: 23px; line-height: 1.4; color: {PALE}; }}
main {{ margin-bottom: 26px; }}
"""
    return document(lang, c["tableau"], style, f'{sky(215)}<h1>{text(c["tableau"])}</h1>'
                    f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table><main><p>{text(c['tableau_note'])}</p></main>"
                    f'<footer><img src="{icon}" alt=""><p>{text(c["pied"])}<strong>{esc(site)}</strong></p></footer>')


def evenings_tall(lang: str, t: dict, icon: str, site: str) -> str:
    """The seven evenings under the moon."""
    s = t["soirs"]
    items = "".join(f'<li><b>{n}</b><span>{text(x["court"])}</span></li>' for n, x in enumerate(s["etapes"], 1))
    style = POSTER + f"""
h1 {{ max-width: 720px; font-size: 82px; }}
ol {{ flex: 1; margin: 62px 0 46px; align-content: space-between; }}
li {{ display: flex; align-items: center; gap: 28px; padding: 21px 28px 21px 22px; background: rgba(255, 255, 255, 0.1); border: 2px solid rgba(255, 255, 255, 0.16); border-radius: 28px; font-size: 40px; font-weight: 700; line-height: 1.16; }}
li b {{ flex: none; display: grid; place-items: center; width: 82px; height: 82px; border-radius: 50%; background: {MOON}; color: #1b1b4a; font-size: 44px; }}
"""
    return document(lang, s["h1"], style, f'{sky(215)}<h1>{text(s["h1"])}</h1><ol>{items}</ol>'
                                          f'<footer><img src="{icon}" alt=""><p>{text(s["papier"]["pied"])}<strong>{esc(site)}</strong></p></footer>')


def wide(lang: str, title: str, marks: list[str], icon: str, site: str) -> str:
    """The title under the moon, with what the page gives: a few bedtimes, or the seven evenings."""
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; padding: 0 64px; display: flex; flex-direction: column; justify-content: center; background: {NIGHT}; color: #fff; }}
.ciel {{ position: absolute; top: 60px; left: 850px; }}
div {{ display: flex; align-items: center; gap: 20px; font-size: 27px; font-weight: 700; color: {PALE}; }}
img {{ width: 84px; height: 84px; border-radius: 19px; }}
h1 {{ font-size: 76px; line-height: 1.04; letter-spacing: -0.03em; font-weight: 800; margin: 30px 0 34px; max-width: 850px; text-wrap: balance; }}
ul {{ list-style: none; display: flex; gap: 14px; }}
li {{ min-width: 84px; padding: 0 20px; height: 84px; display: grid; place-items: center; border-radius: 42px; background: rgba(255, 255, 255, 0.12); font-size: 34px; font-weight: 700; white-space: nowrap; }}
li:first-child {{ background: {MOON}; color: #1b1b4a; }}
"""
    return document(lang, title, style, f'{sky(310)}<div><img src="{icon}" alt="">{esc(site)}</div>'
                                        f'<h1>{text(title)}</h1><ul>{"".join(f"<li>{text(x)}</li>" for x in marks)}</ul>')
