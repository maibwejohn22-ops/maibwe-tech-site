#!/usr/bin/env python3
"""Build the pages of the Android apps (French, English, Spanish and Portuguese, and Zapio in 16 more languages).

    python3 tools/applications/build.py            # pages + sitemap entries
    python3 tools/applications/build.py --images   # also (re)create the images (needs Pillow
                                                   # and the app repositories next to this one)
    python3 tools/applications/build.py --sounds   # also (re)create the sounds of the online tools
                                                   # (needs numpy, ffmpeg and the same repositories)
    python3 tools/applications/build.py --pdf      # also (re)create the printable keyboard: see imprimer.py
    python3 tools/applications/build.py --notes    # also (re)create the picture of each song: see feuilles.py
    python3 tools/applications/build.py --defis    # also (re)create the calendars of the 31-day challenges: see defis.py
    python3 tools/applications/build.py --jours    # also (re)create the keyboard to colour in of the 88 days: see jours.py
    python3 tools/applications/build.py --atelier  # also (re)create the sheets to print of the workshop: see atelier.py
    python3 tools/applications/build.py --sommeil  # also (re)create the bedtime chart and the sleep diary: see sommeil.py
    python3 tools/applications/build.py --air      # also (re)create the pictures of the tune sent by a link: see air.py
    python3 tools/applications/build.py --bouton   # also (re)create the drawings of the button of the TV: see bouton.py
    python3 tools/applications/build.py --bebe     # also (re)create the rules of the white noise for babies: see bebe.py
    python3 tools/applications/build.py --affiche  # also (re)create the pictures of the sign for guests: see affiche.py
    python3 tools/applications/build.py --exemple  # also (re)create the pictures of the safe ID copy: see exemple.py
    python3 tools/applications/build.py --scan     # also (re)create the pictures of the online scanner: see devoir.py
    PRESSE=<folder> python3 tools/applications/build.py --presse   # also (re)create the pictures of the press page

Outputs (never edit them by hand, they are overwritten):
    public/<app>/index.html       https://johnmaibwe.com/<app>/      (fr-CA)
    public/en/<app>/index.html    https://johnmaibwe.com/en/<app>/   (en), the same in es/ and pt/
    public/es/index.html, pt/…    the front page of the languages that the home page does not speak
    public/<language>/zapio/      the page of Zapio and six of its guides, in each language of langues/
    public/<app>/<tool>/…         the online piano (pianova), sleep sounds (lunavo), duplicate photos (kleara),
                                  safe copy of an ID and scanner (pagelo)
    public/<app>/<guide>/…        how to do without a lost remote, one page per kind of TV, and where the button
                                  of a TV is, one page per brand (zapio); how to make room on a full phone (kleara)
    public/<app>/<comparison>/    our app next to better known ones, below its online tool (lunavo, pianova, kleara,
                                  pagelo)
    public/pianova/<keyboard>/    a piano keyboard to print; its PDF files (--pdf only)
    public/<app>/<challenge>/     31 small tasks to tick (pianova, kleara, velvet); the calendar to print (--defis only)
    public/pianova/<88 days>/     a piano that gains one key a day until Piano Day; the keyboard to colour
                                  in (--jours only)
    public/pianova/<record>/      records a tune on the online piano and puts it in a link; the same page plays
                                  the tune to the person who opens that link
    public/zapio/<sign>/          a sign to print for guests: one code for the Wi-Fi, one for the remote; and
                                  public/zapio/<home>/, the page that second code opens
    public/kleara/<workshop>/     a 30-minute session to run with a group; its sheets to print (--atelier only)
    public/lunavo/<bedtime>/      what time to go to bed, by age, and public/lunavo/<evenings>/, seven evenings to
                                  sleep better; the chart and the diary to print (--sommeil only)
    public/lunavo/<fireplace>/    a fireplace and five other night scenes that fill the screen of a TV. Its films
                                  and pictures are not made here: they come from tools/scenes of the app
    public/<press>/               large pictures and short facts about five apps, for people who write about them
    public/assets/applications/   icons, manifests; screenshots, share images (--images only)
    public/assets/presse/         the pictures of the press page (--presse only)
    public/assets/outils/         sounds of the online tools (--sounds only), pictures of the
                                  printable keyboard (--pdf only), of the songs (--notes only), of the
                                  challenges (--defis only), of the 88 days (--jours only), of the
                                  workshop (--atelier only), of the two sleep pages (--sommeil only),
                                  of the tune sent by a link (--air only), of the button of the TV
                                  (--bouton only), of the white noise for babies (--bebe only), of
                                  the sign for guests (--affiche only), of the freed space (--libere only),
                                  of the ID copy (--exemple only) and of the scanner (--scan only)
    public/sitemap.xml            the block between the « applications » markers
    public/llms.txt               the same: the apps in a few words, for the AI assistants that read this file

Texts come from apps.json (apps), outils.json (online tools) and guides.json (guides) for French and
English, and from one file per added language (es.json, pt.json) with the same shape. The printable
keyboard, the challenges, the 88 days, the workshop, the sleep pages, the tune sent by a link, the
button of the TV and the scanner have their four languages in clavier.json, defis.json, jours.json,
atelier.json, sommeil.json, air.json, bouton.json and scan.json. The guide that says which app goes with
which TV is in choix.json: « teles » holds, for each kind of TV, whether Zapio controls it and the guide
that goes on from there.
The pages that compare an app with others are in comparer.json. A row of « applications » is: name, official
page (empty for our app), systems, then one text per column. Read those pages again before changing the date.
The sign for guests and the page its code opens are in maison.json;
what they say in the language of each guest is in maison-langues.json. In the same way, the page that Kleara
sends after a clean-up is in libere.json and libere-langues.json (words of the app itself). The full-screen
fireplace is in feu.json: « sons » mixes the sounds of each scene, « court » is the short address that
deploy/nginx.conf sends to the page. feu-langues.json holds the languages in which it is the only page of
Lunavo; « ui » is there for those that have no page at all elsewhere.
The press page is in presse.json: « textes » holds what an app does not already say in that language in the
files above. Its pictures come from a folder, PRESSE: <app>/icone.png, then <app>/<language>/entete.png
(1600 × 900) and the screenshots 1.jpg to 3.jpg, the ones of the published version of the app.
A language that only speaks about some apps has everything in one file, langues/<language>.json: its words for
the page (« ui »), the other apps to list with a link to Google Play (« autres »), and « apps », « guides » and
« bouton » with the same shape as above. Adding such a file adds its pages: then run --images and --bouton.
Only state what the published app does. The visible FAQ and the FAQPage structured data share the same
text, so they cannot drift apart. Styles: public/assets/applications/applications.css (every page) and
public/assets/outils/outils.css (online tools).
Scripts: page.js (one-tap install, share) on every page, piano.js, sons.js or photos.js on the tools,
feuille.js (finds a sheet of paper in a photo) with copie.js on the ID copy and scan.js on the scanner,
defi.js on the challenges, piano.js and jours.js on the 88 days, atelier.js on the workshop,
heures.js with coucher.js on the bedtimes, and with sons.js and soirs.js on the seven evenings,
feu.js on the full-screen fireplace,
airs.js wherever the piano teaches a song (to send what was played), and with air.js on the page of the tune,
qr.js (a library) and affiche.js on the sign for guests, maison.js on the page its code opens, libere.js
on the page that Kleara sends, and langue.js on all three.
"""
from __future__ import annotations

import datetime
import html
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import affiche
import air
import atelier
import bebe
import bouton
import defis
import devoir
import exemple
import feuilles
import imprimer
import jours
import libere
import sommeil

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
PUBLIC = REPO / "public"
SITE = "https://johnmaibwe.com"
IMG = "/assets/applications"
TOOL = "/assets/outils"
UPDATED = "2026-12-28"
CARDS = json.loads((HERE.parent / "cartes/cartes.json").read_text(encoding="utf-8"))
CARD_UI, CARDS = CARDS["textes"], CARDS["cartes"]
APPS = json.loads((HERE / "apps.json").read_text(encoding="utf-8"))
TOOLS = json.loads((HERE / "outils.json").read_text(encoding="utf-8"))
GUIDES = json.loads((HERE / "guides.json").read_text(encoding="utf-8"))
KEYBOARD = json.loads((HERE / "clavier.json").read_text(encoding="utf-8"))
CHALLENGES = json.loads((HERE / "defis.json").read_text(encoding="utf-8"))
CHALLENGE_UI = CHALLENGES.pop("commun")
DAYS = json.loads((HERE / "jours.json").read_text(encoding="utf-8"))
DAY_LIST = DAYS.pop("jours")
WORKSHOP = json.loads((HERE / "atelier.json").read_text(encoding="utf-8"))
STEP_MINUTES, LENGTHS = WORKSHOP.pop("minutes"), WORKSHOP.pop("durees")
SLEEP = json.loads((HERE / "sommeil.json").read_text(encoding="utf-8"))
FIRE = json.loads((HERE / "feu.json").read_text(encoding="utf-8"))
FIRE_SOUNDS, FIRE_SECONDS = FIRE.pop("sons"), FIRE.pop("secondes")
FIRE |= json.loads((HERE / "feu-langues.json").read_text(encoding="utf-8"))
AGES, NAPS, WAKES, EVENING_SOUNDS = (SLEEP.pop(x) for x in ("ages", "siestes", "levers", "sons"))
TUNE = json.loads((HERE / "air.json").read_text(encoding="utf-8"))
HOUSE = json.loads((HERE / "maison.json").read_text(encoding="utf-8"))
SPOKEN = json.loads((HERE / "maison-langues.json").read_text(encoding="utf-8"))
FREED = json.loads((HERE / "libere.json").read_text(encoding="utf-8"))
FREED_WORDS = json.loads((HERE / "libere-langues.json").read_text(encoding="utf-8"))
for added in ("es", "pt"):
    texts = json.loads((HERE / f"{added}.json").read_text(encoding="utf-8"))
    for group, name in ((APPS, "apps"), (TOOLS, "outils"), (GUIDES, "guides")):
        for app_slug, translation in texts[name].items():
            group[app_slug][added] = translation
BUTTON = json.loads((HERE / "bouton.json").read_text(encoding="utf-8"))
# Languages that only speak about some apps so far (langues/<language>.json): the page of the app and its
# guides, without the other tools. « ui » holds the words that UI and TOOL_UI have for the full languages.
PARTLY = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((HERE / "langues").glob("*.json"))}
for added, texts in PARTLY.items():
    for group, name in ((APPS, "apps"), (GUIDES, "guides")):
        for app_slug, translation in texts[name].items():
            group[app_slug][added] = translation
    BUTTON[added] = texts["bouton"]
for lg, texts in BUTTON.items():  # These guides join the others of Zapio.
    for guide in texts["pages"]:
        if len(guide["places"]) != len(bouton.PLACES[guide["id"]][1]):
            raise SystemExit(f"bouton.json, {lg}, {guide['id']}: not as many « places » as numbers on the drawing")
    GUIDES["zapio"][lg]["pages"] += texts["pages"]
CHOICE = json.loads((HERE / "choix.json").read_text(encoding="utf-8"))
for lg in ("fr", "en", "es", "pt"):  # And this one comes first: it leads to the others.
    if {row[0] for row in CHOICE[lg]["page"]["teles"]} != set(CHOICE["teles"]):
        raise SystemExit(f"choix.json, {lg}: not the same TVs as in « teles »")
    GUIDES["zapio"][lg]["pages"].insert(0, CHOICE[lg]["page"])
for lg, texts in json.loads((HERE / "box.json").read_text(encoding="utf-8")).items():  # Then the boxes of the TV providers.
    GUIDES["zapio"][lg]["pages"].insert(1, texts)
COMPARE = json.loads((HERE / "comparer.json").read_text(encoding="utf-8"))
SCAN = json.loads((HERE / "scan.json").read_text(encoding="utf-8"))
PRESS = json.loads((HERE / "presse.json").read_text(encoding="utf-8"))
PRESS_APPS = PRESS.pop("applications")
PRESS_PICTURES = "/assets/presse"

UI = {
    "fr": dict(lang="fr-CA", skip="Aller au contenu", home="/", name="Français", others="Autres langues", get="Disponible sur", brief="{}, en bref", feat="Ce que fait l’app",
               shots="L’app en images", faq="Questions", more="Nos autres applications Android", privacy="Confidentialité",
               contact="Contact", brand="Retour à l’accueil d’Applications John Maibwe", made="est conçue au Québec par",
               marks="Google Play et Android sont des marques de Google LLC. Les autres marques appartiennent à leurs propriétaires.",
               og="fr_CA", nav="Pages de l’application"),
    "en": dict(lang="en", skip="Skip to content", home="/en/", name="English", others="Other languages", get="Get it on", brief="{} in short", feat="What the app does",
               shots="See the app", faq="Questions", more="Our other Android apps", privacy="Privacy",
               contact="Contact", brand="Back to the Applications John Maibwe home page", made="is made in Québec by",
               marks="Google Play and Android are trademarks of Google LLC. Other trademarks belong to their owners.",
               og="en_CA", nav="App pages"),
    "es": dict(lang="es", skip="Ir al contenido", home="/es/", name="Español", others="Otros idiomas", get="Disponible en", brief="{}, en resumen", feat="Qué hace la app",
               shots="La app en imágenes", faq="Preguntas", more="Nuestras otras apps para Android", privacy="Privacidad",
               contact="Contacto", brand="Volver a la portada de Applications John Maibwe", made="es una app creada en Quebec por",
               marks="Google Play y Android son marcas de Google LLC. Las demás marcas pertenecen a sus propietarios.",
               og="es_LA", nav="Páginas de la app"),
    "pt": dict(lang="pt-BR", skip="Ir para o conteúdo", home="/pt/", name="Português", others="Outros idiomas", get="Disponível no", brief="{}, em resumo", feat="O que o app faz",
               shots="O app em imagens", faq="Perguntas", more="Nossos outros apps para Android", privacy="Privacidade",
               contact="Contato", brand="Voltar à página inicial da Applications John Maibwe", made="é um app criado no Quebec por",
               marks="Google Play e Android são marcas da Google LLC. As outras marcas pertencem aos seus donos.",
               og="pt_BR", nav="Páginas do app"),
}
ADDED = {lg: texts["ui"] for group in (PARTLY, FIRE) for lg, texts in group.items() if "ui" in texts}
WORDS = UI | {lg: dict(words, lang=lg, home="/en/") for lg, words in ADDED.items()}
# Front pages: only the languages that the home page of the site does not speak.
FRONT = {
    "es": dict(title="Seis apps para Android sin cuenta ni suscripción | AJM",
               description="Piano, sonidos para dormir, control remoto de TV, escáner PDF, diario íntimo y limpiador de fotos para Android. Sin cuenta, sin anuncios, sin suscripción.",
               h1="Seis apps para Android, sin cuenta ni suscripción",
               lead="Un piano, sonidos para dormir, un control remoto para la TV, un escáner PDF, un diario íntimo y un limpiador de fotos. Se descargan gratis, no tienen anuncios y las versiones Pro se pagan una sola vez.",
               apps="Las apps", tools="Prueba en línea, sin instalar nada"),
    "pt": dict(title="Seis apps para Android sem conta e sem assinatura | AJM",
               description="Piano, sons para dormir, controle remoto de TV, scanner PDF, diário e limpador de fotos para Android. Sem conta, sem anúncios e sem assinatura.",
               h1="Seis apps para Android, sem conta e sem assinatura",
               lead="Um piano, sons para dormir, um controle remoto para a TV, um scanner PDF, um diário e um limpador de fotos. O download é grátis, não há anúncios e as versões Pro são pagas uma única vez.",
               apps="Os apps", tools="Teste online, sem instalar nada"),
}
TOOL_UI = {
    "fr": dict(song="Morceau", free_play="Jeu libre", names="Notes", names_first="Do Ré Mi", names_other="C D E",
               names_other_id="letters", names_none="Sans nom", lower="Vers les notes graves", higher="Vers les notes aiguës",
               restart="Recommencer", progress="Avancement du morceau", keyboard="Clavier de piano", again="Rejouer",
               written="Les notes, ligne par ligne", low="grave", high="aigu", help_hold="Le tiret indique une note que l’on tient.",
               help_low="« Sol (grave) » est le sol à gauche du do du milieu.",
               help_high="« Sol (aigu) » est le deuxième sol à droite du do du milieu.", volume="Volume :", timer="Minuterie",
               timer_off="Désactivée", stop_all="Tout arrêter", save="Enregistrer cette feuille", save_help="à garder sur le téléphone ou à imprimer", share="Partager", copied="Lien copié", trail="Vous êtes ici"),
    "en": dict(song="Song", free_play="Free play", names="Notes", names_first="C D E", names_other="Do Re Mi",
               names_other_id="solfege", names_none="No names", lower="To the lower notes", higher="To the higher notes",
               restart="Restart", progress="Progress in the song", keyboard="Piano keyboard", again="Play again",
               written="The notes, line by line", low="low", high="high", help_hold="A dash means you hold the note.",
               help_low="“G (low)” is the G to the left of middle C.",
               help_high="“G (high)” is the second G to the right of middle C.", volume="Volume:", timer="Timer",
               timer_off="Off", stop_all="Stop all", save="Save this sheet", save_help="to keep on your phone or to print", share="Share", copied="Link copied", trail="You are here"),
    "es": dict(song="Canción", free_play="Tocar libremente", names="Notas", names_first="Do Re Mi", names_other="C D E",
               names_other_id="letters", names_none="Sin nombres", lower="Hacia las notas graves", higher="Hacia las notas agudas",
               restart="Volver a empezar", progress="Avance de la canción", keyboard="Teclado de piano", again="Tocar otra vez",
               written="Las notas, línea por línea", low="grave", high="agudo", help_hold="El guion indica una nota que se mantiene.",
               help_low="«Sol (grave)» es el sol a la izquierda del do central.",
               help_high="«Sol (agudo)» es el segundo sol a la derecha del do central.", volume="Volumen:", timer="Temporizador",
               timer_off="Apagado", stop_all="Detener todo", save="Guardar esta hoja", save_help="para tenerla en el teléfono o imprimirla", share="Compartir", copied="Enlace copiado", trail="Estás aquí"),
    "pt": dict(song="Música", free_play="Tocar livremente", names="Notas", names_first="Dó Ré Mi", names_other="C D E",
               names_other_id="letters", names_none="Sem nomes", lower="Para as notas graves", higher="Para as notas agudas",
               restart="Recomeçar", progress="Andamento da música", keyboard="Teclado de piano", again="Tocar de novo",
               written="As notas, linha por linha", low="grave", high="agudo", help_hold="O traço indica uma nota sustentada.",
               help_low="“Sol (grave)” é o sol à esquerda do dó central.",
               help_high="“Sol (agudo)” é o segundo sol à direita do dó central.", volume="Volume:", timer="Timer",
               timer_off="Desligado", stop_all="Parar tudo", save="Salvar esta folha", save_help="para guardar no celular ou imprimir", share="Compartilhar", copied="Link copiado", trail="Você está aqui"),
}
TOOL_UI |= ADDED
CREDIT = {
    "fr": 'Son du piano : <a href="https://sfzinstruments.github.io/pianos/salamander" rel="noopener">Salamander Grand Piano</a> '
          'd’Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/deed.fr" rel="license noopener">CC BY 3.0</a>, notes raccourcies.',
    "en": 'Piano sound: <a href="https://sfzinstruments.github.io/pianos/salamander" rel="noopener">Salamander Grand Piano</a> '
          'by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" rel="license noopener">CC BY 3.0</a>, notes shortened.',
    "es": 'Sonido del piano: <a href="https://sfzinstruments.github.io/pianos/salamander" rel="noopener">Salamander Grand Piano</a> '
          'de Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/deed.es" rel="license noopener">CC BY 3.0</a>, notas acortadas.',
    "pt": 'Som do piano: <a href="https://sfzinstruments.github.io/pianos/salamander" rel="noopener">Salamander Grand Piano</a> '
          'de Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/deed.pt-br" rel="license noopener">CC BY 3.0</a>, notas encurtadas.',
}
PUBLISHER = {"@type": "Organization", "@id": SITE + "/#organization", "name": "Applications John Maibwe", "url": SITE + "/"}
PLAY_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M5 3.2c0-.8.9-1.3 1.6-.9l13 8.8c.6.4.6 1.4 0 1.8l-13 8.8c-.7.4-1.6-.1-1.6-.9z"/></svg>')


def esc(s: str) -> str:
    """Text for the page. French punctuation keeps its space without starting a new line."""
    return html.escape(re.sub(r" (?=[?!:;»])|(?<=«) ", "\N{NO-BREAK SPACE}", s), quote=True)


def joined(markup: str) -> str:
    """The same page, but a line never ends inside « Wi-Fi », nor after a Hebrew prefix (« ה-Wi-Fi »):
    read from right to left, half of the word on each line looks like two words in the wrong order."""
    return re.sub(r">[^<]+", lambda text: re.sub(r"(?<=Wi)-(?=Fi)|(?<=[א-ת])-(?=[A-Z])", "\N{NON-BREAKING HYPHEN}", text[0]), markup)


def path(slug: str, lg: str) -> str:
    return f"/{slug}/" if lg == "fr" else f"/{lg}/{slug}/"


def app_paths(slug: str) -> dict:
    """The page of an app, in each language that has it."""
    return {lg: path(slug, lg) for lg in WORDS if lg in APPS[slug]}


