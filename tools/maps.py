"""Hebrew labels on Thorfinn Tait's Gazetteer maps (Atlas of Mystara, CC BY-NC-SA 4.0). Run by hand; commit the output.

    python tools/maps.py ocr karameikos      # find the English labels -> data/map_labels/karameikos.tsv (overwrites!)
    python tools/maps.py build [karameikos]  # erase them, write the Hebrew -> images/maps/karameikos.webp
    python tools/maps.py todo karameikos     # labels with no Hebrew in data/maps.py
    python tools/maps.py regions known-world # the countries as clickable areas -> data/map_labels/known-world-regions.json

The originals sit in `maps/` (git-ignored; downloaded by hand from atlasofmystara.com, which refuses scripts).
`data/maps.py` lists the maps and their English -> Hebrew names. `data/map_labels/<id>.tsv` holds one label per row:
centre x, centre y, width, height, angle (degrees, counter-clockwise), English text, and optionally the English letter
height (for a box joined from several lines), in the original map's pixels.
`ocr` writes a first draft with Windows' OCR (tools/ocr.ps1) over a black-and-white copy, also turned by several
angles for the slanted river names; then edit the file by hand (join two-line labels, fix misread text, add missed
ones, delete noise: a row whose text starts with "#" is ignored). `build` also writes tools/out/maps/<id>-check.png
with every label box drawn, to compare.

The Hebrew is drawn in Assistant (the site's font, SIL OFL), fetched once into tools/out/fonts/.
"""
import csv
import math
import pathlib
import re
import subprocess
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data"))
import maps as MAPS  # noqa: E402  (data/maps.py)

Image.MAX_IMAGE_PIXELS = None
SRC = ROOT / "maps"
LABELS = ROOT / "data" / "map_labels"
OUT = ROOT / "images" / "maps"
WORK = ROOT / "tools" / "out" / "maps"
FONT = ROOT / "tools" / "out" / "fonts" / "Assistant.ttf"
FONT_URL = "https://github.com/google/fonts/raw/main/ofl/assistant/Assistant%5Bwght%5D.ttf"
DARK = 70          # grey level below which a pixel is label ink
ANGLES = (0, 90, -90, 45, -45, 30, -30, 60, -60)
INK, PAPER = (20, 20, 20), (251, 247, 238)


def entry(map_id):
    for m in MAPS.MAPS:
        if m["id"] == map_id:
            return m
    raise SystemExit(f"no map {map_id!r} in data/maps.py")


def load(m):
    im = Image.open(SRC / m["src"]).convert("RGB")
    return im


# --- OCR -----------------------------------------------------------------------------------------------------------

