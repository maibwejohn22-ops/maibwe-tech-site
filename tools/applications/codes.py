"""Codes to scan shown beside the Google Play buttons on wide screens (see « a code to scan » in
public/assets/applications/applications.css). Run again only for a new app or a new link:

    pip install segno && python3 tools/applications/codes.py

One SVG per app, about 6 KB, loaded only where it is shown. Version 6 for every app, so that each
point is exactly 3 pixels wide. Play Console counts these visits under utm_medium=qr.
"""
from pathlib import Path

import segno

APPS = ["zapio", "pianova", "lunavo", "kleara", "pagelo", "velvet"]
OUT = Path(__file__).resolve().parents[2] / "public/assets/applications/qr"


def path(matrix) -> str:
    """One rectangle per run of dark points in a row."""
    out = ""
    for y, row in enumerate(matrix):
        x = 0
        while x < len(row):
            start = x
            while x < len(row) and row[x]:
                x += 1
            if x > start:
                out += f"M{start} {y}h{x - start}v1h-{x - start}z"
            else:
                x += 1
    return out


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for app in APPS:
        link = f"https://play.google.com/store/apps/details?id=com.maibwetech.{app}&utm_source=johnmaibwe.com&utm_medium=qr"
        code = segno.make(link, version=6)
        size = len(code.matrix)
        (OUT / f"{app}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
            f'<path d="{path(code.matrix)}"/></svg>\n')
        print(app, size, code.error, link)
