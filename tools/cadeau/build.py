#!/usr/bin/env python3
"""Build the New Year gift page, in four languages: Pro is free in four Android apps until January 10, 2027.

    python3 tools/cadeau/build.py            # pages + sitemap entries
    python3 tools/cadeau/build.py --images   # also (re)create the preview images
                                             # (needs Pillow and Chrome, or CHROME=/path/to/chrome)

Outputs (never edit them by hand, they are overwritten):
    public/cadeau/index.html, public/en/gift/, public/es/regalo/, public/pt/presente/
    public/assets/cadeau/<lg>.jpg   what WhatsApp shows with the link (--images only)
    public/sitemap.xml              the block between the « cadeau » markers

Texts come from cadeau.json. The apps decide on their own, from the phone's clock, whether the gift
is open: cadeau.js and the ribbon in page.js use the same last day. After it, the page says so by
itself. To remove everything later: this folder, its outputs and the ribbon in page.js.
"""
from __future__ import annotations

import html
import json
import os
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
ASSETS = "/assets/cadeau"
UPDATED = "2026-12-24"
DATA = json.loads((HERE / "cadeau.json").read_text(encoding="utf-8"))
APPS = json.loads((REPO / "tools/applications/apps.json").read_text(encoding="utf-8"))
ORIGIN = "utm_source=johnmaibwe.com&utm_medium=site&utm_campaign=gift"

UI = {
    "fr": dict(lang="fr-CA", og="fr_CA", name="Français", skip="Aller au contenu", langs="Autres langues", get="Disponible sur",
               brand="Retour à l’accueil d’Applications John Maibwe", made="Applications conçues au Québec par", contact="Contact",
               marks="Google Play, Android et Google TV sont des marques de Google LLC. Les autres noms sont des marques de leurs propriétaires, sans lien avec nous."),
    "en": dict(lang="en", og="en_CA", name="English", skip="Skip to content", langs="Other languages", get="Get it on",
               brand="Back to the Applications John Maibwe home page", made="Apps made in Québec by", contact="Contact",
               marks="Google Play, Android and Google TV are trademarks of Google LLC. Other names are trademarks of their owners, who are not affiliated with us."),
    "es": dict(lang="es", og="es_LA", name="Español", skip="Ir al contenido", langs="Otros idiomas", get="Disponible en",
               brand="Volver a la portada de Applications John Maibwe", made="Apps creadas en Quebec por", contact="Contacto",
               marks="Google Play, Android y Google TV son marcas de Google LLC. Los demás nombres son marcas de sus propietarios, sin relación con nosotros."),
    "pt": dict(lang="pt-BR", og="pt_BR", name="Português", skip="Ir para o conteúdo", langs="Outros idiomas", get="Disponível no",
               brand="Voltar à página inicial da Applications John Maibwe", made="Apps criados no Quebec por", contact="Contato",
               marks="Google Play, Android e Google TV são marcas da Google LLC. Os outros nomes são marcas de seus proprietários, sem ligação conosco."),
}
PUBLISHER = {"@type": "Organization", "@id": SITE + "/#organization", "name": "Applications John Maibwe", "url": SITE + "/"}
PLAY_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M5 3.2c0-.8.9-1.3 1.6-.9l13 8.8c.6.4.6 1.4 0 1.8l-13 8.8c-.7.4-1.6-.1-1.6-.9z"/></svg>')
BOX_SVG = """<svg viewBox="0 0 440 250" overflow="visible" aria-hidden="true">
            <defs><radialGradient id="lueur"><stop offset="0" stop-color="#ffe9ae" stop-opacity=".9"/><stop offset=".45" stop-color="#ffe09a" stop-opacity=".34"/><stop offset="1" stop-color="#ffe09a" stop-opacity="0"/></radialGradient></defs>
            <ellipse cx="220" cy="66" rx="220" ry="100" fill="url(#lueur)"/>
            <path d="M70 92 100 62h240l30 30z" fill="#073d2f"/>
            <path d="M70 92 100 62 74 34 30 70zM370 92 340 62l26-28 44 36z" fill="#139a72"/>
            <path d="M70 92h300v138a10 10 0 0 1-10 10H80a10 10 0 0 1-10-10z" fill="#0f7f5f"/>
            <path d="M70 92h300v14H70z" fill="#0b6249"/>
            <path d="M197 92h46v148h-46z" fill="#f4cd72"/>
            <path d="M220 166c-14-34-62-40-64-16s36 30 64 16zm0 0c14-34 62-40 64-16s-36 30-64 16z" fill="#ffe09a"/>
            <path d="M220 166c-10 22-24 36-40 42l8-20-18-4c20-4 36-10 50-18zm0 0c10 22 24 36 40 42l-8-20 18-4c-20-4-36-10-50-18z" fill="#e9b94f"/>
            <circle cx="220" cy="165" r="11" fill="#fff0c4"/>
          </svg>"""


def esc(s: str) -> str:
    """Text for the page. French punctuation keeps its space without starting a new line."""
    return html.escape(re.sub(r" (?=[?!:;»])|(?<=«) ", "\N{NO-BREAK SPACE}", s), quote=True)


