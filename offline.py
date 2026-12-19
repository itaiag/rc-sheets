"""Offline mode: a service worker (sw.js at the site root) that keeps the whole site on the device.

On the first visit it downloads every page, sheet and the search index in the background (about 2 MB compressed);
after that every page opens from the device, with or without a connection. The worker's file list carries a hash of
all the files, so any rebuild changes sw.js, the browser installs the new copy and drops the old one.
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
WORKER = "sw.js"


def register(root):
    """The <script> each page carries. root is the path from the page to the site root ("", "../").
    Pages opened from disk (file:) have no service worker. On the home page a line in the footer
    ([data-offline]) says when the site is ready to use offline."""
    return f"""<script>(function () {{
  if (!("serviceWorker" in navigator) || location.protocol === "file:") return;
  addEventListener("load", function () {{
    navigator.serviceWorker.register("{root}{WORKER}").catch(function () {{}});
  }});
  var line = document.querySelector("[data-offline]");
  if (line) navigator.serviceWorker.ready.then(function () {{ line.hidden = false; }});
}})();</script>"""


# The web app manifest: "Add to home screen" gives an icon that opens the site full-screen, starting at the home
# page. Icons are made by tools/make_icons.py: the app icons from the art of the Hebrew edition's cover (no logo),
# the favicon is our "א". Android draws its own splash screen from the icon, the name and background_color (a dark
# brown from the cover); iOS shows an image instead, one per screen size (SPLASH), the whole cover on that brown.
SPLASH_BG = "#2a1710"
# iOS startup images: (CSS width, CSS height, device pixel ratio, also landscape), portrait sizes.
SPLASH = [
    (320, 568, 2, False), (375, 667, 2, False), (414, 736, 3, False), (375, 812, 3, False), (414, 896, 2, False),
    (414, 896, 3, False), (390, 844, 3, False), (428, 926, 3, False), (393, 852, 3, False), (430, 932, 3, False),
    (402, 874, 3, False), (440, 956, 3, False),
    (768, 1024, 2, True), (744, 1133, 2, True), (810, 1080, 2, True), (820, 1180, 2, True), (834, 1194, 2, True),
    (1024, 1366, 2, True), (1032, 1376, 2, True),
]


def splash_images():
    """(file, media query) for every iOS startup image."""
    out = []
    for w, h, r, land in SPLASH:
        for o in ("portrait", "landscape") if land else ("portrait",):
            pw, ph = (w * r, h * r) if o == "portrait" else (h * r, w * r)
            out.append((f"icons/splash/{pw}x{ph}.jpg",
                        f"(device-width: {w}px) and (device-height: {h}px) and "
                        f"(-webkit-device-pixel-ratio: {r}) and (orientation: {o})"))
    return out


MANIFEST = "manifest.webmanifest"
ICONS = ["icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png",
         "icons/apple-touch-icon.png", "icons/favicon-32.png"]
MANIFEST_DATA = {
    "name": "אוגדן הכללים",
    "short_name": "אוגדן הכללים",
    "description": "חוקי המבוכים והדרקונים בעברית: ספר עזר ודפי רישום",
    "lang": "he",
    "dir": "rtl",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "background_color": SPLASH_BG,
    "theme_color": "#fdfdfb",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}


def head(root):
    """The <head> tags for the manifest, the icons and the browser bar colour (paper, light or dark)."""
    return (f'<link rel="manifest" href="{root}{MANIFEST}">\n'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{root}icons/favicon-32.png">\n'
            f'<link rel="apple-touch-icon" href="{root}icons/apple-touch-icon.png">\n'
            '<meta name="apple-mobile-web-app-title" content="אוגדן הכללים">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n'
            + "".join(f'<link rel="apple-touch-startup-image" media="{m}" href="{root}{f}">\n'
                      for f, m in splash_images()) +
            '<meta name="theme-color" media="(prefers-color-scheme: light)" content="#fdfdfb">\n'
            '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#141414">')


def files():
    """Every file the site serves, as paths from the root."""
    out = ["index.html", "search-index.js", MANIFEST, "images/cover-he.jpg"] + ICONS
    out += sorted(f"images/covers/{p.name}" for p in (HERE / "images" / "covers").glob("*.jpg"))
    out += sorted(f"images/art/{p.name}" for p in (HERE / "images" / "art").glob("*.webp"))
    for folder in ("ref", "sheets"):
        out += sorted(f"{folder}/{p.name}" for p in (HERE / folder).glob("*.html"))
    return out


# Cache first: pages come from the device at once. A page not in the cache (or a font) is fetched and kept.
# Navigations to the folder ("/rc-sheets/") are the home page. A query string (?q=) is ignored when matching.
WORKER_JS = r"""// Generated by offline.py: do not edit.
var VERSION = "rc-sheets-__VERSION__";
var FILES = __FILES__;
var FONTS = "rc-sheets-fonts";
var FONT_CSS = __FONT_CSS__;