def alternates(paths: dict) -> dict:
    """The address of the page for each language, and for visitors of any other one. Languages alone:
    announced as « fr-CA », a French page is not the one Google shows in France or in Kinshasa."""
    codes = {lg: SITE + to for lg, to in paths.items()}
    return {**codes, "x-default": SITE + paths["en"]} if "en" in paths else codes


def tool_path(slug: str, lg: str, ident: str | None = None) -> str:
    """Address of an online tool page; without ident, the page that leads to the others."""
    page = next(p for p in TOOLS[slug][lg]["pages"] if p.get("id") == ident)
    return path(f"{slug}/{page['adresse']}", lg)


def keyboard_path(lg: str) -> str:
    """Address of the page of the printable keyboard."""
    return path(f"pianova/{KEYBOARD[lg]['adresse']}", lg)


def challenge_path(slug: str, lg: str) -> str:
    """Address of the 31-day challenge of an app."""
    return path(f"{slug}/{CHALLENGES[slug][lg]['adresse']}", lg)


def days_path(lg: str) -> str:
    """Address of the piano that gains one key a day."""
    return path(f"pianova/{DAYS[lg]['adresse']}", lg)


def tune_path(lg: str) -> str:
    """Address of the page that records a tune and sends it by a link."""
    return path(f"pianova/{TUNE[lg]['adresse']}", lg)


def workshop_path(lg: str) -> str:
    """Address of the 30-minute workshop, short enough to be typed from a screen."""
    return path(f"kleara/{WORKSHOP[lg]['adresse']}", lg)


def sign_path(lg: str) -> str:
    """Address of the sign to print for guests."""
    return path(f"zapio/{HOUSE[lg]['affiche']['adresse']}", lg)


def home_path(lg: str) -> str:
    """Address of the page that the codes of Zapio open. Signs are printed with it: never change it."""
    return path(f"zapio/{HOUSE[lg]['maison']['adresse']}", lg)


def freed_path(step: int, lg: str) -> str:
    """Address that Kleara sends after a clean-up. step: freed megabytes, rounded down to one of STEPS."""
    amount = re.sub(r"\s", "-", freed_amount(step, lg)).lower() if step else ""
    return path(f"kleara/{FREED[lg]['adresse']}/{amount}".rstrip("/"), lg)


def bedtime_path(lg: str) -> str:
    """Address of the page that counts back from the wake-up time."""
    return path(f"lunavo/{SLEEP[lg]['coucher']['adresse']}", lg)


def evenings_path(lg: str) -> str:
    """Address of the seven evenings and their sleep diary."""
    return path(f"lunavo/{SLEEP[lg]['soirs']['adresse']}", lg)


def fire_path(lg: str) -> str:
    """Address of the full-screen fireplace."""
    return path(f"lunavo/{FIRE[lg]['adresse']}", lg)


def scan_path(lg: str) -> str:
    """Address of the online scanner."""
    return path(f"pagelo/{SCAN[lg]['adresse']}", lg)


def press_path(lg: str) -> str:
    """Address of the press page. Messages to editors give it: never change it."""
    return path(PRESS[lg]["adresse"], lg)


def compare_path(slug: str, lg: str) -> str:
    """Address of the page that puts an app next to others."""
    return path(f"{slug}/{COMPARE[lg]['pages'][slug]['adresse']}", lg)


def compare_link(slug: str, lg: str) -> str:
    """The link to that page, for the apps and the languages that have one."""
    p = COMPARE.get(lg, {"pages": {}})["pages"].get(slug)
    return f'<a href="{compare_path(slug, lg)}">{esc(p["nom"])}</a>' if p else ""


def guide_path(slug: str, lg: str, ident: str) -> str:
    """Address of a guide."""
    page = next(p for p in GUIDES[slug][lg]["pages"] if p["id"] == ident)
    return path(f"{slug}/{page['adresse']}", lg)


def guide_paths(slug: str, ident: str) -> dict:
    """A guide, in each language that has it."""
    return {lg: guide_path(slug, lg, ident) for lg in WORDS
            if lg in GUIDES[slug] and any(p["id"] == ident for p in GUIDES[slug][lg]["pages"])}


def guide_links(slug: str, lg: str, here: str = "", places: bool = False) -> str:
    """One link per guide of the app, except the page we are on. places: the guides that show where the
    button of a TV is, instead of the others."""
    return "".join(f'<li><a href="{guide_path(slug, lg, p["id"])}">{esc(p["nom"])}</a></li>'
                   for p in GUIDES[slug][lg]["pages"] if p["id"] != here and ("places" in p) == places)


def link_section(ident: str, title: str, links: str) -> str:
    return f"""
    <section aria-labelledby="{ident}">
      <div class="wrap">
        <h2 id="{ident}">{esc(title)}</h2>
        <ul class="liens" role="list">{links}</ul>
      </div>
    </section>"""


def guide_list(slug: str, lg: str, ident: str = "guides") -> str:
    """What lists every guide of the app, on the pages that are not guides."""
    lists = link_section(ident, GUIDES[slug][lg]["titre_liens"], guide_links(slug, lg))
    if slug == "zapio":
        lists += "\n" + link_section(f"{ident}-bouton", BUTTON[lg]["titre_liens"], guide_links(slug, lg, places=True))
    return lists


def play(app: dict, place: str) -> str:
    """Store link that says where the visit comes from: Play Console reads the utm_* parameters,
    and the app can read « referrer » after the install."""
    origin = f"utm_source=johnmaibwe.com&utm_medium=site&utm_campaign={place}"
    return f"https://play.google.com/store/apps/details?id={app['package']}&{origin}&referrer={quote(origin)}"


def button(slug: str, lg: str, place: str) -> str:
    return (f'<a class="btn" href="{esc(play(APPS[slug], place))}" rel="noopener">{PLAY_SVG}'
            f'<span><small>{WORDS[lg]["get"]}</small>Google Play</span></a>')


def breadcrumbs(trail: list) -> dict:
    """trail: (name, address) of each page, from the app page to this one."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": SITE + to} for i, (name, to) in enumerate(trail, 1)]}


def questions(faq: list) -> str:
    return "".join(f"\n          <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)


def faq_ld(url: str, lg: str, faq: list) -> dict:
    return {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": WORDS[lg]["lang"], "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def shell(slug: str | None, lg: str, paths: dict, title: str, description: str, ld: list, main: str,
          tool: str = "", credit: str = "", share: str = "", sent: dict | None = None, listed: bool = True) -> str:
    """Everything around <main>. paths: address of the page in each language. No slug: a front page.
    tool: its scripts. share: the picture shown with the link, when it is not the one of the app.
    listed: False for a page that only makes sense for the person who receives its link.
    sent: a page that people send with something of their own after the « # » of the link. « titre » and
    « texte » go with that link, « vue » covers the page of the person who opens it, « scripts » run
    before the page is drawn. Such a page never gives its address: apps would send it instead of the
    whole link."""
    app, u = APPS.get(slug), WORDS[lg]
    og = SITE + (share or (f"{IMG}/{slug}-og-{lg}.jpg" if app else f"{IMG}/apps-og.jpg"))
    links = "\n".join(f'  <link rel="alternate" hreflang="{code}" href="{to}">' for code, to in alternates(paths).items())
    homes = {x: UI[x]["home"] for x in UI}
    top = UI if lg in UI else ("en",)  # The bar has no room for every language: the footer lists the others.
    nav = "".join(
        f'<a href="{to}" hreflang="{UI[x]["lang"]}" lang="{x}" aria-label="{UI[x]["name"]} ({x.upper()})">{x.upper()}</a>'
        for x, to in (paths if set(UI) <= set(paths) else homes).items() if x != lg and x in top)
    others = "".join(f'\n        <a href="{to}" hreflang="{WORDS[x]["lang"]}" lang="{x}">{WORDS[x]["name"]}</a>'
                     for x, to in paths.items() if x != lg)
    others = f'\n      <nav aria-label="{u["others"]}">{others}\n      </nav>' if set(paths) - set(UI) else ""
    installs = f'\n  <link rel="manifest" href="{IMG}/{slug}-manifest.json">' if app else ""
    colors = f' style="--accent:{app["accent"]};--glow:{app["glow"]}"' if app else ""
    about = f"{esc(app['name'])} {u['made']} " if app else ""
    privacy = f'\n        <a href="/{slug}/confidentialite.html">{u["privacy"]}</a>' if app else ""
    graph = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, indent=1)
    styles = f'\n  <link rel="stylesheet" href="{TOOL}/outils.css">' if tool else ""
    script = "".join(f'\n  <script src="{TOOL}/{name}.js" defer></script>' for name in tool.split())
    credit = f"\n      <p>{credit}</p>" if credit else ""
    canonical = f'\n  <link rel="canonical" href="{SITE + paths[lg]}">'
    address = f'\n  <meta property="og:url" content="{SITE + paths[lg]}">'
    shown, view = (title, description), ""
    if lg not in UI:
        main = joined(main)
    if sent:
        canonical = address = ""
        shown, view = (sent["titre"], sent["texte"]), "\n" + sent["vue"]
        styles += '\n  <link rel="stylesheet" href="/assets/cartes/carte.css">'
        styles += "".join(f'\n  <script src="{TOOL}/{name}.js"></script>' for name in sent["scripts"].split())
    return f"""<!doctype html>
<html lang="{u['lang']}"{f' dir="{u["dir"]}"' if "dir" in u else ""}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="{'index, follow, max-image-preview:large' if listed else 'noindex, follow'}">
  <meta name="theme-color" content="#05070d">{canonical}
{links}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">{installs}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Applications John Maibwe">
  <meta property="og:locale" content="{u['og']}">
  <meta property="og:title" content="{esc(shown[0])}">
  <meta property="og:description" content="{esc(shown[1])}">{address}
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="{IMG}/applications.css">{styles}
  <script src="{IMG}/page.js" defer></script>{script}
  <script type="application/ld+json">
{graph.replace('</', '<' + chr(92) + '/')}
  </script>
</head>
<body{colors}>
  <a class="sr-only" href="#main">{u['skip']}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{u['home']}" aria-label="{u['brand']}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
      <nav aria-label="{u['nav']}">{nav}</nav>
    </div>
  </header>

  <main id="main">
{main}
  </main>

  <footer>
    <div class="wrap">
      <p>{about}<a href="{u['home']}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="{esc(app['name'] if app else u['contact'])}">{privacy}
        <a href="mailto:john@johnmaibwe.com">{u['contact']}</a>
      </nav>{others}{credit}
      <p>{u['marks']}</p>
    </div>
  </footer>{view}
</body>
</html>
"""


def app_list(lg: str, here: str = "") -> str:
    """One link per app, except the one we are on. In a language that only has some apps, the others lead
    to Google Play, where their page speaks it."""
    rows = [(s, path(s, lg), a[lg]["kind"], "") for s, a in APPS.items() if s != here and lg in a]
    rows += [(s, esc(play(APPS[s], f"{here}-autres")), kind, ' rel="noopener"') for s, kind in PARTLY.get(lg, {}).get("autres", {}).items()]
    return "".join(
        f'\n          <li><a href="{to}"{rel}><img src="{IMG}/{s}-icon.webp" width="48" height="48" alt="">'
        f'<span><strong>{esc(APPS[s]["name"])}</strong>{esc(kind)}</span></a></li>' for s, to, kind, rel in rows)


def page(slug: str, lg: str) -> str:
    """The page of one app."""
    app, t, u = APPS[slug], APPS[slug][lg], WORDS[lg]
    paths = app_paths(slug)
    url = SITE + paths[lg]
    store = f"https://play.google.com/store/apps/details?id={app['package']}"
    w, h = app["shot"]
    ld = [
        {"@type": "MobileApplication", "@id": url + "#app", "name": app["name"], "url": url,
         "description": t["description"], "applicationCategory": app["category"], "operatingSystem": "Android",
         "installUrl": store, "sameAs": [store], "image": f"{SITE}{IMG}/{slug}-icon.webp",
         "publisher": PUBLISHER},
        faq_ld(url, lg, t["faq"]),
    ]
    btn = button(slug, lg, slug)
    piano_cards = "" if slug != "pianova" else "".join(
        f'\n          <p class="trial"><a href="{path(slug, lg)}{c[lg]["adresse"]}/">{esc(c[lg]["nom"])}</a></p>' for c in CARDS.values())
    trial = ""
    if slug in TOOLS:
        trial = f'\n          <p class="trial"><a href="{tool_path(slug, lg)}">{esc(TOOLS[slug][lg]["lien"])}</a></p>'
    if slug == "pagelo":
        trial = f'\n          <p class="trial"><a href="{scan_path(lg)}">{esc(SCAN[lg]["lien"])}</a></p>' + trial
    if slug in CHALLENGES:
        trial += f'\n          <p class="trial"><a href="{challenge_path(slug, lg)}">{esc(CHALLENGES[slug][lg]["nom"])}</a></p>'
    if slug == "pianova":
        trial += f'\n          <p class="trial"><a href="{tune_path(lg)}">{esc(TUNE[lg]["nom"])}</a></p>'
        trial += f'\n          <p class="trial"><a href="{days_path(lg)}">{esc(DAYS[lg]["nom"])}</a></p>'
    if slug == "kleara":
        trial += f'\n          <p class="trial"><a href="{workshop_path(lg)}">{esc(WORKSHOP[lg]["nom"])}</a></p>'
    if slug == "zapio" and lg in HOUSE:
        trial += "".join(f'\n          <p class="trial"><a href="{to}">{esc(HOUSE[lg][x]["nom"])}</a></p>'
                         for x, to in (("maison", home_path(lg)), ("affiche", sign_path(lg))))
    if slug == "lunavo":
        trial += "".join(f'\n          <p class="trial"><a href="{to}">{esc(SLEEP[lg][x]["nom"])}</a></p>'
                         for x, to in (("coucher", bedtime_path(lg)), ("soirs", evenings_path(lg))))
        trial += f'\n          <p class="trial"><a href="{fire_path(lg)}">{esc(FIRE[lg]["nom"])}</a></p>'
    guides = guide_list(slug, lg) + "\n" if slug in GUIDES else ""
    # One paragraph that says what the app is, for whom and what is free: search engines and assistants
    # such as ChatGPT quote passages, not whole pages.
    brief, compared = "", compare_link(slug, lg)
    if "bref" in t:
        brief = f"""
    <section aria-labelledby="bref">
      <div class="wrap">
        <h2 id="bref">{esc(u['brief'].format(app['name']))}</h2>
        <p class="lead">{esc(t['bref'])}</p>{f'{chr(10)}        <p class="trial">{compared}</p>' if compared else ""}
      </div>
    </section>
"""
    cards = "".join(
        f'\n          <article class="card"><h3>{esc(c[0])}</h3><ul>'
        + "".join(f"<li>{esc(x)}</li>" for x in c[1:]) + "</ul></article>" for c in t["features"])
    shots = "".join(
        f'\n          <figure><img src="{IMG}/{slug}-{lg}-{i}.webp" width="{w}" height="{h}" alt="{esc(a)}" '
        f'loading="lazy" decoding="async"></figure>' for i, a in enumerate(t["shots"][1:], 2))
    wide = " wide" if w > h else ""
    main = f"""    <section class="hero{wide}" aria-labelledby="h1">
      <div class="wrap">
        <div>
          <div class="app-id">
            <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
            <p><strong>{esc(app['name'])}</strong><span>{esc(t['kind'])}</span></p>
          </div>
          <h1 id="h1">{esc(t['h1'])}</h1>
          <p class="lead">{esc(t['lead'])}</p>
          {btn}{trial}{piano_cards}
          <ul class="facts" role="list">{''.join(f'<li>{esc(f)}</li>' for f in t['facts'])}</ul>
        </div>
        <figure class="hero-shot"><img src="{IMG}/{slug}-{lg}-1.webp" width="{w}" height="{h}" alt="{esc(t['shots'][0])}" fetchpriority="high"></figure>
      </div>
    </section>
{brief}
    <section aria-labelledby="features">
      <div class="wrap">
        <h2 id="features">{u['feat']}</h2>
        <div class="grid">{cards}
        </div>
      </div>
    </section>
{guides}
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
          <h2 id="faq">{u['faq']}</h2>{questions(t['faq'])}
        </div>
        <p class="again">{btn}</p>
      </div>
    </section>

    <section aria-labelledby="more">
      <div class="wrap">
        <h2 id="more">{u['more']}</h2>
        <ul class="more" role="list">{app_list(lg, slug)}
        </ul>
      </div>
    </section>"""
    return shell(slug, lg, paths, t["title"], t["description"], ld, main)


def front(lg: str) -> str:
    """Front page of a language that the home page does not speak: every app, tool and guide."""
    t = FRONT[lg]
    tools = "".join(f'<li><a href="{tool_path(s, lg, p.get("id"))}">{esc(p.get("nom", p["h1"]))}</a></li>'
                    for s in TOOLS for p in TOOLS[s][lg]["pages"])
    tools += f'<li><a href="{scan_path(lg)}">{esc(SCAN[lg]["nom"])}</a></li>'
    tools += "".join(f'<li><a href="{challenge_path(s, lg)}">{esc(CHALLENGES[s][lg]["nom"])}</a></li>' for s in CHALLENGES)
    tools += f'<li><a href="{tune_path(lg)}">{esc(TUNE[lg]["nom"])}</a></li><li><a href="{sign_path(lg)}">{esc(HOUSE[lg]["affiche"]["nom"])}</a></li>'
    tools += f'<li><a href="{days_path(lg)}">{esc(DAYS[lg]["nom"])}</a></li><li><a href="{workshop_path(lg)}">{esc(WORKSHOP[lg]["nom"])}</a></li>'
    guides = "".join("\n" + guide_list(s, lg, f"guides-{s}") for s in GUIDES)
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['lead'])}</p>
        <h2>{esc(t['apps'])}</h2>
        <ul class="more" role="list">{app_list(lg)}
        </ul>
      </div>
    </section>

    <section aria-labelledby="tools">
      <div class="wrap">
        <h2 id="tools">{esc(t['tools'])}</h2>
        <ul class="liens" role="list">{tools}</ul>
      </div>
    </section>{guides}"""
    ld = [{"@type": "ItemList", "@id": SITE + UI[lg]["home"] + "#apps", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": a["name"], "url": SITE + path(s, lg)} for i, (s, a) in enumerate(APPS.items(), 1)]}]
    return shell(None, lg, {x: UI[x]["home"] for x in FRONT}, t["title"], t["description"], ld, main)


# ---------- Online tools: a piano (Pianova), sleep sounds (Lunavo), duplicate photos (Kleara), ID copy and scanner (Pagelo) ----------

SOLFEGE = {"fr": "Do Ré Mi Fa Sol La Si", "en": "Do Re Mi Fa Sol La Si", "es": "Do Re Mi Fa Sol La Si", "pt": "Dó Ré Mi Fá Sol Lá Si"}


def written(notes: str, names: str, lg: str, low: list[str] | tuple = ()) -> list[str]:
    """One text per line of a song: « Do Do Sol Sol La La Sol – » (a dash: hold the note).
    low: the notes to mark « (low) », when the song also has the same note one octave higher."""
    text = dict(zip("CDEFGAB", SOLFEGE[lg].split() if names == "solfege" else "CDEFGAB"))
    u = TOOL_UI[lg]
    lines = []
    for line in notes.split(" | "):
        words = []
        for token in line.split():
            note, _, beats = token.partition(":")
            sharp = "♯" if note[1] == "s" else ""
            mark = f" ({u['low']})" if note[-1] == "3" or note in low else f" ({u['high']})" if note == "G5" else ""
            words.append(text[note[0]] + sharp + mark + (" –" if float(beats or 1) >= 2 else ""))
        lines.append(" ".join(words))
    return lines


def song_picture(lg: str, song: str) -> str:
    """The address of the picture with every note of a song, drawn by feuilles.py."""
    return f"{TOOL}/notes/{lg}-{song}.jpg"


def song_pictures() -> None:
    """The sheet of each song, and the posters of the paper keyboard and of the cards."""
    tool, app = TOOLS["pianova"], APPS["pianova"]
    file = lambda address: (PUBLIC / address.strip("/")).as_uri()
    icon = file(f"{IMG}/pianova-icon.webp")
    jobs = []
    for lg in UI:
        site = (SITE + path("pianova", lg)).split("//")[1].rstrip("/")
        names = SOLFEGE[lg].split() if tool[lg]["textes"]["notes"] == "solfege" else list("CDEFGAB")
        for p in (p for p in tool[lg]["pages"] if "id" in p):
            song = tool["morceaux"][p["id"]]
            jobs.append((song_picture(lg, p["id"]), feuilles.sheet(
                UI[lg]["lang"], feuilles.TEXTS[lg], p["nom"], song["notes"], p.get("paroles") or [""] * len(song["notes"].split(" | ")),
                names, song.get("graves", []), app["accent"], icon, site)))
        for subject, texts in feuilles.POSTERS.items():
            sources = [f"{TOOL}/clavier/{lg}-3.webp", f"{TOOL}/clavier/{lg}-1.webp"] if subject == "clavier" else [f"/assets/cartes/{subject}-{lg}.jpg"]
            jobs.append((f"{TOOL}/notes/{lg}-{subject}.jpg", feuilles.poster(
                UI[lg]["lang"], texts[lg], [file(x) for x in sources], app["accent"], icon, feuilles.FREE[lg], site)))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: feuilles.picture(job[1], PUBLIC / job[0].strip("/")), jobs))