def root(lg: str) -> str:
    return "/" if lg == "fr" else f"/{lg}/"


def path(lg: str) -> str:
    return root(lg) + DATA[lg]["adresse"]


def or_english(address: str, english: str, lg: str) -> str:
    """The rest of the site does not speak every language: when it has no such page, the English one."""
    here = root(lg) + address
    return here if (PUBLIC / here.strip("/") / "index.html").exists() else f"/en/{english}"


def store(app: str) -> str:
    """Store link that says where the visit comes from, as on the other pages of the site."""
    return f"https://play.google.com/store/apps/details?id={APPS[app]['package']}&{ORIGIN}&referrer={quote(ORIGIN)}"


def share(lg: str) -> str:
    t = DATA[lg]
    return f"""<div class="envoi">
            <a class="btn whatsapp" href="https://wa.me/?text={quote(t['message'] + ' ' + SITE + path(lg))}" target="_blank" rel="noopener">{esc(t['whatsapp'])}</a>
            <button type="button" class="autre" data-partager="{esc(t['message'])}" data-copie="{esc(t['copie'])}">{esc(t['autrement'])}</button>
          </div>"""


def card(app: str, lg: str) -> str:
    kind, gift = DATA[lg]["applications"][app]
    return f"""
          <li class="card" style="--accent:{APPS[app]['accent']}">
            <img src="/assets/applications/{app}-icon.webp" width="72" height="72" alt="">
            <p class="nom"><strong>{APPS[app]['name']} Pro</strong><span class="offert avant">{esc(DATA[lg]['offert'])}</span><br>{esc(kind)}</p>
            <p class="contenu">{esc(gift)}</p>
            <a class="btn" href="{esc(store(app))}" rel="noopener">{PLAY_SVG}<span><small>{UI[lg]['get']}</small>Google Play</span> <span class="sr-only">{APPS[app]['name']}</span></a>
          </li>"""


def page(lg: str) -> str:
    t, u = DATA[lg], UI[lg]
    paths = {x: path(x) for x in UI}
    url, home = SITE + paths[lg], or_english("", "", lg)
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": t["h1"], "description": t["description"], "inLanguage": u["lang"], "publisher": PUBLISHER},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": u["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
    ]}, ensure_ascii=False).replace("</", "<\\/")
    alternates = "".join(f'\n  <link rel="alternate" hreflang="{x}" href="{SITE + to}">' for x, to in [*paths.items(), ("x-default", paths["en"])])
    langs = " ".join(f'<a href="{paths[x]}" hreflang="{UI[x]["lang"]}" lang="{x}">{UI[x]["name"]}</a>' for x in UI if x != lg)
    icons = "".join(f'\n          <img src="/assets/applications/{app}-icon.webp" width="96" height="96" alt="" style="--i:{i}">' for i, app in enumerate(t["applications"]))
    steps = "".join(f"\n          <li class=\"card\"><h3>{esc(name)}</h3><p>{esc(text)}</p></li>" for name, text in t["etapes"])
    questions = "".join(f"\n          <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faq"])
    english = [address for address, _ in DATA["en"]["essayer"]]
    tools = "".join(f'<li><a href="{or_english(address, other, lg)}">{esc(text)}</a></li>' for (address, text), other in zip(t["essayer"], english))
    return f"""<!doctype html>
<html lang="{u['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title data-fini="{esc(t['fini_h1'])}">{esc(t['titre'])}</title>
  <meta name="description" content="{esc(t['description'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#05070d">
  <link rel="canonical" href="{url}">{alternates}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="{u['og']}">
  <meta property="og:title" content="{esc(t['titre'])}">
  <meta property="og:description" content="{esc(t['description'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}{ASSETS}/{lg}.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/applications/applications.css">
  <link rel="stylesheet" href="/assets/outils/outils.css">
  <link rel="stylesheet" href="{ASSETS}/cadeau.css">
  <script src="{ASSETS}/cadeau.js" defer></script>
  <script src="/assets/applications/page.js" defer></script>
  <script type="application/ld+json">{ld}</script>
</head>
<body style="--accent:#0f7f5f;--glow:#0c4637">
  <a class="sr-only" href="#main">{u['skip']}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{home}" aria-label="{u['brand']}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
    </div>
  </header>

  <main id="main">
    <section class="annonce" aria-labelledby="h1">
      <div class="wrap">
        <div>
          <h1 id="h1" data-fini="{esc(t['fini_h1'])}">{esc(t['h1'])}</h1>
          <p class="lead" data-fini="{esc(t['fini_lead'])}">{esc(t['lead'])}</p>
          <p class="reste avant" data-reste="{esc(t['reste'])}" data-dernier="{esc(t['dernier'])}" hidden></p>
          <p class="iphone avant" hidden>{esc(t['iphone'][0])} <a href="#partage">{esc(t['iphone'][1])}</a></p>
        </div>
        <div class="boite" aria-hidden="true">{icons}
          {BOX_SVG}
        </div>
        <ul class="cadeaux" role="list">{''.join(card(app, lg) for app in t['applications'])}
        </ul>
      </div>
    </section>

    <section class="avant" aria-labelledby="partage">
      <div class="wrap">
        <div class="cta cta-box">
          <h2 id="partage">{esc(t['partage_h2'])}</h2>
          <p>{esc(t['partage_texte'])}</p>
          {share(lg)}
        </div>
      </div>
    </section>

    <section class="avant" aria-labelledby="etapes">
      <div class="wrap">
        <h2 id="etapes">{esc(t['etapes_h2'])}</h2>
        <ol class="steps" role="list">{steps}
        </ol>
      </div>
    </section>

    <section class="avant" aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{esc(t['faq_h2'])}</h2>{questions}
        </div>
      </div>
    </section>

    <section aria-labelledby="essayer">
      <div class="wrap">
        <h2 id="essayer">{esc(t['essayer_h2'])}</h2>
        <ul class="liens" role="list">{tools}</ul>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>{u['made']} <a href="{home}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="{u['langs']}">{langs}</nav>
      <nav aria-label="{u['contact']}"><a href="mailto:john@johnmaibwe.com">{u['contact']}</a></nav>
      <p>{u['marks']}</p>
    </div>
  </footer>
</body>
</html>
"""


