"""Signale les pages nouvelles ou modifiées aux moteurs de recherche, par IndexNow.

    python3 tools/indexnow.py                 # pages modifiées depuis 7 jours
    python3 tools/indexnow.py <commit>        # pages nouvelles ou modifiées depuis ce commit
    python3 tools/indexnow.py --essai [...]   # affiche la liste sans rien envoyer

Bing, Yandex, Seznam, Naver, Amazon et Yep se partagent ce signal ; Google ne
l'utilise pas. Les dates viennent de public/sitemap.xml : une page dont la date
ne change pas n'est pas signalée. La clé n'est pas un secret : elle prouve que
le site est à nous parce qu'il la publie, dans public/<clé>.txt.
"""

import datetime
import json
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

SITE = "johnmaibwe.com"
CLE = "087b68d48bd1bc5c48e72230e1756a20"
RACINE = pathlib.Path(__file__).resolve().parent.parent
PLAN = "public/sitemap.xml"


def pages(plan: str) -> dict[str, str]:
    """Adresse et date de chaque page du plan du site."""
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return {u.findtext("s:loc", "", ns): u.findtext("s:lastmod", "", ns) for u in ET.fromstring(plan).findall("s:url", ns)}


def ancien(commit: str, fichier: str) -> str | None:
    """Le fichier tel qu'il était à ce commit, ou None."""
    lu = subprocess.run(["git", "show", f"{commit}:{fichier}"], cwd=RACINE, capture_output=True, text=True)
    return lu.stdout if lu.returncode == 0 else None


def a_signaler(plan: str, commit: str | None) -> list[str]:
    avant = ancien(commit, PLAN) if commit and ancien(commit, f"public/{CLE}.txt") else None
    if avant is None:  # premier envoi : les pages récentes
        limite = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        return [page for page, date in pages(plan).items() if date >= limite]
    dates = pages(avant)
    return [page for page, date in pages(plan).items() if dates.get(page) != date]


def lire(chemin: str) -> str:
    try:
        with urllib.request.urlopen(f"https://{SITE}/{chemin}", timeout=20) as reponse:
            return reponse.read().decode("utf8")
    except urllib.error.URLError:
        return ""


def attendre_mise_en_ligne(plan: str, minutes: int = 15) -> None:
    """Attend que le site en ligne soit celui de ce dépôt : une page absente serait mal notée."""
    for _ in range(minutes * 3):
        if lire("sitemap.xml") == plan and lire(f"{CLE}.txt").strip() == CLE:
            return
        time.sleep(20)
    sys.exit(f"Le site n'est pas à jour après {minutes} minutes : rien n'a été signalé.")


def envoyer(liste: list[str]) -> None:
    corps = json.dumps({"host": SITE, "key": CLE, "urlList": liste}).encode()
    demande = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=corps, headers={"Content-Type": "application/json; charset=utf-8"}
    )
    try:
        with urllib.request.urlopen(demande, timeout=30) as reponse:
            print(f"{len(liste)} pages signalées (réponse {reponse.status}).")
    except urllib.error.HTTPError as erreur:
        sys.exit(f"Refusé par IndexNow ({erreur.code}) : {erreur.read().decode('utf8', 'replace')[:300]}")


if __name__ == "__main__":
    arguments = [a for a in sys.argv[1:] if a != "--essai"]
    plan = (RACINE / PLAN).read_text(encoding="utf8")
    liste = a_signaler(plan, arguments[0] if arguments else None)
    print("\n".join(liste) or "Aucune page nouvelle ou modifiée.")
    if liste and "--essai" not in sys.argv:
        attendre_mise_en_ligne(plan)
        envoyer(liste)