def piano(slug: str, lg: str, p: dict) -> tuple[str, str, dict]:
    """The keyboard, what to read below it, and the texts and songs its script needs."""
    tool, u = TOOLS[slug], TOOL_UI[lg]
    t, songs = tool[lg], {x["id"]: x for x in tool[lg]["pages"] if "id" in x}
    options = "".join(f'<option value="{i}">{esc(x["nom"])}</option>' for i, x in songs.items())
    player = f"""<div class="reglages">
            <label>{u['song']} <select id="morceau"><option value="">{u['free_play']}</option>{options}</select></label>
            <label>{u['names']} <select id="noms"><option value="{t['textes']['notes']}">{u['names_first']}</option><option value="{u['names_other_id']}">{u['names_other']}</option><option value="none">{u['names_none']}</option></select></label>
            <span class="octaves"><button type="button" id="grave" aria-label="{u['lower']}">←</button><button type="button" id="aigu" aria-label="{u['higher']}">→</button></span>
          </div>
          <div class="reglages" id="lecon" hidden>
            <button type="button" id="ecouter">{t['textes']['ecouter']}</button>
            <button type="button" id="recommencer">{u['restart']}</button>
            <progress id="avance" max="1" value="0" aria-label="{u['progress']}"></progress>
          </div>
          <div id="clavier" role="group" aria-label="{u['keyboard']}"></div>
          <p class="bravo" id="bravo" role="status" hidden><strong id="resultat"></strong> <button type="button" id="rejouer">{u['again']}</button> <a id="envoyer" href="{tune_path(lg)}">{esc(TUNE[lg]['envoyer'])}</a></p>"""
    data = {**t["textes"], "solfege": SOLFEGE[lg], "morceau": p.get("id", ""), "morceaux": {
        i: {**tool["morceaux"][i], "adresse": tool_path(slug, lg, i)} for i in songs}}
    if "id" not in p:
        return player, "", data
    song = tool["morceaux"][p["id"]]
    notes = song["notes"]
    lines = written(notes, t["textes"]["notes"], lg, song.get("graves", ()))
    words = p.get("paroles", [""] * len(lines))
    if len(words) != len(lines):
        raise SystemExit(f"{p['adresse']}: {len(words)} lines of words for {len(lines)} lines of notes")
    lang = f' lang="{p["paroles_langue"]}"' if "paroles_langue" in p else ""
    rows = "".join("\n          <li>" + (f"<span{lang}>{esc(w)}</span>" if w else "") + f"<b>{esc(x)}</b></li>"
                   for w, x in zip(words, lines))
    help_octave = f" {esc(p['aide'])}" if "aide" in p else (
        f" {u['help_low']}" if re.search("[A-G]3", notes) else f" {u['help_high']}" if "G5" in notes else "")
    picture = song_picture(lg, p["id"])
    return player, f"""
    <section aria-labelledby="notes">
      <div class="wrap morceau">
        <div>
          <h2 id="notes">{u['written']}</h2>
          <ol class="partition">{rows}
          </ol>
          <p class="note">{u['help_hold']}{help_octave}</p>
        </div>
        <figure>
          <img src="{picture}" width="{feuilles.W}" height="{feuilles.H}" alt="{esc(feuilles.TEXTS[lg]['alt'].format(p['nom']))}" loading="lazy" decoding="async">
          <figcaption><a href="{picture}" download>{u['save']}</a>, {u['save_help']}</figcaption>
        </figure>
      </div>
    </section>
""", data


def baby_picture(lg: str, shape: str = "") -> str:
    """The five rules of the white noise for babies. shape: « -og » for the picture that goes with the link."""
    return f"{TOOL}/bebe/{lg}{shape}.jpg"


def baby_files() -> None:
    """The poster of the five rules, and the picture that goes with the link."""
    icon = (PUBLIC / f"{IMG}/lunavo-icon.webp".strip("/")).as_uri()
    tasks = []
    for lg in UI:
        r = next(p for p in TOOLS["lunavo"][lg]["pages"] if "regles" in p)["regles"]
        site = (SITE + path("lunavo", lg)).split("//")[1].rstrip("/")  # short enough to be typed
        tasks += [(bebe.tall(UI[lg]["lang"], r["affiche"], r["liste"], icon, site), baby_picture(lg), defis.TALL),
                  (bebe.wide(UI[lg]["lang"], r["affiche"], icon, site), baby_picture(lg, "-og"), defis.WIDE)]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: feuilles.picture(task[0], PUBLIC / task[1].strip("/"), task[2]), tasks))


def sleep(slug: str, lg: str, p: dict) -> tuple[str, str, dict]:
    """The sound tiles, what to read below them, and the texts their script needs. Keys of a page, all optional:
    « noms », another name for a sound; « seulement », the only sounds shown; « regles », the page for babies,
    where the sound starts low and stops by itself."""
    t, u = TOOLS[slug][lg], TOOL_UI[lg]
    mixes, ident, baby = TOOLS[slug]["melanges"], p.get("id"), "regles" in p
    names = {**t["sons"], **p.get("noms", {})}
    icons = {s: f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{d}"/></svg>'
             for s, d in TOOLS[slug]["icones"].items()}
    mix = mixes.get(ident, "")
    first = re.findall("[a-z]+", mix) or [ident]
    shown = p.get("seulement") or sorted(names, key=lambda s: s not in first)  # The sounds of the page come first.
    tiles = "".join(
        f'\n            <li><button type="button" class="son" data-son="{s}" aria-pressed="false">{icons[s]}{esc(names[s])}</button>'
        f'<input type="range" min="0" max="1" step="0.01" value="{0.35 if baby else 0.7}" aria-label="{u["volume"]} {esc(names[s])}" hidden></li>'
        for s in shown)
    ready = "" if baby else f'\n          <p class="melanges"><span>{esc(t["melanges"]["titre"])}</span>' + "".join(
        f' <a href="#mix={mixes[x]}">{esc(name)}</a>' for x, name in t["melanges"]["noms"].items() if x != ident) + "</p>"
    timer = "".join(f'<option value="{n}"{" selected" if baby and n == 30 else ""}>{f"{n} min" if n else u["timer_off"]}</option>' for n in (0, 15, 30, 60))
    player = f"""<div class="recu" id="recu"{f' data-mix="#mix={mix}"' if mix else ' hidden'}>
            <p><strong id="recu-titre">{esc(p['nom'] if mix else t['recu']['titre'])}</strong><span id="recu-sons">{esc(' + '.join(names[s] for s in first)) if mix else ''}</span><a id="recu-app" href="{esc(play(APPS[slug], slug + '-melange'))}" rel="noopener"></a></p>
            <button type="button" id="ecouter">{esc(t['recu']['ecouter'])}</button>
          </div>
          <ul role="list">{tiles}
          </ul>{ready}
          <div class="reglages">
            <label>{u['timer']} <select id="minuterie">{timer}</select></label>
            <button type="button" id="arreter" disabled>{u['stop_all']}</button>
            <button type="button" id="envoyer" data-partager="" data-copie="{u['copied']}" hidden></button>
            <span id="etat" role="status"></span>
          </div>"""
    data = {**t["textes"], "dans_app": t["dans_app"]}
    if not ident:
        return player, "", data
    if baby:
        return player, baby_rules(lg, p), data
    text = "".join(f"\n        <p>{esc(x)}</p>" for x in p["reponse"])
    return player, f"""
    <section aria-labelledby="notes">
      <div class="wrap texte">
        <h2 id="notes">{esc(p['question'])}</h2>{text}
      </div>
    </section>
""", data


def baby_rules(lg: str, p: dict) -> str:
    """The rules, their poster, and what the studies say."""
    r = p["regles"]
    rules = "".join(f"\n            <li><h3>{esc(title)}</h3><p>{esc(rule)}</p></li>" for title, rule in r["liste"])
    text = "".join(f"\n        <h2>{esc(title)}</h2>" + "".join(f"\n        <p>{esc(x)}</p>" for x in body) for title, body in p["sections"])
    save, use = r["garder"]
    return f"""
    <section aria-labelledby="regles">
      <div class="wrap">
        <h2 id="regles">{esc(r['titre'])}</h2>
        <div class="regles">
          <ol class="etapes" role="list">{rules}
          </ol>
          <figure>
            <img src="{baby_picture(lg)}" width="{defis.TALL[0]}" height="{defis.TALL[1]}" alt="{esc(r['affiche'])}" loading="lazy" decoding="async">
            <figcaption><a href="{baby_picture(lg)}" download>{esc(save)}</a> {esc(use)}</figcaption>
          </figure>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{text}
        <p class="note">{esc(p['note'])} {sleep_sources(p)}</p>
      </div>
    </section>
"""


def finder(slug: str, lg: str, p: dict) -> tuple[str, str, dict]:
    """The buttons that choose photos, where the groups go, and the texts their script needs."""
    t = TOOLS[slug][lg]
    b = {k: esc(x) for k, x in t["boutons"].items()}
    return f"""<div class="reglages" id="choix">
            <button type="button" id="dossier">{b['dossier']}</button>
            <button type="button" id="fichiers">{b['fichiers']}</button>
            <input type="file" id="dossier-entree" webkitdirectory hidden>
            <input type="file" id="fichiers-entree" accept="image/*" multiple hidden>
          </div>
          <p class="aide">{b['aide']}</p>
          <progress id="avance" hidden></progress>
          <p id="etat" role="status"></p>
          <div id="resultat" hidden>
            <div class="reglages">
              <strong id="bilan"></strong>
              <button type="button" id="ranger">{b['ranger']}</button>
              <button type="button" id="copier">{b['copier']}</button>
            </div>
            <ol id="groupes" role="list"></ol>
          </div>""", "", t["textes"]


def corners(b: dict) -> str:
    """A photo with a point on each corner of the paper, and a lens for what the finger hides: see feuille.js."""
    points = "".join(f'<button type="button" class="coin" aria-label="{b["coin"].format(i)}"></button>' for i in range(1, 5))
    return f"""<div class="photo">
                  <canvas class="vue"></canvas>
                  <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path fill-rule="evenodd"/></svg>
                  {points}
                  <canvas class="loupe" width="220" height="220" hidden></canvas>
                </div>"""


def menus(t: dict) -> str:
    """The choices of a tool, one menu each."""
    return "".join(f"""
              <label>{esc(t["boutons"][name])} <select id="{name}">{"".join(f'<option value="{value}">{esc(x)}</option>' for value, x in options.items())}</select></label>"""
                   for name, options in t["choix"].items())


def id_copy(slug: str, lg: str, p: dict) -> tuple[str, str, dict]:
    """Two photos to straighten, the words to write across the copy, the page to save; and, below the tool,
    what to do before sending the copy of an identity document, with the official advice."""
    t = TOOLS[slug][lg]
    b = {k: esc(x) for k, x in t["boutons"].items()}
    sides = "".join(f"""
            <div class="cote" role="group" aria-labelledby="{side}">
              <strong id="{side}">{b[side]}</strong>
              <div class="reglages">
                <button type="button" class="photographier premier">{b['photographier']}</button>
                <button type="button" class="choisir premier">{b['choisir']}</button>
                <input type="file" accept="image/*" hidden>
              </div>
              <div class="atelier" hidden>
                <p class="aide">{b['coins']}</p>
                {corners(b)}
                <p class="aide">{b['cacher']}</p>
                <canvas class="plat"></canvas>
                <div class="reglages">
                  <button type="button" class="tourner">{b['tourner']}</button>
                  <button type="button" class="montrer" hidden>{b['montrer']}</button>
                </div>
              </div>
            </div>""" for side in ("recto", "verso"))

    def point(title: str, text: str, label: str = "", to: str = "") -> str:
        source = f' <a href="{esc(to)}" rel="noopener">{esc(label)}</a>' if to else ""
        return f"\n        <p><strong>{esc(title)}</strong> {esc(text)}{source}</p>"

    return f"""<div class="cotes">{sides}
          </div>
          <p class="aide exemple">{b['aide']} <button type="button" id="exemple">{b['exemple']}</button></p>
          <p id="etat" role="status"></p>
          <div id="reste" hidden>
            <div class="reglages">
              <label class="mots">{b['filigrane']} <input type="text" id="filigrane" value="{b['copie']}" maxlength="70" placeholder="{b['modele']}" autocomplete="off"></label>
              <p class="aide">{b['date']}</p>{menus(t)}
              <label><input type="checkbox" id="gris"> {b['gris']}</label>
            </div>
            <canvas id="page" role="img" aria-label="{b['apercu']}"></canvas>
            <div class="reglages" id="fin">
              <button type="button" class="premier" id="envoyer" hidden>{b['envoyer']}</button>
              <button type="button" class="premier" id="pdf">{b['pdf']}</button>
              <button type="button" id="image">{b['image']}</button>
            </div>
          </div>""", f"""
    <section aria-labelledby="conseils">
      <div class="wrap texte">
        <h2 id="conseils">{esc(t['conseils']['titre'])}</h2>{"".join(point(*x) for x in t['conseils']['points'])}
      </div>
    </section>
""", t["textes"]


def id_picture(lg: str, shape: str = "") -> str:
    """The poster of the safe ID copy. shape: « -og » for the one that goes with the link."""
    return f"{TOOL}/copie/{lg}{shape}.jpg"


def id_pictures() -> None:
    """Both sides of an imaginary card, as a phone would photograph them on a table, and the posters."""
    app, icon = APPS["pagelo"], (PUBLIC / f"{IMG}/pagelo-icon.webp".strip("/")).as_uri()
    jobs = [(exemple.photo(side), f"{TOOL}/copie/{side}.jpg", exemple.SIZE) for side in exemple.SIDES]
    for lg in UI:
        site = (SITE + tool_path("pagelo", lg)).split("//")[1].rstrip("/")
        jobs += [(exemple.poster(UI[lg]["lang"], TOOLS["pagelo"][lg], app["accent"], icon, site, size), id_picture(lg, shape), size)
                 for shape, size in (("", exemple.TALL), ("-og", exemple.WIDE))]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: feuilles.picture(job[0], PUBLIC / job[1].strip("/"), job[2]), jobs))


# How each online tool is drawn, and its scripts.
PLAYERS = {"piano": (piano, "airs piano"), "sons": (sleep, "sons"), "photos": (finder, "photos"),
           "copie": (id_copy, "feuille copie")}


def other_tools(slug: str, lg: str, here: str | None = None) -> str:
    """What follows an online tool: its other pages, except the one we are on, then the guides of the app."""
    t = TOOLS[slug][lg]
    links = "".join(f'<li><a href="{tool_path(slug, lg, x["id"])}">{esc(x["nom"])}</a></li>'
                    for x in t["pages"] if x.get("id", here) != here)
    return (link_section("autres", t["autres"], links) if links else "") + (guide_list(slug, lg) if slug in GUIDES else "")


def tool_page(slug: str, lg: str, p: dict) -> str:
    app, t, u = APPS[slug], TOOLS[slug][lg], TOOL_UI[lg]
    ident = p.get("id")
    paths = {x: tool_path(slug, x, ident) for x in UI}
    url, first = SITE + paths[lg], tool_path(slug, lg)
    trail = [(app["name"], path(slug, lg))] + ([(t["nom"], first)] if ident else [])
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": p["h1"], "url": url, "description": p["description"],
         "applicationCategory": app["category"], "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
         "isAccessibleForFree": True, "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([*trail, (p["h1"], paths[lg])]),
    ]
    if "faq" in p:
        ld.append(faq_ld(url, lg, p["faq"]))
    draw, scripts = PLAYERS[TOOLS[slug]["outil"]]
    player, reading, data = draw(slug, lg, p)
    credit = printable = ""
    if TOOLS[slug]["outil"] == "piano":
        credit = CREDIT[lg]
        printable = f' <a href="{tune_path(lg)}">{esc(TUNE[lg]["nom"])}</a> <a href="{keyboard_path(lg)}">{esc(KEYBOARD[lg]["nom"])} (PDF)</a>'
    if slug in CHALLENGES:
        printable += f' <a href="{challenge_path(slug, lg)}">{esc(CHALLENGES[slug][lg]["nom"])}</a>'
    if slug == "pianova":
        printable += f' <a href="{days_path(lg)}">{esc(DAYS[lg]["nom"])}</a>'
    if slug == "kleara":
        printable += f' <a href="{workshop_path(lg)}">{esc(WORKSHOP[lg]["nom"])}</a>'
    if slug == "lunavo":
        printable += (f' <a href="{evenings_path(lg)}">{esc(SLEEP[lg]["soirs"]["nom"])}</a>'
                      f' <a href="{bedtime_path(lg)}">{esc(SLEEP[lg]["coucher"]["nom"])}</a>'
                      f' <a href="{fire_path(lg)}">{esc(FIRE[lg]["nom"])}</a>')
    if slug == "pagelo":
        printable += f' <a href="{scan_path(lg)}">{esc(SCAN[lg]["nom"])}</a>'
    printable += f" {compare_link(slug, lg)}".rstrip()
    crumbs = " › ".join(f'<a href="{to}">{esc(name)}</a>' for name, to in trail)
    faq = f"""
    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(p['faq'])}
        </div>
      </div>
    </section>
""" if "faq" in p else ""
    card = CARDS[p["carte"]][lg] if "carte" in p else None  # The song page that has a card leads to it.
    send = f'\n        <p class="trial"><a href="{path(slug, lg)}{card["adresse"]}/">{esc(card["nom"])}</a></p>' if card else ""
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}">{crumbs}</nav>
        <h1 id="h1">{esc(p['h1'])}</h1>
        <p class="lead">{esc(p['intro'])}</p>
        <div class="jeu {TOOLS[slug]['outil']}">
          {player}
        </div>
        <p class="partage"><button type="button" data-partager="{esc(p.get('partage', t['partage']))}" data-copie="{u['copied']}">{u['share']}</button>{printable}</p>{send}
        <div class="suite">
          <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button(slug, lg, slug + '-en-ligne')}
        </div>
      </div>
    </section>
{reading}{faq}{other_tools(slug, lg, ident)}
    {data_island(data)}"""
    share = baby_picture(lg, "-og") if "regles" in p else id_picture(lg, "-og") if TOOLS[slug]["outil"] == "copie" else ""
    return shell(slug, lg, paths, p["titre"], p["description"], ld, main, scripts, credit, share)


def compare_page(slug: str, lg: str) -> str:
    """Our app next to the ones people leave, or hesitate about: what each one costs, shows and needs. The
    online tool of the app comes first, so that the answer can be tried at once."""
    app, u = APPS[slug], TOOL_UI[lg]
    words, p = COMPARE[lg]["mots"], COMPARE[lg]["pages"][slug]
    if slug == "pagelo":  # Who comes here wants to scan, not to copy an ID.
        t, kind, scripts, first = SCAN[lg], "scan", "feuille scan", scan_path(lg)
        player, data = scanner(lg)
    else:
        t, kind, first = TOOLS[slug][lg], TOOLS[slug]["outil"], tool_path(slug, lg)
        draw, scripts = PLAYERS[kind]
        player, _, data = draw(slug, lg, t["pages"][0])
    paths = {x: compare_path(slug, x) for x in UI}
    url, btn = SITE + paths[lg], button(slug, lg, f"{slug}-comparer")
    trail = [(app["name"], path(slug, lg)), (t["nom"], first)]
    ld = [breadcrumbs([*trail, (p["h1"], paths[lg])]), faq_ld(url, lg, p["faq"])]
    crumbs = " › ".join(f'<a href="{to}">{esc(name)}</a>' for name, to in trail)
    columns = p["colonnes"]
    head = "".join(f'<th scope="col" role="columnheader">{esc(x)}</th>' for x in columns)
    rows = ""
    for name, to, systems, *cells in p["applications"]:
        if len(cells) != len(columns) - 1:
            raise SystemExit(f"comparer.json, {lg}, {slug}, {name}: not one text per column")
        ours, label = ("", "") if to else (' class="notre"', f" <em>{esc(words['notre'])}</em>")
        rows += (f'\n            <tr role="row"{ours}><th scope="row" role="rowheader"><a href="{esc(to or path(slug, lg))}">{esc(name)}</a>'
                 f"{label}<small>{esc(systems)}</small></th>"
                 + "".join(f'<td role="cell" data-colonne="{esc(x)}">{esc(cell)}</td>' for x, cell in zip(columns[1:], cells)) + "</tr>")
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}">{crumbs}</nav>
        <h1 id="h1">{esc(p['h1'])}</h1>
        <p class="lead">{esc(p['intro'])}</p>
        <p class="trial"><a href="#comparer">{esc(words['voir'])}</a></p>
        <div class="jeu {kind}">
          {player}
        </div>
        <p class="partage"><button type="button" data-partager="{esc(p['partage'])}" data-copie="{u['copied']}">{u['share']}</button></p>
        <div class="suite">
          <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {btn}
        </div>
      </div>
    </section>

    <section aria-labelledby="comparer">
      <div class="wrap">
        <h2 id="comparer">{esc(p['comparer'])}</h2>
        <p class="intro">{esc(p['franc'])}</p>
        <table class="comparer" role="table" aria-labelledby="comparer">
          <thead role="rowgroup"><tr role="row">{head}</tr></thead>
          <tbody role="rowgroup">{rows}
          </tbody>
        </table>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{reading(slug, lg, p["sections"])}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{WORDS[lg]['faq']}</h2>{questions(p['faq'])}
        </div>
        <p class="again">{btn}</p>
        <p class="note">{linked(p['note'])}</p>
      </div>
    </section>
{other_tools(slug, lg)}
    {data_island(data)}"""
    credit, share = CREDIT[lg] if kind == "piano" else "", scan_picture(lg, "-og") if kind == "scan" else ""
    return shell(slug, lg, paths, p["titre"], p["description"], ld, main, scripts, credit, share)


