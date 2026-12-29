#!/usr/bin/env python3
"""Build the Scrollcast product pages (French and English) and its online teleprompter (four languages).

    python3 tools/scrollcast/build.py

Outputs (never edit them by hand, they are overwritten):
    public-scrollcast/index.html      https://scrollcast.johnmaibwe.com/      (en)
    public-scrollcast/fr/index.html   https://scrollcast.johnmaibwe.com/fr/   (fr-CA)
    public-scrollcast/<tool_path>     the online teleprompter: /online-teleprompter/, /fr/prompteur-en-ligne/…
    public-scrollcast/sitemap.xml, robots.txt

The texts of the teleprompter are in prompteur.json, its script and styles in
public-scrollcast/assets/prompter.js and prompter.css.

public-scrollcast/ is the web root of the subdomain (see deploy/nginx.conf). The company site,
the support page and the privacy policy stay on johnmaibwe.com.

The visible FAQ and the FAQPage structured data come from the same text below, so they
cannot drift apart. Only state what the shipped apps do (App Store version 2.0.3, Google Play
version 1.0.0): check their code or their store listing before adding a feature. The Android
app is younger and does less: T[…]["android_note"] says what is only on iPhone.
Pure Python 3 standard library. Same inputs -> byte-identical outputs.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from urllib.parse import quote

REPO = Path(__file__).resolve().parent.parent.parent
PUBLIC = REPO / "public-scrollcast"
SITE = "https://scrollcast.johnmaibwe.com"
COMPANY = "https://johnmaibwe.com"
APP_STORE = "https://apps.apple.com/app/scrollcast-teleprompter/id6762070943"
APP_ID = "6762070943"
GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=com.johnmaibwe.scrollcast"
BING_VERIFY = "911430DCED0921DA3C10176C6AD2E66E"  # Bing Webmaster Tools: keep it, or the site is unverified
UPDATED_ISO = "2026-12-29"  # the day this goes online
VERSION = "2.0.3"
LANGUAGES = ["en", "fr", "es", "pt", "ar", "hi", "bn", "ur", "ru", "zh-Hans"]
PRICES = [("4.99", "P1W"), ("7.99", "P1M"), ("39.99", "P1Y")]  # USD, App Store (U.S.)
ASSETS = "/assets"
SHOTS = ["01-prompter", "02-scripts", "03-editor", "04-settings"]
PROMPTER = json.loads((Path(__file__).resolve().parent / "prompteur.json").read_text(encoding="utf-8"))

APPLE_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.37 12.6c-.02-2.3 '
             '1.88-3.4 1.96-3.46-1.07-1.56-2.73-1.78-3.32-1.8-1.41-.14-2.76.83-3.47.83-.72 0-1.82-.81-2.99-.79-1.54'
             '.02-2.96.9-3.75 2.27-1.6 2.78-.41 6.89 1.15 9.14.76 1.1 1.67 2.34 2.86 2.3 1.15-.05 1.58-.74 2.97-.74 '
             '1.38 0 1.77.74 2.98.72 1.23-.02 2.01-1.12 2.76-2.23.87-1.28 1.23-2.52 1.25-2.58-.03-.01-2.39-.92-2.41-3.66zM'
             '14.1 5.86c.63-.77 1.06-1.83.94-2.89-.91.04-2.01.61-2.66 1.37-.58.67-1.1 1.76-.96 2.79 1.01.08 2.05-.52 '
             '2.68-1.27z"/></svg>')
PLAY_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path d="M5 3.2c0-.8.9-1.3 1.6-.9l13 8.8c.6.4.6 1.4 0 1.8l-13 8.8c-.7.4-1.6-.1-1.6-.9z"/></svg>')

T = {
    "en": {
        "lang": "en", "og_locale": "en_CA", "og_alt": "fr_CA",
        "path": "/", "other_path": "/fr/", "other_label": "Français",
        "other_hreflang": "fr-CA", "home": COMPANY + "/en/",
        "title": "Scrollcast — Teleprompter App for iPhone and Android",
        "description": ("Teleprompter app for iPhone and Android. Your script scrolls right under the front "
                        "camera, so you keep eye contact while you record. 7-day free trial."),
        "og_title": "Scrollcast — the teleprompter that keeps your eyes on the lens",
        "og_image": "og-scrollcast-en.jpg",
        "skip": "Skip to content",
        "brand_label": "Back to the Applications John Maibwe home page",
        "nav_store": "App Store",
        "app_line": "Teleprompter for iPhone and Android",
        "h1": "Read your script while looking at the lens",
        "lead": ("Scrollcast is a teleprompter app for iPhone and Android. It shows your script right below the front camera "
                 "while you record, so you keep eye contact, stop memorizing and shoot fewer takes."),
        "btn_small": "Download on the", "btn_big": "App Store", "play_small": "Get it on",
        "facts": ["iPhone · iOS 17 or later", "Android 10 or later", "10 languages", "No account, no ads",
                  "7-day free trial (yearly plan)"],
        "hero_alt": "Scrollcast on iPhone: the script scrolls just below the camera, with the speed control at the bottom",
        "how_h2": "How to read a script while looking at the camera on iPhone",
        "how_intro": "Three steps, a few minutes the first time.",
        "steps": [
            ("Write or import your script",
             "Type it, paste it, or import a text or PDF file. Scrollcast shows the word count, the estimated "
             "duration and a suggested speed."),
            ("Press record: the text scrolls under the lens",
             "The script scrolls right below the front camera, at your pace. One tap pauses it, and you can "
             "change the speed while recording. Or turn on Follow my voice and the text follows you."),
            ("Keep your best take",
             "Every take is numbered per script. Trim it, add captions generated on your iPhone, choose a "
             "format (9:16, 1:1, 4:5 or 16:9) and share it."),
        ],
        "feat_h2": "Everything you need to film from a script",
        "feat_intro": "Built for people who talk to a camera: creators, founders, teachers and speakers.",
        "features": [
            ("Text right under the lens", None,
             ["Reading line and text that scrolls at your pace", "Pause with one tap, change speed while recording",
              "Countdown of 0, 3, 5 or 10 seconds", "Markers to flag the good parts, live mic level"]),
            ("Follow my voice", "Beta",
             ["The text moves as you speak and waits when you pause",
              "Speech recognition runs on your iPhone",
              "Falls back to a fixed speed if your language isn't available offline"]),
            ("Record or rehearse", None,
             ["The same teleprompter, with the camera on or off",
              "Rehearse a pitch or a talk before you film it"]),
            ("Scripts, organized", None,
             ["Unlimited scripts, folders and favorites", "Import text and PDF files, paste from the clipboard",
              "Outline mode: speak from your key points"]),
            ("Writing assistant", None,
             ["Rewrites a passage so it sounds more natural when spoken",
              "Runs on your iPhone with Apple Intelligence (iOS 26 or later)",
              "You accept the suggestion or keep your original"]),
            ("Captions and formats", None,
             ["Captions generated on your iPhone, matched to your script", "Edit them, then burn them into the video",
              "Vertical, square, 4:5 or horizontal 16:9"]),
            ("Camera control", None,
             ["Up to 4K depending on your iPhone", "Auto framing on compatible iPhones",
              "Horizontal video, mirror mode, text size, color and margins"]),
            ("Takes you can trust", None,
             ["Numbered per script, with thumbnail and duration", "Trim a take without touching the original",
              "A call, Siri or full storage never silently deletes your take"]),
            ("Private by design", None,
             ["No account, no ads, no tracking", "Your scripts and videos stay on your iPhone",
              "Works offline"]),
        ],
        "remote": ("Works with a keyboard or a Bluetooth remote: Space pauses the text, the arrows go to the "
                   "previous or next sentence, Return starts or stops recording."),
        "android_note": ("Only on iPhone for now: captions, trimming, folders, markers, outline mode, the writing "
                         "assistant, auto framing and 4K. The Android app adds Word import, and films in up to Full HD."),
        "gallery_h2": "See it on iPhone",
        "gallery": [("02-scripts", "Your scripts, ready to shoot", "Scrollcast scripts list with a Shoot button on each script"),
                    ("03-editor", "Write and format your script", "Scrollcast script editor"),
                    ("04-settings", "Set up each take", "Scrollcast take settings: presets, text size, mirror mode")],
        "who_h2": "Who uses a teleprompter app like Scrollcast?",
        "who": [("YouTubers and short-video creators", "talking-head videos, Reels and Shorts without forgetting your lines"),
                ("Founders and salespeople", "investor pitches, product demos and sales videos"),
                ("Teachers and trainers", "online lessons and tutorials, delivered clearly"),
                ("Actors", "self-tape auditions with the lines right under the lens"),
                ("Speakers and preachers", "rehearse a talk or a sermon, then record it"),
                ("Small businesses", "announcements and welcome videos for your customers")],
        "price_h2": "Price",
        "price_intro": "Scrollcast works with a Scrollcast Pro subscription. Pick the plan that fits how often you film.",
        "plans": ["Weekly", "Monthly", "Yearly"],
        "per": ["per week", "per month", "per year"],
        "trial": "7-day free trial",
        "best": "Best value",
        "price_note": ("Prices in U.S. dollars; the App Store and Google Play show the price in your currency. The "
                       "subscription renews automatically unless you cancel it at least 24 hours before the end of the "
                       "current period, in your App Store or Google Play account. The two stores sell separate subscriptions."),
        "faq_h2": "Questions",
        "faq": [
            ("What is Scrollcast?",
             "Scrollcast is a teleprompter app for iPhone and Android made by Applications John Maibwe (AJM), in Québec, "
             "Canada. It shows your script just below the front camera while you record video, so you read "
             "your text while looking into the lens."),
            ("How do I read a script while looking at the camera on iPhone?",
             "Open your script in Scrollcast and press record. The text scrolls right under the front camera, "
             "so your eyes stay close to the lens. Adjust the speed, pause with one tap, or turn on Follow my "
             "voice so the text follows what you say."),
            ("Is Scrollcast free?",
             "The download is free, but the app needs a Scrollcast Pro subscription: $4.99 a week, $7.99 a "
             "month or $39.99 a year in the U.S., on the App Store as on Google Play. The yearly plan starts with "
             "a 7-day free trial."),
            ("Is Scrollcast available on Android?",
             "Yes. Scrollcast is on Google Play for phones and tablets with Android 10 or later: the text under the "
             "lens, Follow my voice (beta, Android 13 or later), practice mode, mirror mode, sideways filming, and "
             "Word and text import, plus PDF on recent Android versions. Captions, trimming and the writing "
             "assistant are only on iPhone for now."),
            ("Does the text follow my voice?",
             "Yes. Follow my voice (beta) moves the text as you speak and waits when you pause. Recognition "
             "runs on your phone. If your language isn't available offline, the text scrolls at a fixed speed."),
            ("Are my scripts and videos private?",
             "Yes. Scrollcast has no account, no ads and no tracking. Your scripts and videos stay on your "
             "phone, and the app works offline."),
            ("Which iPhones are supported?",
             "Any iPhone with iOS 17 or later. Auto framing needs a compatible iPhone, and the writing "
             "assistant needs Apple Intelligence on iOS 26 or later."),
            ("Can I add captions to my video?",
             "Yes, on iPhone. Scrollcast generates captions on your phone, matched to your script. You can edit them and "
             "burn them into the video, in vertical, square, 4:5 or 16:9 format."),
            ("Can I use a Bluetooth remote or a keyboard?",
             "Yes. Space pauses the text, the arrow keys go to the previous or next sentence, and Return "
             "starts or stops recording."),
            ("Which languages does Scrollcast support?",
             "The app is available in 10 languages: English, French, Spanish, Portuguese, Arabic, Hindi, "
             "Bengali, Urdu, Russian and Simplified Chinese."),
            ("How do I cancel my subscription?",
             "On iPhone, open the Settings app, tap your name, then Subscriptions, then Scrollcast Pro. On Android, "
             "open Google Play, tap your profile picture, then Payments & subscriptions. Cancel at least 24 hours "
             "before the renewal date."),
            ("Was Scrollcast called PromptCam?",
             "Yes. Scrollcast was first published as PromptCam (TELEPromptCam Pro) and was renamed Scrollcast "
             "in November 2026. It is the same app, from the same developer."),
        ],
        "cta_h2": "Look at the lens. Not at your notes.",
        "cta_p": "Try Scrollcast free for 7 days with the yearly plan.",
        "made": "Scrollcast is made in Québec, Canada, by",
        "support": "Support", "privacy": "Privacy policy", "contact": "Contact",
        "support_href": COMPANY + "/promptcam/support.html#english", "privacy_href": COMPANY + "/promptcam/confidentialite.html",
        "updated": "Page updated on December 29, 2026 · iPhone version 2.0.3 · Android version 1.0.0.",
        "trademark": ("Apple, iPhone, Apple Intelligence and App Store are trademarks of Apple Inc. Android and "
                      "Google Play are trademarks of Google LLC."),
        "breadcrumb_home": "Home",
        "category": "Teleprompter",
    },
    "fr": {
        "lang": "fr-CA", "og_locale": "fr_CA", "og_alt": "en_CA",
        "path": "/fr/", "other_path": "/", "other_label": "English",
        "other_hreflang": "en", "home": COMPANY + "/",
        "title": "Scrollcast — Téléprompteur pour iPhone et Android",
        "description": ("Téléprompteur pour iPhone et Android. Votre texte défile juste sous la caméra avant : vous "
                        "gardez le regard vers l’objectif. Essai gratuit de 7 jours."),
        "og_title": "Scrollcast — le téléprompteur qui garde vos yeux vers l’objectif",
        "og_image": "og-scrollcast-fr.jpg",
        "skip": "Aller au contenu",
        "brand_label": "Retour à l’accueil d’Applications John Maibwe",
        "nav_store": "App Store",
        "app_line": "Téléprompteur pour iPhone et Android",
        "h1": "Lisez votre texte en regardant l’objectif",
        "lead": ("Scrollcast est une app de téléprompteur pour iPhone et Android. Votre texte s’affiche juste sous la "
                 "caméra avant pendant que vous filmez : vous gardez le contact visuel, sans apprendre par cœur, "
                 "et vous faites moins de prises."),
        "btn_small": "Télécharger dans l’", "btn_big": "App Store", "play_small": "Disponible sur",
        "facts": ["iPhone · iOS 17 ou plus récent", "Android 10 ou plus récent", "10 langues", "Sans compte, sans pub",
                  "Essai gratuit de 7 jours (forfait annuel)"],
        "hero_alt": "Scrollcast sur iPhone : le texte défile juste sous la caméra, avec le réglage de vitesse en bas (interface en anglais)",
        "how_h2": "Comment lire un texte en regardant la caméra sur iPhone",
        "how_intro": "Trois étapes, quelques minutes la première fois.",
        "steps": [
            ("Écrivez ou importez votre texte",
             "Tapez-le, collez-le ou importez un fichier texte ou PDF. Scrollcast affiche le nombre de mots, "
             "la durée estimée et une vitesse conseillée."),
            ("Lancez l’enregistrement : le texte défile sous l’objectif",
             "Le texte défile juste sous la caméra avant, à votre rythme. Un toucher le met en pause et vous "
             "changez la vitesse pendant la prise. Ou activez « Suivre ma voix » : le texte vous suit."),
            ("Gardez votre meilleure prise",
             "Chaque prise est numérotée par script. Coupez-la, ajoutez des sous-titres créés sur votre "
             "iPhone, choisissez un format (9:16, 1:1, 4:5 ou 16:9) et partagez-la."),
        ],
        "feat_h2": "Tout ce qu’il faut pour filmer à partir d’un texte",
        "feat_intro": "Pensé pour les gens qui parlent à une caméra : créateurs, entrepreneurs, profs et conférenciers.",
        "features": [
            ("Le texte juste sous l’objectif", None,
             ["Ligne de lecture et texte qui défile à votre rythme", "Pause d’un toucher, vitesse réglable pendant la prise",
              "Compte à rebours de 0, 3, 5 ou 10 secondes", "Repères sur les bons passages, niveau du micro en direct"]),
            ("Suivre ma voix", "Bêta",
             ["Le texte avance quand vous parlez et attend quand vous faites une pause",
              "La reconnaissance vocale se fait sur votre iPhone",
              "Vitesse fixe si votre langue n’est pas disponible hors ligne"]),
            ("Filmer ou répéter", None,
             ["Le même téléprompteur, caméra allumée ou éteinte",
              "Répétez un pitch ou une présentation avant de filmer"]),
            ("Des scripts bien rangés", None,
             ["Scripts illimités, dossiers et favoris", "Import de fichiers texte et PDF, collage depuis le presse-papiers",
              "Mode plan : parlez à partir de vos idées clés"]),
            ("Assistant d’écriture", None,
             ["Réécrit un passage pour qu’il sonne plus naturel à l’oral",
              "Fonctionne sur votre iPhone avec Apple Intelligence (iOS 26 ou plus récent)",
              "Vous acceptez la proposition ou gardez votre texte"]),
            ("Sous-titres et formats", None,
             ["Sous-titres créés sur votre iPhone, alignés sur votre texte", "Modifiez-les, puis incrustez-les dans la vidéo",
              "Vertical, carré, 4:5 ou horizontal 16:9"]),
            ("Contrôle de la caméra", None,
             ["Jusqu’à la 4K selon votre iPhone", "Cadrage automatique sur les iPhone compatibles",
              "Vidéo horizontale, mode miroir, taille, couleur et marges du texte"]),
            ("Des prises en sécurité", None,
             ["Numérotées par script, avec miniature et durée", "Coupez une prise sans toucher à l’originale",
              "Un appel, Siri ou un stockage plein n’effacent jamais votre prise en silence"]),
            ("Privé par conception", None,
             ["Sans compte, sans pub, sans pistage", "Vos scripts et vos vidéos restent sur votre iPhone",
              "Fonctionne hors ligne"]),
        ],
        "remote": ("Fonctionne avec un clavier ou une télécommande Bluetooth : Espace met le texte en pause, les "
                   "flèches passent à la phrase précédente ou suivante, Retour lance ou arrête l’enregistrement."),
        "android_note": ("Seulement sur iPhone pour l’instant : les sous-titres, la coupe, les dossiers, les repères, le "
                         "mode plan, l’assistant d’écriture, le cadrage automatique et la 4K. L’app Android importe aussi "
                         "les fichiers Word, et filme jusqu’en Full HD."),
        "gallery_h2": "Sur iPhone",
        "gallery": [("02-scripts", "Vos scripts, prêts à tourner", "Liste des scripts de Scrollcast, avec un bouton Tourner (interface en anglais)"),
                    ("03-editor", "Écrivez et mettez en forme", "Éditeur de texte de Scrollcast (interface en anglais)"),
                    ("04-settings", "Réglez chaque prise", "Réglages de prise de Scrollcast : préréglages, taille du texte, miroir (interface en anglais)")],
        "who_h2": "Qui utilise une app de téléprompteur comme Scrollcast ?",
        "who": [("Créateurs YouTube et vidéos courtes", "vidéos face caméra, Reels et Shorts sans oublier son texte"),
                ("Entrepreneurs et vendeurs", "pitchs aux investisseurs, démos de produit et vidéos de vente"),
                ("Profs et formateurs", "cours en ligne et tutoriels, livrés clairement"),
                ("Comédiens", "auditions filmées (self-tapes) avec le texte sous l’objectif"),
                ("Conférenciers et prédicateurs", "répéter une conférence ou une prédication, puis l’enregistrer"),
                ("Petites entreprises", "annonces et vidéos d’accueil pour vos clients")],
        "price_h2": "Prix",
        "price_intro": "Scrollcast fonctionne avec un abonnement Scrollcast Pro. Choisissez selon la fréquence à laquelle vous filmez.",
        "plans": ["Hebdomadaire", "Mensuel", "Annuel"],
        "per": ["par semaine", "par mois", "par an"],
        "trial": "Essai gratuit de 7 jours",
        "best": "Le plus avantageux",
        "price_note": ("Prix en dollars américains ; l’App Store et Google Play affichent le prix dans votre devise "
                       "(au Canada, 49,99 $ CA par an dans l’App Store). L’abonnement se renouvelle automatiquement, "
                       "sauf si vous l’annulez au moins 24 heures avant la fin de la période en cours, dans votre "
                       "compte App Store ou Google Play. Chaque boutique vend son propre abonnement."),
        "faq_h2": "Questions",
        "faq": [
            ("Qu’est-ce que Scrollcast ?",
             "Scrollcast est une app de téléprompteur pour iPhone et Android créée par Applications John Maibwe (AJM), au "
             "Québec. Elle affiche votre texte juste sous la caméra avant pendant que vous filmez : vous lisez "
             "en regardant l’objectif."),
            ("Comment lire un texte en regardant la caméra sur iPhone ?",
             "Ouvrez votre texte dans Scrollcast et lancez l’enregistrement. Le texte défile juste sous la "
             "caméra avant, donc vos yeux restent près de l’objectif. Réglez la vitesse, mettez en pause d’un "
             "toucher ou activez « Suivre ma voix » pour que le texte suive ce que vous dites."),
            ("Scrollcast est-elle gratuite ?",
             "Le téléchargement est gratuit, mais l’app demande un abonnement Scrollcast Pro : 4,99 $ US par "
             "semaine, 7,99 $ US par mois ou 39,99 $ US par an, dans l’App Store comme sur Google Play. Le forfait "
             "annuel commence par un essai gratuit de 7 jours."),
            ("Scrollcast existe-t-elle sur Android ?",
             "Oui. Scrollcast est sur Google Play, pour les téléphones et les tablettes avec Android 10 ou plus récent : "
             "le texte sous l’objectif, « Suivre ma voix » (bêta, Android 13 ou plus récent), la répétition sans "
             "caméra, le miroir, le téléphone couché, et l’import de fichiers Word et texte (PDF sur les versions "
             "récentes d’Android). Les sous-titres, la coupe et l’assistant d’écriture sont seulement sur iPhone "
             "pour l’instant."),
            ("Le texte peut-il suivre ma voix ?",
             "Oui. « Suivre ma voix » (bêta) fait avancer le texte quand vous parlez et l’arrête quand vous "
             "faites une pause. La reconnaissance se fait sur votre téléphone. Si votre langue n’est pas "
             "disponible hors ligne, le texte défile à vitesse fixe."),
            ("Mes textes et mes vidéos restent-ils privés ?",
             "Oui. Scrollcast n’a ni compte, ni publicité, ni pistage. Vos scripts et vos vidéos restent sur "
             "votre téléphone, et l’app fonctionne hors ligne."),
            ("Quels iPhone sont compatibles ?",
             "Tout iPhone sous iOS 17 ou plus récent. Le cadrage automatique demande un iPhone compatible, et "
             "l’assistant d’écriture demande Apple Intelligence sous iOS 26 ou plus récent."),
            ("Puis-je ajouter des sous-titres à ma vidéo ?",
             "Oui, sur iPhone. Scrollcast crée les sous-titres sur votre téléphone, alignés sur votre texte. Vous pouvez les "
             "modifier et les incruster dans la vidéo, en format vertical, carré, 4:5 ou 16:9."),
            ("Puis-je utiliser une télécommande Bluetooth ou un clavier ?",
             "Oui. Espace met le texte en pause, les flèches passent à la phrase précédente ou suivante, et "
             "Retour lance ou arrête l’enregistrement."),
            ("En quelles langues Scrollcast est-elle offerte ?",
             "L’app est offerte en 10 langues : anglais, français, espagnol, portugais, arabe, hindi, bengali, "
             "ourdou, russe et chinois simplifié."),
            ("Comment annuler mon abonnement ?",
             "Sur iPhone, ouvrez Réglages, touchez votre nom, puis Abonnements, puis Scrollcast Pro. Sur Android, "
             "ouvrez Google Play, touchez votre photo de profil, puis Paiements et abonnements. Annulez au moins "
             "24 heures avant la date de renouvellement."),
            ("Scrollcast s’appelait-elle PromptCam ?",
             "Oui. Scrollcast a d’abord été publiée sous le nom PromptCam (TELEPromptCam Pro), puis renommée "
             "Scrollcast en novembre 2026. C’est la même app, du même développeur."),
        ],
        "cta_h2": "Regardez l’objectif. Pas vos notes.",
        "cta_p": "Essayez Scrollcast gratuitement pendant 7 jours avec le forfait annuel.",
        "made": "Scrollcast est conçue au Québec par",
        "support": "Assistance", "privacy": "Confidentialité", "contact": "Contact",
        "support_href": COMPANY + "/promptcam/support.html", "privacy_href": COMPANY + "/promptcam/confidentialite.html",
        "updated": "Page mise à jour le 29 décembre 2026 · Version iPhone : 2.0.3 · Version Android : 1.0.0.",
        "trademark": ("Apple, iPhone, Apple Intelligence et App Store sont des marques d’Apple Inc. Android et Google "
                      "Play sont des marques de Google LLC."),
        "breadcrumb_home": "Accueil",
        "category": "Téléprompteur",
    },
}


def e(s: str) -> str:
    return html.escape(s, quote=True)


def jsonld(t: dict) -> str:
    url = SITE + t["path"]
    app_id = SITE + "/#app"
    plans_en = ["Weekly", "Monthly", "Yearly"]
    offers = []
    for (price, period), name in zip(PRICES, plans_en):
        offers.append({"@type": "Offer", "name": f"Scrollcast Pro — {name}", "price": price,
                       "priceCurrency": "USD", "url": APP_STORE,
                       "priceSpecification": {"@type": "UnitPriceSpecification", "price": price,
                                              "priceCurrency": "USD", "billingDuration": period}})
    graph = [
        {"@type": "Organization", "@id": COMPANY + "/#organization", "name": "Applications John Maibwe",
         "alternateName": "AJM", "url": COMPANY + "/", "logo": COMPANY + "/assets/ajm-icon-512.png",
         "email": "john@johnmaibwe.com"},
        {"@type": "WebSite", "@id": SITE + "/#website", "name": "Scrollcast", "url": SITE + "/",
         "inLanguage": ["en", "fr-CA"], "publisher": {"@id": COMPANY + "/#organization"}},
        {"@type": "MobileApplication", "@id": app_id, "name": "Scrollcast: Teleprompter",
         "alternateName": ["Scrollcast", "PromptCam", "TELEPromptCam Pro"],
         "description": T["en"]["lead"], "url": SITE + "/",
         "applicationCategory": "MultimediaApplication", "applicationSubCategory": "Teleprompter",
         "operatingSystem": "iOS 17.0 or later, Android 10 or later", "softwareVersion": VERSION,
         "downloadUrl": [APP_STORE, GOOGLE_PLAY], "installUrl": [APP_STORE, GOOGLE_PLAY], "sameAs": [APP_STORE, GOOGLE_PLAY],
         "image": SITE + ASSETS + "/icon-512.png",
         "screenshot": [SITE + ASSETS + f"/{s}.webp" for s in SHOTS],
         "inLanguage": LANGUAGES, "isAccessibleForFree": False, "offers": offers,
         "publisher": {"@id": COMPANY + "/#organization"}, "author": {"@id": COMPANY + "/#organization"}},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": t["title"],
         "description": t["description"], "inLanguage": t["lang"], "dateModified": UPDATED_ISO,
         "about": {"@id": app_id}, "isPartOf": {"@id": SITE + "/#website"},
         "breadcrumb": {"@id": url + "#breadcrumb"}, "primaryImageOfPage": SITE + ASSETS + "/" + t["og_image"]},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["breadcrumb_home"], "item": t["home"]},
            {"@type": "ListItem", "position": 2, "name": "Scrollcast", "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in t["faq"]]},
    ]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return data.replace("</", "<\\/")


def play(place: str) -> str:
    """Google Play link that says where the visit comes from, as on johnmaibwe.com (tools/applications/build.py)."""
    origin = f"utm_source=scrollcast.johnmaibwe.com&utm_medium=site&utm_campaign={place}"
    return f"{GOOGLE_PLAY}&{origin}&referrer={quote(origin)}"


def store_buttons(t: dict, place: str) -> str:
    return (f'<div class="stores"><a class="btn" href="{APP_STORE}" rel="noopener">{APPLE_SVG}'
            f'<span><small>{e(t["btn_small"])}</small>{e(t["btn_big"])}</span></a>'
            f'<a class="btn" href="{e(play(place))}" rel="noopener">{PLAY_SVG}'
            f'<span><small>{e(t["play_small"])}</small>Google Play</span></a></div>')


def alternates(paths: dict) -> dict:
    """The address of the page for each language, and for visitors of any other one. Languages alone:
    announced as « fr-CA », a French page is not the one Google shows in France or in Kinshasa."""
    return {**{code: SITE + path for code, path in paths.items()}, "x-default": SITE + paths["en"]}


def head(t: dict, path: str, paths: dict, ld: str, extra: str = "") -> str:
    """The <head> of every page. t: title, description, og_title, og_image, og_locale."""
    url = SITE + path
    links = "\n".join(f'  <link rel="alternate" hreflang="{code}" href="{to}">' for code, to in alternates(paths).items())
    other = f'\n  <meta property="og:locale:alternate" content="{t["og_alt"]}">' if "og_alt" in t else ""
    og_title = t.get("og_title", t["title"])
    return f"""<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(t['title'])}</title>
  <meta name="description" content="{e(t['description'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#05070d">
  <meta name="msvalidate.01" content="{BING_VERIFY}">
  <meta name="apple-itunes-app" content="app-id={APP_ID}">
  <link rel="canonical" href="{url}">
{links}
  <link rel="icon" href="/favicon.png" type="image/png" sizes="96x96">
  <link rel="apple-touch-icon" href="{ASSETS}/icon-512.png">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Scrollcast">
  <meta property="og:locale" content="{t['og_locale']}">{other}
  <meta property="og:title" content="{e(og_title)}">
  <meta property="og:description" content="{e(t['description'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}{ASSETS}/{t['og_image']}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(og_title)}">
  <meta name="twitter:description" content="{e(t['description'])}">
  <meta name="twitter:image" content="{SITE}{ASSETS}/{t['og_image']}">
  <link rel="stylesheet" href="{ASSETS}/scrollcast.css">{extra}
  <script type="application/ld+json">
{ld}
  </script>
