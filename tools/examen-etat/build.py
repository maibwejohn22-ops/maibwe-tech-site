#!/usr/bin/env python3
"""Build the page about the DR Congo's state exam (Examen d'État, « Exetat »): /examen-etat-rdc/, in French only.

    python3 tools/examen-etat/build.py            # page and sitemap line
    python3 tools/examen-etat/build.py --images   # also (re)create the pictures of the dates and the codes to scan
                                                  # (needs segno, Pillow and Chrome, or CHROME=/path/to/chrome)

Outputs (never edit them by hand, they are overwritten):
    public/examen-etat-rdc/index.html
    public/assets/examen-etat/{dates-2027,partage-2027}.jpg, {page,campus}-code.svg   (--images only)

Dates and texts come from examen.json. EVERY DATE is copied from the ministry's school calendar (link « calendrier »):
read it again, and change « verifie », before changing anything. A picture that changes needs a new name, because
browsers keep it for a month: its name ends with the year of the exam.
The countdown, the picture for a status and the week of revision are made by /assets/examen-etat/examen.js on the
person's phone. Without JavaScript, the dates and the pictures remain. After the last day of the exam, the page says so
by itself, and waits for the next calendar (each summer).
"""
from __future__ import annotations

import datetime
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
ASSETS = "/assets/examen-etat"
D = json.loads((HERE / "examen.json").read_text(encoding="utf-8"))
YEAR = D["annee"]
URL = f"{SITE}/{D['adresse']}"
SHORT = f"https://{D['courte']}"
CHANGED = "2026-12-31"  # day of the last change that a visitor can see: goes to sitemap.xml

DAYS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
MONTHS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def esc(s: str) -> str:
    """Text for the page. French punctuation keeps its space without starting a new line."""
    return html.escape(re.sub(r" (?=[?!:;»])|(?<=«) ", "\N{NO-BREAK SPACE}", s), quote=True)


def span(e: dict, weekday: bool = True) -> str:
    """« lundi 3 mai », « du lundi 21 au jeudi 24 juin »: how a French reader says these days."""
    a, b = (datetime.date.fromisoformat(e[k]) for k in ("debut", "fin"))
    day = lambda d, month: f"{DAYS[d.weekday()] + ' ' if weekday else ''}{d.day}{' ' + MONTHS[d.month - 1] if month else ''}"
    return day(a, True) if a == b else f"du {day(a, a.month != b.month)} au {day(b, True)}"


def store(package: str, campaign: str = "examen-etat") -> str:
    utm = f"utm_source=johnmaibwe.com&utm_medium=site&utm_campaign={campaign}"
    return html.escape(f"https://play.google.com/store/apps/details?id={package}&{utm}&referrer={quote(utm)}", quote=True)


def dates_message() -> str:
    """What « Envoyer les dates » puts in WhatsApp: useful even if nobody opens the link."""
    lines = "".join(f"\n• {e['court'] if e['cle'] != 'oraux' else e['nom']}{' (autodidactes)' if e['cle'] == 'preliminaire' else ''} : {span(e, False)}" for e in D["epreuves"])
    return f"📅 Examen d’État {YEAR}, les dates du calendrier du ministère :{lines}\n\nLe compte à rebours et une semaine de révision à imprimer, gratuits : {SHORT}"


def big_day(e: dict) -> str:
    a, b = (datetime.date.fromisoformat(e[k]) for k in ("debut", "fin"))
    return f"<b>{a.day}{'–' + str(b.day) if b != a else ''}</b> {MONTHS[b.month - 1]}"


def rows() -> str:
    return "".join(f"""
          <li data-epreuve="{e['cle']}">
            <time datetime="{e['debut']}">{big_day(e)}</time>
            <div><strong>{esc(e['nom'])}</strong> <span>{esc(span(e).capitalize())}{'. ' + esc(e['note']) if 'note' in e else ''}</span></div>
            <i class="reste" hidden></i>
          </li>""" for e in D["epreuves"])


