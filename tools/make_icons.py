"""Render the app icons (icons/*.png), the favicon and the iOS startup images (icons/splash/*.jpg).

Run after changing the design: python tools/make_icons.py  (needs the Hebrew PDF in the repo root, which is
git-ignored, and Playwright with Edge and a connection, for the Assistant font of the favicon). The files are
committed; make_sheets.py does not rebuild them.

The app icons (home screen, Android's splash screen, iOS) are the painting of the Hebrew edition's cover, the dragon
and the knight, cut square between the title and the marks in the bottom corners, so no logo is in it (the owner's choice; see README, "Images and
rights"). The maskable icon is the same square at 90% on the splash brown, as Android crops it to a circle or a rounded
square. The favicon stays our design, the paper colour and the letter א in the
accent colour: at 32 px the painting is a smudge. The iOS startup images (offline.SPLASH) are the whole cover centred
on offline.SPLASH_BG; Android draws its own splash screen from the manifest.
"""
import pathlib
import sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "icons"

PAPER, ACCENT = "#fdfdfb", "#7b2a1c"

# The "א" icons (file, size in px, content scale: 1 = full icon, smaller = padded for masking).
ICONS = [
    ("favicon-32.png", 32, 1.0),
]
# The cover icons (file, size in px).
COVER_ICONS = [("icon-192.png", 192), ("icon-512.png", 512), ("icon-maskable-512.png", 512),
               ("apple-touch-icon.png", 180)]
# The square of the painting: left edge, top edge and side, as fractions of the cover's width, height and width.
# Below the title, and above the TSR and publisher's marks in the bottom corners.
ART = (0.02, 0.255, 0.76)


def cover():
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(ROOT / "אוגדן-הכללים.pdf")
    pix = doc[0].get_pixmap(dpi=300)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def cover_images():
    import offline
    from PIL import Image
    im = cover()
    w, h = im.size
    x, y = round(w * ART[0]), round(h * ART[1])
    art = im.crop((x, y, x + round(w * ART[2]), y + round(w * ART[2])))
    for name, s in COVER_ICONS:
        icon = art.resize((s, s), Image.LANCZOS)
        if "maskable" in name:  # Android may cut it to a circle: the painting at 90% on the splash brown
            icon = Image.new("RGB", (s, s), offline.SPLASH_BG)
            k = round(s * 0.9)
            icon.paste(art.resize((k, k), Image.LANCZOS), ((s - k) // 2, (s - k) // 2))
        # a 256-colour palette: a quarter of the size, and the service worker precaches the icons
        icon.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(OUT / name, optimize=True)
        print("wrote icons/" + name)
    (OUT / "splash").mkdir(exist_ok=True)
    for f, _ in offline.splash_images():
        pw, ph = map(int, pathlib.Path(f).stem.split("x"))
        k = min(pw * 0.86 / w, ph * 0.8 / h)
        c = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
        page = Image.new("RGB", (pw, ph), offline.SPLASH_BG)
        page.paste(c, ((pw - c.width) // 2, (ph - c.height) // 2))
        page.save(ROOT / f, quality=70, optimize=True, progressive=True, subsampling="4:2:0")
        print("wrote " + f)

HTML = """<!doctype html><html><head>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Assistant:wght@800&display=block">
<style>
html, body {{ margin:0; }}
.i {{ width:{s}px; height:{s}px; background:{paper}; display:flex; flex-direction:column; align-items:center;
      justify-content:center; font-family:Assistant; }}
.g {{ display:flex; flex-direction:column; align-items:center; transform:translateY({lift}px); }}
.a {{ color:{accent}; font-weight:800; font-size:{f}px; line-height:.9; }}
.r {{ width:{rw}px; height:{rh}px; background:{accent}; margin-top:{gap}px; }}
</style></head><body><div class="i"><div class="g"><div class="a">א</div>{rule}</div></div></body></html>"""


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        page = b.new_page()
        for name, s, k in ICONS:
            small = s < 64  # at favicon size the rule is noise; the letter alone, larger
            f = s * k * (0.86 if small else 0.68)
            rule = "" if small else '<div class="r"></div>'
            page.set_viewport_size({"width": s, "height": s})
            page.set_content(HTML.format(s=s, paper=PAPER, accent=ACCENT, f=round(f, 1),
                                         rw=round(s * k * 0.42), rh=max(1, round(s * k * 0.022)),
                                         gap=round(s * k * 0.05), rule=rule,
                                         lift=round(-s * k * (0.05 if small else 0.08), 1)), wait_until="load")
            page.evaluate("document.fonts.ready")
            page.locator(".i").screenshot(path=str(OUT / name))
            print("wrote icons/" + name)
        b.close()
    cover_images()


if __name__ == "__main__":
    main()
