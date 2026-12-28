"""Where the button of a TV is, drawn: the guides « turn on a TV without its remote » (Zapio).

    python3 tools/applications/build.py --bouton    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

The wide picture (1200 × 630) shows the TV from the front and from behind, with the places to feel for,
numbered in the order to try them. It has no sentence: one picture per brand serves every language, in
the page and with the link, so that the person who receives the link sees the answer at once. The tall one
(1000 × 1500), to pin or to send, sums up every brand. Texts: bouton.json and « bouton » in langues/*.json,
where « places » follows the numbers of the picture. In Arabic, Hebrew, Hindi and Thai, the tall picture needs
the Noto Sans font of that script on this computer.
"""
from __future__ import annotations

from defis import TALL, WIDE, document, text
from imprimer import esc

# For each guide, the name on the TV and the places, in the order of the texts (« places »):
#   centre, droite, logo-droite: under the screen, in the middle, on the right, just after the name
#   bord: under the screen, all along; facade: the name itself, on the front
#   coins, dos: behind, in the bottom corners, anywhere along the sides and the bottom
PLACES = {
    "allumer": ("", ("centre", "droite", "dos")),
    "allumer-samsung": ("SAMSUNG", ("centre", "droite", "coins")),
    "allumer-lg": ("LG", ("centre", "dos")),
    "allumer-sony": ("SONY", ("logo-droite", "dos")),
    "allumer-tcl": ("TCL", ("centre", "bord", "dos")),
    "allumer-hisense": ("Hisense", ("dos", "bord")),
    "allumer-roku": ("Roku TV", ("centre", "dos")),
    "allumer-vizio": ("VIZIO", ("bord", "dos")),
    "allumer-philips": ("PHILIPS", ("bord", "dos")),
    "allumer-panasonic": ("Panasonic", ("dos",)),
    "allumer-xiaomi": ("xiaomi", ("facade", "dos")),
}
MARK, INK = "#ffd23d", "#2a0f12"
NIGHT = "radial-gradient(90% 120% at 50% 0%, #4a1420 0%, #1d0c16 55%, #0b0710 100%)"


def number(n: int, x: float, y: float, r: float = 38) -> str:
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{MARK}"/>'
            f'<text x="{x}" y="{y + r * 0.37:.1f}" text-anchor="middle" font-size="{r * 1.05:.0f}" font-weight="800" fill="{INK}">{n}</text>')


def pointer(n: int, x: float, top: float, bottom: float) -> str:
    """An arrow that rises to the place, from its number."""
    return (f'<path d="M{x} {bottom - 30} V{top + 12} M{x - 15} {top + 27} L{x} {top + 11} L{x + 15} {top + 27}" fill="none" stroke="{MARK}" '
            f'stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>{number(n, x, bottom)}')


def pill(x: float, y: float, w: float, h: float, dashed: bool = False) -> str:
    """The place to feel for. dashed: somewhere along it."""
    box = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}"'
    line = f'<rect {box} fill="{MARK}" fill-opacity="0.28" stroke="{MARK}" stroke-width="4" stroke-dasharray="13 9"/>' if dashed else f'<rect {box} fill="{MARK}"/>'
    return f'<rect {box} fill="{MARK}" opacity="0.7" filter="url(#lueur)"/>{line}'