def choices(kind: str, name: str, items: list[tuple[str, str, bool]]) -> str:
    return "".join(f'<label><input type="{kind}" name="{name}" value="{esc(v)}"{" checked" if on else ""}><span>{esc(t)}</span></label>' for v, t, on in items)


def poster() -> str:
    """Sheet for a classroom wall. Only seen on paper."""
    items = "".join(f"<li><b>{esc(span(e, False))}</b><span>{esc(e['nom'])}{'<small>' + esc(e['note']) + '</small>' if 'note' in e else ''}</span></li>" for e in D["epreuves"])
    return f"""
  <section class="papier affiche" aria-hidden="true">
    <p class="sur">RD Congo · année scolaire {YEAR - 1}-{YEAR}</p>
    <h2>Examen d’État {YEAR}</h2>
    <ul>{items}</ul>
    <p class="source">{esc(f"Dates du calendrier scolaire du ministère de l’Éducation nationale et Nouvelle Citoyenneté, lues le {D['verifie']}. Le ministère peut les changer.")}</p>
    <div class="bas">
      <figure><img src="{ASSETS}/page-code.svg" alt="" width="150" height="150"><figcaption><b>Le compte à rebours</b> et une semaine de révision à imprimer, gratuits : {D['courte']}</figcaption></figure>
      <figure><img src="{ASSETS}/campus-code.svg" alt="" width="150" height="150"><figcaption><b>Et après ?</b> Campus RDC, un annuaire indépendant pour choisir où étudier. Gratuit, sur Google Play.</figcaption></figure>
    </div>
  </section>

  <section class="papier semaine" aria-hidden="true">
    <p class="sur">Examen d’État {YEAR} · <span data-ordinaire>{esc(span(D['epreuves'][-1]))}</span></p>
    <h2>Ma semaine de révision</h2>
    <p class="nom">Nom : <i></i> Classe : <i></i></p>
    <table class="jours"><tbody></tbody></table>
    <h3>Je coche chaque jour fait</h3>
    <ol class="cases"></ol>
    <div class="bas">
      <figure><img src="{ASSETS}/page-code.svg" alt="" width="110" height="110"><figcaption>Faites la vôtre, gratuitement : <b>{D['courte']}</b></figcaption></figure>
      <figure><img src="{ASSETS}/campus-code.svg" alt="" width="110" height="110"><figcaption><b>Et après ?</b> Campus RDC, un annuaire indépendant pour choisir où étudier. Gratuit, sur Google Play.</figcaption></figure>
    </div>
  </section>"""


def page() -> str:
    main = D["epreuves"][-1]
    message = dates_message()
    data = {"epreuves": [{k: e[k] for k in ("cle", "court", "avant", "debut", "fin")} | {"texte": span(e)} for e in D["epreuves"]],
            "conseils": D["conseils"], "veille": D["veille"], "jour": D["jour"], "annee": YEAR, "adresse": D["courte"]}
    schema = [
        {"@context": "https://schema.org", "@type": "WebPage", "name": D["titre"], "description": D["description"], "url": URL, "inLanguage": "fr",
         "dateModified": CHANGED, "author": {"@type": "Person", "name": "John Maibwe", "url": SITE}, "isBasedOn": D["calendrier"]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in D["faq"]]},
    ]
    json_text = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    subjects = D["matieres"]
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(D['titre'])}</title>
  <meta name="description" content="{esc(D['description'])}">
  <meta name="theme-color" content="#05070d">
  <link rel="canonical" href="{URL}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:title" content="{esc(D['h1'])}">
  <meta property="og:description" content="{esc(D['description'])}">
  <meta property="og:url" content="{URL}">
  <meta property="og:image" content="{SITE}{ASSETS}/partage-{YEAR}.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preload" href="{ASSETS}/titres-800.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/applications/applications.css">
  <link rel="stylesheet" href="{ASSETS}/examen.css">
  <script src="{ASSETS}/examen.js" defer></script>
  <script type="application/ld+json">{json_text(schema)}</script>
