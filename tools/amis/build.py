#!/usr/bin/env python3
"""Build the page people open to recommend an app to someone, in French and in English: /amis/ and /en/friends/.

    python3 tools/amis/build.py            # pages
    python3 tools/amis/build.py --images   # also (re)create the preview images
                                           # (needs Pillow and Chrome, or CHROME=/path/to/chrome)

Outputs (never edit them by hand, they are overwritten):
    public/amis/index.html, public/en/friends/index.html
    public/assets/amis/<lg>.jpg   what WhatsApp shows with the link (--images only)

Texts and addresses come from amis.json. Each line of « qui » finishes the sentence that the title
starts, and holds: app, who, what, phones, message; a sixth text means that the line opens the app's
page (its button's words) instead of sending a message. A line with a « fin » date leaves the page that day.
The page is made to be sent to people who know John, not to be found: it stays out of search engines
(noindex) and out of sitemap.xml. Every message works without JavaScript, as a plain WhatsApp link.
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
ASSETS = "/assets/amis"
DATA = json.loads((HERE / "amis.json").read_text(encoding="utf-8"))
LINKS, NAMES = DATA["liens"], DATA["noms"]

UI = {
    "fr": dict(lang="fr-CA", og="fr_CA", name="Français", skip="Aller au contenu", langs="Autre langue", home="/",
               brand="Applications John Maibwe : retour à l’accueil", made="Applications conçues au Québec par", contact="Contact",
               marks="WhatsApp est une marque de WhatsApp LLC. Google Play et Android sont des marques de Google LLC. App Store et iPhone sont des marques d’Apple Inc. "
                     "Les autres noms sont des marques de leurs propriétaires, sans lien avec nous."),
    "en": dict(lang="en", og="en_CA", name="English", skip="Skip to content", langs="Other language", home="/en/",
               brand="Applications John Maibwe: back to the home page", made="Apps made in Québec by", contact="Contact",
               marks="WhatsApp is a trademark of WhatsApp LLC. Google Play and Android are trademarks of Google LLC. App Store and iPhone are trademarks of Apple Inc. "
                     "Other names are trademarks of their owners, who are not affiliated with us."),
}


def esc(s: str) -> str:
    """Text for the page. French punctuation keeps its space without starting a new line, and Wi-Fi is never cut."""
    return html.escape(re.sub(r" (?=[?!:;»])|(?<=«) ", "\N{NO-BREAK SPACE}", s).replace("Wi-Fi", "Wi\N{NON-BREAKING HYPHEN}Fi"), quote=True)


def path(lg: str) -> str:
    return ("/" if lg == "fr" else f"/{lg}/") + DATA[lg]["adresse"]


def link(app: str, kind: str, lg: str) -> str:
    """Address written in a message: the store itself, so that one touch is enough."""
    to = LINKS[app][kind]
    if kind == "android":
        return f"https://play.google.com/store/apps/details?id={to}&utm_source=whatsapp&utm_campaign=amis"
    if kind == "iphone":
        return f"https://apps.apple.com/app/id{to}"
    return to[lg]


def sent(app: str, text: str, lg: str) -> str:
    """The message as it leaves."""
    return re.sub(r"\{(\w+)\}", lambda m: link(app, m[1], lg), text)


def shown(app: str, text: str, lg: str) -> str:
    """The message as the page shows it: long store addresses are replaced by a few words."""
    def words(m: re.Match) -> str:
        to = link(app, m[1], lg)
        return f'<span class="lien">{esc(DATA[lg]["lien"] if m[1] != "site" else to.removeprefix("https://").rstrip("/"))}</span>'
    return re.sub(r"\{(\w+)\}", words, esc(text))


def person(lg: str, app: str, who: str, what: str, phone: str, text: str, open_page: str = "") -> str:
    t, full = DATA[lg], sent(app, text, lg)
    end = f' data-fin="{LINKS[app]["fin"]}"' if "fin" in LINKS[app] else ""
    if open_page:
        inside = f"""
              <p class="note">{esc(text)}</p>
              <div class="envoi">
                <a class="btn whatsapp" href="{link(app, 'site', lg)}" target="_blank" rel="noopener">{esc(open_page)}</a>
              </div>"""
    else:
        inside = f"""
              <p class="message">{shown(app, text, lg)}</p>
              <div class="envoi" data-texte="{html.escape(full, quote=True)}">
                <a class="btn whatsapp" href="https://wa.me/?text={quote(full)}" target="_blank" rel="noopener">{esc(t['whatsapp'])}</a>
                <button type="button" class="autre" data-action="partager" hidden>{esc(t['autrement'])}</button>
                <button type="button" class="autre" data-action="copier" data-copie="{esc(t['copie'])}" hidden>{esc(t['copier'])}</button>
              </div>"""
    return f"""
          <li data-cle="{app}"{end}>
            <details name="qui">
              <summary>
                <img src="{ASSETS}/{app}.webp" width="48" height="48" alt="">
                <span><strong>{esc(who)}</strong> <span class="quoi">{esc(what)}</span> <span class="pour">{esc(phone)}</span></span>
              </summary>{inside}
            </details>
          </li>"""


def video(lg: str, name: str, title: str, size: str, text: str) -> str:
    t, file = DATA[lg], f"{ASSETS}/{name}-{lg}"
    return f"""
          <li class="card">
            <a class="voir" href="{file}.mp4" aria-label="{esc(t['voir'])} : {esc(title)}"><img src="{file}.jpg" width="540" height="960" alt="" loading="lazy"></a>
            <div>
              <h3>{esc(title)}</h3>
              <p>30 s, {esc(size)}</p>
              <button type="button" class="btn whatsapp" data-video="{file}.mp4" data-texte="{html.escape(sent('smartquiz', text, lg), quote=True)}" data-attente="{esc(t['attente'])}" data-pret="{esc(t['pret'])}" hidden>{esc(t['charger'])}</button>
              <a class="autre" href="{file}.mp4" download>{esc(t['enregistrer'])}</a>
            </div>
          </li>"""


def reviews(lg: str) -> str:
    """Links to the store pages, for people who already use the app. Nothing is offered in exchange, and no number of stars is asked for."""
    def chips(kind: str) -> str:
        return "".join(f'<li><a href="{html.escape(link(app, kind, lg) + ("?action=write-review" if kind == "iphone" else ""), quote=True)}" rel="noopener">{NAMES[app]}</a></li>'
                       for app in NAMES if kind in LINKS[app])
    t = DATA[lg]
    return "".join(f"""
          <h3>{esc(t['avis_' + kind])}</h3>
          <ul class="liens" role="list">{chips(kind)}</ul>""" for kind in ("android", "iphone"))


def page(lg: str) -> str:
    t, u = DATA[lg], UI[lg]
    url = SITE + path(lg)
    alternates = "".join(f'\n  <link rel="alternate" hreflang="{x}" href="{SITE + path(x)}">' for x in UI)
    langs = " ".join(f'<a href="{path(x)}" hreflang="{UI[x]["lang"]}" lang="{x}">{UI[x]["name"]}</a>' for x in UI if x != lg)
    return f"""<!doctype html>
