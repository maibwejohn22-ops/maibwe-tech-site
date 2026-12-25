#!/usr/bin/env python3
"""Build the cards played on the piano: New Year, birthday and love, in four languages. The New Year
wish and « I love you » also exist in Lingala, Swahili and Haitian Creole, on pages that otherwise
speak French or English.

    python3 tools/cartes/build.py            # pages + sitemap entries
    python3 tools/cartes/build.py --images   # also (re)create the preview images
                                             # (needs Pillow and Chrome, or CHROME=/path/to/chrome)

Outputs (never edit them by hand, they are overwritten):
    public/pianova/<card>/index.html        https://johnmaibwe.com/pianova/<card>/      (fr-CA)
    public/<lg>/pianova/<card>/index.html   https://johnmaibwe.com/<lg>/pianova/<card>/ (en, es, pt)
    public/assets/cartes/<card>-<lg>.jpg    what WhatsApp shows with the link (--images only)
                        <card>-<wish>-<lg>.jpg   the same for a wish in another language
    public/sitemap.xml                      the block between the « cartes » markers

Texts and tunes come from cartes.json. The names are written in the link after « # », a part that
browsers never send: no page here depends on them. For the same reason a page announces no
canonical address and no og:url: an app that would open that address instead of the link it
received would lose the names. Script and styles: public/assets/cartes/carte.js and carte.css.
"""
from __future__ import annotations

import html
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PUBLIC = REPO / "public"
SITE = "https://johnmaibwe.com"
ASSETS = "/assets/cartes"
UPDATED = "2026-12-25"
DATA = json.loads((HERE / "cartes.json").read_text(encoding="utf-8"))
APP = json.loads((REPO / "tools/applications/apps.json").read_text(encoding="utf-8"))["pianova"]
WISHES = [{**DATA["cartes"][w["carte"]][w["interface"]], **w} for w in DATA["voeux"]]  # The card, with its own words.

UI = {
    "fr": dict(lang="fr-CA", og="fr_CA", name="Français", skip="Aller au contenu", trail="Vous êtes ici", langs="Autres langues",
               brand="Retour à l’accueil d’Applications John Maibwe", get="Disponible sur", faq="Questions", privacy="Confidentialité",
               made="est conçue au Québec par", contact="Contact", notes=["Do", "Ré", "Mi", "Fa", "Sol", "La", "Si"], play="jouer",
               marks="Google Play et Android sont des marques de Google LLC. WhatsApp est une marque de WhatsApp LLC.",
               credit="Son du piano : {name} d’Alexander Holm, {licence}, notes raccourcies.", deed="deed.fr"),
    "en": dict(lang="en", og="en_CA", name="English", skip="Skip to content", trail="You are here", langs="Other languages",
               brand="Back to the Applications John Maibwe home page", get="Get it on", faq="Questions", privacy="Privacy",
               made="is made in Québec by", contact="Contact", notes=list("CDEFGAB"), play="play",
               marks="Google Play and Android are trademarks of Google LLC. WhatsApp is a trademark of WhatsApp LLC.",
               credit="Piano sound: {name} by Alexander Holm, {licence}, notes shortened.", deed=""),
    "es": dict(lang="es", og="es_LA", name="Español", skip="Ir al contenido", trail="Estás aquí", langs="Otros idiomas",
               brand="Volver a la portada de Applications John Maibwe", get="Disponible en", faq="Preguntas", privacy="Privacidad",
               made="es una app creada en Quebec por", contact="Contacto", notes=["Do", "Re", "Mi", "Fa", "Sol", "La", "Si"], play="tocar",
               marks="Google Play y Android son marcas de Google LLC. WhatsApp es una marca de WhatsApp LLC.",
               credit="Sonido del piano: {name} de Alexander Holm, {licence}, notas acortadas.", deed="deed.es"),
    "pt": dict(lang="pt-BR", og="pt_BR", name="Português", skip="Ir para o conteúdo", trail="Você está aqui", langs="Outros idiomas",
               brand="Voltar à página inicial da Applications John Maibwe", get="Disponível no", faq="Perguntas", privacy="Privacidade",
               made="é um app criado no Quebec por", contact="Contato", notes=["Dó", "Ré", "Mi", "Fá", "Sol", "Lá", "Si"], play="tocar",
               marks="Google Play e Android são marcas da Google LLC. WhatsApp é uma marca da WhatsApp LLC.",
               credit="Som do piano: {name} de Alexander Holm, {licence}, notas encurtadas.", deed="deed.pt-br"),
}
PUBLISHER = {"@type": "Organization", "@id": SITE + "/#organization", "name": "Applications John Maibwe", "url": SITE + "/"}
HEART = "M0 .95C-1.35 .1-1.05-.85-.5-.85-.22-.85 0-.68 0-.42 0-.68 .22-.85 .5-.85 1.05-.85 1.35 .1 0 .95z"  # As in carte.js.
PLAY_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M5 3.2c0-.8.9-1.3 1.6-.9l13 8.8c.6.4.6 1.4 0 1.8l-13 8.8c-.7.4-1.6-.1-1.6-.9z"/></svg>')


