"""Render the app icons (icons/*.png) used by the web app manifest and the favicon.

Run once after changing the design: python tools/make_icons.py  (needs Playwright with Edge and a connection,
for the Assistant font). The PNGs are committed; make_sheets.py does not rebuild them.

The design: the site's paper colour, the letter א in the accent colour, a thin accent rule below it.
Maskable icons keep everything inside the middle 80% (Android crops them to a circle or a rounded square).
"""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "icons"

PAPER, ACCENT = "#fdfdfb", "#7b2a1c"

# (file, size in px, content scale: 1 = full icon, smaller = padded for masking)
ICONS = [
    ("icon-192.png", 192, 1.0),
    ("icon-512.png", 512, 1.0),
    ("icon-maskable-512.png", 512, 0.78),
    ("apple-touch-icon.png", 180, 0.92),  # iOS rounds the corners itself
    ("favicon-32.png", 32, 1.0),
]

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


if __name__ == "__main__":
    main()