def front(x: float, y: float, w: float, h: float, name: str, places: dict[str, int]) -> str:
    """The TV from the front. places: the number of each place that can be seen from there."""
    band, low = 34, y + h
    middle, size = x + w / 2, 25
    label = len(name) * size * 0.72
    feet = "".join(f'<path d="M{foot - lean} {low} L{foot + lean} {low + 30}" stroke="#565f7d" stroke-width="11" stroke-linecap="round"/>'
                   for foot, lean in ((x + w * 0.21, 9), (x + w * 0.79, -9)))
    brand = (f'<text x="{middle}" y="{low - 9}" text-anchor="middle" font-size="{size}" font-weight="700" letter-spacing="2" fill="#dfe5f6">{esc(name)}</text>'
             if name else f'<rect x="{middle - 34}" y="{low - 21}" width="68" height="9" rx="4.5" fill="#8b95b4"/>')
    body = f"""{feet}<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#1c2238" stroke="#6d789b" stroke-width="3"/>
<rect x="{x + 11}" y="{y + 11}" width="{w - 22}" height="{h - 11 - band}" rx="6" fill="url(#ecran)"/>
<path d="M{x + w * 0.56:.0f} {y + 11} H{x + w * 0.8:.0f} L{x + w * 0.58:.0f} {low - band} H{x + w * 0.34:.0f} Z" fill="#fff" opacity="0.045"/>{brand}"""
    under, marks = low + 4, ""
    for place, n in places.items():
        if place == "centre":
            marks += pill(middle - 48, under, 96, 17) + pointer(n, middle, under + 20, under + 114)
        elif place == "droite":
            marks += pill(x + w - 100, under, 88, 17) + pointer(n, x + w - 56, under + 20, under + 114)
        elif place == "logo-droite":
            at = middle + label / 2 + 52
            marks += pill(at - 34, under, 68, 17) + pointer(n, at, under + 20, under + 114)
        elif place == "bord":
            at = x + w * (0.68 if "centre" in places else 0.5)
            marks += pill(x + 14, under, w - 28, 19, dashed=True) + pointer(n, at, under + 24, under + 114)
        elif place == "facade":
            marks += (f'<rect x="{middle - label / 2 - 20:.0f}" y="{low - band - 4}" width="{label + 40:.0f}" height="{band + 8}" rx="{band / 2 + 4}" fill="{MARK}" fill-opacity="0.2" stroke="{MARK}" stroke-width="5"/>'
                      + pointer(n, middle, under + 6, under + 114))
    return body + marks


def back(x: float, y: float, w: float, h: float, places: dict[str, int]) -> str:
    """The TV from behind: its case, its sockets, its cable."""
    low = y + h
    vents = "".join(f'<rect x="{x + w * 0.29:.0f}" y="{y + h * 0.17 + 15 * i:.0f}" width="{w * 0.42:.0f}" height="6" rx="3" fill="#1c2238"/>' for i in range(3))
    screws = "".join(f'<circle cx="{x + w * across:.0f}" cy="{y + h * down:.0f}" r="6" fill="#1c2238"/>' for across in (0.4, 0.6) for down in (0.5, 0.72))
    sockets = "".join(f'<rect x="{x + w * 0.205:.0f}" y="{y + h * 0.42 + 20 * i:.0f}" width="26" height="11" rx="3" fill="#11162a"/>' for i in range(4))
    feet = "".join(f'<path d="M{foot - lean} {low} L{foot + lean} {low + 22}" stroke="#565f7d" stroke-width="9" stroke-linecap="round"/>'
                   for foot, lean in ((x + w * 0.21, 6), (x + w * 0.79, -6)))
    cable = f'<path d="M{x + w * 0.76:.0f} {y + h * 0.7:.0f} C{x + w * 0.86:.0f} {low + 6} {x + w * 0.9:.0f} {low + 40} {x + w + 34} {low + 44}" fill="none" stroke="#565f7d" stroke-width="8" stroke-linecap="round"/>'
    body = f"""{feet}<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#2b334f" stroke="#6d789b" stroke-width="3"/>
<rect x="{x + w * 0.14:.0f}" y="{y + h * 0.1:.0f}" width="{w * 0.72:.0f}" height="{h * 0.84:.0f}" rx="16" fill="#39425f"/>{vents}{screws}{sockets}{cable}"""
    marks = ""
    for place, n in places.items():
        if place == "coins":
            for left in (x - 9, x + w - 57):
                marks += pill(left, low - 60, 66, 66, dashed=True) + number(n, left + 33, low - 27, 24)
        elif place == "dos":
            left, right, top = x + 13, x + w - 13, y + h * 0.16
            band = f'M{left} {top:.0f} V{low - 13} H{right} V{top:.0f}'
            marks += (f'<path d="{band}" fill="none" stroke="{MARK}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round" opacity="0.22"/>'
                      f'<path d="{band}" fill="none" stroke="{MARK}" stroke-width="5" stroke-dasharray="14 11" stroke-linecap="round" stroke-linejoin="round"/>'
                      + number(n, x + w / 2, low - 13))
    return body + marks


