#!/usr/bin/env python3
"""Build the product pages of the Android apps (French and English).

    python3 tools/applications/build.py            # pages + sitemap entries
    python3 tools/applications/build.py --images   # also (re)create the images (needs Pillow
                                                   # and the app repositories next to this one)

Outputs (never edit them by hand, they are overwritten):
    public/<app>/index.html       https://johnmaibwe.com/<app>/      (fr-CA)
    public/en/<app>/index.html    https://johnmaibwe.com/en/<app>/   (en)
    public/assets/applications/   icons, screenshots, share images (--images only)
    public/sitemap.xml            the block between the « applications » markers

Texts come from apps.json. Only state what the published app does. The visible FAQ and the
FAQPage structured data share the same text, so they cannot drift apart.
Styles: public/assets/applications/applications.css. No JavaScript.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PUBLIC = REPO / "public"
SITE = "https://johnmaibwe.com"
IMG = "/assets/applications"
UPDATED = "2026-12-23"
APPS = json.loads((HERE / "apps.json").read_text(encoding="utf-8"))

UI = {
    "fr": dict(lang="fr-CA", skip="Aller au contenu", home="/", other="English", get="Disponible sur", feat="Ce que fait l’app",
               shots="L’app en images", faq="Questions", more="Nos autres applications Android", privacy="Confidentialité",
               contact="Contact", brand="Retour à l’accueil d’Applications John Maibwe", made="est conçue au Québec par",
               marks="Google Play et Android sont des marques de Google LLC. Les autres marques appartiennent à leurs propriétaires.",
               og="fr_CA", nav="Pages de l’application"),
    "en": dict(lang="en", skip="Skip to content", home="/en/", other="Français", get="Get it on", feat="What the app does",
               shots="See the app", faq="Questions", more="Our other Android apps", privacy="Privacy",
               contact="Contact", brand="Back to the Applications John Maibwe home page", made="is made in Québec by",
               marks="Google Play and Android are trademarks of Google LLC. Other trademarks belong to their owners.",
               og="en_CA", nav="App pages"),
}
PLAY_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M5 3.2c0-.8.9-1.3 1.6-.9l13 8.8c.6.4.6 1.4 0 1.8l-13 8.8c-.7.4-1.6-.1-1.6-.9z"/></svg>')


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def path(slug: str, lg: str) -> str:
    return f"/{slug}/" if lg == "fr" else f"/en/{slug}/"


def play(app: dict, place: str) -> str:
    return (f"https://play.google.com/store/apps/details?id={app['package']}"
            f"&utm_source=johnmaibwe.com&utm_medium=site&utm_campaign={place}")


def page(slug: str, lg: str) -> str:
    app, t, u = APPS[slug], APPS[slug][lg], UI[lg]
    ot = "en" if lg == "fr" else "fr"
    url, other = SITE + path(slug, lg), SITE + path(slug, ot)
    og = f"{SITE}{IMG}/{slug}-og-{lg}.jpg"
    store = f"https://play.google.com/store/apps/details?id={app['package']}"
    w, h = app["shot"]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "MobileApplication", "@id": url + "#app", "name": app["name"], "url": url,
         "description": t["description"], "applicationCategory": app["category"], "operatingSystem": "Android",
         "installUrl": store, "sameAs": [store], "image": f"{SITE}{IMG}/{slug}-icon.webp",
         "publisher": {"@type": "Organization", "@id": SITE + "/#organization",
                       "name": "Applications John Maibwe", "url": SITE + "/"}},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": u["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
    ]}
    btn = (f'<a class="btn" href="{esc(play(app, slug))}" rel="noopener">{PLAY_SVG}'
           f'<span><small>{u["get"]}</small>Google Play</span></a>')
    cards = "".join(
        f'\n          <article class="card"><h3>{esc(c[0])}</h3><ul>'
        + "".join(f"<li>{esc(x)}</li>" for x in c[1:]) + "</ul></article>" for c in t["features"])
    shots = "".join(
        f'\n          <figure><img src="{IMG}/{slug}-{lg}-{i}.webp" width="{w}" height="{h}" alt="{esc(a)}" '
        f'loading="lazy" decoding="async"></figure>' for i, a in enumerate(t["shots"][1:], 2))
    faq = "".join(f"\n          <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faq"])
    more = "".join(
        f'\n          <li><a href="{path(s, lg)}"><img src="{IMG}/{s}-icon.webp" width="48" height="48" alt="">'
        f'<span><strong>{esc(a["name"])}</strong>{esc(a[lg]["kind"])}</span></a></li>'
        for s, a in APPS.items() if s != slug)
    wide = " wide" if w > h else ""
    return f"""<!doctype html>