</head>
<body style="--accent:#2447e4;--glow:#13299a">
  <a class="sr-only" href="#main">Aller au contenu</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="/" aria-label="Applications John Maibwe : retour à l’accueil">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small> <b>JOHN MAIBWE</b></span>
      </a>
    </div>
  </header>

  <main id="main">
    <section class="tete" aria-labelledby="h1">
      <div class="wrap">
        <h1 id="h1">{esc(D['h1'])}</h1>
        <p class="lead">{esc(D['lead'])}</p>
        <p class="sans-js card">La session ordinaire a lieu <strong>{esc(span(main))} {YEAR}</strong>.</p>
        <form class="compte" hidden>
          <div>
            <p class="nombre" aria-live="polite"><b></b> <span></span></p>
            <fieldset class="puces">
              <legend>Compter les jours avant…</legend>
              {choices("radio", "epreuve", [(e["cle"], e["court"], e is main) for e in D["epreuves"]])}
            </fieldset>
          </div>
          <div class="statut">
            <h2>Votre image du jour, pour le statut WhatsApp</h2>
            <img class="apercu" alt="" width="1080" height="1920">
            <div>
              <label class="champ">Votre classe ou votre école (facultatif)
                <input type="text" name="nom" maxlength="44" autocomplete="off">
              </label>
              <button type="button" class="btn vert" data-action="statut" hidden>Mettre en statut</button>
              <button type="button" class="autre" data-action="enregistrer">Enregistrer l’image</button>
              <p class="note" role="status">L’image change chaque jour, avec un conseil de révision.</p>
            </div>
          </div>
        </form>
      </div>
    </section>

    <section aria-labelledby="dates">
      <div class="wrap">
        <h2 id="dates">Toutes les dates de l’Exetat {YEAR}</h2>
        <ol class="dates" role="list">{rows()}
        </ol>
        <p class="note">{esc("Source :")} <a href="{D['calendrier']}" rel="noopener">calendrier scolaire {YEAR - 1}-{YEAR}</a> du ministère de l’Éducation nationale et Nouvelle Citoyenneté, lu le {D['verifie']}. Le ministère peut changer ces dates{esc(" :")} demandez à votre école.</p>
        <p class="note">{esc("Pour les plus jeunes : " + " ; ".join(f"{e['nom']}, {span(e)}" for e in D['autres']) + ".")}</p>
        <div class="envoi">
          <a class="btn vert" href="https://wa.me/?text={quote(message)}" target="_blank" rel="noopener">Envoyer les dates à ma classe</a>
          <a class="autre" href="{ASSETS}/dates-{YEAR}.jpg" download="examen-etat-{YEAR}-dates.jpg">Image des dates</a>
          <button type="button" class="autre" data-imprimer="affiche" hidden>Affiche à imprimer</button>
        </div>
      </div>
    </section>

    <section class="plan" aria-labelledby="plan" hidden>
      <div class="wrap">
        <h2 id="plan">Votre semaine de révision</h2>
        <p class="intro">Choisissez vos matières et vos jours. La page partage le travail et donne plus de place aux matières difficiles.</p>
        <form class="reglages">
          <fieldset class="puces">
            <legend>1. Mes matières</legend>
            {choices("checkbox", "matiere", [(m, m, True) for m in subjects["toutes"]] + [(m, m, False) for m in subjects["option"]])}
          </fieldset>
          <div class="champ plus"><label for="autre-matiere">Une autre matière</label>
            <span><input type="text" id="autre-matiere" maxlength="24" autocomplete="off"><button type="button" class="autre" data-action="ajouter">Ajouter</button></span>
          </div>
          <fieldset class="puces" data-difficiles>
            <legend>2. Les plus difficiles</legend>
          </fieldset>
          <fieldset class="puces">
            <legend>3. Mes jours</legend>
            {choices("checkbox", "jour", [(str(i), d.capitalize(), i < 6) for i, d in enumerate(DAYS)])}
          </fieldset>
          <fieldset class="puces">
            <legend>4. Matières par jour</legend>
            {choices("radio", "parjour", [(str(n), str(n), n == 2) for n in range(1, 5)])}
          </fieldset>
        </form>
        <div class="resultat card">
          <h3>Ma semaine</h3>
          <table class="jours"><tbody></tbody></table>
          <p class="total" aria-live="polite"></p>
          <div class="envoi">
            <button type="button" class="btn" data-imprimer="semaine">Imprimer, avec les semaines à cocher</button>
            <button type="button" class="autre" data-action="semaine">Envoyer l’image de ma semaine</button>
          </div>
          <p class="note" role="status"></p>
        </div>
      </div>
    </section>

    <section class="apres" aria-labelledby="apres">
      <div class="wrap">
        <div class="app-id"><img src="{ASSETS}/campus.webp" alt="" width="64" height="64"><p><strong>Campus RDC</strong><span>Android et iPhone, gratuit</span></p></div>
        <h2 id="apres">Et après l’Examen d’État, où étudier&nbsp;?</h2>
        <p class="intro">Campus RDC est un annuaire indépendant d’universités et d’instituts supérieurs de la RD Congo{esc(" :")} ville, facultés, conditions d’admission, frais et contacts quand ils sont publiés, avec la source de chaque fiche. On cherche par ville ou par domaine, on compare les établissements et on garde ses favoris. Ce n’est pas une application officielle, et tous les établissements du pays n’y sont pas encore.</p>
        <div class="envoi">
          <a class="btn" href="{store('com.campusrdc.mobile')}" rel="noopener" data-code="campus">Campus RDC sur Google Play</a>
          <a class="autre" href="https://apps.apple.com/app/id6764663959" rel="noopener">Campus RDC sur l’App Store</a>
        </div>
        <div class="ecrans">
          <img src="{ASSETS}/campus-ecran-1.webp" width="480" height="853" loading="lazy" alt="Recherche d’un établissement par ville, par nom ou par faculté dans Campus RDC">
          <img src="{ASSETS}/campus-ecran-2.webp" width="480" height="853" loading="lazy" alt="Les filières dans Campus RDC : médecine, droit, ingénierie, économie">
          <img src="{ASSETS}/campus-ecran-3.webp" width="480" height="853" loading="lazy" alt="La carte des campus dans Campus RDC">
        </div>
      </div>
    </section>

    <section aria-labelledby="pause">
      <div class="wrap">
        <div class="suite">
          <p><strong id="pause">Une minute de pause utile</strong> Cinq questions de drapeaux, de capitales, de culture générale et de calcul. Votre score compte pour la RD Congo dans le classement des pays. Sans rien installer.</p>
          <a class="btn" href="/pays/cd">Jouer pour la RD Congo</a>
        </div>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <h2 id="faq">Questions fréquentes</h2>
        <div class="faq">{"".join(f'''
          <details>
            <summary>{esc(q)}</summary>
            <p>{esc(a)}</p>
          </details>''' for q, a in D['faq'])}
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>Page indépendante, faite par <a href="/">John Maibwe (Applications AJM)</a>. Elle n’appartient ni au ministère, ni à une école.</p>
      <nav aria-label="Contact"><a href="mailto:john@johnmaibwe.com">Contact</a></nav>
      <p>WhatsApp est une marque de WhatsApp LLC. Google Play et Android sont des marques de Google LLC. App Store et iPhone sont des marques d’Apple Inc.</p>
    </div>
  </footer>
{poster()}
  <script type="application/json" id="donnees">{json_text(data)}</script>
