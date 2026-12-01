"""Monster cards (an addition): sheets/monster-cards.html.

Every monster kind of chapter 14 (data/monsters.py) as a 63 × 88 mm card, nine to an A4 sheet with crop marks,
with the same layout and script as the spell cards (spellcards.css, spellcards.js; monster additions in
monstercards.css). A monster with several kinds (giants, dragons, lycanthropes) gets a card per kind, each with
the whole entry's summary. The picker has a search box and the monsters in Hebrew alphabetical order; the choice
is saved under "rc-sheets:monster-cards.html". monster-cards.html#m-orc opens the picker at that monster.
"""
import html
import pathlib
import re

import reference as REF
import rulers
import spellcards as SC
from bidi import fix

HERE = pathlib.Path(__file__).resolve().parent
FILE = "monster-cards.html"
TITLE = "קלפי מפלצות"
LEAD = ("קלף לכל מפלצת: נתוני הקרב, סיכום קצר ומקום לנקודות הפגיעה, תשעה קלפים בדף A4 עם סימני חיתוך. "
        "בוחרים את המפלצות של ההרפתקה או של טבלת ההיתקלויות ומדפיסים רק אותן.")

# The stats on a card, by index in the stats string (reference.STAT_LABELS order), short labels.
# The first nine sit three to a row; the last three take a whole row each.
SHORT = [(0, "דרג״ש"), (1, "קו״פ"), (7, "מוראל"), (5, "מספר"), (6, "ניצל כ"), (9, "תבונה"),
         (8, "אוצר"), (10, "נטייה"), (11, "נק״נ")]
WIDE = [(2, "תנועה"), (3, "התקפות"), (4, "נזק")]


def card_id(en, kind_en):
    return REF.mslug(en)[2:] + ("--" + REF.mslug(kind_en)[2:] if kind_en else "")


def kind_name(he, k_he):
    """The card title: the monster's name, or 'monster – kind' (as ref/monsters-by-hd.html names them)."""
    k = REF.plain_name(k_he)
    if not k:
        return he
    base = re.sub(r"\s*\(.*?\)", "", REF.plain_name(he))
    return (k if "-" in k else f"{base} – {k}") + ("*" if "*" in he else "")


def value(i, v):
    return re.sub(r"</?a\b[^>]*>", "", REF.stat_value(i, v))   # no treasure links on paper


def card(m, kind):
    en, he, _ep, he_page, _kinds, summary = m
    k_en, k_he, stats = kind
    vals = [x.strip() for x in stats.split("|")]
    short = "".join(f"<div><dt>{lab}</dt><dd>{value(i, vals[i])}</dd></div>" for i, lab in SHORT)
    wide = "".join(f'<div class="wide"><dt>{lab}</dt><dd>{value(i, vals[i])}</dd></div>' for i, lab in WIDE)
    en_name = en + (f" · {k_en}" if k_en else "")
    return (f'<article class="card mc" data-id="{card_id(en, k_en)}"><div class="c-frame">'
            f'<header class="c-head"><div class="c-title"><h3>{fix(html.escape(kind_name(he, k_he), quote=False))}</h3>'
            f'<p class="c-en" lang="en" dir="ltr">{html.escape(en_name)}</p></div></header>'
            f'<dl class="c-stats m-short">{short}</dl><dl class="c-stats m-wide">{wide}</dl>'
            f'<div class="c-body"><p>{fix(html.escape(summary, quote=False))}</p></div>'
            f'<footer class="c-foot"><span>עמ׳ {he_page}</span><span class="m-hp">נק״פ</span>'
            f'<span class="c-more">המשך בקלף הבא ←</span></footer></div></article>')


def monsters():
    return [m for m in REF.sorted_monsters() if m[4]]   # two entries are rules only, with no stats


def letters():
    out = []
    for m in monsters():
        first = REF.plain_name(m[1])[0]
        if not out or out[-1][0] != first:
            out.append((first, []))
        out[-1][1].append(m)
    return out


