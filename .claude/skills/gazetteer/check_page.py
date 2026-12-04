"""Check a built Gazetteer page in Edge: JS errors, in-page anchors, links to other pages, screenshots, phone width.

    python .claude/skills/gazetteer/check_page.py glantri [section-id ...]

Screenshots go to tools/out/<page>-<n>-<id>.png: every top-level section by default, or the ids given. Open them
and look (reversed numbers, overflowing tables). A phone scrollWidth above 390 means something is too wide.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
name, ids = sys.argv[1], sys.argv[2:]
out = ROOT / "tools" / "out"
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1300, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "ref" / f"{name}.html").as_uri(), wait_until="load")
    print("JS errors:", errs or "none")
    bad = pg.evaluate("""() => [...document.querySelectorAll('main a[href^="#"]')]
        .map(a => a.getAttribute('href')).filter(h => h.length > 1 && !document.getElementById(h.slice(1)))""")
    print("bad in-page anchors:", bad or "none")
    links = pg.evaluate("""() => [...new Set([...document.querySelectorAll('main a[href]')]
        .map(a => a.getAttribute('href')).filter(h => !h.startsWith('#') && !h.startsWith('http')))]""")
    for h in links:
        f, _, anchor = h.partition("#")
        path = ROOT / "ref" / f
        if not path.exists():
            print("missing file:", h)
        elif anchor and f'id="{anchor}"' not in path.read_text(encoding="utf-8"):
            print("missing anchor:", h)
    print("checked", len(links), "links to other pages")
    if not ids:
        ids = pg.evaluate("() => [...document.querySelectorAll('main section[id], main h2[id]')].map(e => e.id)")
    for i, sid in enumerate(ids):
        pg.evaluate("id => document.getElementById(id) && document.getElementById(id).scrollIntoView()", sid)
        pg.screenshot(path=str(out / f"{name}-{i}-{sid}.png"))
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.screenshot(path=str(out / f"{name}-phone.png"))
    print("phone scrollWidth:", pg.evaluate("document.documentElement.scrollWidth"), "(should be 390)")
    b.close()
