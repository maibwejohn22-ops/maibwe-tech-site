"""The pictures of the safe ID copy (Pagelo): two photos of a card that does not exist, to try the
tool with, and the poster of the tool.

    python3 tools/applications/build.py --exemple    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

Nothing here comes from a real document. The country is Utopia (UTO), the one that the specimens of
the International Civil Aviation Organization use, and the card says SPECIMEN on both sides. Texts:
« affiche » in outils.json, es.json and pt.json.
"""
from __future__ import annotations

from defis import TALL, WIDE, document, text
from imprimer import esc

SIZE = (1280, 960)
SIDES = {
    "recto": """
      <header>UTOPIA <span>SPECIMEN</span></header>
      <svg class="face" viewBox="0 0 70 90"><rect width="70" height="90" fill="#dfe6ee"/><circle cx="35" cy="34" r="16" fill="#7c8ea6"/>
        <path d="M5 90c0-22 13-33 30-33s30 11 30 33z" fill="#7c8ea6"/></svg>
      <dl><dt>Name</dt><dd>SPECIMEN</dd><dt>First name</dt><dd>ALEX</dd><dt>Date of birth</dt><dd>01 01 2000</dd>
        <dt>Card number</dt><dd>UT0000000</dd></dl>
      <svg class="nom" viewBox="0 0 120 40"><path d="M6 32C16 6 24 4 25 14s-3 16 2 17 9-26 14-25-9 24-2 25 10-13 15-12-1 12 5 11 6-10 12-9 7 9 33 1"
        fill="none" stroke="#22304f" stroke-width="2.4" stroke-linecap="round"/></svg>""",
    "verso": """
      <header>UTOPIA <span>SPECIMEN</span></header>
      <dl class="dos"><dt>Address</dt><dd>1 EXAMPLE STREET</dd><dt>Issued</dt><dd>01 01 2025</dd><dt>Expires</dt><dd>01 01 2035</dd></dl>
      <pre>I&lt;UTOUT00000000&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;
0001010X3501010UTO&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;0
SPECIMEN&lt;&lt;ALEX&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;</pre>""",
}
CARD = """
article { position: absolute; width: 856px; height: 540px; padding: 34px 40px; border-radius: 32px;
  background: repeating-radial-gradient(circle at 80% 120%, #0000 0 9px, #5b8fb01f 9px 11px), linear-gradient(120deg, #eaf4f3, #cfe3ee 55%, #e8e4f3); }
header { font-size: 40px; font-weight: 800; letter-spacing: .06em; display: flex; justify-content: space-between; color: #24508a; }
header span { color: #b3263c; }
.face { position: absolute; left: 40px; top: 118px; width: 214px; border-radius: 10px; }
.nom { position: absolute; right: 44px; bottom: 26px; width: 250px; }
dl { position: absolute; left: 296px; top: 112px; }
dt { font-size: 21px; color: #4d6184; }
dd { font-size: 33px; font-weight: 700; margin: 0 0 13px; }
.dos { left: 40px; display: grid; grid-template-columns: 170px 1fr; align-items: baseline; }
pre { position: absolute; left: 40px; bottom: 34px; font: 700 41.2px/1.25 "Liberation Mono", monospace; }
"""
TILT = {"recto": "rotateX(17deg) rotateZ(-7deg)", "verso": "rotateX(14deg) rotateY(-5deg) rotateZ(5deg)"}


def photo(side: str) -> str:
    """The card on a wooden table, seen at an angle."""
    style = f"""
body {{ width: {SIZE[0]}px; height: {SIZE[1]}px; display: grid; place-items: center; perspective: 960px; color: #1c2740;
  background: repeating-linear-gradient(92deg, #0000 0 150px, #0003 150px 153px), linear-gradient(115deg, #8a5a38, #5f3a22); }}
body::after {{ content: ""; position: absolute; inset: 0; background: radial-gradient(circle at 30% 15%, #fff2 0, #0000 45%, #0005 100%); }}
article {{ transform: {TILT[side]}; box-shadow: 0 18px 34px #0008, 0 2px 4px #0006; }}
"""
    return document("en", "Specimen", CARD + style, f"<article>{SIDES[side]}</article>")


def poster(lang: str, t: dict, accent: str, icon: str, site: str, size: tuple[int, int]) -> str:
    """What the tool makes, beside (WIDE, the picture that goes with the link) or above (TALL, to save
    or to pin) what it is for."""
    title, *points = t["affiche"]
    tall = size == TALL
    sides = "".join(f"<article>{side}</article>" for side in SIDES.values())
    words = esc(t["boutons"]["modele"]) + " · 12.01.2027    "
    lines = "".join(f'<text x="{-40 - 170 * (n % 3)}" y="{40 * n}">{words * 5}</text>' for n in range(-6, 30))
    style = f"""
body {{ width: {size[0]}px; height: {size[1]}px; padding: {"70px 76px 60px" if tall else "0 74px"}; display: flex; align-items: center; color: #fff;
  flex-direction: {"column" if tall else "row"}; gap: {"44px" if tall else "50px"}; background: linear-gradient(150deg, {accent}, #17153f 75%); }}
.texte {{ {"display: contents" if tall else "flex: 1"}; }}
h1 {{ font-size: {82 if tall else 58}px; line-height: 1.06; letter-spacing: -0.025em; font-weight: 800; text-wrap: balance; {"text-align: center" if tall else "margin: 22px 0 26px"}; }}
.texte img {{ width: 84px; height: 84px; border-radius: 19px; border: 2px solid #fff3; {"display: none" if tall else ""} }}
ol {{ gap: {"18px" if tall else "12px"}; font-size: {40 if tall else 30}px; line-height: 1.25; font-weight: 600; {"order: 2; align-self: start; margin-left: 40px" if tall else ""}; }}
ol li::before {{ content: "✓"; margin-right: 16px; color: #ffd76a; }}
.texte strong {{ font-size: {33 if tall else 25}px; font-weight: 600; color: #d9d8ff; {"order: 3; text-align: center" if tall else "display: block; margin-top: 26px"}; }}
.feuille {{ position: relative; flex: none; width: 400px; height: 566px; overflow: hidden; background: #fff; color: #1c2740; border-radius: 4px; box-shadow: 0 24px 60px #0008;
  transform: rotate(3deg){" scale(1.36)" if tall else ""}; {"order: 1; margin: 118px 0 122px" if tall else ""}; }}
article {{ left: 60px; top: 78px; transform: scale(.327); transform-origin: 0 0; box-shadow: 0 0 0 4px #b9bfcc; }}
article + article {{ top: 298px; }}
article::after {{ content: ""; position: absolute; background: #101218; right: 36px; bottom: 26px; width: 280px; height: 96px; }}
article + article::after {{ left: 26px; right: 26px; bottom: 26px; width: auto; height: 176px; }}
.feuille > svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.feuille text {{ font: 700 15px Inter, Arial, sans-serif; fill: #96143c; fill-opacity: .5; white-space: pre; }}
"""
    *points, foot = points
    return document(lang, title, CARD + style,
                    f'<div class="texte"><img src="{icon}" alt=""><h1>{text(title)}</h1><ol>{"".join(f"<li>{text(x)}</li>" for x in points)}</ol>'
                    f'<strong>{text(foot)}<br>{esc(site)}</strong></div>'
                    f'<div class="feuille">{sides}<svg><g transform="rotate(-28 200 283)">{lines}</g></svg></div>')