def sitemap() -> None:
    """Right after the two home pages: the blocks of the other scripts stay where they are."""
    paths = {lg: SITE + path(lg) for lg in UI}
    links = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{to}"/>' for x, to in [*paths.items(), ("x-default", paths["en"])])
    rows = "".join(f"  <url><loc>{to}</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority>{links}</url>\n" for to in paths.values())
    f = PUBLIC / "sitemap.xml"
    x = re.sub(r"  <!-- cadeau: start -->.*?<!-- cadeau: end -->\n", "", f.read_text(encoding="utf-8"), flags=re.S)
    here = f"  <url><loc>{SITE}/confidentialite.html</loc>"
    if x.count(here) != 1:
        raise SystemExit("sitemap.xml: the privacy page is no longer where the gift pages go")
    f.write_text(x.replace(here, f"  <!-- cadeau: start -->\n{rows}  <!-- cadeau: end -->\n{here}"), encoding="utf-8")


# ---------- Preview images ----------

def chrome() -> str:
    found = os.environ.get("CHROME") or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome"))), "")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not found and not Path(mac).exists():
        raise SystemExit("Chrome not found: set CHROME=/path/to/chrome")
    return found or mac


def images() -> None:
    from PIL import Image
    folder_icons = PUBLIC / "assets/applications"
    for lg in UI:
        t = DATA[lg]
        icons = "".join(f'<img src="{(folder_icons / f"{app}-icon-512.png").as_uri()}" style="left:{x}px;top:{y}px;transform:rotate({angle}deg)">'
                        for app, (x, y, angle) in zip(t["applications"], ((610, 150, -10), (752, 70, -3), (894, 78, 5), (1030, 160, 11))))
        with tempfile.TemporaryDirectory() as folder:
            source, shot = Path(folder, "image.html"), Path(folder, "image.png")
            source.write_text(f"""<!doctype html><meta charset="utf-8"><style>
              body {{ margin: 0; width: 1200px; height: 630px; overflow: hidden; color: #fff; font-family: "Inter", "Liberation Sans", Arial, sans-serif;
                      background: radial-gradient(900px 620px at 78% 70%, #0e5a45 0%, #071d1c 60%, #05070d 100%); }}
              img {{ position: absolute; width: 132px; height: 132px; border-radius: 30px; box-shadow: 0 14px 40px rgba(0, 0, 0, .55); }}
              svg {{ position: absolute; left: 610px; top: 268px; width: 560px; }}
              div {{ position: absolute; left: 64px; top: 0; width: 520px; height: 630px; display: flex; flex-direction: column; justify-content: center; }}
              b {{ font-size: 74px; line-height: 1.04; letter-spacing: -.03em; }} b + b {{ margin-top: 14px; font-size: 48px; letter-spacing: -.02em; color: #ffe09a; }}
              span {{ margin-top: 34px; font-size: 30px; color: #c9e4da; }}
              </style>{BOX_SVG}{icons}<div><b>{esc(t['image'][0])}</b><b>{esc(t['image'][1])}</b><span>{esc(t['image_note'])}</span></div>""", encoding="utf-8")
            subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630",
                            f"--user-data-dir={folder}/profil", f"--screenshot={shot}", source.as_uri()], check=True, capture_output=True, timeout=60)
            Image.open(shot).convert("RGB").save(PUBLIC / ASSETS.strip("/") / f"{lg}.jpg", quality=84, optimize=True)


def main() -> None:
    if "--images" in sys.argv:
        images()
    for lg in UI:
        target = PUBLIC / path(lg).strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(lg), encoding="utf-8")
    sitemap()
    print(f"{len(UI)} gift pages")


if __name__ == "__main__":
    main()