def esc(s: str) -> str:
    """Text for the page. French punctuation keeps its space without starting a new line."""
    return html.escape(re.sub(r" (?=[?!:;»])|(?<=«) ", "\N{NO-BREAK SPACE}", s), quote=True)


def script(data: object) -> str:
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def root(lg: str) -> str:
    return "/" if lg == "fr" else f"/{lg}/"


def path(card: str, lg: str, wish: dict | None = None) -> str:
    return f"{root(lg)}pianova/{(wish or DATA['cartes'][card][lg])['adresse']}/"


def picture(card: str, lg: str, wish: dict | None = None) -> str:
    return f"{card}-{wish['langue']}-{lg}.jpg" if wish else f"{card}-{lg}.jpg"


def translations(card: str, wish: dict | None = None) -> dict[str, str]:
    """The addresses of the same page, for each language of the buttons."""
    if wish:
        return {w["interface"]: path(card, w["interface"], w) for w in WISHES if (w["carte"], w["langue"]) == (card, wish["langue"])}
    return {lg: path(card, lg) for lg in UI}


def or_english(address: str, lg: str) -> str:
    """The rest of the site does not speak every language: when it has no such page, the English one."""
    here = f"{root(lg)}{address}"
    return here if (PUBLIC / here.strip("/") / "index.html").exists() else f"/en/{address}"


def store(campaign: str) -> str:
    """Store link that says where the visit comes from, as on the other pages of the site."""
    origin = f"utm_source=johnmaibwe.com&utm_medium=site&utm_campaign={campaign}"
    return f"https://play.google.com/store/apps/details?id={APP['package']}&{origin}&referrer={quote(origin)}"


def app_strip(campaign: str, lg: str) -> str:
    """The app, below the card. page.js shows the last sentence as long as the gift lasts."""
    t = DATA["textes"][lg]
    return f"""<div class="suite">
          <img src="/assets/applications/pianova-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])} <b class="cadeau" hidden>{esc(t['cadeau'])}</b></p>
          <a class="btn" href="{esc(store(campaign))}" rel="noopener">{PLAY_SVG}<span><small>{UI[lg]['get']}</small>Google Play</span></a>
        </div>"""


def wish_links(card: str, lg: str, wish: dict | None) -> str:
    """The same card with the wish in another language."""
    words = [w for w in WISHES if (w["carte"], w["interface"]) == (card, lg)]
    if not words:
        return ""
    pages = [(None, UI[lg]["name"].lower() if lg == "fr" else UI[lg]["name"]), *((w, w["nom_langue"]) for w in words)]
    links = "".join(f'<li><a href="{path(card, lg, w)}">{esc(name)}</a></li>' for w, name in pages if w != wish)
    return f"""
        <p class="voeux">{esc(DATA['cartes'][card][lg]['voeux'])}</p>
        <ul class="liens" role="list">{links}</ul>"""