def scanner(lg: str) -> tuple[str, dict]:
    """The photos to take or to choose, the pages they make, the PDF, the window where the corners of a page
    are moved, and the texts the script needs."""
    t = SCAN[lg]
    b = {k: esc(x) for k, x in t["boutons"].items()}
    return f"""<div class="reglages">
            <button type="button" class="premier photographier" id="photographier">{b['photographier']}</button>
            <button type="button" class="premier" id="choisir">{b['choisir']}</button>
            <button type="button" id="exemple">{b['exemple']}</button>
            <input type="file" id="photos" accept="image/*" multiple hidden>
          </div>
          <p class="aide">{b['aide']}</p>
          <div class="reglages">
            <p id="etat" role="status"></p>
            <button type="button" id="remettre" hidden>{b['remettre']}</button>
          </div>
          <ol id="pages" role="list"></ol>
          <template id="modele"><li>
            <button type="button" class="voir"><canvas></canvas></button>
            <div class="ordre">
              <button type="button" class="avancer">←</button>
              <strong></strong>
              <button type="button" class="reculer">→</button>
              <button type="button" class="retirer">✕</button>
            </div>
          </li></template>
          <div id="finir" hidden>
            <p class="aide">{b['ajuster']}</p>
            <div class="reglages">{menus(t)}
              <label class="nom">{b['nom']} <input type="text" id="nom" maxlength="80" autocomplete="off"></label>
            </div>
            <p id="suivi" role="status"></p>
            <button type="button" class="premier" id="creer">{b['creer']}</button>
            <div class="reglages" id="pret" hidden>
              <button type="button" class="premier" id="envoyer" hidden>{b['envoyer']}</button>
              <button type="button" class="premier" id="pdf">{b['pdf']}</button>
            </div>
          </div>
          <dialog id="retouche" aria-label="{b['retouche']}">
            <p class="aide">{b['coins']}</p>
                {corners(b)}
            <div class="reglages">
              <button type="button" class="tourner">{b['tourner']}</button>
              <button type="button" class="entiere">{b['entiere']}</button>
              <button type="button" class="premier fermer">{b['fermer']}</button>
            </div>
          </dialog>""", t["textes"]


def scan_page(lg: str) -> str:
    app, t, u = APPS["pagelo"], SCAN[lg], TOOL_UI[lg]
    paths = {x: scan_path(x) for x in UI}
    url = SITE + paths[lg]
    player, data = scanner(lg)
    w, h = defis.TALL
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + scan_picture(lg), "applicationCategory": app["category"], "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("pagelo", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{path('pagelo', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu scan">
          {player}
        </div>
        <p class="partage"><button type="button" data-partager="{esc(t['partage'])}" data-copie="{u['copied']}">{u['share']}</button> <a href="{tool_path('pagelo', lg)}">{esc(TOOLS['pagelo'][lg]['nom'])}</a> {compare_link('pagelo', lg)}</p>
        <div class="suite">
          <img src="{IMG}/pagelo-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('pagelo', lg, 'pagelo-scanner')}
        </div>
      </div>
    </section>

    <section>
      <div class="wrap morceau">
        <div class="texte guide">{reading('pagelo', lg, t['sections'])}
        </div>
        <figure>
          <img src="{scan_picture(lg)}" width="{w}" height="{h}" alt="{esc('. '.join(t['affiche']))}" loading="lazy" decoding="async">
        </figure>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>
    {data_island(data)}"""
    return shell("pagelo", lg, paths, t["titre"], t["description"], ld, main, "feuille scan", share=scan_picture(lg, "-og"))


def scan_picture(lg: str, shape: str = "") -> str:
    """The poster of the scanner. shape: « -og » for the one that goes with the link."""
    return f"{TOOL}/scan/{lg}{shape}.jpg"


def scan_files() -> None:
    """The two photos to try the scanner with, and its posters."""
    app, icon = APPS["pagelo"], (PUBLIC / f"{IMG}/pagelo-icon.webp".strip("/")).as_uri()
    jobs = [(devoir.photo(n), f"{TOOL}/scan/devoir-{n}.jpg", devoir.SIZE) for n in devoir.SHEETS]
    for lg in UI:
        site = (SITE + scan_path(lg)).split("//")[1].rstrip("/")
        jobs += [(devoir.poster(UI[lg]["lang"], SCAN[lg]["affiche"], app["accent"], icon, site, size), scan_picture(lg, shape), size)
                 for shape, size in (("", defis.TALL), ("-og", defis.WIDE))]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: feuilles.picture(job[0], PUBLIC / job[1].strip("/"), job[2]), jobs))


# ---------- Guides: the lost remote, one page per kind of TV (Zapio); the full phone (Kleara) ----------

def shared(t: dict, p: dict, name: str) -> list:
    """The questions or the steps of a guide. A name stands for one that several guides have: the texts of
    the language (t) hold it."""
    return [t[f"{name}_commune"][x] if isinstance(x, str) else x for x in p[name]]


def reading(slug: str, lg: str, sections: list) -> str:
    """The text of a guide. A section can end with the name of the guide that goes on from there."""
    text = ""
    for title, body, *guide in sections:
        text += f"\n        <h2>{one_piece(title)}</h2>" + "".join(f"\n        <p>{linked(x)}</p>" for x in body)
        if guide:
            name = next(q["h1"] for q in GUIDES[slug][lg]["pages"] if q["id"] == guide[0])
            text += f'\n        <p class="trial"><a href="{guide_path(slug, lg, guide[0])}">{one_piece(name)}</a></p>'
    return text


def help_pages(lg: str, p: dict, english: list) -> str:
    """The official help pages behind a guide, in small letters. The languages of langues/ point to the ones
    of the English guide (english), except those of a TV that they have no guide for."""
    links = p.get("sources", [])
    if lg not in UI:
        there = {q["id"] for q in GUIDES["zapio"][lg]["pages"]}
        links = [x for q in english if q["id"] == p["id"] for x in q.get("sources", [])
                 if SYSTEM_GUIDES.get(x[0].lower()) in there | {None}]
    if not links:
        return ""
    names = ", ".join(f'<a href="{esc(to)}">{esc(name)}</a>' for name, to in links)
    return f'\n        <p class="note">{esc(BUTTON[lg]["sources"])} {names}.</p>'


def guide_page(slug: str, lg: str, p: dict) -> str:
    app, t = APPS[slug], GUIDES[slug][lg]
    paths = guide_paths(slug, p["id"])
    url, btn = SITE + paths[lg], button(slug, lg, f"{slug}-{p['id']}")
    faq = shared(t, p, "faq")
    ld = [breadcrumbs([(app["name"], path(slug, lg)), (p["h1"], paths[lg])]), faq_ld(url, lg, faq)]
    h1 = one_piece(p["h1"])
    steps = "".join(f'\n          <li class="card"><h2>{one_piece(a)}</h2><p>{esc(b)}</p></li>' for a, b in shared(t, p, "etapes"))
    text = reading(slug, lg, p["sections"])
    beyond = {"outil": lambda: (tool_path(slug, lg), TOOLS[slug][lg]["lien"]),
              "defi": lambda: (challenge_path(slug, lg), CHALLENGES[slug][lg]["nom"])}
    more = ""
    if "vers" in p:  # the free tool or the challenge that goes with this guide
        to, name = beyond[p["vers"]]()
        more = f'\n        <p class="trial"><a href="{to}">{esc(name)}</a></p>'
    if slug == "zapio":  # the first step is to turn the TV on
        there = {q["id"]: q for q in BUTTON[lg]["pages"]}
        ident = f"allumer-{p['id']}" if f"allumer-{p['id']}" in there else "allumer"
        where = there[ident]
        more = f'\n        <p class="trial"><a href="{guide_path(slug, lg, ident)}">{esc(where["lien"])}</a></p>'
    sources = help_pages(lg, p, GUIDES["zapio"]["en"]["pages"]) if slug == "zapio" else ""
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path(slug, lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{h1}</h1>
        <p class="lead">{esc(p['intro'])}</p>
        <ol class="steps" role="list">{steps}
        </ol>{more}
        <div class="suite">
          <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {btn}
        </div>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{text}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{WORDS[lg]['faq']}</h2>{questions(faq)}
        </div>
        <p class="again">{btn}</p>{sources}
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list">{guide_links(slug, lg, p['id'])}</ul>
      </div>
    </section>"""
    return shell(slug, lg, paths, p["titre"], p["description"], ld, main)


# ---------- Guides: where the button of a TV is, one page per brand (Zapio) ----------

# What the TV shows once it is on, and the guide that goes on from there, when Zapio controls it. « vizio » is
# here for its help pages only: they stay out of the languages that have no guide for that brand.
SYSTEM_GUIDES = {"google": "android", "roku": "roku", "firetv": "firetv", "titan": "philips", "viera": "panasonic", "vizio": "vizio"}


def button_picture(ident: str) -> str:
    """The TV from both sides. No words on it: the same picture serves every language."""
    return f"{TOOL}/bouton/{ident}.jpg"


def button_poster(lg: str) -> str:
    """Every brand on one picture, to keep or to send."""
    return f"{TOOL}/bouton/affiche-{lg}.jpg"


def brand_rows(lg: str) -> list:
    """The brands in the order of the list, and where their button is. Their names are the same in every
    language, but a brand can be missing from the ones of countries that hardly sell it."""
    places = BUTTON[lg]["pages"][0]["marques"]
    return [(q["id"], q["nom"], places[q["id"]]) for q in BUTTON["en"]["pages"][1:] if q["id"] in places]


def button_page(lg: str, p: dict) -> str:
    """The TV is off and its remote is lost: where to feel for the button, then the phone takes over.
    The first page of the list leads to the ones of the brands."""
    app, t, b, hub = APPS["zapio"], GUIDES["zapio"][lg], BUTTON[lg], BUTTON[lg]["pages"][0]
    paths = guide_paths("zapio", p["id"])
    url, btn = SITE + paths[lg], button("zapio", lg, f"zapio-{p['id']}")
    faq = shared(t, p, "faq")
    trail = [(app["name"], path("zapio", lg))] + ([] if p is hub else [(hub["nom"], guide_path("zapio", lg, hub["id"]))])
    crumbs = " › ".join(f'<a href="{to}">{esc(name)}</a>' for name, to in trail)
    ld = [breadcrumbs([*trail, (p["h1"], paths[lg])]), faq_ld(url, lg, faq)]
    places = "".join(f"\n            <li>{esc(x)}</li>" for x in p["places"])
    steps = "".join(f'\n          <li class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for a, b in shared(t, p, "etapes"))

    brands = systems = ""
    if p is hub:
        pages, rows = {q["id"] for q in b["pages"]}, ""
        for ident, name, place in brand_rows(lg):
            words = f"<span><strong>{esc(name)}</strong>{esc(place)}</span>"
            rows += f'\n            <li><a href="{guide_path("zapio", lg, ident)}">{words}</a></li>' if ident in pages else f"\n            <li>{words}</li>"
        brands = f"""
        <h2 id="marques">{esc(b['marque'])}</h2>
        <div class="marques">
          <ul class="more" role="list">{rows}
          </ul>
          <img src="{button_poster(lg)}" width="{defis.TALL[0]}" height="{defis.TALL[1]}" alt="{esc(' '.join(b['affiche']))}" loading="lazy" decoding="async">
        </div>"""
    if "systemes" in p:
        cards = ""
        for ident in p["systemes"]:
            name, words = b["systemes"][ident]
            if ident in SYSTEM_GUIDES:
                words = f'{esc(words)} <a href="{guide_path("zapio", lg, SYSTEM_GUIDES[ident])}" aria-label="{esc(b["guide"])} ({esc(name)})">{esc(b["guide"])}</a>'
            else:
                words = esc(words)
            cards += f'\n          <article class="card"><h3>{esc(name)}</h3><p>{words}</p></article>'
        systems = f"""
    <section aria-labelledby="systemes">
      <div class="wrap">
        <h2 id="systemes">{esc(b['ecran'])}</h2>
        <div class="systemes">{cards}
        </div>
      </div>
    </section>
"""
    text, sources = reading("zapio", lg, p["sections"]), help_pages(lg, p, BUTTON["en"]["pages"])
    others = "" if p is hub else link_section("autres", b["autres"], guide_links("zapio", lg, p["id"], places=True)) + "\n"
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}">{crumbs}</nav>
        <h1 id="h1">{esc(p['h1'])}</h1>
        <p class="lead">{esc(p['intro'])}</p>
        <div class="bouton">
          <figure>
            <img src="{button_picture(p['id'])}" width="{defis.WIDE[0]}" height="{defis.WIDE[1]}" alt="{esc(b['dessin'].format(tele=p.get('tele')))}" fetchpriority="high">
            <figcaption>{esc(b['legende'])}</figcaption>
          </figure>
          <ol role="list">{places}
          </ol>
        </div>
        <p class="partage">{esc(b['aide'])} <button type="button" data-partager="{esc(b['partage'].format(tele=p.get('tele')))}" data-copie="{TOOL_UI[lg]['copied']}">{esc(b['inviter'])}</button></p>{brands}
        <h2 id="ensuite">{esc(b['ensuite'])}</h2>
        <ol class="steps" role="list">{steps}
        </ol>
        <div class="suite">
          <img src="{IMG}/zapio-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {btn}
        </div>
      </div>
    </section>
{systems}
    <section>
      <div class="wrap texte guide">{text}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{WORDS[lg]['faq']}</h2>{questions(faq)}
        </div>
        <p class="again">{btn}</p>{sources}
      </div>
    </section>
{others}{link_section("apres", b["apres"], guide_links("zapio", lg))}"""
    return shell("zapio", lg, paths, p["titre"], p["description"], ld, main, share=button_picture(p["id"]))


def linked(s: str) -> str:
    """For the texts that name official pages: [words](address) becomes a link."""
    return re.sub(r"\[([^]]+)]\(([^)]+)\)", r'<a href="\2">\1</a>', esc(s))


def choice_page(lg: str, p: dict) -> str:
    """Which app controls which TV (« teles ») or which box of a TV provider (« boites »): the official one
    first and what it asks for, then whether Zapio does too. The TVs are the same in every language, so their
    answers are kept once, in choix.json. The boxes change with the country: each one holds its own answer."""
    app, t, c = APPS["zapio"], GUIDES["zapio"][lg], CHOICE[lg] | p.get("mots", {})
    rows = ([(ident, name, *CHOICE["teles"][ident], official, ours) for ident, name, official, ours in p["teles"]]
            if "teles" in p else [(ident, name, answer, None, official, ours) for ident, name, answer, official, ours in p["boites"]])
    place = f"zapio-{p['id']}"
    paths, btn = guide_paths("zapio", p["id"]), button("zapio", lg, place)
    url = SITE + paths[lg]
    faq = shared(t, p, "faq")
    text = lambda s: linked(s).replace("Wi-Fi", "Wi\N{NON-BREAKING HYPHEN}Fi")  # Never cut after its hyphen, as in joined().
    ld = [breadcrumbs([(app["name"], path("zapio", lg)), (p["h1"], paths[lg])]), faq_ld(url, lg, faq)]
    brands = "".join(f'<li><a href="#{ident}">{esc(BUTTON[lg]["autres"] if ident == "autres-marques" else name)}</a></li>'
                     for ident, name, *_ in rows)
    cards, there = "", {q["id"] for q in t["pages"]}  # Portuguese has no guide for the brands not sold in Brazil.
    for ident, name, answer, guide, official, ours in rows:
        links = [(guide_path("zapio", lg, guide), BUTTON[lg]["guide"], f"{BUTTON[lg]['guide']} ({name})")] if guide in there else []
        if answer != "non":
            links.append((play(app, place), c["installer"], f"{c['installer']} ({name})"))
        more = " ".join(f'<a href="{esc(to)}" aria-label="{esc(label)}">{esc(words)}</a>' for to, words, label in links)
        cards += f"""
          <article class="card" id="{ident}">
            <div><h3>{esc(name)}</h3><span class="{answer}">{esc(c['verdict'][answer])}</span></div>
            <p>{text(official)}</p>
            <p>{text(ours)}</p>{f'{chr(10)}            <p class="vers">{more}</p>' if more else ""}
          </article>"""
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path('zapio', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(p['h1'])}</h1>
        <p class="lead">{esc(p['intro'])}</p>
        <p class="intro">{linked(p['franc'])}</p>
        <h2 id="choisir">{esc(c['choisir'])}</h2>
        <ul class="liens" role="list">{brands}</ul>
        <div class="choix">{cards}
        </div>
        <p class="partage">{esc(c['aide'])} <button type="button" data-partager="{esc(c['partage'])}" data-copie="{TOOL_UI[lg]['copied']}">{esc(BUTTON[lg]['inviter'])}</button></p>
        <div class="suite">
          <img src="{IMG}/zapio-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {btn}
        </div>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{reading("zapio", lg, p["sections"])}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{WORDS[lg]['faq']}</h2>{questions(faq)}
        </div>
        <p class="again">{btn}</p>
      </div>
    </section>
{link_section("guides", t["titre_liens"], guide_links("zapio", lg, p["id"]))}
{link_section("guides-bouton", BUTTON[lg]["titre_liens"], guide_links("zapio", lg, places=True))}"""
    return shell("zapio", lg, paths, p["titre"], p["description"], ld, main)


def button_files() -> None:
    """The drawing of each brand, and the poster of them all in each language."""
    icon = (PUBLIC / f"{IMG}/zapio-icon.webp".strip("/")).as_uri()
    tasks = [(bouton.wide(ident, icon), button_picture(ident), defis.WIDE) for ident in bouton.PLACES]
    for lg, t in BUTTON.items():
        site = (SITE + path("zapio", lg)).split("//")[1].rstrip("/")  # short enough to be typed
        rows = [(name, place) for _, name, place in brand_rows(lg)]
        tasks.append((bouton.tall(WORDS[lg]["lang"], *t["affiche"], rows, icon, site, "dir" in WORDS[lg]), button_poster(lg), defis.TALL))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: feuilles.picture(task[0], PUBLIC / task[1].strip("/"), task[2]), tasks))


# ---------- A sign for guests, with a code for the Wi-Fi and one for the remote (Zapio) ----------

# What the received page and the sign say in 35 languages. A guest whose language has no page of its own
# gets the page of a neighbour, or the English one: maison.js puts the first lines in their language.
RECEIVED = ("titre", "texte", "installer", "bouton", "iphone", "meme_wifi", "accepter", "compatibles")
PRINTED = ("bienvenue", "scan_wifi", "reseau", "cle", "telecommande", "scan_tele", "accepter", "gratuit")
NEIGHBOURS = {"es-ES": "es", "ca": "es", "pt-PT": "pt"}


def tie(s: str) -> str:
    """For the texts that a script writes: the spaces that a line must not end on."""
    return re.sub(r" (?=[?!:;»])|(?<=«) |(?<=Google) (?=Play)", "\N{NO-BREAK SPACE}", s)


def spoken(keys: tuple) -> dict:
    """These texts in every language."""
    return {lg: {k: tie(t[k]) for k in keys} for lg, t in SPOKEN.items()}


def codes() -> dict:
    """What the second code of the sign opens. « en » serves every language that is not listed."""
    pages = {lg: lg for lg in UI} | NEIGHBOURS
    return {lg: f"{SITE}{home_path(to)}#a" for lg, to in pages.items()}


def one_piece(s: str) -> str:
    """A title where « Wi-Fi » is never cut after its hyphen."""
    return esc(s).replace("Wi-Fi", '<span class="uni">Wi-Fi</span>')


def data_island(data: dict) -> str:
    return f'<script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>'


def house_picture(kind: str, lg: str, shape: str = "") -> str:
    """kind: « affiche » or « maison ». shape: « -og » for the picture that goes with the link."""
    return f"{TOOL}/affiche/{kind}-{lg}{shape}.jpg"