def rot_point(x, y, deg):
    """Turn the vector (x, y) counter-clockwise on screen (y points down) by deg."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def ocr(map_id):
    m = entry(map_id)
    im = load(m)
    bw = im.convert("L").point(lambda v: 0 if v < DARK else 255)
    tiles_dir = WORK / "tiles"
    tiles_dir.mkdir(parents=True, exist_ok=True)
    for old in tiles_dir.glob("*.png"):
        old.unlink()
    W, H = bw.size
    jobs = {}
    for ang in ANGLES:
        r = bw.rotate(ang, expand=True, fillcolor=255) if ang else bw
        for scale in (1, 0.5):
            s = r if scale == 1 else r.resize((round(r.width * scale), round(r.height * scale)), Image.LANCZOS)
            size, step = 2400, 1800
            for ty in range(0, max(1, s.height - 600), step):
                for tx in range(0, max(1, s.width - 600), step):
                    box = (tx, ty, min(tx + size, s.width), min(ty + size, s.height))
                    tile = s.crop(box)
                    if tile.getextrema()[0] > 0:
                        continue  # no ink at all
                    name = f"t{len(jobs):04}.png"
                    tile.save(tiles_dir / name)
                    jobs[name] = (ang, scale, tx, ty, r.width, r.height, tile.width, tile.height)
    print(f"{len(jobs)} tiles")
    rows = []
    names = sorted(jobs)
    for i in range(0, len(names), 60):
        out = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                              str(ROOT / "tools" / "ocr.ps1")] + [str(tiles_dir / n) for n in names[i:i + 60]],
                             capture_output=True, text=True, encoding="utf-8")
        for line in out.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) != 6:
                continue
            name, x, y, w, h, text = parts
            name, skew = name.split("|")
            skew = float(skew or 0)
            ang, scale, tx, ty, rw, rh, tw, th = jobs[name]
            # the OCR straightens a slanted tile (turns it by skew about its centre) and gives boxes in that frame
            x, y, w, h = (int(v) for v in (x, y, w, h))
            bx, by = rot_point(x + w / 2 - tw / 2, y + h / 2 - th / 2, -skew)
            cx, cy = (tx + tw / 2 + bx) / scale, (ty + th / 2 + by) / scale
            w, h = w / scale, h / scale
            # back from the turned image to the original
            dx, dy = rot_point(cx - rw / 2, cy - rh / 2, -ang)
            rows.append([dx + W / 2, dy + H / 2, w, h, (-ang - skew + 180) % 360 - 180, text.strip()])
        print(f"  {min(i + 60, len(names))}/{len(names)}")
    kept = dedupe(rows)
    LABELS.mkdir(exist_ok=True)
    write_labels(map_id, sorted(kept, key=lambda r: (round(r[1] / 200), r[0])))
    print(f"{len(kept)} labels -> data/map_labels/{map_id}.tsv")


def score(text):
    letters = sum(c.isalpha() for c in text)
    junk = sum(not (c.isalpha() or c in " ()'.-&") for c in text)
    return letters - 2 * junk


def inside(r, x, y, pad=0.0):
    cx, cy, w, h, ang = r[:5]
    dx, dy = rot_point(x - cx, y - cy, -ang)
    return abs(dx) <= w / 2 * (1 + pad) and abs(dy) <= h / 2 * (1 + pad) + 4


def dedupe(rows):
    rows = [r for r in rows if score(r[5]) >= 3]
    rows.sort(key=lambda r: -score(r[5]))
    kept = []
    for r in rows:
        if any(inside(k, r[0], r[1], 0.1) or inside(r, k[0], k[1], 0.1) for k in kept):
            continue
        kept.append(r)
    return kept


def read_labels(map_id):
    with open(LABELS / f"{map_id}.tsv", encoding="utf-8", newline="") as f:
        rows = []
        for r in csv.reader(f, delimiter="\t"):
            if not r or r[0].startswith("x") or r[5].startswith("#"):
                continue
            rows.append([float(v) for v in r[:5]] + [r[5], float(r[6]) if len(r) > 6 and r[6] else None])
        return rows


def write_labels(map_id, rows):
    with open(LABELS / f"{map_id}.tsv", "w", encoding="utf-8", newline="\n") as f:
        f.write("x\ty\tw\th\tangle\ttext\tsize\n")
        for r in rows:
            size = r[6] if len(r) > 6 and r[6] else ""
            f.write("\t".join(str(round(v)) for v in r[:5]) + "\t" + r[5] + (f"\t{round(size)}" if size else "") + "\n")


# --- build ---------------------------------------------------------------------------------------------------------

def visual(s):
    """Hebrew in visual order for Pillow without raqm: reverse, mirror brackets, keep digit/Latin runs."""
    s = s[::-1].translate(str.maketrans("()[]", ")(]["))
    return re.sub(r"[0-9A-Za-z][0-9A-Za-z.,:/'\-+−]*", lambda t: t.group(0)[::-1], s)


def font(px):
    if not FONT.exists():
        FONT.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(FONT_URL, FONT)
    f = ImageFont.truetype(str(FONT), px)
    f.set_variation_by_name("Bold")
    return f


def key(text):
    return re.sub(r"\s+", " ", text.strip().upper())


def erase(arr, r, grow=2, pad=0):
    """Fill the label's ink (dark pixels inside its turned box) from the colours around it. grow: pixels added
    around the ink (a map whose letters have a light outline needs more); pad: added to the box."""
    cx, cy, w, h, ang = r[:5]
    half = math.hypot(w, h) / 2 + 6 + pad
    x0, y0 = max(0, int(cx - half)), max(0, int(cy - half))
    x1, y1 = min(arr.shape[1], int(cx + half) + 1), min(arr.shape[0], int(cy + half) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    sub = arr[y0:y1, x0:x1].astype(np.float32)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    a = math.radians(ang)
    dx, dy = xs - cx, ys - cy
    u = dx * math.cos(a) - dy * math.sin(a)       # along the text
    v = dx * math.sin(a) + dy * math.cos(a)       # across it
    box = (np.abs(u) <= w / 2 + 6 + pad) & (np.abs(v) <= h / 2 + 5 + pad / 2)
    mask = box & (sub.max(axis=2) < DARK + 15)  # near black only: the mountains' dark brown is not ink
    for _ in range(grow):  # grow by two pixels for the anti-aliased edge
        g = mask.copy()
        g[1:] |= mask[:-1]; g[:-1] |= mask[1:]; g[:, 1:] |= mask[:, :-1]; g[:, :-1] |= mask[:, 1:]
        mask = g & box
    known = ~mask
    for _ in range(200):
        if known.all():
            break
        total = np.zeros_like(sub)
        count = np.zeros(mask.shape, np.float32)
        for sy, sx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            k = np.roll(known, (sy, sx), axis=(0, 1))
            total += np.roll(sub, (sy, sx), axis=(0, 1)) * k[..., None]
            count += k
        fill = ~known & (count > 0)
        sub[fill] = total[fill] / count[fill][:, None]
        known = known | fill
    arr[y0:y1, x0:x1] = sub.astype(np.uint8)


def draw_label(im, r, hebrew, size):
    """The English letter height: the row's size column, else a level box under 50 px (one line), else the map's."""
    cx, cy, w, h, ang = r[:5]
    lines = hebrew.split("/")
    letter = r[6] if len(r) > 6 and r[6] else h if h < 50 and not ang else size  # a slanted box is too tall
    px = max(18, round(letter * 1.2))
    f = font(px)
    stroke = max(2, px // 9)
    widths = [f.getbbox(visual(t))[2] for t in lines]
    pad = stroke + 4
    lh = round(px * 1.05)
    canvas = Image.new("RGBA", (max(widths) + 2 * pad, lh * len(lines) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    for i, t in enumerate(lines):
        tw = widths[i]
        d.text(((canvas.width - tw) / 2, pad + i * lh + lh / 2), visual(t), font=f, fill=INK + (255,),
               anchor="lm", stroke_width=stroke, stroke_fill=PAPER + (235,))
    if ang:
        canvas = canvas.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(canvas, (round(cx - canvas.width / 2), round(cy - canvas.height / 2)))


def build(map_id):
    m = entry(map_id)
    names = {key(k): v for k, v in MAPS.NAMES.items()}
    names.update({key(k): v for k, v in m.get("names", {}).items()})
    rows = read_labels(map_id)
    im = load(m)
    arr = np.array(im)
    missing = []
    todo = []
    for r in rows:
        k = key(r[5])
        if k in names and names[k] is None:
            continue           # keep it in English (or it is not a label)
        if k not in names:
            missing.append(r[5])
            continue
        erase(arr, r, m.get("grow", 2), m.get("pad", 0))
        todo.append((r, names[k]))
    out = Image.fromarray(arr).convert("RGBA")
    for r, he in todo:
        if he:                 # "" = only erase the English
            draw_label(out, r, he, m.get("size", 25))
    out = out.convert("RGB")
    check = out.copy()
    d = ImageDraw.Draw(check)
    for r in rows:
        cx, cy, w, h, ang = r[:5]
        pts = [rot_point(sx * w / 2, sy * h / 2, ang) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        d.polygon([(cx + x, cy + y) for x, y in pts], outline=(255, 0, 255), width=3)
    WORK.mkdir(parents=True, exist_ok=True)
    check.save(WORK / f"{map_id}-check.png")
    if m.get("crop"):
        out = out.crop(m["crop"])
    scale = m.get("scale", 0.6)
    out = out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{map_id}.webp"
    out.save(path, quality=82, method=6)
    print(f"{path.relative_to(ROOT)} {out.size} {path.stat().st_size // 1024} KB; "
          f"{len(todo)} labels, {len(missing)} without Hebrew")
    for t in missing:
        print("   no Hebrew:", t)


def todo(map_id):
    m = entry(map_id)
    names = {key(k) for k in list(MAPS.NAMES) + list(m.get("names", {}))}
    for r in read_labels(map_id):
        if key(r[5]) not in names:
            print(r[5])


# --- clickable areas -------------------------------------------------------------------------------------------------

def regions(map_id):
    """The countries of a map as SVG paths, for links over the image: data/map_labels/<id>-regions.json.

    m["regions"]: seeds {name: (x, y)} in source pixels, one point inside each country; sea (names whose area takes
    the water inside its border, for island realms); cuts, lines drawn where the red border is broken (by a river, a
    road or a label); frame (x0, y0, x1): the map's edges. A country is the area around its seed bounded by the red
    borders and open water (rivers are thinner and do not count). The paths are rectangles of CELL source pixels,
    in a viewBox of the cropped map in cells."""
    import json
    from scipy import ndimage
    m = entry(map_id)
    cfg = m["regions"]
    im = load(m)
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    red = (a[..., 0] > 180) & (a[..., 1] < 90) & (a[..., 2] < 90)
    lab, _ = ndimage.label(red, structure=np.ones((3, 3)))
    keep = [i + 1 for i, s in enumerate(ndimage.find_objects(lab))
            if s and max(s[0].stop - s[0].start, s[1].stop - s[1].start) > 90]   # lines, not the capitals' stars
    red = np.isin(lab, keep)
    cut = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(cut)
    for pts in cfg.get("cuts", []):
        d.line(pts, fill=255, width=14)
    red = ndimage.binary_dilation(red | (np.asarray(cut) > 0), iterations=17)
    water = (a[..., 2] > a[..., 0] + 50) & (a[..., 2] > 170)
    water = ndimage.binary_closing(water, structure=np.ones((3, 3)), iterations=4)     # through the hex lines
    sea = ndimage.binary_opening(water, structure=np.ones((3, 3)), iterations=14)      # rivers gone
    x0, y0, x1 = cfg["frame"]
    frame = np.ones_like(red)
    frame[y0:, x0:x1] = False
    land, _ = ndimage.label(~red & ~sea & ~frame)
    full, _ = ndimage.label(~red & ~frame)
    cx0, cy0, cx1, cy1 = m.get("crop", (0, 0, W, H))
    cell = cfg.get("cell", 10)
    cols, rows = (cx1 - cx0) // cell, (cy1 - cy0) // cell
    out = {"w": cols, "h": rows, "regions": {}}
    check = np.asarray(im).copy()
    rng = np.random.default_rng(1)
    for name, (x, y) in cfg["seeds"].items():
        lb = full if name in cfg.get("sea", ()) else land
        if not lb[y, x]:
            raise SystemExit(f"{name}: the seed ({x}, {y}) is on a border or in the water")
        mask = ndimage.binary_dilation(lb == lb[y, x], iterations=17)    # back out to the border line
        check[mask] = (check[mask] * 0.4 + rng.integers(0, 255, 3) * 0.6).astype(np.uint8)
        g = mask[cy0:cy0 + rows * cell, cx0:cx0 + cols * cell].reshape(rows, cell, cols, cell).mean(axis=(1, 3)) > 0.5
        rects, open_ = [], {}
        for r in range(rows + 1):
            runs = set()
            if r < rows:
                row = np.concatenate([[False], g[r], [False]])
                edges = np.flatnonzero(row[1:] != row[:-1])
                runs = set(zip(edges[::2], edges[1::2]))
            for run in list(open_):
                if run not in runs:
                    start = open_.pop(run)
                    rects.append((run[0], start, run[1] - run[0], r - start))
            for run in runs:
                open_.setdefault(run, r)
        path = "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in rects)
        out["regions"][name] = path
        print(f"{name}: {len(rects)} rects, {len(path)} chars")
    path = LABELS / f"{map_id}-regions.json"
    path.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8", newline="\n")
    WORK.mkdir(parents=True, exist_ok=True)
    Image.fromarray(check).resize((W // 4, H // 4)).save(WORK / f"{map_id}-regions.png")
    print(f"{path.relative_to(ROOT)}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd, *ids = sys.argv[1:]
    if cmd == "ocr":
        for i in ids:
            ocr(i)
    elif cmd == "build":
        for i in ids or [m["id"] for m in MAPS.MAPS]:
            build(i)
    elif cmd == "todo":
        for i in ids:
            todo(i)
    elif cmd == "regions":
        for i in ids:
            regions(i)
