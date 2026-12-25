"""The pictures of the sign for guests, and of the page its second code opens (Zapio).

    python3 tools/applications/build.py --affiche    # needs Chrome (or CHROME=/path/to/chrome) and Pillow

The sign is drawn by the script of its page (public/assets/outils/affiche.js), so that the pictures always
show what people print. Texts: maison.json; the words on the sign, in 35 languages: maison-langues.json.
"""
from __future__ import annotations

import json
from pathlib import Path

from defis import TALL, WIDE, document, text
from imprimer import esc

NIGHT = "radial-gradient(90% 120% at 0% 0%, #5a1622 0%, #220d17 52%, #0b0710 100%)"
WALL = "linear-gradient(#f4efe6 0 78%, #e4dac8 78% 100%)"


def sign(scripts: Path, words: dict, choice: dict, addresses: dict, icon: str) -> str:
    """The sign itself: the script of the page, with an invented network."""
    data = json.dumps({"langues": {lg: words[lg] for lg in (choice["langue"], choice["seconde"])}, "adresses": addresses}, ensure_ascii=False)
    code = "\n".join((scripts / name).read_text(encoding="utf-8") for name in ("qr.js", "affiche.js"))
    return (f'<canvas></canvas><img id="icone" src="{icon}" alt=""><script>{code}</script><script>onload = () => Affiche.dessiner('
            f'document.querySelector("canvas"), {json.dumps(choice, ensure_ascii=False)}, '
            f'{{ ...{data}, icone: document.getElementById("icone") }});</script>')


FRAME = """
canvas { display: block; width: 100%; }
#icone { position: absolute; width: 1px; height: 1px; opacity: 0; }
.cadre { background: #fff; border: 12px solid #2b2320; padding: 12px; box-shadow: 0 26px 46px rgba(60, 40, 20, 0.28), 0 4px 10px rgba(60, 40, 20, 0.2); }
"""


def wide(lang: str, title: str, subtitle: str, drawn: str, icon: str, site: str) -> str:
    """The sign in its frame, beside its name: the picture that goes with the link."""
    style = FRAME + f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; padding: 0 64px; display: flex; align-items: center; gap: 60px; background: {WALL}; }}
.mots {{ flex: 1; }}
h1 {{ font-size: {66 if len(title) < 30 else 58}px; line-height: 1.05; letter-spacing: -0.025em; font-weight: 800; text-wrap: balance; }}
.mots p {{ font-size: 32px; line-height: 1.32; color: #4b5165; margin: 20px 0 30px; text-wrap: balance; }}
.app {{ display: flex; align-items: center; gap: 16px; font-size: 25px; font-weight: 700; }}
.app img {{ width: 64px; height: 64px; border-radius: 15px; }}
.cadre {{ flex: none; width: 424px; }}
"""
    return document(lang, title, style, f'<div class="mots"><h1>{text(title)}</h1><p>{text(subtitle)}</p><div class="app"><img src="{icon}" alt="">{esc(site)}</div></div>'
                                        f'<div class="cadre">{drawn}</div>')


def tall(lang: str, title: str, subtitle: str, drawn: str, icon: str, site: str) -> str:
    """The sign standing on a shelf: the picture to pin or to send."""
    top = 408  # The frame is 944 pixels high and stands on the shelf, at 1352.
    style = FRAME + f"""
body {{ width: {TALL[0]}px; height: {TALL[1]}px; text-align: center; background: linear-gradient(#f4efe6 0 1352px, #c9a982 1352px 1376px, #b08f68 1376px 1382px, #ece4d6 1382px); }}
.mots {{ height: {top}px; padding: 0 60px; display: flex; flex-direction: column; justify-content: center; }}
h1 {{ font-size: {72 if len(title) < 30 else 62}px; line-height: 1.05; letter-spacing: -0.025em; font-weight: 800; text-wrap: balance; }}
.sous {{ font-size: 32px; line-height: 1.3; color: #4b5165; margin: 16px 0 0; text-wrap: balance; }}
.cadre {{ position: absolute; left: 130px; top: {top}px; width: 740px; }}
.app {{ position: absolute; left: 0; right: 0; top: 1406px; display: flex; align-items: center; justify-content: center; gap: 18px; font-size: 32px; font-weight: 700; }}
.app img {{ width: 64px; height: 64px; border-radius: 15px; }}
"""
    return document(lang, title, style, f'<div class="mots"><h1>{text(title)}</h1><p class="sous">{text(subtitle)}</p></div><div class="cadre">{drawn}</div>'
                                        f'<div class="app"><img src="{icon}" alt="">{esc(site)}</div>')


def phones(lang: str, title: str, subtitle: str, screen: str, icon: str) -> str:
    """One remote per phone: the picture that goes with the link of the received page."""
    style = f"""
body {{ width: {WIDE[0]}px; height: {WIDE[1]}px; background: {NIGHT}; color: #fff; }}
.mots {{ position: absolute; left: 64px; top: 0; height: {WIDE[1]}px; width: 500px; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; }}
.mots img {{ width: 92px; height: 92px; border-radius: 21px; }}
h1 {{ font-size: {60 if len(title) < 42 else 54}px; line-height: 1.07; letter-spacing: -0.025em; font-weight: 800; margin: 26px 0 18px; text-wrap: balance; }}
p {{ font-size: 30px; line-height: 1.32; color: #e6cfd3; text-wrap: balance; }}
i {{ position: absolute; display: block; width: 258px; height: 566px; border-radius: 42px; background: url("{screen}") -30px -112px / 312px auto no-repeat; box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55); }}
"""
    places = ((612, 60, -9), (906, 60, 9), (759, 26, 0))  # the one in the middle comes last, above the others
    body = "".join(f'<i style="left:{x}px;top:{y}px;transform:rotate({a}deg)"></i>' for x, y, a in places)
    return document(lang, title, style, f'<div class="mots"><img src="{icon}" alt=""><h1>{text(title)}</h1><p>{text(subtitle)}</p></div>{body}')