// Google Fonts send CORS headers, so the stylesheets can be read for their font files. Best effort: a failure
// here leaves the fallback font offline but never stops the pages from being kept.
function keepFonts() {
  return caches.open(FONTS).then(function (c) {
    return Promise.all(FONT_CSS.map(function (u) {
      return c.match(u, { ignoreVary: true }).then(function (hit) {
        if (hit) return;
        return fetch(u, { mode: "cors" }).then(function (res) {
          if (!res.ok) return;
          return res.clone().text().then(function (css) {
            var fonts = (css.match(/url\((https:[^)]+)\)/g) || []).map(function (m) { return m.slice(4, -1); });
            return Promise.all([c.put(u, res)].concat(fonts.map(function (f) {
              return fetch(f, { mode: "cors" }).then(function (r) { if (r.ok) return c.put(f, r); });
            })));
          });
        });
      });
    })).catch(function () {});
  });
}

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) {
    return c.addAll(["./"].concat(FILES).map(function (f) { return new Request(f, { cache: "reload" }); }));
  }).then(keepFonts).then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== VERSION && k !== FONTS; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function keep(cacheName, req, res) {
  if (res && (res.ok || res.type === "opaque")) {
    var copy = res.clone();
    caches.open(cacheName).then(function (c) { c.put(req, copy); });
  }
  return res;
}

self.addEventListener("fetch", function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== "GET") return;
  if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") {
    e.respondWith(caches.match(req, { ignoreVary: true }).then(function (hit) {
      return hit || fetch(req).then(function (res) { return keep(FONTS, req, res); });
    }));
    return;
  }
  if (url.origin !== location.origin) return;
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) {
    return hit || fetch(req).then(function (res) { return keep(VERSION, req, res); }).catch(function (err) {
      if (req.mode === "navigate") return caches.match("index.html");
      throw err;
    });
  }));
});
"""


def js_list(items):
    return "[\n  " + ",\n  ".join(f'"{i}"' for i in items) + "\n]"


def write_worker():
    """Write the manifest, then sw.js (the manifest is one of the files it hashes)."""
    (HERE / MANIFEST).write_text(json.dumps(MANIFEST_DATA, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8", newline="\n")
    names = files()
    css = sorted({u for n in names if n.endswith(".html")
                  for u in re.findall(r'https://fonts\.googleapis\.com/css2[^"]*', (HERE / n).read_text("utf-8"))})
    h = hashlib.sha256()
    for name in names:
        h.update(name.encode())
        h.update((HERE / name).read_bytes())
    js = (WORKER_JS.replace("__VERSION__", h.hexdigest()[:12])
          .replace("__FONT_CSS__", js_list(css))
          .replace("__FILES__", js_list(names)))
    (HERE / WORKER).write_text(js, encoding="utf-8", newline="\n")
    print(f"wrote {WORKER} ({len(names)} files)")
