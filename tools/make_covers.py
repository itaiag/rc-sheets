"""Render the Gazetteers' covers, small, for their summary pages: images/covers/gaz<n>.jpg, 360 px wide.

Run by hand when a Gazetteer page is added: python tools/make_covers.py  (needs the owner's Drive folder,
tools/book.py GAZ_DIR). The images are committed; make_sheets.py does not rebuild them, and reference.gaz_cover()
reads their sizes. The cover is the PDF's first page in every scan (GAZ1-GAZ12). Like the home page's cover they
only name the book (see README, "Images and rights"): keep them small.
"""
import io
import pathlib
import sys

import pymupdf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from book import GAZ_DIR  # noqa: E402

OUT = ROOT / "images" / "covers"
WIDTH = 360


def main(numbers):
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(GAZ_DIR.glob("GAZ*.pdf")):
        n = int(pdf.name[3:5])
        if numbers and n not in numbers:
            continue
        page = pymupdf.open(pdf)[0]
        zoom = 2 * WIDTH / page.rect.width       # render at twice the size, then scale down for a smooth image
        png = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("png")
        im = Image.open(io.BytesIO(png)).convert("RGB")
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        im.save(OUT / f"gaz{n}.jpg", quality=82, optimize=True, progressive=True)
        print(f"gaz{n}.jpg {im.size}")


if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
