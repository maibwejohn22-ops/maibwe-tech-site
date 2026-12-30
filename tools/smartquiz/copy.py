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


def listed(page: Path) -> bool:
    """The live ranking is made to be shared: its pages say « noindex » and stay out of the plan."""
    return page.exists() and 'name="robots" content="noindex"' not in page.read_text(encoding="utf-8")


def main(source: str, day: str = datetime.date.today().isoformat()) -> None:
    here = PUBLIC / "smartquiz-country"
    if not (Path(source) / "jeu.js").exists():
        sys.exit(f"No game in {source}")
    shutil.rmtree(here)
    shutil.copytree(source, here)
    # Each page names its own translations: one page per language, and in some languages one per continent.
    done, rows, todo = set(), "", [HOME]
    while todo:
        page = todo.pop(0)
        if page in done:
            continue
        done.add(page)
        folder = here / page.removeprefix(HOME)
        links = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', (folder / "index.html").read_text(encoding="utf-8"))
        assert page in dict(links).values() and all((here / to.removeprefix(HOME) / "index.html").exists() for _, to in links), page
        others = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{to}"/>' for lg, to in links)
        rows += f"  <url><loc>{page}</loc><lastmod>{day}</lastmod><priority>{0.8 if page.count('/') < 6 else 0.6}</priority>{others}</url>\n"
        todo += [to for _, to in links] + [f"{page}{x.name}/" for x in sorted(folder.iterdir()) if page != HOME and listed(x / "index.html")]
    every = list(here.rglob("index.html"))
    assert len(done) == len([x for x in every if listed(x)])
    plan = PUBLIC / "sitemap.xml"
    x = plan.read_text(encoding="utf-8")
    x, n = re.subn(r"  <!-- smartquiz: start -->\n.*?  <!-- smartquiz: end -->\n", "", x, flags=re.S)
    if not n:
        x, n = re.subn(rf"  <url><loc>{re.escape(HOME)}</loc>.*?</url>\n", "", x)
    mark = "  <!-- applications: start -->\n"
    assert n == 1 and x.count(mark) == 1
    plan.write_text(x.replace(mark, f"  <!-- smartquiz: start -->\n{rows}  <!-- smartquiz: end -->\n{mark}"), encoding="utf-8")
    print(f"{len(done)} pages in the plan, {len(every) - len(done)} to share, {day}")


main(*sys.argv[1:])
