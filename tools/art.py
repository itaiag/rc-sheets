"""Download the spot art in data/art.py from Wikimedia Commons and write images/art/<id>.webp (twice the shown width).

Run by hand when data/art.py changes: python tools/art.py [id ...]. The images are committed; make_sheets.py does
not rebuild them, and reference.page_art() reads their sizes. Commons rate-limits, so the script goes slowly.
"""
import io
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data"))
from art import ART, display_rem  # noqa: E402

OUT = ROOT / "images" / "art"
WIDTH = 512
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "rc-sheets-art/1.0"}


def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # 429: wait and try again
            print("  retry", k + 1, e)
            time.sleep(10 * (k + 1))
    raise SystemExit("could not fetch " + url)


def original(title):
    """URL of a reasonably large rendering (Commons scales on request; the originals can be huge)."""
    q = urllib.parse.urlencode(dict(action="query", prop="imageinfo", iiprop="url|size", iiurlwidth=2 * WIDTH,
                                    titles="File:" + title, format="json"))
    page = next(iter(json.loads(get(f"{API}?{q}"))["query"]["pages"].values()))
    info = page["imageinfo"][0]
    return info["thumburl"] if info["width"] > 2 * WIDTH else info["url"]


def main(ids):
    OUT.mkdir(parents=True, exist_ok=True)
    for page, key, title, crop, kind, alt, caption in ART:
        if ids and key not in ids:
            continue
        im = Image.open(io.BytesIO(get(original(title))))
        im = im.convert("L" if kind == "line" else "RGB")
        if crop:
            w, h = im.size
            im = im.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
        width = min(WIDTH, round(display_rem(*im.size) * 32))    # twice the shown size (1 rem = 16 px)
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(OUT / f"{key}.webp", quality=82, method=6)
        print(f"{key}.webp {im.size}")
        time.sleep(3)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