</head>"""


def page(code: str) -> str:
    t = T[code]
    steps = "\n".join(f'          <li class="card"><h3>{e(h)}</h3><p>{e(p)}</p></li>' for h, p in t["steps"])
    feats = []
    for h, tag, items in t["features"]:
        tag_html = f'<span class="tag">{e(tag)}</span>' if tag else ""
        li = "".join(f"<li>{e(i)}</li>" for i in items)
        feats.append(f'          <article class="card"><h3>{e(h)}{tag_html}</h3><ul>{li}</ul></article>')
    gallery = "\n".join(
        f'          <figure><img src="{ASSETS}/{f}.webp" width="600" height="1304" alt="{e(alt)}" loading="lazy" '
        f'decoding="async"><figcaption>{e(cap)}</figcaption></figure>' for f, cap, alt in t["gallery"])
    who = "\n".join(f"          <li><strong>{e(h)}</strong> — {e(p)}</li>" for h, p in t["who"])
    prices = []
    for i, (plan, per) in enumerate(zip(t["plans"], t["per"])):
        price = PRICES[i][0]
        amount = f"{price.replace('.', ',')} $ US" if code == "fr" else f"${price}"
        best = i == 2
        extra = f'<p><strong>{e(t["trial"])}</strong> · {e(t["best"])}</p>' if best else "<p>&nbsp;</p>"
        prices.append(f'          <div class="card price{" best" if best else ""}"><h3>{e(plan)}</h3>'
                      f'<p class="amount">{e(amount)}</p><p>{e(per)}</p>{extra}</div>')
    faq = "\n".join(f"          <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])
    facts = "".join(f"<li>{e(f)}</li>" for f in t["facts"])
    return f"""<!doctype html>