def drawing(ident: str, width: int = WIDE[0], height: int = WIDE[1]) -> str:
    """Both sides of the same TV: the grey arrow walks around it."""
    name, places = PLACES[ident]
    order = {place: n for n, place in enumerate(places, 1)}
    around = '<path d="M716 128 C764 72 850 64 902 96 M880 106 L905 98 L899 72" fill="none" stroke="#8b95b4" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    return f"""<svg width="{width}" height="{height}" viewBox="0 0 1200 630" aria-hidden="true"><defs>
<linearGradient id="ecran" x2="1" y2="1"><stop stop-color="#232c4d"/><stop offset="1" stop-color="#0d1226"/></linearGradient>
<filter id="lueur" x="-60%" y="-160%" width="220%" height="420%"><feGaussianBlur stdDeviation="13"/></filter></defs>
{front(46, 62, 640, 384, name, order)}{around}{back(770, 134, 376, 226, order)}</svg>"""


def wide(ident: str, icon: str) -> str:
    return document("fr", PLACES[ident][0] or "TV", f"""
body {{ position: relative; width: {WIDE[0]}px; height: {WIDE[1]}px; background: {NIGHT}; }}
svg {{ display: block; }}
p {{ position: absolute; right: 56px; bottom: 44px; display: flex; align-items: center; gap: 18px; color: #fff; font-size: 44px; font-weight: 800; letter-spacing: -0.02em; }}
img {{ width: 78px; height: 78px; border-radius: 18px; }}""", f'{drawing(ident)}<p><img src="{icon}" alt="">Zapio</p>')


def tall(lang: str, title: str, lead: str, rows: list[tuple[str, str]], icon: str, site: str, rtl: bool = False) -> str:
    """rows: each brand and where its button is. rtl: the language is written from right to left."""
    brands = "".join(f"<li><b>{text(name)}</b><span>{text(place)}</span></li>" for name, place in rows)
    return document(lang, title, f"""
body {{ position: relative; width: {TALL[0]}px; height: {TALL[1]}px; background: {NIGHT}; color: #fff; direction: {"rtl" if rtl else "ltr"}; }}
main {{ padding: 56px 56px 0; }}
h1 {{ font-size: 66px; line-height: 1.08; letter-spacing: -0.03em; text-wrap: balance; }}
h1:is(:lang(ar), :lang(he), :lang(hi), :lang(th)) {{ line-height: 1.25; letter-spacing: normal; }}
main > p {{ margin-top: 18px; font-size: 35px; line-height: 1.3; color: #f0cfd3; text-wrap: balance; }}
svg {{ display: block; margin: 6px -36px 0; }}
ol {{ margin-top: 2px; }}
li {{ display: grid; grid-template-columns: 220px 1fr; align-items: baseline; gap: 20px; padding: {13 if len(rows) < 8 else 8 if len(rows) < 10 else 5}px 0; border-top: 2px solid rgba(255, 255, 255, 0.16); font-size: 32px; line-height: 1.25; }}
li b {{ font-size: 36px; color: {MARK}; }}
footer {{ position: absolute; left: 0; right: 0; bottom: 0; height: 128px; padding: 0 56px; display: flex; align-items: center; gap: 22px; background: #0b0710; font-size: 34px; line-height: 1.2; color: #f0cfd3; }}
footer img {{ width: 84px; height: 84px; border-radius: 19px; }}
footer b {{ display: block; color: #fff; font-size: 40px; }}
""", f'<main><h1>{text(title)}</h1><p>{text(lead)}</p>{drawing("allumer", 960, 504)}<ol>{brands}</ol></main>'
     f'<footer><img src="{icon}" alt=""><p><b>Zapio</b>{esc(site)}</p></footer>')