<html lang="{u['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(t['title'])}</title>
  <meta name="description" content="{esc(t['description'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#05070d">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="fr-CA" href="{SITE + path(slug, 'fr')}">
  <link rel="alternate" hreflang="en" href="{SITE + path(slug, 'en')}">
  <link rel="alternate" hreflang="x-default" href="{SITE + path(slug, 'en')}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="{u['og']}">
  <meta property="og:title" content="{esc(t['title'])}">
  <meta property="og:description" content="{esc(t['description'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="{IMG}/applications.css">
  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1).replace('</', '<' + chr(92) + '/')}
  </script>
</head>
<body style="--accent:{app['accent']};--glow:{app['glow']}">
  <a class="sr-only" href="#main">{u['skip']}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{u['home']}" aria-label="{u['brand']}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
      <nav aria-label="{u['nav']}"><a href="{path(slug, ot)}" hreflang="{UI[ot]['lang']}" lang="{ot}">{u['other']}</a></nav>
    </div>
  </header>

  <main id="main">
    <section class="hero{wide}" aria-labelledby="h1">
      <div class="wrap">
        <div>
          <div class="app-id">
            <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
            <p><strong>{esc(app['name'])}</strong><span>{esc(t['kind'])}</span></p>
          </div>
          <h1 id="h1">{esc(t['h1'])}</h1>
          <p class="lead">{esc(t['lead'])}</p>
          {btn}
          <ul class="facts" role="list">{''.join(f'<li>{esc(f)}</li>' for f in t['facts'])}</ul>
        </div>
        <figure class="hero-shot"><img src="{IMG}/{slug}-{lg}-1.webp" width="{w}" height="{h}" alt="{esc(t['shots'][0])}" fetchpriority="high"></figure>
      </div>
    </section>

    <section aria-labelledby="features">
      <div class="wrap">
        <h2 id="features">{u['feat']}</h2>
        <div class="grid">{cards}
        </div>
      </div>
    </section>

    <section aria-labelledby="gallery">
      <div class="wrap">
        <h2 id="gallery">{u['shots']}</h2>
        <div class="gallery{wide}">{shots}
        </div>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{u['faq']}</h2>{faq}
        </div>
        <p class="again">{btn}</p>
      </div>
    </section>

    <section aria-labelledby="more">
      <div class="wrap">
        <h2 id="more">{u['more']}</h2>
        <ul class="more" role="list">{more}
        </ul>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>{esc(app['name'])} {u['made']} <a href="{u['home']}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="{esc(app['name'])}">
        <a href="/{slug}/confidentialite.html">{u['privacy']}</a>
        <a href="mailto:john@johnmaibwe.com">{u['contact']}</a>
      </nav>
      <p>{u['marks']}</p>
    </div>
  </footer>
</body>
</html>
"""


def sitemap() -> None:
    f = PUBLIC / "sitemap.xml"
    rows = "".join(
        f"  <url><loc>{SITE + path(s, lg)}</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority>"
        f'<xhtml:link rel="alternate" hreflang="fr-CA" href="{SITE + path(s, "fr")}"/>'
        f'<xhtml:link rel="alternate" hreflang="en" href="{SITE + path(s, "en")}"/></url>\n'
        for s in APPS for lg in ("fr", "en"))
    block = f"  <!-- applications: start -->\n{rows}  <!-- applications: end -->\n"
    x = re.sub(r"  <!-- applications: start -->.*?<!-- applications: end -->\n", "", f.read_text(encoding="utf-8"), flags=re.S)
    f.write_text(x.replace("</urlset>", block + "</urlset>"), encoding="utf-8")


def images() -> None:
    from PIL import Image
    out = PUBLIC / IMG.lstrip("/")
    out.mkdir(parents=True, exist_ok=True)
    for slug, app in APPS.items():
        src = REPO.parent / app["repo"]
        icon = Image.open(src / "assets/icon.png").convert("RGB")
        icon.resize((192, 192), Image.LANCZOS).save(out / f"{slug}-icon.webp", quality=88)
        for lg in ("fr", "en"):
            for i, name in enumerate(app["files"], 1):
                im = Image.open(src / app["dir"] / lg / name).convert("RGB")
                im.resize(tuple(app["shot"]), Image.LANCZOS).save(out / f"{slug}-{lg}-{i}.webp", quality=80)
            first = Image.open(src / app["dir"] / lg / app["files"][0]).convert("RGB")
            card = Image.new("RGB", (1200, 630), app["glow"])
            first.thumbnail((640, 570), Image.LANCZOS)
            card.paste(icon.resize((300, 300), Image.LANCZOS), (110, 165))
            card.paste(first, (1150 - first.width, (630 - first.height) // 2))
            card.save(out / f"{slug}-og-{lg}.jpg", quality=85)


def main() -> None:
    if "--images" in sys.argv:
        images()
    for slug in APPS:
        for lg in ("fr", "en"):
            f = PUBLIC / path(slug, lg).strip("/") / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(page(slug, lg), encoding="utf-8")
    sitemap()
    print(f"{len(APPS) * 2} pages")


if __name__ == "__main__":
    main()