<html lang="{t['lang']}">
{head(t, t['path'], {c: T[c]['path'] for c in T}, jsonld(t))}
<body>
  <a class="sr-only" href="#main">{e(t['skip'])}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{t['home']}" aria-label="{e(t['brand_label'])}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
      <nav aria-label="Scrollcast">
        <a href="{t['other_path']}" hreflang="{t['other_hreflang']}" lang="{t['other_hreflang']}">{e(t['other_label'])}</a>
        <a class="shop" href="{APP_STORE}" rel="noopener">{e(t['nav_store'])}</a>
        <a class="shop" href="{e(play("nav"))}" rel="noopener">Google Play</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero" aria-labelledby="h1">
      <div class="wrap">
        <div>
          <div class="app-id">
            <img src="{ASSETS}/icon-512.webp" width="64" height="64" alt="">
            <p><strong>Scrollcast</strong><span>{e(t['app_line'])}</span></p>
          </div>
          <h1 id="h1">{e(t['h1'])}</h1>
          <p class="lead">{e(t['lead'])}</p>
          {store_buttons(t, "top")}
          <p class="trial"><a href="{PROMPTER[code]['tool_path']}">{e(PROMPTER[code]['link'])}</a></p>
          <ul class="facts" role="list">{facts}</ul>
        </div>
        <figure class="hero-shot"><img src="{ASSETS}/01-prompter.webp" width="600" height="1304" alt="{e(t['hero_alt'])}" fetchpriority="high"></figure>
      </div>
    </section>

    <section aria-labelledby="how">
      <div class="wrap">
        <h2 id="how">{e(t['how_h2'])}</h2>
        <p class="intro">{e(t['how_intro'])}</p>
        <ol class="steps">
{steps}
        </ol>
      </div>
    </section>

    <section aria-labelledby="features">
      <div class="wrap">
        <h2 id="features">{e(t['feat_h2'])}</h2>
        <p class="intro">{e(t['feat_intro'])}</p>
        <div class="grid">
{chr(10).join(feats)}
        </div>
        <p class="note">{e(t['remote'])}</p>
        <p class="note">{e(t['android_note'])}</p>
      </div>
    </section>

    <section aria-labelledby="gallery">
      <div class="wrap">
        <h2 id="gallery">{e(t['gallery_h2'])}</h2>
        <div class="gallery">
{gallery}
        </div>
      </div>
    </section>

    <section aria-labelledby="who">
      <div class="wrap">
        <h2 id="who">{e(t['who_h2'])}</h2>
        <ul class="audience" role="list">
{who}
        </ul>
      </div>
    </section>

    <section aria-labelledby="price">
      <div class="wrap">
        <h2 id="price">{e(t['price_h2'])}</h2>
        <p class="intro">{e(t['price_intro'])}</p>
        <div class="prices">
{chr(10).join(prices)}
        </div>
        <p class="note">{e(t['price_note'])}</p>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
        <h2 id="faq">{e(t['faq_h2'])}</h2>
{faq}
        </div>
      </div>
    </section>

    <section class="cta" aria-labelledby="cta">
      <div class="wrap">
        <div class="cta-box">
        <h2 id="cta">{e(t['cta_h2'])}</h2>
        <p>{e(t['cta_p'])}</p>
        {store_buttons(t, "end")}
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <p>{e(t['made'])} <a href="{t['home']}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="Scrollcast">
        <a href="{t['support_href']}">{e(t['support'])}</a>
        <a href="{t['privacy_href']}">{e(t['privacy'])}</a>
        <a href="mailto:john@johnmaibwe.com">{e(t['contact'])}</a>
        <a href="{t['other_path']}" hreflang="{t['other_hreflang']}" lang="{t['other_hreflang']}">{e(t['other_label'])}</a>
      </nav>
      <p>{e(t['updated'])}</p>
      <p>{e(t['trademark'])}</p>
    </div>
  </footer>