def entry(m):
    en, he, *_x, kinds, _s = m
    text = html.escape(" ".join([he, en] + [k[1] + " " + k[0] for k in kinds]))
    hd = lambda k: fix(html.escape(k[2].split("|")[1].strip(), quote=False))
    if len(kinds) == 1:
        return (f'<label id="{REF.mslug(en)}" data-text="{text}"><input type="checkbox" value="{card_id(en, "")}"> '
                f'{fix(html.escape(he, quote=False))} <span class="sc-hd">{hd(kinds[0])}</span></label>')
    boxes = "".join(f'<label><input type="checkbox" value="{card_id(en, k[0])}"> {fix(html.escape(REF.plain_name(k[1]), quote=False))} '
                    f'<span class="sc-hd">{hd(k)}</span></label>' for k in kinds)
    return (f'<fieldset id="{REF.mslug(en)}" data-text="{text}"><legend><button type="button" data-all="{card_id(en, "")}">'
            f'{fix(html.escape(he, quote=False))}</button></legend>{boxes}</fieldset>')


def picker():
    groups = "".join(
        f'<details id="ml{n}" data-group="ml{n}"><summary>{letter} <span class="sc-n">{len(ms)} ערכים</span> '
        f'<span class="sc-chosen"></span></summary><div class="sc-levels mc-list">{"".join(entry(m) for m in ms)}</div></details>'
        for n, (letter, ms) in enumerate(letters()))
    return (f'<div class="sc-pick screen-only" data-store="{FILE}" data-one="מפלצת אחת" data-many="מפלצות" '
            f'data-empty="לא נבחרו מפלצות. חפשו מפלצת או פתחו אות, והקלפים יופיעו למטה.">'
            f'<p class="sc-bar"><span data-status>לא נבחרו מפלצות.</span> '
            f'<button type="button" data-clear-all>ניקוי הבחירה</button></p>'
            f'<p class="sc-search"><input type="search" data-filter placeholder="חיפוש מפלצת, בעברית או באנגלית" '
            f'aria-label="חיפוש מפלצת"></p>{groups}'
            f'<p class="sc-hint">ליד כל מפלצת – קוביות הפגיעה שלה. למפלצת עם כמה סוגים (ענקים, דרקונים, אנשי־זאב) '
            f'יש קלף לכל סוג; לחיצה על שם המפלצת בוחרת את כל הסוגים, או מבטלת את כולם.</p></div>')


NOTE = ('<a href="../index.html">← חזרה לאוגדן הכללים</a> · <a href="../ref/monsters.html">מפלצות</a> · '
        '<a href="../ref/monsters-by-hd.html">מפלצות לפי קוביות פגיעה</a> · '
        '<a href="../ref/encounters.html">היתקלות והתחמקות</a><br>'
        "בוחרים מפלצות, והקלפים מסתדרים תשעה בדף. גודל קלף 63 × 88 מ״מ, כמו קלף משחק. הבחירה נשמרת בדפדפן הזה בלבד.<br>"
        "קו״פ – קוביות פגיעה, נק״פ – נקודות פגיעה (כותבים בעיפרון). כוכבית אחרי השם: רק נשק קסום או מיוחד פוגע בה. "
        "המרחקים במטרים, הסיכום קצר – התיאור המלא בספר גובר.<br>"
        "להדפסה: Ctrl+P ← גודל נייר A4, שוליים: ללא, הדפסה חד-צדדית. גוזרים לפי סימני החיתוך."
        "<br><small>{disclaimer}</small>")

CSS = (HERE / "monstercards.css").read_text(encoding="utf-8")


def write_page(out_dir, document):
    cards = "".join(card(m, k) for m in monsters() for k in m[4])
    body = (f"<style>{SC.CSS}{CSS}</style>{picker()}"
            f'<template id="sc-cards">{cards}</template>'
            f'<div class="sc-sheets"></div>')
    note = NOTE.format(disclaimer=rulers.DISCLAIMER)
    (out_dir / FILE).write_text(document(TITLE, body, note, SC.SCRIPT), encoding="utf-8", newline="\n")
    n = sum(len(m[4]) for m in monsters())
    print(f"wrote {FILE} ({n} cards)")
    # (file, name, English name, description, contents line, link label), like rulers.write_pages()
    return [(FILE, TITLE, "Monster Cards", LEAD, f"{len(monsters())} מפלצות · {n} סוגים · 9 קלפים בדף",
             "קלפים להדפסה")]
