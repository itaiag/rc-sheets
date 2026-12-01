"""Spell cards (an addition): sheets/spell-cards.html.

Every spell of chapter 3 (lists from data/spells.py, descriptions from data/spell_notes.py) as a 63 × 88 mm card,
nine to an A4 sheet with crop marks. The cards are rendered here into a <template>; spellcards.js shows a picker
(screen only), fits each chosen card's text by shrinking its font, carries a description that still does not fit
onto a continuation card, and lays the cards out on sheets. The choice is saved under "rc-sheets:spell-cards.html".
"""
import html
import pathlib

import reference as REF
import rulers
import spells as SP
import spell_notes as SN
from bidi import fix

HERE = pathlib.Path(__file__).resolve().parent
FILE = "spell-cards.html"
TITLE = "קלפי לחשים"
LEAD = ("קלף לכל לחש: טווח, משך, השפעה ותיאור, תשעה קלפים בדף A4 עם סימני חיתוך. "
        "בוחרים את הלחשים שהדמות זוכרת ומדפיסים רק אותם.")

# (prefix, class on the card, list heading, spells, notes)
CLASSES = [
    ("c", "כוהן", "לחשי כוהנים", SP.CLERIC, SN.CLERIC),
    ("d", "דרואיד", "לחשי דרואידים", SP.DRUID, SN.DRUID),
    ("m", "קוסם", "לחשי קוסמים", SP.MU, SN.MU),
]


def card_id(prefix, en):
    return prefix + REF.slug(en)[1:]   # "s-cure-light-wounds" -> "c-cure-light-wounds"


def card(prefix, cls, level, s, notes):
    effect, body = notes[s["en"]]
    rev = '<span class="c-rev">הפיך</span>' if s["reversible"] else ""
    return (f'<article class="card" data-id="{card_id(prefix, s["en"])}"><div class="c-frame">'
            f'<header class="c-head"><span class="c-lv">{level}</span>'
            f'<div class="c-title"><h3>{s["he"]}</h3>'
            f'<p class="c-en" lang="en" dir="ltr">{html.escape(s["en"])}</p></div></header>'
            f'<dl class="c-stats"><div><dt>טווח</dt><dd>{REF.num(s["range"])}</dd></div>'
            f'<div><dt>משך</dt><dd>{REF.num(s["duration"])}</dd></div>'
            f'<div class="wide"><dt>השפעה</dt><dd>{fix(effect)}</dd></div></dl>'
            f'<div class="c-body">{REF.spell_body(body)}</div>'
            f'<footer class="c-foot"><span>{cls} · עוצמה {level}</span>{rev}'
            f'<span class="c-more">המשך בקלף הבא ←</span></footer></div></article>')


def picker():
    groups = []
    for prefix, _cls, head, spells, _notes in CLASSES:
        levels = "".join(
            f'<fieldset><legend><button type="button" data-all="{prefix}{lv}">עוצמה {lv}</button></legend>'
            + "".join(f'<label><input type="checkbox" value="{card_id(prefix, s["en"])}"> {s["he"]}</label>'
                      for s in ss)
            + "</fieldset>"
            for lv, ss in spells.items())
        n = sum(len(ss) for ss in spells.values())
        groups.append(f'<details id="{prefix}" data-group="{prefix}"><summary>{head} '
                      f'<span class="sc-n">{n} לחשים</span> <span class="sc-chosen"></span></summary>'
                      f'<div class="sc-levels">{levels}</div></details>')
    return (f'<div class="sc-pick screen-only" data-store="{FILE}" data-one="לחש אחד" data-many="לחשים" '
            f'data-empty="לא נבחרו לחשים. בחרו לחשים מהרשימות, והקלפים יופיעו למטה.">'
            f'<p class="sc-bar"><span data-status>לא נבחרו לחשים.</span> '
            f'<button type="button" data-clear-all>ניקוי הבחירה</button></p>'
            f'{"".join(groups)}'
            f'<p class="sc-hint">לחיצה על "עוצמה" בוחרת את כל הלחשים שלה, או מבטלת את כולם. הדרואיד מטיל גם את לחשי '
            f'הכוהן. האלף מטיל את לחשי הקוסם עד עוצמה 5.</p></div>')


NOTE = ('<a href="../index.html">← חזרה לאוגדן הכללים</a> · '
        '<a href="../ref/spells-cleric.html">לחשי כוהנים</a> · <a href="../ref/spells-druid.html">לחשי דרואידים</a> · '
        '<a href="../ref/spells-magic-user.html">לחשי קוסמים</a><br>'
        "בוחרים לחשים, והקלפים מסתדרים תשעה בדף. גודל קלף 63 × 88 מ״מ, כמו קלף משחק. הבחירה נשמרת בדפדפן הזה בלבד.<br>"
        "להדפסה: Ctrl+P ← גודל נייר A4, שוליים: ללא, הדפסה חד-צדדית. גוזרים לפי סימני החיתוך."
        "<br><small>{disclaimer}</small>")

CSS = (HERE / "spellcards.css").read_text(encoding="utf-8")
SCRIPT = (HERE / "spellcards.js").read_text(encoding="utf-8")


def write_page(out_dir, document):
    cards = "".join(card(prefix, cls, lv, s, notes)
                    for prefix, cls, _h, spells, notes in CLASSES
                    for lv, ss in spells.items() for s in ss)
    body = (f"<style>{CSS}</style>{picker()}"
            f'<template id="sc-cards">{cards}</template>'
            f'<div class="sc-sheets"></div>')
    note = NOTE.format(disclaimer=rulers.DISCLAIMER)
    (out_dir / FILE).write_text(document(TITLE, body, note, SCRIPT), encoding="utf-8", newline="\n")
    n = sum(len(ss) for *_x, spells, _n in CLASSES for ss in spells.values())
    print(f"wrote {FILE} ({n} cards)")
    # (file, name, English name, description, contents line, link label), like rulers.write_pages()
    return [(FILE, TITLE, "Spell Cards", LEAD, f"{n} לחשים · כוהן, דרואיד וקוסם · 9 קלפים בדף", "קלפים להדפסה")]