</body>
</html>
"""


# ---------- Pictures of the dates, codes to scan ----------

def chrome() -> str:
    found = os.environ.get("CHROME") or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome"))), "")
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not found and not Path(mac).exists():
        raise SystemExit("Chrome not found: set CHROME=/path/to/chrome")
    return found or mac


def shot(body: str, width: int, height: int, target: str) -> None:
    from PIL import Image
    folder_assets = PUBLIC / ASSETS.strip("/")
    with tempfile.TemporaryDirectory() as folder:
        source, png = Path(folder, "image.html"), Path(folder, "image.png")
        source.write_text(f"""<!doctype html><meta charset="utf-8"><style>
          @font-face {{ font-family: Titres; src: url("{(folder_assets / 'titres-800.woff2').as_uri()}"); font-weight: 800; }}
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{ width: {width}px; height: {height}px; overflow: hidden; position: relative; color: #fff; font: 600 30px/1.3 Inter, "Liberation Sans", Arial, sans-serif;
                 background: linear-gradient(rgba(255,255,255,.06) 2px, transparent 2px) 20px 20px / 77px 77px, linear-gradient(90deg, rgba(255,255,255,.06) 2px, transparent 2px) 20px 20px / 77px 77px, linear-gradient(158deg, #2447e4, #13299a); }}
          h1 {{ font: 800 100px/1.04 Titres; letter-spacing: -.03em; }}
          h1 b {{ display: inline-block; background: #ffd24a; color: #0b1020; padding: 0 .12em .05em; font-weight: 800; }}
          </style>{body}""", encoding="utf-8")
        subprocess.run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--window-size={width},{height}",
                        "--virtual-time-budget=2000", f"--user-data-dir={folder}/profil", f"--screenshot={png}", source.as_uri()], check=True, capture_output=True, timeout=60)
        Image.open(png).convert("RGB").save(folder_assets / target, quality=88, optimize=True, progressive=True)


def dates_card(top: int, height: int, gap: int, row: int) -> str:
    """The six dates on a white card, the ordinary session in yellow."""
    icon = (PUBLIC / ASSETS.strip("/") / "campus.webp").as_uri()
    items = "".join(f"""<li class="{'fort' if e is D['epreuves'][-1] else ''}"><b>{big_day(e).replace('<b>', '').replace('</b>', '')}</b><span>{esc(e['nom'])}{'<small>' + esc(e['note']) + '</small>' if e['cle'] == 'preliminaire' else ''}</span></li>""" for e in D["epreuves"])
    return f"""<style>
      .sur {{ font: 700 27px/1 Inter; letter-spacing: .12em; text-transform: uppercase; color: #dfe6ff; }}
      .haut {{ position: absolute; left: 70px; right: 70px; top: {top}px; }} h1 {{ margin-top: 26px; font-size: 101px; white-space: nowrap; }}
      ul {{ position: absolute; left: 50px; right: 50px; top: {top + 200 + gap}px; list-style: none; background: #f8faff; color: #0b1020; border-radius: 34px; padding: 14px 0 0; overflow: hidden; box-shadow: 0 30px 80px rgba(3, 8, 40, .45); }}
      li {{ display: grid; grid-template-columns: 330px 1fr; align-items: center; gap: 24px; height: {row}px; padding: 0 40px; }}
      li + li {{ border-top: 2px solid #e3e8f8; }} li b {{ font: 800 44px/1 Titres; letter-spacing: -.02em; color: #2447e4; white-space: nowrap; }}
      li span {{ font: 700 34px/1.15 Inter; letter-spacing: -.015em; }} li small {{ display: block; font: 500 25px/1.3 Inter; color: #56607c; letter-spacing: 0; }}
      .fort {{ background: #ffd24a; border-color: #ffd24a; }} .fort b {{ color: #0b1020; font-size: 50px; }} .fort span {{ font-size: 42px; font-weight: 800; }}
      .source {{ position: absolute; left: 70px; right: 70px; top: {top + 200 + gap + 14 + row * 6 + 26}px; font: 500 23px/1.4 Inter; color: #dfe6ff; }}
      .bas {{ position: absolute; left: 70px; right: 70px; top: {height}px; display: flex; gap: 28px; align-items: center; }}
      .bas img {{ width: 118px; height: 118px; border-radius: 28px; box-shadow: 0 10px 30px rgba(3, 8, 40, .4); }} .bas p {{ font: 500 29px/1.35 Inter; color: #dfe6ff; }}
      .bas strong {{ display: block; font: 800 42px/1.15 Titres; letter-spacing: -.02em; color: #fff; }}
      </style><div class="haut"><p class="sur">RD Congo · {YEAR - 1}-{YEAR}</p><h1>Examen d’État <b>{YEAR}</b></h1></div><ul>{items}</ul>
      <p class="source">{esc(f"Calendrier scolaire du ministère de l’Éducation nationale et Nouvelle Citoyenneté, lu le {D['verifie']}. Le ministère peut changer ces dates.")}</p>
      <div class="bas"><img src="{icon}"><p><strong>{esc("Et après ? Choisis où étudier")}</strong>Campus RDC, gratuit sur Android et iPhone.<br>Annuaire indépendant, pas officiel.</p></div>"""


def code(target: str, link: str) -> None:
    """A code to scan, one rectangle per run of dark points (same drawing as tools/applications/codes.py)."""
    import segno
    matrix = segno.make(link, error="m", micro=False).matrix
    size, path = len(matrix), ""
    for y, line in enumerate(matrix):
        for run in re.finditer(b"\x01+", bytes(line)):
            path += f"M{run.start()} {y}h{len(run[0])}v1h-{len(run[0])}z"
    (PUBLIC / ASSETS.strip("/") / f"{target}-code.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {size + 6} {size + 6}" shape-rendering="crispEdges"><path fill="#fff" d="M-3-3h{size + 6}v{size + 6}h-{size + 6}z"/><path d="{path}"/></svg>\n')


def images() -> None:
    code("page", SHORT)
    code("campus", "https://play.google.com/store/apps/details?id=com.campusrdc.mobile&utm_source=johnmaibwe.com&utm_medium=qr&utm_campaign=examen-etat")
    shot(dates_card(70, 1180, 0, 124), 1080, 1350, f"dates-{YEAR}.jpg")
    main = D["epreuves"][-1]
    icon = (PUBLIC / ASSETS.strip("/") / "campus.webp").as_uri()
    shot(f"""<style>.mots {{ position: absolute; left: 64px; top: 0; height: 630px; display: flex; flex-direction: column; justify-content: center; gap: 26px; }}
      h1 {{ font-size: 118px; }} .mots p {{ font: 600 38px/1.35 Inter; color: #dfe6ff; }} .mots p b {{ color: #fff; font-weight: 700; }} .icone {{ position: absolute; right: 64px; bottom: 56px; width: 150px; border-radius: 35px; box-shadow: 0 14px 40px rgba(3, 8, 40, .5); }}</style>
      <div class="mots"><h1>Examen d’État<br><b>{YEAR}</b></h1><p>Session ordinaire : <b>{esc(span(main, False))}</b><br>Les dates, les jours qui restent,<br>une semaine de révision à imprimer</p></div><img class="icone" src="{icon}">""", 1200, 630, f"partage-{YEAR}.jpg")


def sitemap() -> None:
    """One line of its own, between two marks, before the end of sitemap.xml."""
    file = PUBLIC / "sitemap.xml"
    text = file.read_text(encoding="utf-8")
    block = (f"  <!-- examen-etat: start -->\n  <url><loc>{URL}</loc><lastmod>{CHANGED}</lastmod><priority>0.8</priority>"
             f'<image:image xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"><image:loc>{SITE}{ASSETS}/dates-{YEAR}.jpg</image:loc></image:image></url>\n  <!-- examen-etat: end -->\n')
    old = re.search(r"  <!-- examen-etat: start -->.*?<!-- examen-etat: end -->\n", text, flags=re.S)
    file.write_text(text.replace(old[0], block) if old else text.replace("</urlset>", block + "</urlset>"), encoding="utf-8")


def main() -> None:
    if "--images" in sys.argv:
        images()
    target = PUBLIC / D["adresse"].strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page(), encoding="utf-8")
    sitemap()
    print(f"{target.relative_to(REPO)} : {target.stat().st_size / 1000:.1f} KB")


if __name__ == "__main__":
    main()