def page(card: str, lg: str, wish: dict | None = None) -> str:
    base, t, u = DATA["cartes"][card][lg], DATA["textes"][lg], UI[lg]
    c = wish or base
    campaign = c.get("campagne", DATA["cartes"][card]["campagne"])
    messages = [*wish["messages"], *base["messages"]] if wish else base["messages"]
    paths = translations(card, wish)
    url, app_page = SITE + paths[lg], or_english("pianova/", lg)
    online = f"{app_page}{UI['en' if app_page.startswith('/en/') else lg]['play']}/"
    learn, lesson_text = c.get("morceau", ("", ""))
    lesson = f"{root(lg)}pianova/{learn}/"
    if not learn or not (PUBLIC / lesson.strip("/") / "index.html").exists():  # No page for this song in this language.
        lesson, lesson_text = online, t["essayer"]
    faq = [*([wish["question"]] if wish else []), *t["questions"], [t["question_musique"], c["musique"]]]
    ld = script({"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "@id": url + "#outil", "name": c["h1"], "url": url, "description": c["description"],
         "applicationCategory": APP["category"], "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
         "isAccessibleForFree": True, "inLanguage": u["lang"], "publisher": PUBLISHER},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Pianova", "item": SITE + app_page},
            {"@type": "ListItem", "position": 2, "name": c["nom"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": u["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ]})
    texts = script({
        **{k: t[k] for k in ("carte_pour", "carte", "signe", "attente", "jouez", "bravo")},
        **{k: c.get(k) or t[k] for k in ("partage", "partage_nom")},
        "formule": c["formule"], "formule_nom": c["formule_nom"], "messages": messages, "nom_air": c["air"], "air": DATA["airs"][card], "notes": u["notes"], "envol": DATA["cartes"][card]["envol"],
    })
    alternates = "".join(f'\n  <link rel="alternate" hreflang="{x}" href="{SITE + to}">'
                         for x, to in [*paths.items(), ("x-default", paths["en"])]) if len(paths) > 1 else ""
    langs = " ".join(f'<a href="{to}" hreflang="{UI[x]["lang"]}" lang="{x}">{UI[x]["name"]}</a>' for x, to in paths.items() if x != lg)
    langs = langs and f'      <nav aria-label="{u["langs"]}">{langs}</nav>\n'
    options = "".join(f"<option>{esc(m)}</option>" for m in base["messages"])
    if wish:  # carte.js counts the messages in this order.
        own = "".join(f'<option lang="{wish["langue"]}">{esc(m)}</option>' for m in wish["messages"])
        options = f'<optgroup label="{esc(wish["nom_langue"].capitalize())}">{own}</optgroup><optgroup label="{u["name"]}">{options}</optgroup>'
    questions = "".join(f"\n          <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    others = "".join(f'<li><a href="{path(x, lg)}">{esc(DATA["cartes"][x][lg]["nom"])}</a></li>' for x in DATA["cartes"] if wish or x != card)
    credit = u["credit"].format(
        name='<a href="https://sfzinstruments.github.io/pianos/salamander" rel="noopener">Salamander Grand Piano</a>',
        licence=f'<a href="https://creativecommons.org/licenses/by/3.0/{u["deed"]}" rel="license noopener">CC BY 3.0</a>')
    send = f"""<a class="btn whatsapp" href="https://wa.me/" target="_blank" rel="noopener">{esc(t['whatsapp'])}</a>
            <button type="button" class="autre" data-partager="" data-copie="{esc(t['copie'])}">{esc(t['autrement'])}</button>"""
    return f"""<!doctype html>
<html lang="{u['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(c['titre'])}</title>
  <meta name="description" content="{esc(c['description'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#05070d">{alternates}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="manifest" href="/assets/applications/pianova-manifest.json">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="{u['og']}">
  <meta property="og:title" content="{esc(c['apercu'])}">
  <meta property="og:description" content="{esc(t['son'])}">
  <meta property="og:image" content="{SITE}{ASSETS}/{picture(card, lg, wish)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/applications/applications.css">
  <link rel="stylesheet" href="/assets/outils/outils.css">
  <link rel="stylesheet" href="{ASSETS}/carte.css">
  <script src="{ASSETS}/carte.js"></script>
  <script src="/assets/applications/page.js" defer></script>
  <script type="application/ld+json">{ld}</script>
</head>
<body class="{card}" style="--accent:{APP['accent']};--glow:{APP['glow']}">
  <a class="sr-only" href="#main">{u['skip']}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{or_english('', lg)}" aria-label="{u['brand']}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
    </div>
  </header>

  <main id="main">
    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{app_page}">Pianova</a></nav>
        <h1 id="h1">{esc(c['h1'])}</h1>
        <p class="lead">{esc(c['intro'])}</p>{wish_links(card, lg, wish)}
        <form class="jeu creer" id="creer" autocomplete="off">
          <label>{esc(t['pour'])} <input id="a" maxlength="30" placeholder="{esc(t['prenom'])}"></label>
          <label>{esc(t['de'])} <input id="de" maxlength="30" placeholder="{esc(t['votre_prenom'])}"></label>
          <label class="large">{esc(t['message'])} <select id="message">{options}</select></label>
          <div class="envoi large">
            <button class="btn">{esc(t['voir'])}</button>
            {send}
          </div>
          <p class="prive large">{esc(t['prive'])}</p>
        </form>
        {app_strip(campaign, lg)}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{u['faq']}</h2>{questions}
        </div>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list">{others}<li><a href="{online}">{esc(t['essayer'])}</a></li></ul>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>Pianova {u['made']} <a href="{or_english('', lg)}">Applications John Maibwe (AJM)</a>.</p>
{langs}      <nav aria-label="Pianova">
        <a href="/pianova/confidentialite.html">{u['privacy']}</a>
        <a href="mailto:john@johnmaibwe.com">{u['contact']}</a>
      </nav>
      <p>{credit}</p>
      <p>{u['marks']}</p>
    </div>
  </footer>

  <section class="carte" id="carte" role="dialog" aria-modal="true" aria-label="{esc(t['carte'])}" tabindex="-1">
    <canvas id="ciel" aria-hidden="true"></canvas>
    <div class="scene">
      <div class="couverture">
        <p class="pour"><span id="pour"></span> <bdi class="grand" id="pour_nom"></bdi></p>
        <p id="signe"></p>
        <button type="button" class="btn" id="ouvrir">{esc(t['ouvrir'])}</button>
        <small>{esc(t['son'])}</small>
      </div>
      <div class="voeu">
        <span class="formule" id="formule"{f' lang="{wish["langue"]}"' if wish else ''}></span>
        <bdi class="grand" id="nom"></bdi>
        <p class="souhait" id="souhait"></p>
        <p class="signature" id="signature" dir="auto"></p>
      </div>
    </div>
    <div class="bas">
      <p class="consigne" id="consigne" role="status"></p>
      <div id="clavier" role="group" aria-label="{esc(t['clavier'])}"></div>
      <div class="envoi">
            {send}
      </div>
      <div class="apres">
        <div class="envoi">
          <button type="button" class="btn" id="mon_tour">{esc(t['mon_tour'])}</button>
          <button type="button" class="autre" id="revoir">{esc(t['revoir'])}</button>
        </div>
        {app_strip(campaign, lg)}
        <a href="{lesson}">{esc(lesson_text)}</a>
      </div>
    </div>
    <button type="button" class="fermer" id="fermer" aria-label="{esc(t['fermer'])}">×</button>
  </section>
  <script type="application/json" id="textes">{texts}</script>
</body>
</html>
"""


def sitemap() -> None:
    """First block of the file: the other scripts add theirs at the end."""
    rows = ""
    groups = [translations(card) for card in DATA["cartes"]]
    groups += {w["langue"]: translations(w["carte"], w) for w in WISHES}.values()
    for paths in groups:
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE + to}"/>'
                        for x, to in [*paths.items(), ("x-default", paths["en"])]) if len(paths) > 1 else ""
        rows += "".join(f"  <url><loc>{SITE + to}</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority>{links}</url>\n" for to in paths.values())
    f = PUBLIC / "sitemap.xml"
    x = re.sub(r"  <!-- cartes: start -->.*?<!-- cartes: end -->\n", "", f.read_text(encoding="utf-8"), flags=re.S)
    head, tail = re.split(r"(?<=xhtml\">)\n", x, maxsplit=1)
    f.write_text(f"{head}\n  <!-- cartes: start -->\n{rows}  <!-- cartes: end -->\n{tail}", encoding="utf-8")


