---
name: gazetteer
description: Build a Hebrew summary page of a Known World Gazetteer (GAZ1-GAZ14) for rc-sheets, like ref/karameikos.html, ref/ylaruam.html and ref/glantri.html. Use when the owner asks to "do GAZn", add a Gazetteer, or summarise another official Mystara book the same way.
---

# A Gazetteer summary page

Done so far: GAZ1 Karameikos (`data/gaz_karameikos.py`), GAZ2 Ylaruam (`data/gaz_ylaruam.py`), GAZ3 Glantri
(`data/gaz_glantri.py`), GAZ4 Ierendi (`data/gaz_ierendi.py`), GAZ5 Alfheim (`data/gaz_alfheim.py`), GAZ6 Rockhome (`data/gaz_rockhome.py`), GAZ7 Northern Reaches (`data/gaz_northern.py`), GAZ8 Five Shires (`data/gaz_shires.py`), GAZ9 Minrothad Guilds (`data/gaz_minrothad.py`), GAZ10 Orcs of Thar (`data/gaz_thar.py`), GAZ11 Darokin (`data/gaz_darokin.py`), GAZ12 Ethengar (`data/gaz_ethengar.py`), GAZ13 Shadow Elves (`data/gaz_shadow_elves.py`). Read the newest of them before starting: it is the model to copy. The general rules in
`AGENTS.md` (terminology, bidi, sources, publishing) all apply; this is the Gazetteer-specific part.

## What the owner wants
- **Our own Hebrew summary**, not a translation: rules and tables **in full**, everything else condensed.
- **Invent nothing.** What the book doesn't say stays unsaid (a festival with only a name stays a name).
- The page says it is **not from the RC** and names the source (title, TSR number, author, year).
- **DM-only material is marked "(למנחה)"**: secrets of people and houses, adventure plots, hidden truths.
- **Metric**: miles × 1.6 = km, feet / 3 = metres (the RC's way: 10' → 3 m), square miles × 2.59 = km²,
  °F → °C; rounded. Rules counted per hex stay per hex (a map hex is 8 miles = 13 km, as in the RC).
- **Hebrew RC names** for spells, monsters, classes, terms, the countries and their rulers (`data/spells.py`,
  `data/monsters.py`, `data/world.py`). Other people and places: our transliteration. If the Mitzuv Hebrew edition
  exists (see `data/adventures.py` `HEBREW`) but we haven't seen it, say so.
- A list of **where the Gazetteer and the RC disagree** (and where the Gazetteer contradicts itself), on the page
  (`DIFFERENCES`) and in `README.md`.
- At the end, a list of the **interpretations** you made, for the owner to pass to the referee.

## Steps

### 1. Read the book
- `python tools/book.py image gazN <index> 1.8` renders a page to `tools/out/gazN-<index>.png`; read the PNG. The
  text layer is garbled OCR: use it only to find things (`find gazN "word"`), never to copy numbers or tables.
- Map PDF indexes to printed pages first and write the mapping in the module docstring. Pull-out sections may sit
  elsewhere in the PDF (GAZ3: indexes 89-96 are the centre pull-out, pages 69-76). Page comments in the module are
  **printed** pages.
- Go through the whole book in order. Keep notes per chapter in `tools/out/gazN/` (git-ignored); a long book
  will outlast the context, and the notes are what survives a summary.
- Note every place where it disagrees with the RC (`tools/book.py find en/he`) or with our other pages
  (calendar, world, monsters, spells, earlier Gazetteers).

### 2. Write `data/gaz_<land>.py`
- Docstring: the book, that it is not part of the RC, the page mapping, the unit conversions, the naming rule.
- `SOURCE`, `LEAD` (one-sentence summary for the home page and page header), `ABOUT` (what the page is, units,
  time AC 1000, who the book is for), `ABOUT_NOTE` (the "למנחה" convention), `DIFFERENCES` `(term, text)`.
- Then the chapters as constants, and `SECTIONS = [(id, title, blocks)]` at the end. Blocks (`reference.prose()`):
  a str paragraph, `("h3", id, title)`, `("rules", rows)` (`(term, text)`; empty term continues the row above; a
  list as text = bullets), `("table", head, rows)`, `("bullets", items)`, `("note", text)`, `("en", name)`.
- Repeated structures (noble houses, crafts, monster stat blocks) get a small helper (`_houses()`, `_crafts()`,
  `_critter()` in `gaz_glantri.py`) and their own anchors (`h-<house>`).
- Links: `«label|key»`. `m:English` (exact key in `data/monsters.py`), `smu:`/`scl:`/`sdr:` + English spell name
  (exact, from `data/spells.py`), `i:`/`w:` magic item anchors, or a plain key from the page's `ProseLinks`.
- A long book: write it in parts in the scratchpad (`glp1.py` … each defining some constants), then concatenate
  into the module; copy the parts to `tools/out/gazN/` as a backup.

### 3. Wire it into `reference.py`
Copy the `GL_` block (search `Gazetteers (additions`):
- `import gaz_<land> as XX` with the other data imports;
- `XX_PAGE, XX_TITLE`, `XX_LINKS = ProseLinks(...)` (other pages: `calendar`, `world="world.html#<land>"`,
  `adventures`, `strongholds`, `war`, `making`, earlier Gazetteers; in-page anchors as `"#id"`);
- `xx_sections()` (swaps `PROSE_LINKS`, adds the "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZn …" note)
  and `xx_rows()`;
- the `GAZETTEERS` list (the "רשומונים" menu folder), `rows += xx_rows()` in `search_index()`, a row in the home page's "gazetteers" section
  (English title, `LEAD`, a contents line of section names joined by " · ", "דף אחד"), `pages.append(...)`;
