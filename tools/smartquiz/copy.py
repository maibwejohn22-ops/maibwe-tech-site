#!/usr/bin/env python3
"""The pages of SmartQUIZ Country PRO. They are built in the game's own repository (node tools/build-site.mjs); this puts them here and lists them in the plan of the site.

    python3 tools/smartquiz/copy.py <the game>/site/smartquiz-country [2026-12-30]

The date is the day the pages go online.
"""
import datetime
import re
import shutil
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[2] / "public"
HOME = "https://johnmaibwe.com/smartquiz-country/"


def main(source: str, day: str = datetime.date.today().isoformat()) -> None:
    here = PUBLIC / "smartquiz-country"
    if not (Path(source) / "jeu.js").exists():
        sys.exit(f"No game in {source}")
    shutil.rmtree(here)
    shutil.copytree(source, here)
    # The order and the codes of the languages are those of the shared page.
    links = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', (here / "index.html").read_text(encoding="utf-8")))
    others = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{to}"/>' for lg, to in links.items())
    assert links["x-default"] == HOME and all((here / to.removeprefix(HOME) / "index.html").exists() for to in links.values())
    rows = "".join(f"  <url><loc>{to}</loc><lastmod>{day}</lastmod><priority>0.8</priority>{others}</url>\n" for to in [HOME, *(to for lg, to in links.items() if lg != "x-default")])
    plan = PUBLIC / "sitemap.xml"
    x = plan.read_text(encoding="utf-8")
    x, n = re.subn(r"  <!-- smartquiz: start -->\n.*?  <!-- smartquiz: end -->\n", "", x, flags=re.S)
    if not n:
        x, n = re.subn(rf"  <url><loc>{re.escape(HOME)}</loc>.*?</url>\n", "", x)
    mark = "  <!-- applications: start -->\n"
    assert n == 1 and x.count(mark) == 1
    plan.write_text(x.replace(mark, f"  <!-- smartquiz: start -->\n{rows}  <!-- smartquiz: end -->\n{mark}"), encoding="utf-8")
    print(f"{len(links) - 1} languages, {day}")


main(*sys.argv[1:])