# ---------- Preview images ----------

def chrome() -> str:
    found = os.environ.get("CHROME") or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome"))), "")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not found and not Path(mac).exists():
        raise SystemExit("Chrome not found: set CHROME=/path/to/chrome")
    return found or mac


def fireworks(dice: random.Random) -> str:
    out = ""
    for x, y, reach, color in ((170, 150, 120, "#ffd98a"), (1010, 130, 135, "#ff7eae"), (385, 95, 70, "#8fd0ff"),
                               (820, 85, 65, "#c3a1ff"), (75, 330, 60, "#ffb067"), (1120, 330, 70, "#8fd0ff")):
        for i in range(40):
            a, far = 2 * math.pi * i / 40, reach * dice.uniform(0.6, 1)
            near = far * 0.72
            out += (f'<line x1="{x + math.cos(a) * near:.0f}" y1="{y + math.sin(a) * near:.0f}" x2="{x + math.cos(a) * far:.0f}" '
                    f'y2="{y + math.sin(a) * far:.0f}" stroke="{color}" stroke-width="3.5" stroke-linecap="round" opacity="{dice.uniform(0.55, 1):.2f}"/>')
    return out


def balloons(dice: random.Random) -> str:
    out = ""
    colors = ("#ff5f8f", "#ffb454", "#ffe27a", "#6fd6a8", "#64b5ff", "#b592ff")
    for i, (x, y) in enumerate(((75, 190), (190, 90), (205, 300), (95, 390), (405, 72), (600, 62), (795, 72), (1010, 90), (1128, 195), (1000, 305), (1108, 400))):
        r = dice.uniform(34, 48)
        out += (f'<path d="M{x} {y + r * 1.2:.0f}q-10 45 4 90" stroke="#fff" stroke-width="2" fill="none" opacity=".5"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="{r:.0f}" ry="{r * 1.2:.0f}" fill="{colors[i % 6]}"/>'
                f'<ellipse cx="{x - r * .35:.0f}" cy="{y - r * .45:.0f}" rx="{r * .16:.0f}" ry="{r * .3:.0f}" fill="#fff" opacity=".5" transform="rotate(24 {x} {y})"/>')
    return out