def home_page(lg: str) -> str:
    """Somebody scanned the code of Zapio: what it is, the button, then three steps."""
    app, t, w, u = APPS["zapio"], HOUSE[lg]["maison"], SPOKEN[lg], UI[lg]
    paths = {x: home_path(x) for x in UI}
    url = SITE + paths[lg]
    ld = [breadcrumbs([(app["name"], path("zapio", lg)), (t["nom"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    btn = button("zapio", lg, "zapio-maison").replace("<small>", '<small data-t="bouton">')
    steps = "".join(f'\n          <li class="card"><h2 data-t="{k}">{esc(w[k])}</h2></li>' for k in ("installer", "meme_wifi", "accepter"))
    main = f"""    <section class="outil maison" aria-labelledby="h1">
      <div class="wrap" id="recu">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path('zapio', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1" data-t="titre">{esc(w['titre'])}</h1>
        <p class="lead" data-t="texte">{esc(w['texte'])}</p>
        <p class="note" id="iphone" data-t="iphone">{esc(w['iphone'])}</p>
        {btn}
        <ol class="steps" role="list">{steps}
        </ol>
        <p class="note" data-t="compatibles">{esc(w['compatibles'])}</p>
      </div>
    </section>

    <section aria-labelledby="faq" data-ailleurs>
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{u['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>

    <section aria-labelledby="invites" data-ailleurs>
      <div class="wrap">
        <h2 id="invites">{esc(t['affiche'])}</h2>
        <p class="lead">{esc(t['affiche_texte'])}</p>
        <ul class="liens" role="list"><li><a href="{sign_path(lg)}">{esc(HOUSE[lg]['affiche']['nom'])}</a></li></ul>
      </div>
    </section>
    {data_island({"langues": spoken(RECEIVED), "adresses": paths})}"""
    return shell("zapio", lg, paths, t["titre"], t["description"], ld, main, "langue maison", share=house_picture("maison", lg, "-og"))


def sign_page(lg: str) -> str:
    """The sign: a small form, its preview, and the reasons to put the remote on it."""
    app, t, u = APPS["zapio"], HOUSE[lg]["affiche"], TOOL_UI[lg]
    paths = {x: sign_path(x) for x in UI}
    url, f = SITE + paths[lg], {k: esc(x) for k, x in t["champs"].items()}
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + house_picture("affiche", lg), "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("zapio", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]

    def languages(ident: str, chosen: str, none: str = "") -> str:
        first = f'<option value="">{none}</option>' if none else ""
        return f'<select id="{ident}">{first}' + "".join(
            f'<option value="{code}"{" selected" if code == chosen else ""}>{esc(w["nom"])}</option>' for code, w in SPOKEN.items()) + "</select>"

    typed = 'type="text" maxlength="64" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false"'
    data = {**t["textes"], "exemple": t["champs"]["reseau"], "icone": f"{IMG}/zapio-icon-192.png", "adresses": codes(), "langues": spoken(PRINTED)}
    reading = "".join(f"\n        <h2>{one_piece(title)}</h2>\n        <p>{esc(x)}</p>" for title, x in t["lire"])
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{path('zapio', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{one_piece(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu affiche">
          <div class="champs">
            <label>{f['reseau']} <input {typed} id="reseau"></label>
            <label>{f['cle']} <input {typed} id="cle"></label>
            <label>{f['langue']} {languages('langue', lg)}</label>
            <label>{f['seconde']} {languages('seconde', '', f['aucune'])}</label>
            <label class="case"><input type="checkbox" id="montrer" checked> {f['montrer']}</label>
            <label class="case"><input type="checkbox" id="tele" checked> {f['tele']}</label>
            <p id="etat" role="status">{esc(t['textes']['vide'])}</p>
            <div class="reglages">
              <button type="button" id="imprimer" disabled>{f['imprimer']}</button>
              <button type="button" id="enregistrer" disabled>{f['enregistrer']}</button>
            </div>
            <p class="aide">{f['aide']}</p>
          </div>
          <canvas id="affiche" width="1700" height="2200" role="img" aria-label="{esc(t['textes']['apercu'])}"></canvas>
        </div>
        <p class="partage"><button type="button" data-partager="{esc(t['partage'])}" data-copie="{u['copied']}">{u['share']}</button></p>
        <div class="suite">
          <img src="{IMG}/zapio-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('zapio', lg, 'zapio-affiche-page')}
        </div>
      </div>
    </section>

    <section>
      <div class="wrap morceau">
        <div class="texte guide">{reading}
          <p class="note">{sleep_sources(t)}</p>
        </div>
        <figure>
          <img src="{house_picture('affiche', lg)}" width="{w}" height="{h}" alt="{esc(' '.join(t['image']))}" loading="lazy" decoding="async">
        </figure>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>
{guide_list('zapio', lg)}
    {data_island(data)}"""
    return shell("zapio", lg, paths, t["titre"], t["description"], ld, main, "qr langue affiche", share=house_picture("affiche", lg, "-og"))


def sign_files() -> None:
    """In each language, the sign in its frame (to pin, and with the link) and the link of the received page."""
    scripts, folder = PUBLIC / TOOL.strip("/"), PUBLIC / IMG.strip("/")
    icon, words, addresses = (folder / "zapio-icon.webp").as_uri(), spoken(PRINTED), codes()
    tasks = []
    for lg, t in HOUSE.items():
        lang, site = UI[lg]["lang"], (SITE + sign_path(lg)).split("//")[1].rstrip("/")
        network, password, second = t["affiche"]["exemple"]
        choice = {"langue": lg, "seconde": second, "reseau": network, "cle": password, "montrer": True, "tele": True}
        drawn = affiche.sign(scripts, words, choice, addresses, icon)
        tasks.append((affiche.tall(lang, *t["affiche"]["image"], drawn, icon, site), house_picture("affiche", lg), defis.TALL))
        tasks.append((affiche.wide(lang, *t["affiche"]["image"], drawn, icon, SITE.split("//")[1]), house_picture("affiche", lg, "-og"), defis.WIDE))
        tasks.append((affiche.phones(lang, *t["maison"]["image"], (folder / f"zapio-{lg}-1.webp").as_uri(), icon), house_picture("maison", lg, "-og"), defis.WIDE))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: feuilles.picture(task[0], PUBLIC / task[1].strip("/"), task[2]), tasks))


# ---------- What the app sends after a clean-up: the freed space, in big (Kleara) ----------

# Megabytes. The preview of a link only shows what its address says, so there is one page per step, below
# the real figure: libere.js reads the exact one after the « # ». 0 is for less than the first step.
# The app knows the same steps (src/share.ts in its repository): add some if needed, never remove one.
STEPS = (0, 100, 250, 500, 1000, 2000, 3000, 5000, 10000, 20000, 50000)


def freed_amount(step: int, lg: str) -> str:
    """« 500 Mo », « 2 Go »."""
    small, big = FREED_WORDS[lg]["unites"]
    return f"{step // 1000}\N{NO-BREAK SPACE}{big}" if step >= 1000 else f"{step}\N{NO-BREAK SPACE}{small}"


def freed_title(step: int, lg: str, key: str) -> str:
    """The title for this step, « {n} » included. « 1 Go libéré », without the « s » of « 2 Go libérés »."""
    title = FREED[lg][key][0 if step else 1]
    return re.sub(r"(libéré|liberado)s\b", r"\1", title) if step == 1000 else title


def freed_picture(step: int, lg: str) -> str:
    return f"{TOOL}/libere/{step}-{lg}.jpg"


def freed_page(step: int, lg: str) -> str:
    """Somebody has just freed some space: how much, then the app, then a five-minute challenge."""
    app, t, w, u = APPS["kleara"], FREED[lg], FREED_WORDS[lg], UI[lg]
    paths = {x: freed_path(step, x) for x in UI}
    title, h1 = (freed_title(step, lg, k) for k in ("titre", "h1"))
    amount, following = freed_amount(step, lg), next((s for s in STEPS if s > step), 10 ** 6)
    btn = button("kleara", lg, "kleara-libere").replace("<small>", '<small data-t="bouton">')
    steps = "".join(f'\n          <li class="card"><h3>{esc(name)}</h3><p>{esc(what)}</p></li>' for name, what in t["etapes"])
    words = {x: {k: tie(v) if isinstance(v, str) else v for k, v in said.items()} for x, said in FREED_WORDS.items()}
    main = f"""    <section class="outil libere" aria-labelledby="h1">
      <div class="wrap" id="recu">
        <div class="gagne">
          <a href="{path('kleara', lg)}"><img src="{IMG}/kleara-icon.webp" width="48" height="48" alt="">{esc(app['name'])}</a>
          <h1 id="h1">{esc(h1).replace('{n}', f'<b>{esc(amount)}</b>')}</h1>
          <p data-ailleurs>{esc(t['recu'])}</p>
        </div>
        <h2 data-t="question">{esc(t['question'])}</h2>
        <p class="lead" data-t="texte">{esc(w['texte'])}</p>
        {btn}
        <p class="note" id="iphone" data-t="iphone">{esc(w['iphone'])}</p>
        <p class="note" data-t="prive">{esc(w['prive'])}</p>
        <p id="en-ligne" data-ailleurs>{esc(t['en_ligne'])} <a href="{tool_path('kleara', lg)}">{esc(TOOLS['kleara'][lg]['lien'])}</a></p>
      </div>
    </section>

    <section aria-labelledby="defi" data-ailleurs>
      <div class="wrap">
        <h2 id="defi">{esc(t['defi'])}</h2>
        <ol class="steps" role="list">{steps}
        </ol>
      </div>
    </section>

    <section aria-labelledby="faq" data-ailleurs>
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{u['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>
    {data_island({"de": step, "avant": following, "langues": words, "adresses": paths})}"""
    ld = [breadcrumbs([(app["name"], path("kleara", lg)), (t["nom"], paths[lg])])]
    return shell("kleara", lg, paths, title.replace("{n}", amount), t["description"], ld, main, "langue libere",
                 share=freed_picture(step, lg), listed=False)


def freed_files() -> None:
    icon = (PUBLIC / IMG.strip("/") / "kleara-icon.webp").as_uri()
    tasks = [(libere.wide(UI[lg]["lang"], freed_title(step, lg, "h1"), freed_amount(step, lg), t["question"], icon), freed_picture(step, lg))
             for step in STEPS for lg, t in FREED.items()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: feuilles.picture(task[0], PUBLIC / task[1].strip("/"), defis.WIDE), tasks))


# ---------- A piano keyboard to print (Pianova) ----------

def keyboard_page(lg: str) -> str:
    app, t, tool = APPS["pianova"], KEYBOARD[lg], TOOLS["pianova"][lg]
    paths = {x: keyboard_path(x) for x in UI}
    url = SITE + paths[lg]
    ld = [breadcrumbs([(app["name"], path("pianova", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    files = "".join(f'\n          <a class="btn" href="{paths[lg]}{name}"><span><small>{esc(where)}</small>{esc(label)}</span></a>'
                    for _, name, label, where in t["fichiers"])
    w, h = (round(mm / 25.4 * 72) for mm in imprimer.PAPERS[t["fichiers"][0][0]])
    views = "".join(f'\n          <figure><img src="{TOOL}/clavier/{lg}-{n}.webp" width="{w}" height="{h}" alt="" decoding="async">'
                    f"<figcaption>{esc(caption)}</figcaption></figure>" for n, caption in t["vues"])
    steps = "".join(f'\n          <li class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></li>' for a, b in t["etapes"])
    links = (f'<li><a href="{tool_path("pianova", lg)}">{esc(tool["nom"])}</a></li>'
             f'<li><a href="{challenge_path("pianova", lg)}">{esc(CHALLENGES["pianova"][lg]["nom"])}</a></li>'
             f'<li><a href="{days_path(lg)}">{esc(DAYS[lg]["nom"])}</a></li>') + "".join(
        f'<li><a href="{tool_path("pianova", lg, p["id"])}">{esc(p["nom"])}</a></li>' for p in tool["pages"] if "id" in p)
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path('pianova', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <p class="feuilles">{files}
        </p>
        <div class="vues">{views}
        </div>
        <div class="suite">
          <img src="{IMG}/pianova-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(tool['suite'])}</strong>{esc(tool['suite_texte'])}</p>
          {button('pianova', lg, 'pianova-clavier')}
        </div>
      </div>
    </section>

    <section aria-labelledby="comment">
      <div class="wrap">
        <h2 id="comment">{esc(t['comment'])}</h2>
        <ol class="steps" role="list">{steps}
        </ol>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list">{links}</ul>
      </div>
    </section>"""
    return shell("pianova", lg, paths, t["titre"], t["description"], ld, main)


def keyboard_files() -> None:
    """The PDF files, next to their page, and the pictures of the page."""
    for lg, t in KEYBOARD.items():
        tool, u = TOOLS["pianova"], TOOL_UI[lg]
        notes = tool[lg]["textes"]["notes"]
        names = SOLFEGE[lg].split() if notes == "solfege" else list("CDEFGAB")
        files = []
        for paper, name, *_ in t["fichiers"]:
            files.append(PUBLIC / keyboard_path(lg).strip("/") / name)
            imprimer.print_pdf(imprimer.sheets(
                UI[lg]["lang"], t, paper, names, APPS["pianova"]["accent"], [p for p in tool[lg]["pages"] if "id" in p],
                lambda song: written(tool["morceaux"][song]["notes"], notes, lg, tool["morceaux"][song].get("graves", ())),
                f"{u['help_hold']} {u['help_low']}",
                SITE + path("pianova", lg), SITE + tool_path("pianova", lg)), files[-1])
        for n, _ in t["vues"]:
            imprimer.picture(files[0], n, PUBLIC / TOOL.strip("/") / f"clavier/{lg}-{n}.webp")


# ---------- 31-day challenges: piano for beginners (Pianova), a lighter phone (Kleara) ----------

def challenge_picture(slug: str, lg: str, shape: str = "") -> str:
    """The calendar as a picture. shape: « -og » for the one that goes with the link."""
    return f"{TOOL}/defis/{slug}-{lg}{shape}.jpg"


def challenge_pdf(slug: str, lg: str, paper: str) -> str:
    return f"{challenge_path(slug, lg)}{CHALLENGES[slug][lg]['adresse']}-{paper}.pdf"


def challenge_page(slug: str, lg: str) -> str:
    app, t, c = APPS[slug], CHALLENGES[slug][lg], CHALLENGE_UI[lg]
    paths = {x: challenge_path(slug, x) for x in UI}
    url, first = SITE + paths[lg], TOOLS.get(slug, CHALLENGES[slug])[lg]  # An app without a tool says it in the challenge.
    place = f"{slug}-defi"

    def link(to: str) -> str:
        """What helps on that day: the online tool, one of its songs, the musical card or the app."""
        if to == "app":
            return f'<a href="{esc(play(app, place))}" rel="noopener">{esc(c["avec"].format(app=app["name"]))}</a>'
        if to == "carte":
            card = CARDS["anniversaire"][lg]
            return f'<a href="{path(slug, lg)}{card["adresse"]}/">{esc(card["nom"])}</a>'
        page = None if to in ("libre", "outil") else to
        name = next(p["nom"] for p in first["pages"] if p.get("id") == page) if page else first["nom"]
        return f'<a href="{tool_path(slug, lg, page)}">{esc(name)}</a>'

    def day(n: int, title: str, task: str, to: str = "") -> str:
        help_link = f'<p class="aide">{link(to)}</p>' if to else ""
        return (f'\n          <li id="jour-{n}"><label><input type="checkbox"><span><small>{esc(c["jour"].format(n=n))}</small>'
                f'<strong>{esc(title)}</strong></span></label><p>{esc(task)}</p>{help_link}</li>')

    weeks = "".join(f"""

    <section aria-labelledby="semaine-{i + 1}">
      <div class="wrap">
        <h2 id="semaine-{i + 1}">{esc(c["semaine"].format(n=i + 1, titre=t["semaines"][i]) if i < 4 else c["derniers"])}</h2>
        <ol class="jours" start="{7 * i + 1}" role="list">{"".join(day(n, *t["jours"][n - 1]) for n in range(7 * i + 1, min(7 * i + 8, 32)))}
        </ol>
      </div>
    </section>""" for i in range(5))
    faq = [c[x] if isinstance(x, str) else x for x in t["faq"]]
    ld = [
        {"@type": "LearningResource", "@id": url + "#defi", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + challenge_picture(slug, lg), "isAccessibleForFree": True, "timeRequired": "P31D",
         "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path(slug, lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, faq)]
    files = "".join(f'<a href="{challenge_pdf(slug, lg, paper)}">{esc(label)}</a>' for paper, label in c["fichiers"])
    reminder = (f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={quote(t['agenda'])}&details={quote(url)}"
                f"&recur={quote('RRULE:FREQ=DAILY;COUNT=31')}")
    data = {"app": slug, **{k: c[k] for k in ("avance", "avance_un", "debut", "suite", "fini", "effacer_question")}}
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path(slug, lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu defi">
          <p id="etat" role="status">{esc(c['debut'])}</p>
          <progress id="avance" max="31" value="0" aria-labelledby="etat"></progress>
          <div class="reglages">
            <a id="suite" href="#jour-1" hidden></a>
            <button type="button" data-partager="{esc(t['partage'])}" data-copie="{esc(c['copie'])}">{esc(c['inviter'])}</button>
            <a id="rappel" href="{esc(reminder)}" target="_blank" rel="noopener">{esc(c['rappel'])}</a>
            <button type="button" id="effacer" hidden>{esc(c['effacer'])}</button>
          </div>
          <p class="aide">{esc(c['rappel_aide'])}</p>
        </div>
        <p class="partage"><strong>{esc(c['imprimer'])}</strong> {files}</p>
        <div class="suite">
          <img src="{IMG}/{slug}-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(first['suite'])}</strong>{esc(first['suite_texte'])}</p>
          {button(slug, lg, place)}
        </div>
      </div>
    </section>{weeks}

    <section aria-labelledby="faq">
      <div class="wrap morceau">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(faq)}
          <p class="again">{button(slug, lg, place)}</p>
        </div>
        <figure>
          <img src="{challenge_picture(slug, lg)}" width="{w}" height="{h}" alt="{esc(c['imprimer'])} : {esc(t['h1'])}" loading="lazy" decoding="async">
          <figcaption><a href="{challenge_picture(slug, lg)}" download>{esc(c['image'])}</a>, {esc(c['image_aide'])}</figcaption>
        </figure>
      </div>
    </section>
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    if lg != "fr":  # French alone puts a space before the colon.
        main = main.replace(f'alt="{esc(c["imprimer"])} : ', f'alt="{esc(c["imprimer"])}: ')
    return shell(slug, lg, paths, t["titre"], t["description"], ld, main, "defi", share=challenge_picture(slug, lg, "-og"))


def challenge_files() -> None:
    """The calendar of each challenge: PDF files next to the page, and its two pictures."""
    jobs = []
    for slug in CHALLENGES:
        accent, icon = APPS[slug]["accent"], (PUBLIC / f"{IMG}/{slug}-icon.webp".strip("/")).as_uri()
        for lg in UI:
            t, c, lang = CHALLENGES[slug][lg], CHALLENGE_UI[lg], UI[lg]["lang"]
            url = SITE + challenge_path(slug, lg)
            site = url.split("//")[1].rstrip("/")
            for paper, _ in c["fichiers"]:
                jobs.append((imprimer.print_pdf, defis.calendar(lang, c, t, paper, accent, icon, url), challenge_pdf(slug, lg, paper)))
            jobs.append((feuilles.picture, defis.tall(lang, c, t, accent, icon, site), challenge_picture(slug, lg), defis.TALL))
            jobs.append((feuilles.picture, defis.wide(lang, c, t, accent, icon, site), challenge_picture(slug, lg, "-og"), defis.WIDE))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda job: job[0](job[1], PUBLIC / job[2].strip("/"), *job[3:]), jobs))


# ---------- 88 days, 88 keys: a piano that gains one key a day until Piano Day (Pianova) ----------

def days_picture(lg: str, shape: str = "") -> str:
    """The keyboard to colour in as a picture. shape: « -og » for the one that goes with the link."""
    return f"{TOOL}/jours/{lg}{shape}.jpg"


def days_pdf(lg: str, paper: str) -> str:
    return f"{days_path(lg)}{DAYS[lg]['adresse']}-{paper}.pdf"


def days_page(lg: str) -> str:
    app, t, u, tool = APPS["pianova"], DAYS[lg], TOOL_UI[lg], TOOLS["pianova"][lg]
    paths = {x: days_path(x) for x in UI}
    url = SITE + paths[lg]
    letters = tool["textes"]["notes"] == "letters"
    names = dict(zip("CDEFGAB", "CDEFGAB" if letters else SOLFEGE[lg].split()))

    def day(n: int) -> str:
        x = DAY_LIST[n - 1]
        iso, date = jours.when(n, t)
        key = names[x["touche"][0]] + ("♯" if "s" in x["touche"] else "")
        return (f'\n            <li><small><time datetime="{iso}">{esc(date)}</time><span> · <b>{key}</b></span></small>'
                f'<h3>{esc(x[lg][0])}</h3><p>{esc(x[lg][1])}</p></li>')

    start, months = 1, ""
    for label, size in zip(t["liste"], (31, 28, 29)):
        months += f"""
        <details>
          <summary>{esc(label)}</summary>
          <ol class="histoires" start="{start}" role="list">{"".join(day(n) for n in range(start, start + size))}
          </ol>
        </details>"""
        start += size
    title, story = DAY_LIST[0][lg]
    files = "".join(f'<a href="{days_pdf(lg, paper)}">{esc(label)}</a>' for paper, label in t["fichiers"])
    others = "".join(f'<li><a href="{to}">{esc(name)}</a></li>' for to, name in (
        (tool_path("pianova", lg), tool["nom"]), (challenge_path("pianova", lg), CHALLENGES["pianova"][lg]["nom"]),
        (keyboard_path(lg), KEYBOARD[lg]["nom"]),
        *((path("pianova", lg) + c[lg]["adresse"] + "/", c[lg]["nom"]) for c in CARDS.values())))
    reminder = f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={quote(t['agenda'])}&details={quote(url)}"
    ld = [
        {"@type": "LearningResource", "@id": url + "#jours", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + days_picture(lg), "isAccessibleForFree": True, "timeRequired": f"P{len(DAY_LIST)}D",
         "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("pianova", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    keys = [jours.midi(x["touche"]) for x in DAY_LIST]
    data = {
        **{k: tool["textes"][k] for k in ("notes", "ecouter", "arreter")}, "solfege": SOLFEGE[lg], "morceaux": {},
        **dict.fromkeys(("parfait", "erreur", "erreurs"), t["bravo"]),
        **{k: t[k] for k in ("fini", "jour", "plan", "demain", "attente", "jouer", "partage", "suite_apres")},
        "touches": keys, "jours": jours.tunes(DAY_LIST, TOOLS["pianova"]["morceaux"])}
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{path('pianova', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu pousse">
          <div class="reglages date">
            <button type="button" id="avant" aria-label="{esc(t['avant'])}" disabled>‹</button>
            <p><strong id="jour">{esc(t['jour'].format(n=1))}</strong> <span id="date">{esc(jours.when(1, t)[1])}</span></p>
            <button type="button" id="apres" aria-label="{esc(t['apres'])}" disabled>›</button>
          </div>
          <div aria-live="polite">
            <h2 id="titre-jour">{esc(title)}</h2>
            <p id="texte-jour">{esc(story)}</p>
          </div>
          <div class="reglages" id="lecon">
            <button type="button" id="ecouter">{esc(tool['textes']['ecouter'])}</button>
            <button type="button" id="recommencer">{u['restart']}</button>
            <progress id="avance" max="1" value="0" aria-label="{esc(t['avance'])}"></progress>
          </div>
          <div id="clavier" role="group" aria-label="{u['keyboard']}"></div>
          <p class="bravo" id="bravo" role="status" hidden><strong id="resultat"></strong> <button type="button" id="suivant" hidden>{esc(t['apres'])}</button> <button type="button" id="rejouer">{u['again']}</button> <a id="envoyer" href="{tune_path(lg)}">{esc(TUNE[lg]['envoyer'])}</a></p>
          <p class="aide" id="demain"></p>
          <div class="plan">
            <button type="button" id="grave" aria-label="{u['lower']}">←</button>
            {jours.plan(DAY_LIST)}
            <button type="button" id="aigu" aria-label="{u['higher']}">→</button>
          </div>
          <div class="reglages">
            <p>{esc(t['touche'])} <b id="nouvelle">{names['C']}</b><br><span id="compte">{esc(t['plan'].format(n=1))}</span></p>
            <label>{u['names']} <select id="noms"><option value="{tool['textes']['notes']}">{u['names_first']}</option><option value="{u['names_other_id']}">{u['names_other']}</option><option value="none">{u['names_none']}</option></select></label>
          </div>
        </div>
        <p class="partage"><button type="button" data-partager="{esc(t['partage'].format(n=1))}" data-copie="{u['copied']}">{esc(t['inviter'])}</button> <a id="rappel" href="{esc(reminder)}" target="_blank" rel="noopener">{esc(t['rappel'])}</a></p>
        <p class="note" id="rappel-aide">{esc(t['rappel_aide'])}</p>
        <div class="suite">
          <img src="{IMG}/pianova-icon.webp" width="64" height="64" alt="">
          <p><strong id="suite">{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('pianova', lg, 'pianova-88')}
        </div>
      </div>
    </section>

    <section aria-labelledby="calendrier">
      <div class="wrap">
        <h2 id="calendrier">{esc(t['calendrier'])}</h2>
        <p class="lead">{esc(t['principe'])}</p>{months}
      </div>
    </section>

    <section aria-labelledby="colorier">
      <div class="wrap morceau">
        <div>
          <h2 id="colorier">{esc(t['colorier'])}</h2>
          <p>{esc(t['colorier_texte'])}</p>
          <p class="partage">{files}</p>
          <div class="faq">
            <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
          </div>
        </div>
        <figure>
          <img src="{days_picture(lg)}" width="{w}" height="{h}" alt="{esc(t['colorier'])}" loading="lazy" decoding="async">
        </figure>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list">{others}</ul>
      </div>
    </section>
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    return shell("pianova", lg, paths, t["titre"], t["description"], ld, main, "airs piano jours", CREDIT[lg], days_picture(lg, "-og"))


def days_files() -> None:
    """The keyboard to colour in: PDF files next to the page, and its two pictures."""
    icon, tasks = (PUBLIC / f"{IMG}/pianova-icon.webp".strip("/")).as_uri(), []
    for lg, t in DAYS.items():
        lang, url = UI[lg]["lang"], SITE + days_path(lg)
        site = url.split("//")[1].rstrip("/")
        for paper, _ in t["fichiers"]:
            tasks.append((imprimer.print_pdf, jours.colouring(lang, t, DAY_LIST, paper, icon, url), days_pdf(lg, paper)))
        tasks.append((feuilles.picture, jours.tall(lang, t, DAY_LIST, icon, site), days_picture(lg), defis.TALL))
        tasks.append((feuilles.picture, jours.wide(lang, t, DAY_LIST, icon, site), days_picture(lg, "-og"), defis.WIDE))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: task[0](task[1], PUBLIC / task[2].strip("/"), *task[3:]), tasks))


# ---------- A tune played on the online piano, sent by a link (Pianova) ----------

def tune_picture(lg: str, shape: str = "") -> str:
    """The poster of the page. shape: « -og » for the picture that goes with the link."""
    return f"{TOOL}/airs/{lg}{shape}.jpg"


def tune_page(lg: str) -> str:
    """The page records a tune, then puts it in a link. The person who opens that link sees « vue »."""
    app, t, u, c, tool = APPS["pianova"], TUNE[lg], TOOL_UI[lg], CARD_UI[lg], TOOLS["pianova"][lg]
    paths = {x: tune_path(x) for x in UI}
    url = SITE + paths[lg]
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": t["h1"], "url": url, "description": t["description"],
         "applicationCategory": app["category"], "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
         "isAccessibleForFree": True, "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("pianova", lg)), (tool["nom"], tool_path("pianova", lg)), (t["h1"], paths[lg])]),
        faq_ld(url, lg, t["faq"])]
    player, _, data = piano("pianova", lg, {})
    data |= {k: t[k] for k in ("enregistrer", "terminer", "recommencer", "jouez", "rien", "bilan", "partage", "pour", "pour_nom", "duree", "ecouter_air", "abime", "jouer")}
    data["touches"] = SOLFEGE[lg].split() if tool["textes"]["notes"] == "solfege" else list("CDEFGAB")
    send = f"""<a class="btn whatsapp" href="https://wa.me/" target="_blank" rel="noopener">{esc(c['whatsapp'])}</a>
            <button type="button" class="autre" data-partager="" data-copie="{u['copied']}">{esc(c['autrement'])}</button>"""
    strip = f"""<div class="suite">
          <img src="{IMG}/pianova-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(tool['suite'])}</strong>{esc(tool['suite_texte'])}</p>
          {button('pianova', lg, 'pianova-air')}
        </div>"""
    songs = "".join(f'<li><a href="{tool_path("pianova", lg, x["id"])}">{esc(x["nom"])}</a></li>' for x in tool["pages"] if "id" in x)
    others = "".join(f'<li><a href="{to}">{esc(name)}</a></li>' for to, name in (
        (tool_path("pianova", lg), tool["nom"]),
        *((path("pianova", lg) + x[lg]["adresse"] + "/", x[lg]["nom"]) for x in CARDS.values()),
        (days_path(lg), DAYS[lg]["nom"]), (challenge_path("pianova", lg), CHALLENGES["pianova"][lg]["nom"]), (keyboard_path(lg), KEYBOARD[lg]["nom"])))
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{path('pianova', lg)}">{esc(app['name'])}</a> › <a href="{tool_path('pianova', lg)}">{esc(tool['nom'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu piano">
          <div class="reglages prise" id="prise">
            <button type="button" id="enregistrer">{esc(t['enregistrer'])}</button>
            <b id="temps" role="timer"></b>
            <span id="etat" role="status"></span>
          </div>
          {player}
          <form class="creer" id="envoi" autocomplete="off" hidden>
            <p class="large" id="bilan" role="status"></p>
            <label class="large">{esc(c['de'])} <input id="de" maxlength="30" placeholder="{esc(c['votre_prenom'])}"></label>
            <div class="envoi large">
            <button class="btn">{esc(t['voir'])}</button>
            {send}
            </div>
            <p class="prive large">{esc(t['prive'])}</p>
          </form>
        </div>
        {strip}
      </div>
    </section>

    <section aria-labelledby="morceaux">
      <div class="wrap">
        <h2 id="morceaux">{esc(t['morceaux'])}</h2>
        <p class="lead">{esc(t['morceaux_texte'])}</p>
        <ul class="liens" role="list">{songs}</ul>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(DAYS[lg]['autres'])}</h2>
        <ul class="liens" role="list">{others}</ul>
      </div>
    </section>
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    view = f"""  <section class="carte air" id="air" role="dialog" aria-modal="true" aria-label="{esc(t['air'])}" tabindex="-1">
    <div class="scene">
      <canvas id="toile" aria-hidden="true"></canvas>
      <div class="couverture">
        <p class="pour"><bdi class="grand" id="pour_nom"></bdi> <span id="pour"></span></p>
        <button type="button" class="btn" id="ouvrir">{esc(t['ecouter_air'])}</button>
        <small id="duree"></small>
      </div>
      <p id="attente" role="status" hidden>{esc(c['attente'])}</p>
      <p class="fin">{esc(t['fin'])}</p>
    </div>
    <div class="bas">
      <div class="envoi">
            {send}
      </div>
      <div class="apres">
        <div class="envoi">
          <button type="button" class="btn" id="mon_tour">{esc(t['mon_tour'])}</button>
          <button type="button" class="autre" id="revoir">{esc(t['revoir'])}</button>
        </div>
        {strip}
      </div>
    </div>
    <button type="button" class="fermer" id="fermer" aria-label="{esc(t['fermer'])}">×</button>
  </section>"""
    return shell("pianova", lg, paths, t["titre"], t["description"], ld, main, "piano", CREDIT[lg], tune_picture(lg, "-og"),
                 dict(titre=t["apercu"], texte=t["apercu_texte"], vue=view, scripts="airs air"))


def tune_files() -> None:
    """The picture that goes with the link, and the poster of the page."""
    font, icon = ((PUBLIC / x.strip("/")).as_uri() for x in ("/assets/cartes/playfair-latin.woff2", f"{IMG}/pianova-icon.webp"))
    for lg, t in TUNE.items():
        site = (SITE + path("pianova", lg)).split("//")[1].rstrip("/")
        feuilles.picture(air.wide(UI[lg]["lang"], t, font), PUBLIC / tune_picture(lg, "-og").strip("/"), air.WIDE)
        feuilles.picture(air.tall(UI[lg]["lang"], t, font, icon, site), PUBLIC / tune_picture(lg).strip("/"), air.TALL)


# ---------- A 30-minute workshop to run with a group (Kleara) ----------

def workshop_picture(lg: str, shape: str = "") -> str:
    """The eight steps as a picture. shape: « -og » for the one that goes with the link."""
    return f"{TOOL}/atelier/{lg}{shape}.jpg"


def workshop_pdf(lg: str, paper: str) -> str:
    return f"{workshop_path(lg)}{WORKSHOP[lg]['adresse']}-{paper}.pdf"


def workshop_page(lg: str) -> str:
    app, t, tool = APPS["kleara"], WORKSHOP[lg], TOOLS["kleara"][lg]
    paths = {x: workshop_path(x) for x in UI}
    url, place = SITE + paths[lg], "kleara-atelier"
    site = url.split("//")[1].rstrip("/")
    duplicates = f'\n            <p class="vers"><a href="{tool_path("kleara", lg)}">{esc(t["outil"])}</a></p>'
    steps = "".join(
        f"""
          <li>
            <h3>{esc(x['titre'])}</h3>
            <p>{esc(x['texte'])}</p>
            <p class="ou"><b>Android</b> {esc(x['android'])}</p>
            <p class="ou"><b>iPhone</b> {esc(x['iphone'])}</p>{duplicates if n == 5 else ''}
          </li>""" for n, x in enumerate(t["etapes"], 1))
    files = "".join(f'<a href="{workshop_pdf(lg, paper)}">{esc(label)}</a>' for paper, label in t["fichiers"])
    advice = "".join(f'\n          <article class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></article>' for a, b in t["conseils"])
    day = "".join("\n        <p>" + re.sub(r"digital-cleanup-day\.fr|digitalcleanupday\.org", r'<a href="https://\g<0>/" rel="noopener">\g<0></a>', esc(x)) + "</p>"
                  for x in t["journee_texte"])
    label, *sources = t["sources"]
    sources = ", ".join(f'<a href="{to}" rel="noopener">{esc(name)}</a>' for name, to in sources)
    links = (f'<li><a href="{tool_path("kleara", lg)}">{esc(tool["lien"])}</a></li>'
             f'<li><a href="{challenge_path("kleara", lg)}">{esc(CHALLENGES["kleara"][lg]["nom"])}</a></li>{guide_links("kleara", lg)}')
    ld = [
        {"@type": "LearningResource", "@id": url + "#atelier", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + workshop_picture(lg), "isAccessibleForFree": True, "timeRequired": f"PT{sum(STEP_MINUTES)}M",
         "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("kleara", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    data = {"minutes": STEP_MINUTES, "icone": f"{IMG}/kleara-icon.webp", "site": site, **{k: t[k] for k in (
        "rang", "ensuite", "derniere", "pause", "reprendre", "bilan", "fini", "unites", "enlever", "total", "telephones", "photos",
        "effacer_question", "invalide", "enorme", "votre_total", "pas_baisse")}}
    units = "".join(f"<option>{x}</option>" for x in t["unites"])
    before, after = t["mesure"]
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path('kleara', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu atelier" id="scene">
          <div id="accueil">
            <h2>{esc(t['animer'][0])}</h2>
            <p class="aide">{esc(t['animer'][1])}</p>
            <div class="reglages">
              <label>{esc(t['duree'])} <select id="duree">{"".join(f'<option value="{n}"{" selected" if n == sum(STEP_MINUTES) else ""}>{esc(t["minutes"].format(n=n))}</option>' for n in LENGTHS)}</select></label>
              <button type="button" id="commencer">{esc(t['commencer'])}</button>
            </div>
          </div>
          <div id="seance" hidden>
            <p class="rang"><span id="rang"></span> <progress id="avance" max="{len(STEP_MINUTES)}" value="0" aria-labelledby="rang"></progress></p>
            <div class="corps">
              <div id="consigne" aria-live="polite"></div>
              <div class="minuteur">
                <b id="reste" role="timer"></b>
                <figure><img src="{TOOL}/atelier/{lg}-code.svg" width="160" height="160" alt=""><figcaption>{esc(t['code'])} <b>{esc(site).replace("/", "/<wbr>")}</b></figcaption></figure>
              </div>
            </div>
            <p class="aide" id="ensuite"></p>
            <div class="reglages">
              <button type="button" id="avant">{esc(t['avant'])}</button>
              <button type="button" id="pause">{esc(t['pause'])}</button>
              <button type="button" id="plus">{esc(t['plus'])}</button>
              <button type="button" id="apres">{esc(t['apres'])}</button>
              <button type="button" id="plein" hidden>{esc(t['plein'])}</button>
              <button type="button" id="arreter">{esc(t['arreter'])}</button>
              <label><input type="checkbox" id="son" checked> {esc(t['son'])}</label>
            </div>
          </div>
          <div id="compteur">
            <h2 id="titre-compteur">{esc(t['bilan'])}</h2>
            <p class="aide">{esc(t['bilan_aide'])}</p>
            <form class="reglages" id="ajout">
              <label>{esc(t['libere'])} <input type="text" id="chiffre" inputmode="decimal" autocomplete="off" size="6" required></label>
              <select id="unite" aria-label="{esc(t['unite'])}">{units}</select>
              <button>{esc(t['ajouter'])}</button>
            </form>
            <p class="aide" id="alerte" role="alert"></p>
            <div id="somme" hidden>
              <p>{esc(t['total'])}<strong id="total" role="status"></strong><span id="telephones"></span><br><span id="photos"></span></p>
              <ul id="chiffres" role="list"></ul>
              <div class="reglages">
                <label>{esc(t['groupe'])} <input type="text" id="groupe" maxlength="40" autocomplete="off"></label>
                <button type="button" id="image">{esc(t['image'])}</button>
                <button type="button" id="effacer">{esc(t['effacer'])}</button>
              </div>
            </div>
          </div>
        </div>
        <p class="partage"><button type="button" data-partager="{esc(t['partage'])}" data-copie="{TOOL_UI[lg]['copied']}">{esc(t['inviter'])}</button> <strong>{esc(t['imprimer'])}</strong> {files}</p>
      </div>
    </section>

    <section id="fiche" aria-labelledby="titre-fiche">
      <div class="wrap">
        <h2 id="titre-fiche">{esc(t['fiche'])}</h2>
        <p class="lead">{esc(t['fiche_aide'])}</p>
        <div class="jeu mesure">
          <div class="reglages">
            <label>{esc(before)} <span><input type="text" id="mesure-avant" inputmode="decimal" autocomplete="off" size="6"> {t['unites'][0]}</span></label>
            <label>{esc(after)} <span><input type="text" id="mesure-apres" inputmode="decimal" autocomplete="off" size="6"> {t['unites'][0]}</span></label>
          </div>
          <p id="resultat" role="status"></p>
          <p class="aide">{esc(t['garde'])}</p>
        </div>
        <ol class="etapes" role="list">{steps}
        </ol>
        <div class="suite">
          <img src="{IMG}/kleara-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('kleara', lg, place)}
        </div>
      </div>
    </section>

    <section aria-labelledby="preparer">
      <div class="wrap">
        <h2 id="preparer">{esc(t['preparer'])}</h2>
        <div class="grid">{advice}
        </div>
      </div>
    </section>

    <section aria-labelledby="imprimer">
      <div class="wrap morceau">
        <div>
          <h2 id="imprimer">{esc(t['imprimer'])}</h2>
          <p>{esc(t['imprimer_texte'])}</p>
          <p class="partage">{files}</p>
          <div class="texte guide">
        <h2>{esc(t['journee'])}</h2>{day}
        <p class="note">{esc(label)} {sources}.</p>
          </div>
        </div>
        <figure>
          <img src="{workshop_picture(lg)}" width="{w}" height="{h}" alt="{esc(t['image_page'])}" loading="lazy" decoding="async">
        </figure>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list">{links}</ul>
      </div>
    </section>
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    return shell("kleara", lg, paths, t["titre"], t["description"], ld, main, "atelier", share=workshop_picture(lg, "-og"))


def workshop_files() -> None:
    """The sheets to print, next to the page; the code shown on the big screen; the two pictures."""
    accent, icon = APPS["kleara"]["accent"], (PUBLIC / f"{IMG}/kleara-icon.webp".strip("/")).as_uri()
    # A short link: this one is only ever read from paper, and Play Console needs no more than its source.
    store = f"https://play.google.com/store/apps/details?id={APPS['kleara']['package']}&utm_source=kleara-fiche"
    tasks = []
    for lg, t in WORKSHOP.items():
        lang, url = UI[lg]["lang"], SITE + workshop_path(lg)
        site = url.split("//")[1].rstrip("/")
        atelier.code_file(url + "#fiche", PUBLIC / f"{TOOL}/atelier/{lg}-code.svg".strip("/"))
        for paper, _ in t["fichiers"]:
            size = "a4" if paper == "a4" else "lettre"
            tasks.append((imprimer.print_pdf, atelier.kit(lang, t, STEP_MINUTES, size, accent, icon, url, store),
                          workshop_pdf(lg, paper)))
        tasks.append((feuilles.picture, atelier.tall(lang, t, STEP_MINUTES, accent, icon, site), workshop_picture(lg), defis.TALL))
        tasks.append((feuilles.picture, atelier.wide(lang, t, accent, icon, site), workshop_picture(lg, "-og"), defis.WIDE))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: task[0](task[1], PUBLIC / task[2].strip("/"), *task[3:]), tasks))


# ---------- Bedtimes by age, and seven evenings to sleep better (Lunavo) ----------

def sleep_path(kind: str, lg: str) -> str:
    return bedtime_path(lg) if kind == "coucher" else evenings_path(lg)


def sleep_picture(kind: str, lg: str, shape: str = "") -> str:
    """kind: « coucher » or « soirs ». shape: « -og » for the picture that goes with the link."""
    return f"{TOOL}/sommeil/{kind}-{lg}{shape}.jpg"


def sleep_pdf(kind: str, lg: str, paper: str) -> str:
    return f"{sleep_path(kind, lg)}{SLEEP[lg][kind]['adresse']}-{paper}.pdf"


def sleep_sources(t: dict) -> str:
    label, *sources = t["sources"]
    return f"{esc(label)} " + ", ".join(f'<a href="{to}" rel="noopener">{esc(name)}</a>' for name, to in sources) + "."


def sleep_parts(kind: str, lg: str, place: str) -> dict:
    """What the two pages share: the line about the app, the questions, the links to the other pages."""
    t, other = SLEEP[lg][kind], "soirs" if kind == "coucher" else "coucher"
    sounds = "".join(f'<li><a href="{tool_path("lunavo", lg, p.get("id"))}">{esc(p.get("nom") or p["h1"])}</a></li>'
                     for p in TOOLS["lunavo"][lg]["pages"])
    return {
        "files": "".join(f'<a href="{sleep_pdf(kind, lg, paper)}">{esc(label)}</a>' for paper, label in t["fichiers"]),
        "next": f"""<div class="suite">
          <img src="{IMG}/lunavo-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('lunavo', lg, place)}
        </div>""",
        "end": f"""
    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{UI[lg]['faq']}</h2>{questions(t['faq'])}
        </div>
        <p class="note">{sleep_sources(t)}</p>
      </div>
    </section>

    <section aria-labelledby="autres">
      <div class="wrap">
        <h2 id="autres">{esc(t['autres'])}</h2>
        <ul class="liens" role="list"><li><a href="{sleep_path(other, lg)}">{esc(SLEEP[lg][other]["nom"])}</a></li><li><a href="{fire_path(lg)}">{esc(FIRE[lg]["nom"])}</a></li>{sounds}</ul>
      </div>
    </section>"""}


def minutes_list(name: str, values: tuple, chosen: int, patterns: list[str], none: str = "") -> str:
    """A menu of durations: « 15 min », « 1 h 30 »."""
    def label(n: int) -> str:
        if not n and none:
            return none
        h, m = divmod(n, 60)
        return patterns[3 if not h else 0 if m else 1 if h > 1 else 2].format(h=h, m=f"{m:02d}" if h else m)
    return f'<select id="{name}">' + "".join(
        f'<option value="{n}"{" selected" if n == chosen else ""}>{esc(label(n))}</option>' for n in values) + "</select>"


def bedtime_page(lg: str) -> str:
    app, t = APPS["lunavo"], SLEEP[lg]["coucher"]
    clock, length = SLEEP[lg]["heure"], SLEEP[lg]["duree"]
    paths = {x: bedtime_path(x) for x in UI}
    url, place, adult, wake = SITE + paths[lg], "lunavo-coucher", len(AGES) - 2, 420
    part = sleep_parts("coucher", lg, place)
    ages = "".join(f'<label><input type="radio" name="age" value="{n}"{" checked" if n == adult else ""}><span>{esc(x)}</span></label>'
                   for n, x in enumerate(t["ages"]))
    latest = sommeil.bedtimes(wake, AGES[adult])[1]
    head = "".join(f'<th scope="col">{esc(x)}</th>' for x in [t["colonne"], *t["ages"][1:]])
    body = "".join(
        f'\n              <tr><th scope="row">{esc(at)}</th>' + "".join(f"<td>{sommeil.cell(SLEEP[lg], *x)}</td>" for x in times) + "</tr>"
        for at, times in sommeil.rows(SLEEP[lg], AGES, WAKES))
    reading = "".join(f"\n        <h2>{esc(title)}</h2>\n        <p>{esc(x)}</p>" for title, x in t["lire"])
    data = {"heure": clock, "duree": length, "ages": AGES, "siestes": NAPS, "adresse": paths[lg], **{k: t[k] for k in (
        "conseil", "conseil_sieste", "conseil_adulte", "sommeil", "minimum", "maintenant", "assez", "manque", "trop_tot",
        "deja", "plan", "plan_un")}}
    reminder = (f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={quote(t['agenda'])}&details={quote(url)}"
                f"&recur={quote('RRULE:FREQ=DAILY')}")
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + sleep_picture("coucher", lg), "applicationCategory": app["category"], "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("lunavo", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{TOOL_UI[lg]['trail']}"><a href="{path('lunavo', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu coucher">
          <fieldset class="ages"><legend>{esc(t['pour'])}</legend>{ages}</fieldset>
          <div class="reglages">
            <label>{esc(t['lever'])} <input type="time" id="lever" value="{wake // 60:02d}:{wake % 60:02d}" required></label>
            <label>{esc(t['endormir'])} {minutes_list('endormir', (5, 10, 15, 20, 30, 45, 60), sommeil.ASLEEP, length)}</label>
            <label id="choix-sieste" hidden>{esc(t['sieste'])} {minutes_list('sieste', (0, 30, 60, 90, 120, 150, 180), 0, length, t['aucune'])}</label>
          </div>
          <div role="status">
            <p class="reponse">{esc(t['resultat'])} <strong id="heure">{esc(sommeil.hour(latest, clock))}</strong></p>
            <p class="aide" id="conseil">{esc(t['conseil_adulte'].format(d=length[1].format(h=AGES[adult][0])))}</p>
          </div>
          <ul id="nuits" class="nuits" role="list"></ul>
          <div class="reglages">
            <button type="button" id="eteindre">{esc(t['eteindre'])}</button>
            <a id="rappel" href="{esc(reminder)}" target="_blank" rel="noopener">{esc(t['rappel'])}</a>
            <button type="button" id="envoyer" data-partager="{esc(t['partage'])}" data-copie="{TOOL_UI[lg]['copied']}">{esc(t['partager'])}</button>
          </div>
          <p class="aide" id="maintenant" role="status"></p>
          <p class="aide">{esc(t['rappel_aide'])}</p>
        </div>
        {part['next']}
      </div>
    </section>

    <section aria-labelledby="tableau">
      <div class="wrap morceau">
        <div>
          <h2 id="tableau">{esc(t['tableau'])}</h2>
          <p>{esc(t['tableau_texte'])}</p>
          <div class="defile" tabindex="0" role="region" aria-labelledby="tableau">
            <table class="heures">
              <thead><tr>{head}</tr></thead>
              <tbody>{body}
              </tbody>
            </table>
          </div>
          <p class="note">{esc(t['tableau_note'])}</p>
          <p class="partage"><strong>{esc(t['imprimer'])}</strong> {part['files']}</p>
        </div>
        <figure>
          <img src="{sleep_picture('coucher', lg)}" width="{w}" height="{h}" alt="{esc(t['tableau'])}" loading="lazy" decoding="async">
          <figcaption><a href="{sleep_picture('coucher', lg)}" download>{esc(t['image'])}</a></figcaption>
        </figure>
      </div>
    </section>

    <section aria-labelledby="retard">
      <div class="wrap">
        <h2 id="retard">{esc(t['retard'])}</h2>
        <p class="intro">{esc(t['retard_texte'])}</p>
        <div class="jeu coucher">
          <div class="reglages">
            <label>{esc(t['actuel'])} <input type="time" id="actuel" value="23:30" required></label>
            <label>{esc(t['but'])} <input type="time" id="but" value="{latest % 1440 // 60:02d}:{latest % 60:02d}" required></label>
          </div>
          <p class="reponse" id="plan" role="status"></p>
          <ol id="etapes" role="list"></ol>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{reading}
        <p><a href="{evenings_path(lg)}">{esc(SLEEP[lg]['soirs']['nom'])}</a></p>
      </div>
    </section>
{part['end']}
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    return shell("lunavo", lg, paths, t["titre"], t["description"], ld, main, "heures coucher", share=sleep_picture("coucher", lg, "-og"))


def evening_sounds(lg: str) -> list[str]:
    """The name of the sound of each evening; the last one is a mix of your own."""
    names = {**TOOLS["lunavo"][lg]["sons"], "mix": SLEEP[lg]["soirs"]["melange"]}
    return [names[x] for x in EVENING_SOUNDS]


def evenings_page(lg: str) -> str:
    app, t, u, tool = APPS["lunavo"], SLEEP[lg]["soirs"], TOOL_UI[lg], TOOLS["lunavo"][lg]
    length = SLEEP[lg]["duree"]
    paths = {x: evenings_path(x) for x in UI}
    url, place, first = SITE + paths[lg], "lunavo-soirs", t["etapes"][0]
    part = sleep_parts("soirs", lg, place)
    icons = {s: f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{d}"/></svg>'
             for s, d in {**TOOLS["lunavo"]["icones"], "mix": "M6 3v7.3a3 3 0 0 0 0 5.4V21h2v-5.3a3 3 0 0 0 0-5.4V3H6zm5 0v1.3a3 3 0 0 0 0 5.4V21h2V9.7a3 3 0 0 0 0-5.4V3h-2zm5 0v10.3a3 3 0 0 0 0 5.4V21h2v-2.3a3 3 0 0 0 0-5.4V3h-2z"}.items()}
    tiles = ""
    for n, (sound, name) in enumerate(zip(EVENING_SOUNDS, evening_sounds(lg)), 1):
        tiles += f'\n            <li data-soir="{n}"{"" if sound in tool["sons"] else " hidden"}>' + (
            f'<button type="button" class="son" data-son="{sound}" aria-pressed="false">{icons[sound]}{esc(name)}</button>'
            f'<input type="range" min="0" max="1" step="0.01" value="0.7" aria-label="{u["volume"]} {esc(name)}" hidden>' if sound in tool["sons"] else
            f'<a class="son" href="{esc(play(app, place))}" rel="noopener">{icons[sound]}{esc(name)}<small>{esc(t["gratuit"])}</small></a>') + "</li>"
    evenings = "".join(f"""
          <li>
            <h3>{esc(x['titre'])}</h3>
            <p>{esc(x['texte'])}</p>
            <p class="ou"><b>{esc(t['ce_soir'])}</b> {esc(x['action'])}</p>
          </li>""" for x in t["etapes"])
    tabs = "".join(f'<li><button type="button" aria-label="{esc(t["soir"].format(n=n))}"{" aria-current=" + chr(34) + "step" + chr(34) if n == 1 else ""}>{n}</button></li>'
                   for n in range(1, 8))
    marks = "".join(f'<label><input type="radio" name="note" value="{n}"><span>{esc(x)}</span></label>' for n, x in enumerate(t["notes"], 1))
    day = re.sub(r"worldsleepday\.org", r'<a href="https://\g<0>/" rel="noopener">\g<0></a>', esc(t["journee_texte"]))
    data = {**tool["textes"], "heure": SLEEP[lg]["heure"], "duree": length, "icone": f"{IMG}/lunavo-icon.webp",
            "site": url.split("//")[1].rstrip("/"), **{k: t[k] for k in (
                "soir", "bonne_nuit", "matin", "notee", "impossible", "nuit", "moyenne", "regularite", "image_titre", "effacer_question")}}
    reminder = (f"https://calendar.google.com/calendar/render?action=TEMPLATE&text={quote(t['agenda_titre'])}&details={quote(url)}"
                f"&recur={quote('RRULE:FREQ=DAILY;COUNT=7')}")
    ld = [
        {"@type": "LearningResource", "@id": url + "#soirs", "name": t["h1"], "url": url, "description": t["description"],
         "image": SITE + sleep_picture("soirs", lg), "isAccessibleForFree": True, "timeRequired": "P7D",
         "inLanguage": UI[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], path("lunavo", lg)), (t["h1"], paths[lg])]), faq_ld(url, lg, t["faq"])]
    w, h = defis.TALL
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{u['trail']}"><a href="{path('lunavo', lg)}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu sons soirs">
          <ol id="semaine" role="list">{tabs}</ol>
          <div aria-live="polite">
            <h2 id="titre-soir"><small>{esc(t['soir'].format(n=1))}</small> <span>{esc(first['titre'])}</span></h2>
            <p id="texte-soir">{esc(first['texte'])}</p>
            <p id="action-soir">{esc(t['ce_soir'])} {esc(first['action'])}</p>
          </div>
          <p id="compter"><a href="{bedtime_path(lg)}">{esc(t['compter'])}</a></p>
          <div class="reglages">
            <label class="fait"><input type="checkbox" id="fait"> {esc(t['fait'])}</label>
            <span class="aide" id="bonne-nuit" role="status"></span>
          </div>
          <h3>{esc(t['son'])}</h3>
          <ul role="list">{tiles}
          </ul>
          <div class="reglages">
            <label>{u['timer']} <select id="minuterie"><option value="0">{u['timer_off']}</option><option value="15">15 min</option><option value="30" selected>30 min</option><option value="60">60 min</option></select></label>
            <button type="button" id="arreter" disabled>{u['stop_all']}</button>
            <span id="etat" role="status"></span>
          </div>
          <p class="aide">{esc(t['ecran'])}</p>
          <form id="matin">
            <h3 id="titre-matin">{esc(t['matin'].format(n=1))}</h3>
            <div class="reglages">
              <label>{esc(t['coucher'])} <input type="time" id="coucher" value="23:00" required></label>
              <label>{esc(t['endormir'])} {minutes_list('endormir', (5, 10, 15, 20, 30, 45, 60, 90, 120), 15, length)}</label>
              <label>{esc(t['eveil'])} {minutes_list('eveil', (0, 5, 10, 20, 30, 45, 60, 90, 120, 180), 0, length)}</label>
              <label>{esc(t['lever'])} <input type="time" id="lever" value="07:00" required></label>
            </div>
            <fieldset class="ages"><legend>{esc(t['note'])}</legend>{marks}</fieldset>
            <div class="reglages">
              <button>{esc(t['noter'])}</button>
              <span class="aide" id="notee" role="status"></span>
            </div>
          </form>
        </div>
        <p class="partage"><button type="button" data-partager="{esc(t['partage'])}" data-copie="{u['copied']}">{esc(t['inviter'])}</button> <a id="rappel" href="{esc(reminder)}" target="_blank" rel="noopener">{esc(t['rappel'])}</a></p>
      </div>
    </section>

    <section id="agenda" aria-labelledby="titre-agenda">
      <div class="wrap">
        <h2 id="titre-agenda">{esc(t['agenda'])}</h2>
        <p id="agenda-vide">{esc(t['agenda_vide'])}</p>
        <div class="jeu" id="bilan-nuits" hidden>
          <p class="reponse" id="moyenne"></p>
          <p class="aide" id="regularite"></p>
          <ul id="nuits" class="nuits" role="list"></ul>
          <div class="reglages">
            <button type="button" id="image">{esc(t['image'])}</button>
            <button type="button" id="effacer">{esc(t['effacer'])}</button>
          </div>
        </div>
        {part['next']}
      </div>
    </section>

    <section aria-labelledby="sept">
      <div class="wrap">
        <h2 id="sept">{esc(t['semaine'])}</h2>
        <ol class="etapes" role="list">{evenings}
        </ol>
      </div>
    </section>

    <section aria-labelledby="imprimer">
      <div class="wrap morceau">
        <div>
          <h2 id="imprimer">{esc(t['imprimer'])}</h2>
          <p>{esc(t['imprimer_texte'])}</p>
          <p class="partage">{part['files']}</p>
          <div class="texte guide">
        <h2>{esc(t['medecin'])}</h2>
        <p>{esc(t['medecin_texte'])}</p>
        <h2>{esc(t['journee'])}</h2>
        <p>{day}</p>
          </div>
        </div>
        <figure>
          <img src="{sleep_picture('soirs', lg)}" width="{w}" height="{h}" alt="{esc(t['h1'])}" loading="lazy" decoding="async">
          <figcaption><a href="{sleep_picture('soirs', lg)}" download>{esc(t['affiche_image'])}</a></figcaption>
        </figure>
      </div>
    </section>
{part['end']}
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    return shell("lunavo", lg, paths, t["titre"], t["description"], ld, main, "heures sons soirs", share=sleep_picture("soirs", lg, "-og"))


def sleep_files() -> None:
    """The chart and the diary to print, next to their pages, and the pictures of both pages."""
    accent, icon = APPS["lunavo"]["accent"], (PUBLIC / f"{IMG}/lunavo-icon.webp".strip("/")).as_uri()
    tasks = []
    for lg, t in SLEEP.items():
        lang, clock = UI[lg]["lang"], t["heure"]
        bed, evenings = (SITE + sleep_path(kind, lg) for kind in ("coucher", "soirs"))
        for kind, url in (("coucher", bed), ("soirs", evenings)):
            for paper, _ in t[kind]["fichiers"]:
                size = "a4" if paper == "a4" else "lettre"
                sheet = (sommeil.chart(lang, t, AGES, WAKES, size, accent, icon, url) if kind == "coucher"
                         else sommeil.diary(lang, t, evening_sounds(lg), size, accent, icon, url))
                tasks.append((imprimer.print_pdf, sheet, sleep_pdf(kind, lg, paper)))
        sites = [url.split("//")[1].rstrip("/") for url in (bed, evenings)]
        times = [f"{sommeil.hour(x, clock)}" for x in (1185, 1245, 1305, 1365)]
        tasks += [
            (feuilles.picture, sommeil.chart_tall(lang, t, AGES, WAKES, icon, sites[0]), sleep_picture("coucher", lg), defis.TALL),
            (feuilles.picture, sommeil.wide(lang, t["coucher"]["h1"], times, icon, sites[0]), sleep_picture("coucher", lg, "-og"), defis.WIDE),
            (feuilles.picture, sommeil.evenings_tall(lang, t, icon, sites[1]), sleep_picture("soirs", lg), defis.TALL),
            (feuilles.picture, sommeil.wide(lang, t["soirs"]["h1"], [str(n) for n in range(1, 8)], icon, sites[1]),
             sleep_picture("soirs", lg, "-og"), defis.WIDE)]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda task: task[0](task[1], PUBLIC / task[2].strip("/"), *task[3:]), tasks))
    for lg, t in SLEEP.items():
        for kind, pages in (("coucher", 1), ("soirs", 2)):
            for paper, _ in t[kind]["fichiers"]:
                found = (PUBLIC / sleep_pdf(kind, lg, paper).strip("/")).read_bytes().count(b"/Type /Page\n")
                if found != pages:
                    raise SystemExit(f"{sleep_pdf(kind, lg, paper)}: {found} pages instead of {pages}")


# ---------- A fireplace that fills the screen of a TV (Lunavo) ----------

FILMS = f"{TOOL}/feu"


def fire_page(lg: str) -> str:
    app, t, c = APPS["lunavo"], FIRE[lg], TOOL_UI[lg]
    paths = {x: fire_path(x) for x in FIRE}
    home = path("lunavo", lg if lg in app else "en")
    url, short = SITE + paths[lg], f"{SITE.split('//')[1]}/{t['court']}"
    television = play({"package": "com.maibwetech.lunavo.tv"}, "lunavo-feu")  # Another app, only for Google TV and Android TV.
    typed = lambda s: re.sub(r"(?<=\d) (?=M[Bo])", "\N{NO-BREAK SPACE}", linked(s.replace("{tv}", television))).replace("{court}", f'<strong class="uni">{short}</strong>')
    faq = [(q, a.replace("{court}", short)) for q, a in t["faq"]]
    names = {name: title.replace("\N{SOFT HYPHEN}", "") for name, title in t["scenes"].items()}  # It only helps the captions.
    films = [
        {"@type": "VideoObject", "@id": f"{url}#{name}", "name": title, "description": t["description"], "contentUrl": f"{SITE}{FILMS}/{name}.mp4",
         "thumbnailUrl": f"{SITE}{FILMS}/{name}.webp", "uploadDate": "2026-12-26T12:00:00-05:00", "duration": f"PT{seconds}S"}
        for (name, title), seconds in zip(names.items(), FIRE_SECONDS)]
    ld = [
        {"@type": "WebApplication", "@id": url + "#outil", "name": t["h1"], "url": url, "description": t["description"],
         "image": f"{SITE}{FILMS}/partage.jpg", "applicationCategory": app["category"], "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "inLanguage": WORDS[lg]["lang"], "publisher": PUBLISHER},
        breadcrumbs([(app["name"], home), (t["h1"], paths[lg])]), faq_ld(url, lg, faq), *films]
    scenes = "".join(
        f'\n              <li><button type="button" data-scene="{name}" aria-pressed="{str(name == "fire").lower()}">'
        f'<img src="{FILMS}/{name}-carte.jpg" width="320" height="180" alt="" loading="lazy" decoding="async"><span>{esc(title)}</span></button></li>'
        for name, title in t["scenes"].items())
    ways = "".join(f'\n          <li class="card"><h3>{esc(title)}</h3><p>{typed(how)}</p></li>' for title, how in t["tele"]["liste"])
    text = "".join(f"\n        <h2>{esc(title)}</h2>" + "".join(f"\n        <p>{typed(x)}</p>" for x in body) for title, body in t["lire"])
    remote = f'<a href="{path("zapio", lg)}">' if lg in APPS["zapio"] else f'<a href="{esc(play(APPS["zapio"], "lunavo-feu"))}" rel="noopener">'
    others = ""
    if "autres" in t:
        evening = [(evenings_path(lg), SLEEP[lg]["soirs"]["nom"]), (bedtime_path(lg), SLEEP[lg]["coucher"]["nom"])]
        evening += [(tool_path("lunavo", lg, p.get("id")), p.get("nom") or p["h1"]) for p in TOOLS["lunavo"][lg]["pages"]]
        others = "\n" + link_section("autres", t["autres"], "".join(f'<li><a href="{to}">{esc(name)}</a></li>' for to, name in evening))
    durations = t["duree"] if "duree" in t else SLEEP[lg]["duree"]
    # A browser that gives the menu its last choice back would promise a timer that is not running.
    timer = minutes_list("minuterie", (0, 30, 60, 120, 180), 0, durations, t["jamais"]).replace("<select", '<select autocomplete="off"')
    data = {"sons": FIRE_SOUNDS, "scenes": names, "charge": t["charge"], "echec": t["echec"]}
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <nav class="fil" aria-label="{c['trail']}"><a href="{home}">{esc(app['name'])}</a></nav>
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['intro'])}</p>
        <div class="jeu feu" id="scene">
          <div class="ecran">
            <img id="fixe" src="{FILMS}/fire-960.webp" srcset="{FILMS}/fire-960.webp 960w, {FILMS}/fire.webp 1920w" sizes="(min-width: 1080px) 1024px, 100vw" width="1920" height="1080" alt="{esc(names['fire'])}" fetchpriority="high">
            <video id="film" muted loop playsinline preload="none" tabindex="-1" aria-hidden="true"></video>
            <time id="heure" hidden></time>
            <span id="voile"></span>
            <button type="button" id="plein"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4"/></svg>{esc(t['plein'])}</button>
          </div>
          <div class="commandes">
            <ul role="list" aria-label="{esc(t['decors'])}">{scenes}
            </ul>
            <div class="reglages">
              <button type="button" id="son" aria-pressed="false">{esc(t['son'])}</button>
              <input type="range" id="volume" min="0" max="1" step="0.01" value="0.75" aria-label="{esc(t['volume'])}">
              <label>{esc(t['clarte'])} <input type="range" id="clarte" min="0.2" max="1" step="0.05" value="1" autocomplete="off"></label>
              <label>{esc(t['minuterie'])} {timer}</label>
              <label><input type="checkbox" id="horloge"> {esc(t['horloge'])}</label>
              <button type="button" id="quitter" hidden>{esc(t['quitter'])}</button>
              <span id="etat" role="status"></span>
            </div>
          </div>
        </div>
        <p class="partage"><button type="button" id="envoyer" data-partager="{esc(t['partage'])}" data-copie="{c['copied']}">{t['partager'] if 'partager' in t else c['share']}</button></p>
        <div class="suite">
          <img src="{IMG}/lunavo-icon.webp" width="64" height="64" alt="">
          <p><strong>{esc(t['suite'])}</strong>{esc(t['suite_texte'])}</p>
          {button('lunavo', lg, 'lunavo-feu')}
        </div>
      </div>
    </section>

    <section aria-labelledby="tele">
      <div class="wrap">
        <h2 id="tele">{esc(t['tele']['titre'])}</h2>
        <p class="intro">{typed(t['tele']['intro'])}</p>
        <ul class="tele" role="list">{ways}
        </ul>
        <p>{esc(t['tele']['zapio'])} {remote}{esc(t['tele']['zapio_lien'])}</a></p>
      </div>
    </section>

    <section>
      <div class="wrap texte guide">{text}
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{WORDS[lg]['faq']}</h2>{questions(faq)}
        </div>
      </div>
    </section>
{others}
    <script type="application/json" id="textes">{json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>"""
    return shell("lunavo", lg, paths, t["titre"], t["description"], ld, main, "feu", share=f"{FILMS}/partage.jpg")


# ---------- Press page: what a person who writes about our apps looks for ----------

def press_picture(slug: str, lg: str, name: str) -> str:
    """One of the pictures of an app, in the language of the page when the app has it."""
    return f"{PRESS_PICTURES}/{slug}-{lg if lg in PRESS_APPS[slug].get('images', PRESS) else 'en'}{name}"


def press_app(slug: str, lg: str) -> str:
    """One app: what it is, its price, and its pictures, each one leading to the large file."""
    t, app, ours = PRESS[lg], PRESS_APPS[slug], APPS.get(slug)
    own = t["textes"].get(slug) or ours[lg]
    (w, h), foreign = app["capture"], lg not in app.get("images", PRESS)
    price = f"{app.get('prix', 0):.2f}" if lg == "en" else f"{app.get('prix', 0):.2f}".replace(".", ",")
    facts = own.get("faits") or [t["appareils"], t["prix"].format(price), t["langues"]]
    stores = app.get("magasins") or {"Google Play": play(ours, "presse")}
    pages = app.get("page") or app_paths(slug)
    page_lg = lg if lg in pages else "en"
    name = t["noms"][slug].split(",")[0]
    links = [(to, store, ' rel="noopener"') for store, to in stores.items()]
    links.append((pages[page_lg], t["page"].format(name) + ("" if page_lg == lg else f" ({t['anglais']})"), "" if page_lg == lg else ' hreflang="en"'))
    links.append((f"{PRESS_PICTURES}/{slug}-icone.png", t["icone"], ""))
    note = f" ({t['anglais']})" if foreign else ""
    thumb = 720 if w > h else 540
    shots = "".join(f'\n          <a href="{press_picture(slug, lg, f"-{i}.jpg")}"><img src="{press_picture(slug, lg, f"-{i}.webp")}" width="{thumb}" height="{round(thumb * h / w)}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
                    for i, alt in enumerate(own["shots"], 1))
    return f"""
    <section class="presse" id="{slug}" aria-labelledby="{slug}-nom" style="--accent:{ours['accent'] if ours else app['accent']}">
      <div class="wrap">
        <div class="app-id"><img src="{PRESS_PICTURES}/{slug}-icone.png" width="64" height="64" alt="" loading="lazy"><h2 id="{slug}-nom">{esc(t['noms'][slug])}</h2></div>
        <div class="presse-fiche">
          <div>
            <p>{esc(own['bref'])}</p>
            <dl>{''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in zip(t['faits'], facts))}</dl>
            <p class="vers">{''.join(f'<a href="{esc(to)}"{more}>{esc(label)}</a>' for to, label, more in links)}</p>
          </div>
          <figure><a href="{press_picture(slug, lg, '.jpg')}"><img src="{press_picture(slug, lg, '.webp')}" width="960" height="540" alt="{esc(t['entete'] + (' : ' if lg == 'fr' else ': ') + name)}" loading="lazy" decoding="async"></a>
            <figcaption>{esc(t['entete'])}, 1600 × 900 px{esc(note)}</figcaption></figure>
        </div>
        <div class="presse-captures{' large' if w > h else ''}">{shots}
        </div>
        <p class="note">{esc(t['captures'])}, {w} × {h} px{esc(note)}</p>
      </div>
    </section>"""


def press_page(lg: str) -> str:
    t, paths = PRESS[lg], {x: press_path(x) for x in WORDS if x in PRESS}
    url = SITE + paths[lg]
    others = "".join(f'<li><a href="{to}" hreflang="{WORDS[x]["lang"]}" lang="{x}">{WORDS[x]["name"]}</a></li>' for x, to in paths.items() if x != lg)
    anchors = "".join(f'<li><a href="#{s}">{esc(t["noms"][s].split(",")[0])}</a></li>' for s in PRESS_APPS)
    (use, use_text, same), (who, who_text), (write_us, question, spoken_here) = t["images"], t["qui"], t["contact"]
    main = f"""    <section class="outil" aria-labelledby="h1">
      <div class="wrap">
        <h1 id="h1">{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['lead'])}</p>
        <ul class="liens" role="list">{anchors}</ul>
        <div class="grid presse-regles">
          <article class="card" id="images"><h2>{esc(use)}</h2><p>{esc(use_text)}</p></article>
          <article class="card"><h2>{esc(who)}</h2><p>{esc(who_text)}</p></article>
          <article class="card"><h2>{esc(write_us)}</h2><p>{esc(question)} <a href="mailto:john@johnmaibwe.com">john@johnmaibwe.com</a>, {esc(spoken_here)}</p></article>
        </div>
      </div>
    </section>
{''.join(press_app(s, lg) for s in PRESS_APPS)}

    <section aria-labelledby="langues">
      <div class="wrap">
        <h2 id="langues">{esc(same.rstrip(' :'))}</h2>
        <ul class="liens" role="list">{others}</ul>
      </div>
    </section>"""
    credit = "Applications John Maibwe"
    ld = [{"@type": "CollectionPage", "@id": url, "url": url, "name": t["h1"], "description": t["description"], "inLanguage": WORDS[lg]["lang"], "publisher": PUBLISHER}]
    ld += [{"@type": "ImageObject", "contentUrl": SITE + press_picture(s, lg, ".jpg"), "name": t["noms"][s], "license": url + "#images", "acquireLicensePage": url + "#images",
            "creditText": credit, "copyrightNotice": credit, "creator": {"@type": "Organization", "name": credit}} for s in PRESS_APPS]
    return shell(None, lg, paths, t["title"], t["description"], ld, main)


def press_files() -> None:
    import os
    from PIL import Image
    source, out = Path(os.environ["PRESSE"]), PUBLIC / PRESS_PICTURES.strip("/")
    out.mkdir(parents=True, exist_ok=True)

    def both(picture: Path, name: str, size: tuple[int, int], width: int) -> None:
        """The large file to publish, and the small one that the page shows."""
        im = Image.open(picture).convert("RGB")
        if im.size != size:
            raise SystemExit(f"{picture}: {im.size}, not {size}")
        im.save(out / f"{name}.jpg", quality=80, optimize=True, progressive=True, subsampling=0)
        im.resize((width, round(width * im.height / im.width)), Image.LANCZOS).save(out / f"{name}.webp", quality=78, method=6)

    for slug, app in PRESS_APPS.items():
        Image.open(source / slug / "icone.png").convert("RGB").resize((512, 512), Image.LANCZOS).save(out / f"{slug}-icone.png")
        for lg in app.get("images", PRESS):
            both(source / slug / lg / "entete.png", f"{slug}-{lg}", (1600, 900), 960)
            for i in (1, 2, 3):
                both(source / slug / lg / f"{i}.jpg", f"{slug}-{lg}-{i}", tuple(app["capture"]), 720 if app["capture"][0] > app["capture"][1] else 540)


def manifest(slug: str) -> str:
    """Lets Chrome (Android) open Google Play's install window on top of the page."""
    app = APPS[slug]
    return json.dumps({
        "name": app["name"], "short_name": app["name"], "start_url": path(slug, "fr"), "display": "browser",
        "background_color": "#05070d", "theme_color": "#05070d",
        "icons": [{"src": f"{IMG}/{slug}-icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)],
        "prefer_related_applications": True,
        "related_applications": [{"platform": "play", "id": app["package"], "url": play(app, slug + "-fenetre")}],
    }, ensure_ascii=False, indent=2) + "\n"


def addresses() -> list[dict]:
    """The addresses that search engines should know, one {language: address} per page."""
    pages = [{lg: UI[lg]["home"] for lg in FRONT}]
    pages += [app_paths(s) for s in APPS]
    pages += [{lg: tool_path(s, lg, p.get("id")) for lg in UI} for s in TOOLS for p in TOOLS[s]["fr"]["pages"]]
    pages += [guide_paths(s, p["id"]) for s in GUIDES for p in GUIDES[s]["fr"]["pages"]]
    pages.append({lg: keyboard_path(lg) for lg in UI})
    pages += [{lg: challenge_path(s, lg) for lg in UI} for s in CHALLENGES]
    pages += [{lg: tune_path(lg) for lg in UI}, {lg: days_path(lg) for lg in UI}, {lg: workshop_path(lg) for lg in UI}]
    pages += [{lg: sleep_path(kind, lg) for lg in UI} for kind in ("coucher", "soirs")]
    pages.append({lg: fire_path(lg) for lg in FIRE})
    pages.append({lg: scan_path(lg) for lg in UI})
    pages += [{lg: compare_path(s, lg) for lg in UI} for s in COMPARE["fr"]["pages"]]
    pages += [{lg: sign_path(lg) for lg in UI}, {lg: home_path(lg) for lg in UI}]
    pages.append({lg: press_path(lg) for lg in WORDS if lg in PRESS})
    return pages


def between_markers(name: str, block: str, before: str) -> None:
    """Replace the block of this builder in a file that also holds other things. The first time, put it before « before »."""
    f = PUBLIC / name
    x = re.sub(r" *<!-- applications: start -->.*?<!-- applications: end -->\n\n?", "", f.read_text(encoding="utf-8"), flags=re.S)
    assert x.count(before) == 1, (name, before)
    f.write_text(x.replace(before, block + before), encoding="utf-8")


def sitemap() -> None:
    pictures = {tool_path("pianova", lg, p["id"]): SITE + song_picture(lg, p["id"]) for lg in UI for p in TOOLS["pianova"][lg]["pages"] if "id" in p}
    pictures |= {challenge_path(s, lg): SITE + challenge_picture(s, lg) for s in CHALLENGES for lg in UI}
    pictures |= {tune_path(lg): SITE + tune_picture(lg) for lg in UI} | {days_path(lg): SITE + days_picture(lg) for lg in UI} | {workshop_path(lg): SITE + workshop_picture(lg) for lg in UI}
    pictures |= {tool_path("lunavo", lg, "baby"): SITE + baby_picture(lg) for lg in UI}
    pictures |= {sleep_path(kind, lg): SITE + sleep_picture(kind, lg) for kind in ("coucher", "soirs") for lg in UI}
    pictures |= {fire_path(lg): f"{SITE}{FILMS}/partage.jpg" for lg in FIRE}
    pictures |= {guide_path("zapio", lg, p["id"]): SITE + button_picture(p["id"]) for lg in BUTTON for p in BUTTON[lg]["pages"]}
    pictures |= {sign_path(lg): SITE + house_picture("affiche", lg) for lg in UI} | {scan_path(lg): SITE + scan_picture(lg) for lg in UI}
    # Pages that changed after UPDATED: only their own date moves, and IndexNow is told only about them.
    later = {to: "2026-12-30" for paths in (app_paths("zapio"), guide_paths("zapio", "choix"), guide_paths("zapio", "box")) for to in paths.values()}
    later |= {fire_path(lg): "2026-12-30" for lg in FIRE}
    rows = "".join(
        f"  <url><loc>{SITE + to}</loc><lastmod>{later.get(to, UPDATED)}</lastmod><priority>0.8</priority>"
        + "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{link}"/>' for code, link in alternates(paths).items())
        + (f'<image:image xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"><image:loc>{pictures[to]}</image:loc></image:image>' if to in pictures else "")
        + "</url>\n" for paths in addresses() for to in paths.values())
    between_markers("sitemap.xml", f"  <!-- applications: start -->\n{rows}  <!-- applications: end -->\n", "</urlset>")


def summary(address: str) -> str:
    """A page that is already written, as a line of llms.txt: its title, its address and its description."""
    x = (PUBLIC / address.strip("/") / "index.html").read_text(encoding="utf-8")
    title = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", x, flags=re.S)[1])
    description = re.search(r'<meta name="description" content="([^"]*)"', x)[1]
    return f"- [{html.unescape(title)}]({SITE}{address}): {html.unescape(description)}\n"


def assistants() -> None:
    """The apps in llms.txt, with the words of their English pages, so that both always say the same thing.
    An app is in it once it has its paragraph « bref »."""
    month = datetime.date.fromisoformat(UPDATED).strftime("%B %Y")
    english = [paths["en"] for paths in addresses() if "en" in paths and paths["en"] != home_path("en")]
    block = ""
    for slug, app in APPS.items():
        t = app["en"]
        if "bref" not in t:
            continue
        others = [f"[{WORDS[lg]['name']}]({SITE}{to})" for lg, to in app_paths(slug).items() if lg != "en"]
        block += (f"## {app['name']}: {t['kind']} (Android)\n\n{t['bref']}\n\n"
                  f"- [{app['name']} on Google Play](https://play.google.com/store/apps/details?id={app['package']})\n"
                  + "".join(summary(to) for to in english if to.startswith(path(slug, "en")))
                  + f"- {app['name']} in other languages: {', '.join(others)}\n\nKey facts ({month}):\n- {'; '.join(t['facts'])}.\n"
                  + "".join(f"- {title}: {'; '.join(x)}.\n" for title, *x in t["features"])
                  + "".join(f"- {q} {a}\n" for q, a in t["faq"]) + "\n")
    between_markers("llms.txt", f"<!-- applications: start -->\n{block}<!-- applications: end -->\n\n", "## Company")


def images() -> None:
    from PIL import Image
    out = PUBLIC / IMG.lstrip("/")
    out.mkdir(parents=True, exist_ok=True)
    every = Image.new("RGB", (1200, 630), "#0b1328")
    size = min(190, 1070 // len(APPS) - 25)
    step, left = size + 25, (1225 - (size + 25) * len(APPS)) // 2
    for rank, (slug, app) in enumerate(APPS.items()):
        src = REPO.parent / app["repo"]
        icon = Image.open(src / "assets/icon.png").convert("RGB")
        every.paste(icon.resize((size, size), Image.LANCZOS), (left + step * rank, (630 - size) // 2))
        icon.resize((192, 192), Image.LANCZOS).save(out / f"{slug}-icon.webp", quality=88)
        for n in (192, 512):  # Manifest icons: Chrome wants PNG files.
            icon.resize((n, n), Image.LANCZOS).quantize(256, dither=Image.Dither.NONE).save(out / f"{slug}-icon-{n}.png", optimize=True)
        # One folder per language, or the language in the name of the file.
        picture = lambda src, lg, name, d=app["dir"]: src / d / name.format(lg=lg) if "{lg}" in name else src / d / lg / name
        for lg in app_paths(slug):
            for i, name in enumerate(app["files"], 1):
                im = Image.open(picture(src, lg, name)).convert("RGB")
                im.resize(tuple(app["shot"]), Image.LANCZOS).save(out / f"{slug}-{lg}-{i}.webp", quality=80)
            first = Image.open(picture(src, lg, app["files"][0])).convert("RGB")
            card = Image.new("RGB", (1200, 630), app["glow"])
            first.thumbnail((640, 570), Image.LANCZOS)
            card.paste(icon.resize((300, 300), Image.LANCZOS), (110, 165))
            card.paste(first, (1150 - first.width, (630 - first.height) // 2))
            card.save(out / f"{slug}-og-{lg}.jpg", quality=85)
    every.save(out / "apps-og.jpg", quality=85)


def sounds() -> None:
    """Piano notes from Pianova, and 30-second loops made by Lunavo's own generator."""
    out = PUBLIC / TOOL.lstrip("/")
    for folder in ("piano", "sons"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    for note in ("a0", "c1", "fs1", "c2", "fs2", "c3", "fs3", "c4", "fs4", "c5", "fs5", "c6", "fs6", "c7", "fs7", "c8"):
        shutil.copy(REPO.parent / f"pianova/assets/samples/{note}.mp3", out / "piano")
    source = REPO.parent / "lunavo/tools/synth_sounds.py"
    code = re.sub(r"^N = .*$", "N = SR * 30", source.read_text(encoding="utf-8"), flags=re.M)
    lunavo = {"__name__": "lunavo", "__file__": str(source)}
    exec(compile(code, str(source), "exec"), lunavo)
    for name in ("rain", "ocean", "white", "brown", "wind", "crickets", "fire", "fan"):  # The ones that are free in the app.
        x = lunavo["finish"](lunavo["SOUNDS"][name]())
        x = lunavo["np"].concatenate([x, x[:lunavo["SR"] // 4]])  # See « LOOP » in sons.js.
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(lunavo["SR"]), "-ac", "1", "-i", "-",
                        "-c:a", "libmp3lame", "-b:a", "96k", "-map_metadata", "-1", str(out / f"sons/{name}.mp3")],
                       input=(x * 32767).astype("<i2").tobytes(), check=True)


def write(address: str, text: str) -> None:
    f = PUBLIC / address.strip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")


def main() -> None:
    if "--images" in sys.argv:
        images()
    if "--sounds" in sys.argv:
        sounds()
    if "--pdf" in sys.argv:
        keyboard_files()
    if "--notes" in sys.argv:
        song_pictures()
    if "--defis" in sys.argv:
        challenge_files()
    if "--jours" in sys.argv:
        days_files()
    if "--atelier" in sys.argv:
        workshop_files()
    if "--sommeil" in sys.argv:
        sleep_files()
    if "--air" in sys.argv:
        tune_files()
    if "--bouton" in sys.argv:
        button_files()
    if "--bebe" in sys.argv:
        baby_files()
    if "--affiche" in sys.argv:
        sign_files()
    if "--libere" in sys.argv:
        freed_files()
    if "--exemple" in sys.argv:
        id_pictures()
    if "--scan" in sys.argv:
        scan_files()
    if "--presse" in sys.argv:
        press_files()
    for lg in FRONT:
        write(UI[lg]["home"], front(lg))
    for slug in APPS:
        (PUBLIC / IMG.strip("/") / f"{slug}-manifest.json").write_text(manifest(slug), encoding="utf-8")
        for lg, to in app_paths(slug).items():
            write(to, page(slug, lg))
    tools = [(s, lg, p) for s in TOOLS for lg in UI for p in TOOLS[s][lg]["pages"]]
    for slug, lg, p in tools:
        write(path(f"{slug}/{p['adresse']}", lg), tool_page(slug, lg, p))
    guides = [(s, lg, p) for s in GUIDES for lg in WORDS if lg in GUIDES[s] for p in GUIDES[s][lg]["pages"]]
    for slug, lg, p in guides:
        special = button_page if "places" in p else choice_page if "teles" in p or "boites" in p else None
        write(guide_path(slug, lg, p["id"]), special(lg, p) if special else guide_page(slug, lg, p))
    for lg in UI:
        write(keyboard_path(lg), keyboard_page(lg))
        write(days_path(lg), days_page(lg))
        write(tune_path(lg), tune_page(lg))
        write(workshop_path(lg), workshop_page(lg))
        write(bedtime_path(lg), bedtime_page(lg))
        write(evenings_path(lg), evenings_page(lg))
        write(scan_path(lg), scan_page(lg))
        write(sign_path(lg), sign_page(lg))
        write(home_path(lg), home_page(lg))
        for step in STEPS:
            write(freed_path(step, lg), freed_page(step, lg))
        for slug in CHALLENGES:
            write(challenge_path(slug, lg), challenge_page(slug, lg))
        for slug in COMPARE[lg]["pages"]:
            write(compare_path(slug, lg), compare_page(slug, lg))
    for lg in FIRE:
        write(fire_path(lg), fire_page(lg))
    for lg in PRESS:
        write(press_path(lg), press_page(lg))
    sitemap()
    assistants()
    print(f"{len(FRONT)} front pages, {sum(len(app_paths(s)) for s in APPS)} app pages, {len(tools)} tool pages, {len(guides)} guides")


if __name__ == "__main__":
    main()
