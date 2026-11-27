"""One-time setup: self-host the fonts (no Google requests from visitors) and pull the chosen design's CSS
out of assets-src/design-source.html (Claude artifact "Piggy Dipper Classic Variations", button "Current").
Run:  python tools/setup_assets.py <path to Google fonts css>
"""
import re
import shutil
import sys
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
FONTS = SITE / "assets" / "fonts"
CSS = SITE / "assets" / "css"

# ---- fonts: keep only the "latin" block of each family, download the woff2 files ----
src = Path(sys.argv[1]).read_text(encoding="utf-8")
blocks = re.split(r"/\* ([a-z\-]+) \*/", src)
out = []
seen = {}
for i in range(1, len(blocks), 2):
    name, body = blocks[i], blocks[i + 1]
    if name != "latin":
        continue
    m = re.search(r"url\((https://[^)]+\.woff2)\)", body)
    url = m.group(1)
    if url not in seen:
        fn = f"{len(seen)+1:02d}-" + url.rsplit("/", 1)[1]
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        (FONTS / fn).write_bytes(urllib.request.urlopen(req).read())
        seen[url] = fn
    body = body.replace(url, "../fonts/" + seen[url])
    out.append(body.strip())
(CSS / "fonts.css").write_text("\n".join(out) + "\n", encoding="utf-8")
print("fonts:", len(seen), "files,", len(out), "faces")

# ---- design CSS: shared styles + Home 1 + inner pages ----
lines = (SITE / "assets-src" / "design-source.html").read_text(encoding="utf-8").split("\n")
def rng(a, b):  # 1-based inclusive
    return "\n".join(lines[a - 1:b])
css = rng(9, 170) + "\n" + rng(278, 370) + "\n"
(CSS / "design.css").write_text(css, encoding="utf-8")
print("design.css", len(css), "bytes")

# ---- images: copy the design's photos ----
img_src = SITE / "assets-src" / "img"
for p in img_src.iterdir():
    shutil.copy2(p, SITE / "assets" / "img" / p.name)
print("images copied")
