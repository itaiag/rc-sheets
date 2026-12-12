"""Search engines and visitor counts.

head() gives every page its canonical address, Open Graph tags (the preview card when a link is shared in
WhatsApp, Facebook, Discord …) and, on the home page, structured data naming the site. finish() (called by
make_sheets.main() before the service worker is written) fills the same tags into the printable sheets, which are
built without knowing their own file name, and writes sitemap.xml. No robots.txt: crawlers read it only at the
host root (itaiag.github.io/robots.txt), never in /rc-sheets/, so the sitemap is submitted in Search Console.

Analytics are off until an ID is set below: GA_ID for Google Analytics 4 ("G-…"), GSC_TOKEN for the Google Search
Console meta tag (the "content" of <meta name="google-site-verification">).
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://itaiag.github.io/rc-sheets/"
NAME = "אוגדן הכללים"
IMAGE = "icons/icon-512.png"
MARK = "<!--seo-->"   # left in a sheet's <head> by make_sheets.document(), replaced by finish()

GA_ID = "G-3YTMEJ1TJV"        # Google Analytics 4 measurement ID, e.g. "G-ABC123XYZ"; empty = no analytics
GSC_TOKEN = "ML8ktQFFgv8Kx_rxIlQ2h6-WRVoWgb5MCzliiCsnUTU"    # Google Search Console verification token; empty = no tag


def url(path):
    return SITE if path == "index.html" else SITE + path


def plain(text):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", text)).strip()


def analytics():
    if not GA_ID:
        return ""
    # Off on pages opened from disk and on the local test server, so only real visits are counted.
    return f"""<script>(function () {{
  if (location.hostname !== "itaiag.github.io") return;
  var s = document.createElement("script");
  s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id={GA_ID}";
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () {{ dataLayer.push(arguments); }};
  gtag("js", new Date());
  gtag("config", "{GA_ID}");
}})();</script>"""


def head(path, title, description):
    """The <head> tags for one page. path is from the site root ("index.html", "ref/monsters.html")."""
    t, d, u = html.escape(title), html.escape(plain(description)), url(path)
    out = [f'<link rel="canonical" href="{u}">',
           '<meta property="og:type" content="website">',
           f'<meta property="og:site_name" content="{NAME}">',
           '<meta property="og:locale" content="he_IL">',
           f'<meta property="og:title" content="{t}">',
           f'<meta property="og:description" content="{d}">',
           f'<meta property="og:url" content="{u}">',
           f'<meta property="og:image" content="{SITE}{IMAGE}">',
           '<meta name="twitter:card" content="summary">']
    if path == "index.html":
        if GSC_TOKEN:
            out.append(f'<meta name="google-site-verification" content="{GSC_TOKEN}">')
        data = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME,
                "alternateName": ["Rules Cyclopedia בעברית", "D&D Rules Cyclopedia Hebrew"],
                "url": SITE, "inLanguage": "he"}
        out.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>")
    a = analytics()
    if a:
        out.append(a)
    return "\n".join(out)


def pages():
    """Every page, as paths from the root: the home page first."""
    return ["index.html"] + [f"{d}/{p.name}" for d in ("ref", "sheets") for p in sorted((HERE / d).glob("*.html"))]


def finish(rows):
    """rows: (path from root, name, English, description, …) of the sheets, as on the home page; a row of two is
    an ascending AC copy (path, class name)."""
    info = {}
    for r in rows:
        if len(r) == 2:
            info[r[0]] = f"דף דמות {r[1]} להדפסה, עם דרג״ש עולה ותוסף התקפה במקום THAC0."
        else:
            info[r[0]] = f"{plain(r[3])} דף להדפסה (A4) לאוגדן הכללים."
    for path in pages():
        if not path.startswith("sheets/"):
            continue
        f = HERE / path
        text = f.read_text("utf-8")
        if MARK not in text:
            continue
        title = re.search(r"<title>([^<]*)</title>", text).group(1)
        desc = info.get(path) or f"{title.split(' · ')[0]}: דף להדפסה (A4) לאוגדן הכללים, חוקי המבוכים והדרקונים בעברית."
        tags = f'<meta name="description" content="{html.escape(plain(desc))}">\n' + head(path, html.unescape(title), desc)
        f.write_text(text.replace(MARK, tags), encoding="utf-8", newline="\n")
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{url(p)}</loc></url>" for p in pages()]
    sitemap.append("</urlset>")
    (HERE / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote sitemap.xml ({len(pages())} pages)")