- the note in `world_sections()` that links the Gazetteer pages ("על <land> (GAZn) – …").

### 4. Add its adventures to the classic adventures page (always, part of the page's commit)
Every Gazetteer has adventures: full scenarios, short ideas, or boxed adventures spread through the book. List them
**all** in `data/adventures.py` `GAZETTEER`, after the previous Gazetteer's rows (GAZ1-GAZ8 are there as models):
- One row per adventure, short ideas included: `(code, English title, levels, year, Hebrew title, link, summary)`.
- **English title** exactly as printed: read it on the rendered page image, not the OCR text layer.
- **Hebrew title** the same as on our Gazetteer page; if our page lumps several ideas into one row, give each its
  own row here with a Hebrew name taken from our text.
- **Levels** as the book gives them, as RC ranges: Basic 1–3, Expert 4–14, Companion 15–25, Master 26–36 (a
  combined label like Expert/Companion → 4–25); a finer split if the book gives one (GAZ1: Expert 4–9 and 10–14);
  "כל דרגה" for "any"; "לא צוין" when the book gives none. Put a comment above the group saying where the levels
  come from (pages).
- **Link** to the most specific anchor on our page (`<page>.html#<id>`; check it exists in the built HTML).
- **Summary**: one short Hebrew line, the hook rather than the twist.
- While matching, check that our page has every adventure the book has and that its page references are right
  (GAZ4's "The Tunnels" was missing); fix the page if not.
- Update the `GAZETTEER` sentence in `README.md`'s adventures bullet (how many, how the levels were read).
- Check `ref/adventures.html` with `check_page.py adventures` and look at the table (long level cells wrap).

### 5. Check
1. `PYTHONIOENCODING=utf-8 python .claude/skills/gazetteer/check_data.py gaz_<land>`: no MISSING; labels
   match the RC names it prints; every plain key is in `XX_LINKS`; no duplicate ids.
2. `python make_sheets.py`.
3. `python .claude/skills/gazetteer/check_page.py <page>`: no JS errors, no bad anchors or links; **open the
   screenshots and look**; phone width 390.
4. `python tools/check.py` (every page, since the menu changed everywhere).
5. Proof-read the rendered Hebrew for bidi: see the gotchas below.

### 6. Document, publish, report
- `README.md`: a `ref/<page>.html` bullet (contents, what is full and what condensed, the differences, the
  interpretations), and add the module to the files line that names the Gazetteer modules.
- `AGENTS.md`: a row for `data/gaz_<land>.py` in the files table (next to the other Gazetteers).
- Commit ("Add a Hebrew summary page of the Gazetteer GAZn, <Land>"), push to `main`, wait for
  `gh api repos/itaiag/rc-sheets/pages/builds/latest --jq '.status+" "+.commit[0:7]'` to say `built <sha>`, and
  curl the page's `<h1>`.
- Report to the owner: what the page holds, the adventures added to the adventures page, the disagreements, the
  interpretations for the referee.
- Offer the follow-up where the book feeds another page: the country's holidays on `ref/calendar.html`
  (`data/thyatian_calendar.py` `HOLIDAYS`; keep the existing dates, give the Gazetteer's in the text, add its
  missing festivals, update the sources paragraph and the README calendar bullet; holiday text may carry
  `«label|key»` links through `reference.CAL_LINKS`). (The adventures are not a follow-up: step 4 does them.)

## Gotchas met so far
- **Bidi**: Latin after a number in Hebrew reorders ("802 AC" → write just "802" or "שנת 802"); "X / Y" pairs of
  numbers render reversed (write them out in words); "קוסם 15 – 75%" breaks (write "לקוסם בדרגה 15 הסיכוי 75%");
  no sign right after a Hebrew prefix letter ("ו+1" → "ובונוס +1"). Dice as `2ק6`.
- **Name collisions**: check that a Hebrew name isn't already an RC term for something else (GAZ3's Imp became
  "שדונון" because the RC's "שד" is the Haunt). Look the RC name up rather than translating fresh.
- A spell or monster the book names may not exist in the RC (Delayed Blast Fire Ball): write it as plain text.
- A monster missing from the RC but described in an earlier Gazetteer (the nosferatu in GAZ1): link to it there.
- **Dice in table cells**: never wrap a plain die like `1ק6` in `N()` (a num-ltr span shows it as `ק16`); `bidi.fix()` wraps `1ק6` but not `1ק6/1ק6` or `0 (1ק3)`; wrap such cells in a
  `num-ltr` span (`N()` in `gaz_alfheim.py`). Ranges after a prefix letter ("ב־1–3") stay unwrapped: write "בגלגול 1–3".
- **No text layer** (GAZ5): render pages and OCR them with the Windows OCR engine (PowerShell 5.1, `powershell.exe`),
  then check every number against the image; the OCR read 15,000 as 13,000.
- `PYTHONIOENCODING=utf-8` for any script that prints Hebrew on Windows.
- **Rules rows are escaped**: HTML (`EN()`, `N()`) in a `(term, text)` row shows as raw `<span>` text. Use it only in
  table cells and `h3` titles; in rules rows write English in plain parentheses.
- A sign or range right after a maqaf prefix ("ב־+2", "ו־3–6") is not wrapped by `bidi.fix()` either: write "בבונוס +2",
  "ושלושה עד שישה".
- Don't grep the module source for links: strings are concatenated across lines. Walk `SECTIONS` (check_data.py).
- When the Gazetteer contradicts one of our pages (GAZ3's seasons start two months earlier than our calendar),
  don't silently change the other page: note it in both places and let the referee choose.