<html lang="{u['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(t['titre'])}</title>
  <meta name="description" content="{esc(t['description'])}">
  <meta name="robots" content="noindex, follow">
  <meta name="theme-color" content="#05070d">
  <link rel="canonical" href="{url}">{alternates}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="{u['og']}">
  <meta property="og:title" content="{esc(t['h1'])}">
  <meta property="og:description" content="{esc(t['description'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}{ASSETS}/{lg}.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/applications/applications.css">
  <link rel="stylesheet" href="{ASSETS}/amis.css">
  <script src="{ASSETS}/amis.js" defer></script>
</head>
<body style="--accent:#0f7f5f;--glow:#0c4637">
  <a class="sr-only" href="#main">{u['skip']}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{u['home']}" aria-label="{u['brand']}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small> <b>JOHN MAIBWE</b></span>
      </a>
    </div>
  </header>

  <main id="main" data-merci="{esc(t['merci'])}">
    <section class="tete" aria-labelledby="h1">
      <div class="wrap">
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['lead'])}</p>
        <h2 class="sr-only">{esc(t['liste_h2'])}</h2>
        <ul class="qui" role="list">{''.join(person(lg, *line) for line in t['qui'])}
        </ul>
        <p class="note">{esc(t['conseil'])}</p>
      </div>
    </section>

    <section aria-labelledby="statut">
      <div class="wrap">
        <h2 id="statut">{esc(t['statut_h2'])}</h2>
        <p class="intro">{esc(t['statut'])}</p>
        <ul class="videos" role="list">{''.join(video(lg, *line) for line in t['videos'])}
        </ul>
      </div>
    </section>

    <section aria-labelledby="avis">
      <div class="wrap">
        <h2 id="avis">{esc(t['avis_h2'])}</h2>
        <p class="intro">{esc(t['avis'])}</p>
        <div class="magasins">{reviews(lg)}
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>{u['made']} <a href="{u['home']}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="{u['langs']}">{langs}</nav>
      <nav aria-label="{u['contact']}"><a href="mailto:john@johnmaibwe.com">{u['contact']}</a></nav>
      <p>{u['marks']}</p>
    </div>
  </footer>
</body>
</html>
"""


# ---------- Preview images ----------

def chrome() -> str:
    found = os.environ.get("CHROME") or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome"))), "")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not found and not Path(mac).exists():
        raise SystemExit("Chrome not found: set CHROME=/path/to/chrome")
    return found or mac


def images() -> None:
    from PIL import Image
    for lg in UI:
        t = DATA[lg]
        lines = "".join(f'<li><img src="{(PUBLIC / ASSETS.strip("/") / f"{app}.webp").as_uri()}"><span>{esc(a)}<br>{esc(b)}</span></li>' for app, a, b in t["image_lignes"])
        with tempfile.TemporaryDirectory() as folder:
            source, shot = Path(folder, "image.html"), Path(folder, "image.png")
            source.write_text(f"""<!doctype html><meta charset="utf-8"><style>
              body {{ margin: 0; width: 1200px; height: 630px; overflow: hidden; color: #fff; font-family: "Inter", "Liberation Sans", Arial, sans-serif;
                      background: radial-gradient(900px 620px at 78% 60%, #0e5a45 0%, #071d1c 60%, #05070d 100%); }}
              h1 {{ position: absolute; left: 56px; top: 0; height: 630px; margin: 0; display: flex; flex-direction: column; justify-content: center;
                    font-size: 67px; line-height: 1.1; letter-spacing: -.03em; white-space: nowrap; }}
              ul {{ position: absolute; left: 622px; top: 0; height: 630px; margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; justify-content: center; gap: 34px; }}
              li {{ display: flex; gap: 26px; align-items: center; font-size: 42px; line-height: 1.16; font-weight: 600; color: #ffe9b8; white-space: nowrap; }}
              img {{ width: 124px; height: 124px; border-radius: 29px; box-shadow: 0 12px 34px rgba(0, 0, 0, .5); }}
              </style><h1>{''.join(f'<span>{esc(line)}</span>' for line in t['image'])}</h1><ul>{lines}</ul>""", encoding="utf-8")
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
    print(f"{len(UI)} pages")


if __name__ == "__main__":
    main()