def hearts(dice: random.Random) -> str:
    out = ""
    colors = ("#ff5f8f", "#ffc2d4", "#ff7a6b", "#ffd98a", "#ff8fb1")
    for i, (x, y) in enumerate(((78, 175), (195, 82), (150, 300), (88, 400), (400, 66), (610, 52), (815, 66), (1015, 86), (1130, 185), (1050, 300), (1115, 402))):
        out += (f'<path d="{HEART}" transform="translate({x} {y}) rotate({dice.uniform(-20, 20):.0f}) scale({dice.uniform(30, 48):.0f})" '
                f'fill="{colors[i % 5]}" opacity="{dice.uniform(0.75, 1):.2f}"/>')
    return out


def keys() -> str:
    """Two octaves, with one lit key under the title."""
    width = 1200 / 14
    white = "".join(f'<rect x="{i * width + 1:.1f}" y="480" width="{width - 2:.1f}" height="170" rx="9" fill="{"#ffd27a" if i == 7 else "#f7f4f1"}"/>' for i in range(14))
    black = "".join(f'<rect x="{(i + 1) * width - 25:.1f}" y="476" width="50" height="98" rx="7" fill="#15131f"/>' for i in range(13) if i % 7 not in (2, 6))
    return white + black


def images() -> None:
    from PIL import Image
    font = (PUBLIC / ASSETS.strip("/") / "playfair-latin.woff2").as_uri()
    skies = {"nouvel-an": "radial-gradient(130% 90% at 50% 112%, #7b2457 0%, #2a1550 46%, #0a0a20 100%)",
             "anniversaire": "radial-gradient(120% 95% at 50% 110%, #f0716b 0%, #a22d6b 42%, #35185f 100%)",
             "amour": "radial-gradient(120% 95% at 50% 110%, #d94a6a 0%, #7d1b45 44%, #260a26 100%)"}
    for card, drawing in (("nouvel-an", fireworks), ("anniversaire", balloons), ("amour", hearts)):
        for lg, wish in [*((lg, None) for lg in UI), *((w["interface"], w) for w in WISHES if w["carte"] == card)]:
            title = (wish or DATA["cartes"][card][lg])["image"]
            with tempfile.TemporaryDirectory() as folder:
                source, shot = Path(folder, "image.html"), Path(folder, "image.png")
                source.write_text(f"""<!doctype html><meta charset="utf-8"><style>
                  @font-face {{ font-family: P; src: url("{font}"); }}
                  body {{ margin: 0; width: 1200px; height: 630px; overflow: hidden; background: {skies[card]}; text-align: center; color: #fff; }}
                  svg {{ position: absolute; inset: 0; }} div {{ position: absolute; inset: 0; padding: 150px 150px 0; }}
                  b {{ display: block; text-wrap: balance; font: 116px/1.06 P; color: #ffe3a6; text-shadow: 0 4px 30px rgba(0, 0, 0, .55); }}
                  span {{ display: block; margin-top: 22px; font: 600 40px "Inter", "Liberation Sans", Arial, sans-serif; text-shadow: 0 2px 16px rgba(0, 0, 0, .7); }}
                  </style><svg viewBox="0 0 1200 630">{drawing(random.Random(7))}{keys()}</svg>
                  <div><b>{esc(title)}</b><span>{esc(DATA['textes'][lg]['carte'])}</span></div>""", encoding="utf-8")
                subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630",
                                f"--user-data-dir={folder}/profil", f"--screenshot={shot}", source.as_uri()], check=True, capture_output=True, timeout=60)
                Image.open(shot).convert("RGB").save(PUBLIC / ASSETS.strip("/") / picture(card, lg, wish), quality=84, optimize=True)


def main() -> None:
    if "--images" in sys.argv:
        images()
    pages = [*((card, lg, None) for card in DATA["cartes"] for lg in UI), *((w["carte"], w["interface"], w) for w in WISHES)]
    for card, lg, wish in pages:
        target = PUBLIC / path(card, lg, wish).strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(card, lg, wish), encoding="utf-8")
    sitemap()
    print(f"{len(pages)} card pages")


if __name__ == "__main__":
    main()