</body>
</html>
"""


# ---------- Online teleprompter ----------

ICONS = {  # 24 × 24, drawn with lines
    "play": '<path d="M8 5v14l11-7z" fill="currentColor"/>',
    "pause": '<path d="M8 5v14M16 5v14" stroke-width="4"/>',
    "flip": '<path d="M12 3v18M9 7 4 17h5zM15 7l5 10h-5z"/>',
    "restart": '<path d="M4 11a8 8 0 1 1 2.3 6.7M4 5v6h6"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
}


def icon(name: str, css: str = "icon") -> str:
    return (f'<svg class="{css}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def prompter(code: str) -> str:
    """The page of the online teleprompter. Shared texts (footer, store buttons) come from T when it speaks the language."""
    t = {**T.get(code, {}), **PROMPTER[code]}
    t.pop("og_title", None), t.pop("og_alt", None)
    u, paths = t["ui"], {c: PROMPTER[c]["tool_path"] for c in PROMPTER}
    url = SITE + t["tool_path"]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "@id": url + "#tool", "name": t["h1"], "url": url, "description": t["description"],
         "applicationCategory": "MultimediaApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
         "isAccessibleForFree": True, "inLanguage": t["lang"],
         "publisher": {"@type": "Organization", "@id": COMPANY + "/#organization", "name": "Applications John Maibwe", "url": COMPANY + "/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Scrollcast", "item": SITE + t["path"]},
            {"@type": "ListItem", "position": 2, "name": t["h1"], "item": url}]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
    ]}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    nav = "".join(f'<a href="{to}" hreflang="{c}" lang="{c}">{c.upper()}</a>' for c, to in paths.items() if c != code)
    steps = "".join(f'\n          <li class="card"><h3>{e(h)}</h3><p>{e(p)}</p></li>' for h, p in t["steps"])
    faq = "".join(f"\n          <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])

    def slider(name: str, low: int, high: int, by: int) -> str:
        return (f'<label>{e(u[name])} <b id="{name}-now"></b>'
                f'<input type="range" id="{name}" min="{low}" max="{high}" step="{by}"></label>')

    def button(ident: str, content: str) -> str:
        return f'<button type="button" id="{ident}" aria-label="{e(u[ident])}">{content}</button>'

    files = (f'\n  <link rel="stylesheet" href="{ASSETS}/prompter.css">'
             f'\n  <script src="{ASSETS}/prompter.js" defer></script>')
    said = json.dumps({k: u[k] for k in ("count", "unit", "left", "play", "pause")}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{t['lang']}">
{head(t, t['tool_path'], paths, ld, files)}
<body>
  <a class="sr-only" href="#main">{e(t['skip'])}</a>
  <header class="top">
    <div class="wrap">
      <a class="brand" href="{t['home']}" aria-label="{e(t['brand_label'])}">
        <img src="/assets/ajm-icon.svg" alt="" width="34" height="34">
        <span><small>APPLICATIONS</small><b>JOHN MAIBWE</b></span>
      </a>
      <nav aria-label="Scrollcast">{nav}</nav>
    </div>
  </header>

  <main id="main">
    <section class="tool" aria-labelledby="h1">
      <div class="wrap">
        <p class="trail"><a href="{t['path']}">Scrollcast</a></p>
        <h1 id="h1">{e(t['h1'])}</h1>
        <p class="lead">{e(t['lead'])}</p>
        <div class="panel">
          <label class="sr-only" for="script">{e(u['text'])}</label>
          <textarea id="script" dir="auto" autocomplete="off" spellcheck="false">{e(t['sample'])}</textarea>
          <p id="count" role="status"></p>
          <div class="sliders">
            {slider("speed", 60, 260, 10)}
            {slider("size", 4, 18, 1)}
            {slider("width", 40, 100, 5)}
          </div>
          <div class="checks">
            <label><input type="checkbox" id="mirror"> {e(u['mirror'])}</label>
            <label><input type="checkbox" id="countdown"> {e(u['countdown'])}</label>
          </div>
          <button type="button" class="btn" id="start">{e(u['start'])}</button>
          <p class="keys">{e(u['keys'])}</p>
        </div>
        <div class="next">
          <img src="{ASSETS}/icon-512.webp" width="64" height="64" alt="">
          <p><strong>{e(t['next'])}</strong>{e(t['next_text'])}</p>
          {store_buttons(t, "prompter")}
        </div>
      </div>
    </section>

    <section aria-labelledby="how">
      <div class="wrap">
        <h2 id="how">{e(t['how_h2'])}</h2>
        <ol class="steps">{steps}
        </ol>
      </div>
    </section>

    <section aria-labelledby="faq">
      <div class="wrap">
        <div class="faq">
          <h2 id="faq">{e(t['faq_h2'])}</h2>{faq}
        </div>
      </div>
    </section>
  </main>

  <dialog id="stage" tabindex="-1" aria-label="{e(u['stage'])}">
    <div id="pane"><div id="scroll" dir="auto"></div></div>
    <p id="count3" hidden></p>
    <div id="bar">
      {button("play", icon("play", "to-play") + icon("pause", "to-pause"))}
      {button("slower", "−")}
      <span id="speed-stage"></span>
      {button("faster", "+")}
      {button("smaller", "A−")}
      {button("larger", "A+")}
      {button("flip", icon("flip"))}
      {button("restart", icon("restart"))}
      {button("close", icon("close"))}
      <p id="left"></p>
    </div>
    <progress id="progress" max="1" value="0" aria-hidden="true"></progress>
  </dialog>
  <script type="application/json" id="ui">{said}</script>

  <footer>
    <div class="wrap">
      <p>{e(t['made'])} <a href="{t['home']}">Applications John Maibwe (AJM)</a>.</p>
      <nav aria-label="{e(t['contact'])}">
        <a href="{t['support_href']}">{e(t['support'])}</a>
        <a href="{t['privacy_href']}">{e(t['privacy'])}</a>
        <a href="mailto:john@johnmaibwe.com">{e(t['contact'])}</a>
      </nav>
      <p>{e(t['trademark'])}</p>
    </div>
  </footer>
</body>
</html>
"""


def main() -> None:
    for code, out in (("en", PUBLIC / "index.html"), ("fr", PUBLIC / "fr" / "index.html")):
        text = page(code)
        # The structured data must parse, and every FAQ entry must be visible on the page.
        start = text.index('<script type="application/ld+json">') + len('<script type="application/ld+json">')
        json.loads(text[start:text.index("</script>", start)])
        for q, _ in T[code]["faq"]:
            assert f"<summary>{e(q)}</summary>" in text, q
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"{out.relative_to(REPO)}  {len(text.encode()) // 1024} KB")
    for code in PROMPTER:
        out = PUBLIC / PROMPTER[code]["tool_path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(prompter(code), encoding="utf-8")
        print(f"{out.relative_to(REPO)}")
    urls = ""
    for paths in ({c: T[c]["path"] for c in T}, {c: PROMPTER[c]["tool_path"] for c in PROMPTER}):
        links = "".join(f'    <xhtml:link rel="alternate" hreflang="{code}" href="{to}"/>\n' for code, to in alternates(paths).items())
        urls += "".join(f"  <url>\n    <loc>{SITE + to}</loc>\n    <lastmod>{UPDATED_ISO}</lastmod>\n{links}  </url>\n" for to in paths.values())
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n', encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    main()
