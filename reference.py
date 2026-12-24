"""Hebrew web reference ("ספר עזר") for the Rules Cyclopedia: the character classes and the equipment tables.

Screen-first pages that also print on A4, built from data/tables.py and data/equipment.py. Writes into ref/:
    classes.html (overview), one page per class (fighter.html ... mystic.html), equipment.html,
    spells-cleric.html, spells-druid.html, spells-magic-user.html (lists from data/spells.py, notes from data/spell_notes.py).
Rules and page numbers: Hebrew Rules Cyclopedia ch. 2 (classes, pp. 13-31), ch. 4 (equipment, pp. 62-71),
movement p. 88, attack rolls p. 106. Wording follows the Hebrew edition; numbers the English one.
"""
import html
import json
import pathlib
import re
import urllib.parse

import offline
import seo
import adventures as ADV
import art as ART
import maps as GMAPS
import titles as TI
import ascending_ac as AAC
import thief_options as TO
import house_rules as HR
import npc_generator as NG
import retainers as RET
import settlement as ST
import adventure_seeds as AS
import dungeon_stock as DS
import shops as SHP
import combat as CB
import creation as CR
import mastery as MA
import movement as MV
import npcs as NPC
import procedures as PR
import strongholds as SH
import enchanting as EN
import encounters as ENC
import equipment as E
import magic_items as MI
import monsters as MO
import monster_rules as MR
import monster_variants as MV_
import variant_rules as VR
import planes as PL
import world as WO
import gaz_karameikos as GK
import gaz_ylaruam as GY
import gaz_glantri as GL
import gaz_ierendi as GI
import gaz_alfheim as GA
import gaz_rockhome as GR
import gaz_northern as GN
import gaz_shires as GS
import gaz_minrothad as GM
import gaz_thar as GT
import gaz_darokin as GD
import gaz_ethengar as GE
import gaz_shadow_elves as GH
import adnd as AD
import mini_games as MG
import campaign as CA
import weapons_armor as WA
import siege as SG
import war_machine as WM
import rulers as RU
import spell_notes as SN
import spells as SP
import tables as T
import treasure as TR
import experience as XP
import thyatian_calendar as CAL
from bidi import dice, dice_in, fix, ltr

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "ref"


# ---------------------------------------------------------------- small helpers

def num(v):
    """A table cell value: dice, signed and ranged numbers kept in order in RTL."""
    if isinstance(v, int):
        return ltr(f"−{-v}") if v < 0 else f"{v:,}"
    s = str(v)
    if re.fullmatch(r"\d*ק\d+(?:[+-]\d+)?", s):
        return dice(s)
    if s.startswith("−") or re.fullmatch(r"[+±]\d.*", s):
        return ltr(s)
    return fix(s)


def roll_die(head, firsts):
    """(count, sides) when a table can get a roll button: the header names one die roll (2ק6, 1ק100) and the first
    cells (HTML) are numbers or ranges (6–8; 00 = 100 on 1ק100) covering every result once. Else None."""
    m = re.fullmatch(r"(\d+)ק(\d+)", re.sub(r"<[^>]+>|\s", "", head))
    if not m or not firsts:
        return None
    n, sides = int(m.group(1)), int(m.group(2))
    hits = []
    for c in firsts:
        r = re.fullmatch(r"(\d+)(?:[–-](\d+))?", re.sub(r"<[^>]+>|\s", "", str(c)))
        if not r:
            return None
        lo, hi = int(r.group(1)), int(r.group(2) or r.group(1))
        if sides == 100:
            lo, hi = lo or 100, hi or 100
        hits += range(lo, hi + 1)
    return (n, sides) if sorted(hits) == list(range(n, n * sides + 1)) else None


def table(head, rows, cls="", cols=None):
    """head: list of header cells (HTML); rows: list of lists of cell HTML, or ('group', title) / ('cls', css, cells).
    A roll table (roll_die()) gets a roll button above it."""
    plain = [r[2] if isinstance(r, tuple) and r[0] != "group" else r for r in rows]
    die = None if any(isinstance(r, tuple) for r in plain) else roll_die(head[0], [r[0] for r in plain if r])
    return (roll_button(*die) if die else "") + _table(head, rows, cls, cols)


def _table(head, rows, cls="", cols=None):
    cols = cols or [""] * len(head)
    th = "".join(f'<th class="{c}">{h}</th>' if c else f"<th>{h}</th>" for h, c in zip(head, cols))
    body = []
    for r in rows:
        tr_cls = ""
        if isinstance(r, tuple) and r[0] == "group":
            body.append(f'<tr class="group"><th colspan="{len(head)}" scope="rowgroup">{r[1]}</th></tr>')
            continue
        if isinstance(r, tuple):
            _, tr_cls, r = r
        tds = "".join(f'<td class="{c}">{v}</td>' if c else f"<td>{v}</td>" for v, c in zip(r, cols))
        body.append(f'<tr class="{tr_cls}">{tds}</tr>' if tr_cls else f"<tr>{tds}</tr>")
    return (f'<div class="tbl"><table class="{cls}"><thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def facts(rows):
    return '<dl class="facts">' + "".join(f"<dt>{k}</dt><dd>{fix(v)}</dd>" for k, v in rows) + "</dl>"


def bullets(items):
    return '<ul class="bullets">' + "".join(f"<li>{fix(i)}</li>" for i in items) + "</ul>"


def note(text):
    return f'<p class="note">{fix(text)}</p>'


def hit_dice(level, die, extra, cap=9):
    """'Nק<die>' up to level `cap`, then 'capק<die>+X' with `extra` hit points per level after it."""
    return f"{level}ק{die}" if level <= cap else f"{cap}ק{die}+{extra * (level - cap)}"


def span(first, last):
    return str(first) if first == last else f"{first}–{last}"


# ---------------------------------------------------------------- shared tables

def level_rows(xp, die, extra, thac0, spells=None, n_spells=0, ranks=None, cap=9, extra_cols=None):
    """Rows for the experience table. Demihumans: `ranks` continue after the last level; the first rank
    comes with the last level (same row), like the book's tables."""
    rows = []
    last = len(xp)
    for lv in range(1, last + 1):
        row = [str(lv), num(xp[lv - 1]), dice(hit_dice(lv, die, extra, cap)), str(T.by_range(thac0, lv))]
        if ranks is not None:
            row.insert(1, T.RANK_HE[ranks[0][0]] if lv == last else "")
        if n_spells:
            got = (spells or {}).get(lv, [])
            row += [str(got[i]) if i < len(got) and got[i] else "–" for i in range(n_spells)]
        if extra_cols:
            row += extra_cols(lv)
        rows.append(row)
    for rank, need in (ranks or [])[1:]:
        row = ["", T.RANK_HE[rank], num(need), dice(hit_dice(last, die, extra, cap)), str(T.THAC0_RANK[rank])]
        if n_spells:
            got = spells[last]
            row += [str(g) for g in got] + ["–"] * (n_spells - len(got))
        rows.append(("row", "rank", row))
    return rows


def level_table(xp, die, extra, thac0, spells=None, n_spells=0, ranks=None, cap=9, extra_head=(), extra_cols=None):
    head = ["דרגה"] + (["דרגת<br>התקפה"] if ranks else []) + ["נק״נ", "קוביות<br>פגיעה", "THAC0"]
    head += [f'<span class="sp">{i}</span>' for i in range(1, n_spells + 1)] + list(extra_head)
    cols = ["n"] * len(head)
    rows = level_rows(xp, die, extra, thac0, spells, n_spells, ranks, cap, extra_cols)
    out = ""
    if n_spells:
        out += f'<p class="cap">לחשים ליום לפי עוצמת לחש: עמודות {ltr(f"1–{n_spells}")}</p>'
    return out + table(head, rows, "levels", cols)


def saves_table(groups, first_row=None, last_note=None):
    head = ["דרגה"] + T.SAVE_NAMES
    rows = [[first_row[0]] + [str(v) for v in first_row[1]]] if first_row else []
    rows += [[ltr(span(a, b))] + [str(v) for v in vals] for a, b, vals in groups]
    out = table(head, rows, "saves", ["n"] * 6)
    return out + (note(last_note) if last_note else "")


SAVES_HOW = "מגלגלים ק20. מצליחים אם התוצאה שווה למספר בטבלה או גבוהה ממנו."
THAC0_HOW = ("THAC0 הוא המספר שצריך לגלגל בק20 כדי לפגוע ביריב עם דירוג שריון 0. "
             "כדי לפגוע בדירוג שריון אחר מחסירים אותו: מול דרג״ש 4 צריך THAC0 פחות 4, מול דרג״ש −2 צריך THAC0 ועוד 2. "
             "מוסיפים לגלגול בונוס כוח בקרב פנים אל פנים ובונוס זריזות בירי (טבלת ההתקפות, עמ׳ 106).")


# ---------------------------------------------------------------- the classes

def turn_table():
    TURN_HE = {"T": "ג", "D": "ה", "D+": "ה+", "D#": "ה#"}
    head = ["אל-מת"] + [ltr(lv) for lv in T.TURN_LEVELS]
    rows = [[f"<b>{u}</b>"] + [TURN_HE.get(v, v) for v in T.TURN[u]] for u in T.TURN_UNDEAD]
    return table(head, rows, "turn", [""] + ["n"] * len(T.TURN_LEVELS))


TURN_LEGEND = ("<b>מספר:</b> מגלגלים 2ק6, ומצליחים בתוצאה שווה או גבוהה יותר. <b>ג:</b> גירוש בלי לגלגל. "
               "<b>ה:</b> השמדה בלי לגלגל. <b>–:</b> אי אפשר לגרש. "
               "בהצלחה המנחה מגלגלת 2ק6: כמה קוביות פגיעה של אל-מתים בורחים (תמיד לפחות אחד). "
               "<b>ה</b> – הם מושמדים במקום לברוח; <b>ה+</b> – השמדה של 3ק6 קוביות פגיעה; <b>ה#</b> – של 4ק6. "
               "מי שנכשל מול אל-מת מסוים לא יכול לנסות לגרש אותו שוב באותו קרב.")


def thief_table():
    head = ["דרגה"] + [n.replace(" ", "<br>", 1) for n in T.THIEF_SKILL_NAMES]
    rows = [[str(lv)] + [f"{v}%" for v in T.THIEF_SKILLS[lv]] for lv in range(1, 37)]
    return table(head, rows, "skills", ["n"] * 9)


def mystic_cols(lv):
    ac, mv, at, dmg, ability = T.MYSTIC_TABLE[lv]
    return [num(ac), str(mv), str(at), dice(dmg), ability]


FIGHTER = dict(
    key="fighter", file="fighter.html", name="לוחם", en="Fighter", pages="16–18",
    lead="מי שהלחימה היא דרכו בחיים. הכי טוב בקרב, עם הכי הרבה נקודות פגיעה, ויכול להשתמש בכל נשק ובכל שריון.",
    facts=[("דרישה ראשית", "כוח"), ("בונוס ניסיון", "+5% לכוח 13–15, +10% לכוח 16–18"),
           ("קוביות פגיעה", "1ק8 לכל דרגה עד דרגה 9. מדרגה 10: +2 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "36"), ("שריון", "כל סוג; מותר מגן"), ("נשק", "כל סוג")],
    abilities=[
        "<b>תמרוני קרב:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות (פרק 8).",
        "<b>דרגה 9 – אפשרויות הקרב של הלוחם:</b> מכה, הדיפה ופירוק מנשק (עמ׳ 104–105).",
        "<b>התקפות מרובות:</b> אם מספיק לו לגלגל 2 (עם כל הבונוסים) כדי לפגוע ביריב, הלוחם תוקף אותו פעמיים בסיבוב "
        "מדרגה 12, שלוש פעמים מדרגה 24 וארבע פעמים מדרגה 36.",
        "<b>דרגה 9 (דרגת השם):</b> הלוחם נקרא אדון או גבירה ובוחר דרך: <b>לוחם בעל אדמות</b>, שמקבל אדמה מהשליטים "
        "ובונה עליה טירה על חשבונו (ברון ומעלה, ראו דף הדומיניון), או <b>לוחם נודד</b> – למטה.",
    ],
)

TRAVELING = [
    ("פאלאדין", "לוחם נודד שנוטה לסדר", [
        "נשבע אמונים למסדר כוהנים של סדר, ועושה מה שמנהיגיו מבקשים כל עוד זה בשירות הטוב.",
        "מגלה רוע (כמו לחש הכוהנים) פעם בסיבוב, עד 40 מ׳, בריכוז. לא תוקף באותו סיבוב.",
        "עם חוכמה 13 ומעלה מטיל לחשי כוהן כמו כוהן בשליש מדרגתו (מעגלים למטה): בדרגה 9 – כמו כוהן בדרגה 3.",
        "מגרש אל-מתים כמו כוהן בשליש מדרגתו.",
        "שכירים: לא יותר מדרגת הכוהן שלו.",
        "חייב לעזור לכל מי שמבקש עזרה – בשירות, לא בכסף – חוץ מרשעים. במשימה מטעם אדונו מספיקה עזרה קטנה והסבר.",
    ]),
    ("אביר", "לוחם נודד נייטרלי, או לוחם של סדר או תוהו שלא הפך לפאלאדין או לנוקם", [
        "נשבע אמונים לנסיך, למלך או לקיסר. כשהאדון קורא לו, הוא מתייצב ומשרת.",
        "מסרב לאדונו או נשבע לאחר: מאבד 3 דרגות ניסיון, ואולי גם את חייו ואת שמו הטוב.",
        "רשאי לבקש מקלט בכל טירה: עד 3 ימים, עם אוכל ושתייה.",
        "חייב להיענות לקריאה לנשק שנשמעת באזור שבו הוא עובר, וזכאי למתנה על השירות.",
    ]),
    ("נוקם", "לוחם נודד שנוטה לתוהו", [
        "כורת ברית עם מסדר כוהנים של תוהו ומציית למנהיגיו. מסרב – מאבד את יכולות הנוקם.",
        "מגלה רוע כמו הפאלאדין.",
        "עם חוכמה 13 ומעלה מטיל לחשי כוהן בשליש מדרגתו, תמורת תשלום למסדר (מומלץ: 10,000 פ״ז לכל עוצמת לחש).",
        "מגרש אל-מתים בשליש מדרגתו. בתוצאה של גירוש או השמדה הוא יכול במקום זה לשלוט בהם: תור לכל דרגה.",
        "אין לו שכירים בני אדם או בני-אדם-למחצה; רק מפלצות של תוהו שהוא משכנע להצטרף.",
    ]),
]

CLERIC = dict(
    key="cleric", file="cleric.html", name="כוהן", en="Cleric", pages="13–15", also="ודרואיד",
    lead="משרת האל: נלחם בנשק קהה, מרפא בלחשים ומגרש אל-מתים בכוח האמונה.",
    facts=[("דרישה ראשית", "חוכמה"), ("בונוס ניסיון", "+5% לחוכמה 13–15, +10% לחוכמה 16–18"),
           ("קוביות פגיעה", "1ק6 לכל דרגה עד דרגה 9. מדרגה 10: +1 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "36"), ("שריון", "כל סוג; מותר מגן"),
           ("נשק", "נשק קהה בלבד, בלי להב ובלי חוד (מסומן כ בטבלת הנשק)")],
    abilities=[
        "<b>לחשים:</b> מדרגה 2, לפי הטבלה. אחרי שינה טובה הכוהן מתפלל שעה ומקבל את לחשיו. אין לו ספר לחשים: "
        "הוא יכול לבקש כל לחש כוהנים מעוצמה שהוא מספיק מנוסה להטיל.",
        "<b>לחש הפיך:</b> אפשר להטיל אותו הפוך. כוהני סדר עושים זאת רק בסכנת חיים.",
        "<b>גירוש אל-מתים:</b> במקום לתקוף. מצליבים את הדרגה עם סוג האל-מת בטבלה למטה.",
        "<b>דרגה 9:</b> הכוהן נקרא פטריארך או מטריארך. <b>כוהן בעל אדמות</b> בונה מבצר בחסות המסדר "
        "(המסדר יכול לממן חלק, בדרך כלל 50%, ו-1ק6 כוהנים בדרגות נמוכות באים לעזור), או <b>כוהן נודד</b>.",
        "<b>דרואיד:</b> כוהן נייטרלי בדרגות 9–29 יכול להפוך לדרואיד – למטה.",
    ],
)

DRUID = [
    ("איך", "כוהן נייטרלי בדרגות 9–29 גר ביער ומתבודד 1ק4 חודשים. דרואיד בדרגה גבוהה (בדרך כלל 25 ומעלה) "
            "בוחן ומלמד אותו."),
    ("טבלאות", "כמו של הכוהן: נק״נ, קוביות פגיעה, לחשים ליום וגלגולי הצלה מדרגה 9 ומעלה."),
    ("שריון", "שריון עור בלבד; מגן רק מעץ ומעור. בלי שום פריט מתכת."),
    ("נשק", "כמו הכוהן, אבל בלי חלקי מתכת. נשק מעץ בלבד עולה 50% יותר."),
    ("לחשים", "לחשי כוהנים – חוץ מלחשים שקשורים בטוב ורע, כגון הגנה מרוע – ובנוסף לחשי דרואידים."),
    ("הגבלות", "לא מגרש אל-מתים. גר בסביבה טבעית ולא בעיר. שומר על היער שלו ומעניש מי שהורס אותו בכוונה. "
               "דרואיד שמשנה נטייה מאבד את כל יכולות הדרואיד."),
    ("דרגות 30–36", "יש רק 9 דרואידים בדרגה 30, 7 בדרגה 31, 5 ב-32, 4 ב-33, 3 ב-34, 2 ב-35 ודרואיד גדול אחד ב-36. "
                    "כדי לעלות, מנצחים דרואיד מהדרגה החדשה בקסם ובקרב בלי נשק. המפסיד נשאר נקודה אחת לפני הדרגה."),
]

MU = dict(
    key="mu", file="magic-user.html", name="קוסם", en="Magic-User", pages="18–20",
    lead="חלש בקרב, אבל ספר הלחשים שלו הופך אותו לדמות החזקה ביותר בדרגות הגבוהות.",
    facts=[("דרישה ראשית", "תבונה"), ("בונוס ניסיון", "+5% לתבונה 13–15, +10% לתבונה 16–18"),
           ("קוביות פגיעה", "1ק4 לכל דרגה עד דרגה 9. מדרגה 10: +1 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "36"), ("שריון", "אסור שריון ואסור מגן"),
           ("נשק", "פגיון בלבד. באישור המנחה גם מטה, קנה נשיפה, שמן בוער, מים קדושים, רשת, אבן, קלע ושוט "
                   "(מסומנים ל בטבלת הנשק)")],
    abilities=[
        "<b>ספר הלחשים:</b> המורה נותן ספר עם 2 לחשים מעוצמה 1. בדרגה 2 הוא מוסיף לחש מעוצמה 1, בדרגה 3 לחש מעוצמה 2, "
        "ובדרגה 4 עוד לחש מעוצמה 2. מכאן מחפשים לחשים לבד: במגילות, בספרים ובמחקר.",
        "<b>לחשים ביום:</b> לפי הטבלה. כל לחש שמוטל נשכח, עד שלומדים אותו שוב מהספר אחרי שינה טובה.",
        "<b>בלי שריון ובלי מגן:</b> הקוסם הכי חלש בקרב, ויש לו הכי מעט נקודות פגיעה.",
    ],
)

THIEF = dict(
    key="thief", file="thief.html", name="גנב", en="Thief", pages="21–23",
    lead="פותח מנעולים, מפרק מלכודות, מטפס על קירות ודוקר מאחור.",
    facts=[("דרישה ראשית", "זריזות"), ("בונוס ניסיון", "+5% לזריזות 13–15, +10% לזריזות 16–18"),
           ("קוביות פגיעה", "1ק4 לכל דרגה עד דרגה 9. מדרגה 10: +2 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "36"), ("שריון", "שריון עור בלבד; בלי מגן"),
           ("נשק", "כל כלי ירייה, וכל נשק ביד אחת לקרב פנים אל פנים")],
    abilities=[
        "<b>מיומנויות גנב:</b> מגלגלים ק100. הצלחה אם התוצאה שווה לאחוז או נמוכה ממנו (טבלה למטה). "
        "מציאת מלכודות, תנועה חרישית, התחבאות בצללים ושמיעת רחשים – המנחה מגלגלת בסוד.",
        "<b>מעל 100%:</b> במשימה קשה המנחה מורידה מחסר מהאחוז. אם נשאר 100% או יותר, מצליחים.",
        "<b>דקירה מאחור:</b> מתגנבים אל יריב שלא שם לב, עם נשק ביד אחת לקרב פנים אל פנים: +4 להתקפה ונזק כפול.",
        "<b>דרגה 4:</b> קריאת כל כתב או שפה רגילים (לא כתב קסום) בסיכוי 80%. נכשלתם? מנסים שוב רק בדרגה הבאה.",
        "<b>דרגה 10:</b> הטלת לחשי קוסם ממגילה. בסיכוי 10% הלחש משתבש.",
    ],
)

DWARF = dict(
    key="dwarf", file="dwarf.html", name="גמד", en="Dwarf", pages="23–24",
    lead="לוחם עיקש מתחת להרים. רואה בחושך, מגלה מלכודות, וממשיך להשתפר בדרגות התקפה אחרי דרגה 12.",
    facts=[("דרישה ראשית", "כוח"), ("דרישות נוספות", "כושר 9 ומעלה"),
           ("בונוס ניסיון", "+5% לכוח 13–15, +10% לכוח 16–18"),
           ("קוביות פגיעה", "1ק8 לכל דרגה עד דרגה 9. מדרגה 10: +3 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "12, ואחריה דרגות התקפה ג–מ"), ("שריון", "כל סוג; מותר מגן"),
           ("נשק", "כל נשק קטן או בינוני לקרב פנים אל פנים; קשת קצרה ורובי-קשת. לא קשת ארוכה")],
    abilities=[
        "<b>זיוונות:</b> רואה חום בחושך עד 20 מ׳. לא עובדת ליד אור רגיל או קסום, ולא מספיקה כדי לקרוא.",
        "<b>גילוי:</b> מחפש מלכודות, קירות זזים, מעברים משופעים ובנייה חדשה. המנחה מגלגלת ק6, הצלחה ב-1–2.",
        "<b>שפות:</b> מדוברת, שפת הנטייה, ועוד גמדית, נומית, גובלינית וקובולדית.",
        "<b>תמרוני לוחם:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות. ב-660,000 נק״נ: אפשרויות הקרב של הלוחם "
        "ושתי התקפות בסיבוב; ב-2,200,000 נק״נ: שלוש.",
        "<b>אחרי דרגה 12:</b> הגמד לא עולה בדרגה, אבל צובר <b>דרגות התקפה</b> (ג עד מ) שמשפרות את ה-THAC0. "
        "קוביות הפגיעה וגלגולי ההצלה נשארים כמו בדרגה 12.",
        "<b>ב-1,400,000 נק״נ:</b> חצי נזק מלחשים ומיכולות דמויות לחש (רבע נזק בגלגול הצלה מוצלח). לא כולל נשיפת דרקון.",
    ],
)

ELF = dict(
    key="elf", file="elf.html", name="אלף", en="Elf", pages="24–26",
    lead="לוחם וקוסם בגוף אחד: לובש שריון, נלחם בכל נשק ומטיל לחשי קוסם. מגיע רק לדרגה 10, ואחריה דרגות התקפה.",
    facts=[("דרישות ראשיות", "כוח ותבונה"), ("דרישות נוספות", "תבונה 9 ומעלה"),
           ("בונוס ניסיון", "+5% לכוח 13 ומעלה ותבונה 13–15; +10% לכוח 13 ומעלה ותבונה 16–18"),
           ("קוביות פגיעה", "1ק6 לכל דרגה עד דרגה 9. בדרגה 10: +2 נק״פ, בלי התאמת כושר"),
           ("דרגה מרבית", "10, ואחריה דרגות התקפה ד–מ"), ("שריון", "כל סוג; מותר מגן"), ("נשק", "כל סוג")],
    abilities=[
        "<b>לחשים:</b> לחשי קוסם, עם ספר לחשים כמו של הקוסם, לפי הטבלה. אחרי דרגה 10 מספר הלחשים לא עולה.",
        "<b>זיוונות:</b> כמו הגמד – רואה חום בחושך עד 20 מ׳.",
        "<b>שפות:</b> מדוברת, שפת הנטייה, ועוד אלפית, נולית, הובגובלינית ואורקית.",
        "<b>גילוי:</b> מוצא דלתות סודיות ונחבאות בסיכוי 1 מ-3 – רק כשאומרים למנחה שמחפשים.",
        "<b>חסין לשיתוק של גועל.</b> שיתוק אחר (כמו של זחל נבלות) פועל עליו כרגיל.",
        "<b>תמרוני לוחם:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות.",
        "<b>ב-850,000 נק״נ:</b> אפשרויות הקרב של הלוחם – מכה, הדיפה ופירוק מנשק – ושתי התקפות בסיבוב. "
        "ב-2,600,000 נק״נ: שלוש התקפות. אף פעם לא ארבע.",
        "<b>ב-1,600,000 נק״נ:</b> חצי נזק מכל נשיפה, רבע נזק בגלגול הצלה מוצלח (תמיד לפחות נקודה אחת).",
        "<b>דרגה 9:</b> נקרא אדון קוסם או גבירה קוסמת, ויכול לבנות מבצר ביער שמשתלב בטבע. חיות היער עד 8 ק״מ "
        "מסביב נעשות ידידותיות: מזהירות מזרים ומעבירות הודעות.",
    ],
)

HALFLING = dict(
    key="halfling", file="halfling.html", name="זוטון", en="Halfling", pages="26–27",
    lead="קטן, אוהב בית ונוחות, וקשה מאוד לראות אותו ביער. נלחם כמו לוחם ושורד כמו גמד.",
    facts=[("דרישות ראשיות", "כוח וזריזות"), ("דרישות נוספות", "זריזות 9 ומעלה וכושר 9 ומעלה"),
           ("בונוס ניסיון", "+5% אם כוח או זריזות 13 ומעלה; +10% אם שניהם 13 ומעלה"),
           ("קוביות פגיעה", "1ק6 לכל דרגה עד דרגה 8"),
           ("דרגה מרבית", "8, ואחריה דרגות התקפה א–כ"),
           ("שריון", "כל סוג ומותר מגן, אבל רק בגודל של זוטון"),
           ("נשק", "כל נשק קטן לקרב פנים אל פנים; קשת קצרה ורובה-קשת קל")],
    abilities=[
        "<b>בונוסים בקרב:</b> −2 לדירוג השריון מול יצורים גדולים מאדם (דרג״ש 6 נעשה 4); +1 להתקפה עם כלי קליעים; "
        "+1 ליוזמה אישית. גדול מאדם: ענק או עצום בתיאור, חיה גדולה מאדם, או יצור לא דמוי-אדם עם 4 ק״פ ומעלה.",
        "<b>הסתתרות:</b> בלי לזוז. ביער ובסבך 90%; בתוך מבנה, בצל או מאחורי מחסה, 33%. המנחה מגלגלת ק100. "
        "אור חזק, או אור שהזוטון עצמו נושא, מבטלים את הסיכוי.",
        "<b>תמרון לוחם:</b> כיוון חנית כנגד הסתערות. קטן מדי לתקיפה ברומח.",
        "<b>ב-300,000 נק״נ:</b> חצי נזק מלחשים ומיכולות דמויות לחש (רבע בגלגול הצלה מוצלח).",
        "<b>ב-900,000 נק״נ:</b> אפשרויות הקרב של הלוחם ושתי התקפות בסיבוב. פירוק מנשק לא עובד מול יריב בגודל ענק. "
        "ב-3,000,000 נק״נ: שלוש התקפות.",
        "<b>ב-2,100,000 נק״נ:</b> חצי נזק מכל נשיפה (רבע בגלגול הצלה מוצלח).",
        "<b>מבצר:</b> בכל דרגה, כשיש כסף. בדרגה 8 הזוטון נקרא שריף.",
    ],
)

MYSTIC = dict(
    key="mystic", file="mystic.html", name="מיסטיקן", en="Mystic", pages="29–31", optional=True,
    lead="נזיר ממנזר שנלחם בידיים חשופות, בלי שריון. ככל שהוא עולה בדרגה הוא מהיר יותר, קשה לפגוע בו, ותוקף יותר פעמים.",
    facts=[("דרישות ראשיות", "כוח וזריזות"), ("דרישות נוספות", "חוכמה 13 ומעלה וזריזות 13 ומעלה"),
           ("בונוס ניסיון", "+5% לכוח 13–15, +10% לכוח 16–18. מיסטיקן אקרובט: −20%"),
           ("קוביות פגיעה", "1ק6 לכל דרגה עד דרגה 9. מדרגה 10: +2 נק״פ לדרגה, בלי התאמת כושר"),
           ("דרגה מרבית", "16"),
           ("שריון", "אסור שריון ואסור מגן, וגם חפצי קסם מגוננים (טבעות, גלימות וכדומה)"),
           ("נשק", "כל סוג; רבים מעדיפים ידיים חשופות או מקל הליכה")],
    abilities=[
        "<b>בטבלה:</b> דירוג השריון, התנועה (מ׳ לתור), מספר ההתקפות בסיבוב (בידיים או בנשק לקרב פנים אל פנים "
        "ונשק מוטל, לא בכלי קליעים) והנזק בידיים חשופות. מוסיפים בונוס כוח לנזק.",
        "<b>יכולות גנב:</b> כמו גנב באותה דרגה – מציאת מלכודות, פירוק מלכודות, תנועה חרישית, טיפוס על קירות "
        "והתחבאות בצללים.",
        "<b>תמרוני לוחם:</b> כיוון חנית כנגד הסתערות (לא תקיפה ברומח). בדרגה 9: מכה, הדיפה ופירוק מנשק – "
        "בלי התקפות מרובות, בנשק או בידיים.",
        "<b>אקרובטיקה</b> (לא לכל מיסטיקן): קפיצות, גלגולים, תפיסות, תנופות ושיווי משקל. הסיכוי באחוזים: "
        "פי 3 מהזריזות ועוד פי 2 מהדרגה. בהצלחה חוצה שטח קשה בלי להאט, או חוצה שורת אויבים. מחיר: −20% לנק״נ.",
        "<b>אורח חיים:</b> מקבל נק״נ על אוצר רק אם תרם אותו לנזקקים, ונותן 10% למנזר. כל רכושו שייך למנזר. "
        "מפר שבועה – מגורש מהמנזר.",
        "<b>דרגות גבוהות:</b> בדרגה 9 נקרא מורה או מורה. רק 7 מיסטיקנים בכל דרגה 10–12, 5 בכל דרגה 13–15 ו-3 בדרגה 16: "
        "כדי לעלות מנצחים אחד מהם בקרב בלי נשק.",
    ],
)

MYSTIC_ABILITIES = [
    ("מודעות", 2, "מופתע רק ב-1 בק6."),
    ("ריפוי עצמי", 4, "פעם ביום: מתרכז סיבוב אחד ומרפא לעצמו נקודת פגיעה אחת לכל דרגה."),
    ("דיבור עם חיות", 6, "מדבר עם כל חיה רגילה או ענקית, כמה שרוצה. החיה לא חייבת לענות."),
    ("עמידות", 8, "חצי נזק מכל לחש ונשיפה שגורמים נזק, רבע בגלגול הצלה מוצלח (מעגלים למטה, לפחות 1)."),
    ("דיבור עם כל אחד", 10, "מדבר עם כל יצור חי שיש לו שפה, כמה שרוצה."),
    ("מחסום מוח", 12, "חסין לתע״ח, עצירה והאטה, להקסמה, למשימה ולפיקוד."),
    ("היעלמות", 14, "פעם ביום: מתרכז סיבוב, ואף יצור חי או אל-מת לא רואה אותו – סיבוב לכל דרגה, או עד שהוא תוקף."),
    ("מגע עדין", 16, "פעם ביום, בגלגול פגיעה: הקסמה, ריפוי כל, מוות, משימה או שיתוק. בלי גלגול הצלה; 24 שעות "
                     "(המוות לתמיד). לא עובד על יצור עם יותר קוביות פגיעה מדרגת המיסטיקן."),
]

CLASSES = [CLERIC, FIGHTER, MU, THIEF, DWARF, ELF, HALFLING, MYSTIC]  # book order (ch. 2)


def class_sections(c):
    """(id, title, html) for a class page."""
    k = c["key"]
    s = [("about", "בקצרה", facts(c["facts"] + [("בספר", f"עמודים {c['pages']}")]))]
    if k == "fighter":
        lv = level_table(T.FIGHTER_XP, 8, 2, T.THAC0_FIGHTER)
        sv = saves_table(T.FIGHTER_SAVES, ("אדם רגיל", T.NORMAL_MAN_SAVES), SAVES_HOW + " אדם רגיל: מי שאינו הרפתקן.")
    elif k == "cleric":
        lv = level_table(T.CLERIC_XP, 6, 1, T.THAC0_CTD, T.CLERIC_SPELLS, 7)
        sv = saves_table(T.CLERIC_SAVES, last_note=SAVES_HOW)
    elif k == "mu":
        lv = level_table(T.MU_XP, 4, 1, T.THAC0_MU, T.MU_SPELLS, 9)
        sv = saves_table(T.MU_SAVES, last_note=SAVES_HOW)
    elif k == "thief":
        lv = level_table(T.THIEF_XP, 4, 2, T.THAC0_CTD)
        sv = saves_table(T.THIEF_SAVES, last_note=SAVES_HOW)
    elif k == "dwarf":
        lv = level_table(T.DWARF_XP, 8, 3, T.THAC0_FIGHTER, ranks=T.DWARF_RANKS)
        sv = saves_table(T.DWARF_SAVES, last_note=SAVES_HOW + " אחרי דרגה 12 – כמו בדרגה 12.")
    elif k == "elf":
        lv = level_table(T.ELF_XP, 6, 2, T.THAC0_FIGHTER, T.ELF_SPELLS, 5, ranks=T.ELF_RANKS)
        sv = saves_table(T.ELF_SAVES, last_note=SAVES_HOW + " אחרי דרגה 10 – כמו בדרגה 10.")
    elif k == "halfling":
        lv = level_table(T.HALFLING_XP, 6, 0, T.THAC0_FIGHTER, ranks=T.HALFLING_RANKS, cap=8)
        sv = saves_table(T.HALFLING_SAVES, last_note=SAVES_HOW + " אחרי דרגה 8 – כמו בדרגה 8.")
    elif k == "mystic":
        lv = level_table(T.MYSTIC_XP, 6, 2, T.THAC0_FIGHTER,
                         extra_head=["דרג״ש", "תנועה<br>(מ׳)", "התקפות", "נזק<br>בידיים", "יכולת חדשה"],
                         extra_cols=mystic_cols)
        sv = saves_table(T.MYSTIC_SAVES, last_note=SAVES_HOW)
    ranks_note = (" <b>דרגות התקפה</b> (אחרי הדרגה המרבית): צוברים נק״נ כרגיל, וכל דרגת התקפה משפרת את ה-THAC0."
                  if k in ("dwarf", "elf", "halfling") else "")
    if k in ("dwarf", "elf", "halfling", "mystic"):
        ranks_note += (f' חוק משתנה: עד דרגה 36 – <a href="{VR_PAGE[4:]}#{k}">{VR_TITLE}</a> '
                       f'(<a href="{VR_PAGE[4:]}#xp-table">טבלת ניסיון מורחבת</a>).')
    s.append(("levels", "עלייה בדרגה", lv + note(THAC0_HOW) + (f'<p class="note">{ranks_note}</p>' if ranks_note else "")))
    s.append(("saves", "גלגולי הצלה", sv))
    s.append(("abilities", "יכולות", bullets(c["abilities"])))
    if k == "fighter":
        body = "".join(f'<h3>{n} <span class="sub">{w}</span></h3>' + bullets(items) for n, w, items in TRAVELING)
        s.append(("traveling", "לוחמים נודדים", note("בדרגה 9 ומעלה, לוחם שלא לקח אדמה יכול להפוך לאחד מאלה. "
                                                      "היכולות לא באות לבד: צריך לעמוד בתנאים.") + body))
    if k == "cleric":
        s.append(("turn", "גירוש אל-מתים", turn_table() + note(TURN_LEGEND)))
        s.append(("druid", "דרואיד (אופציונלי)", facts(DRUID)))
    if k == "thief":
        s.append(("skills", "מיומנויות גנב", thief_table()
                  + note(f'הגנב חלש מדי? חוקי בית נפוצים לחיזוק שלו ב<a href="{TO_PAGE[4:]}">{TO_TITLE}</a>.')))
    if k == "mystic":
        body = facts([(f"{n} <span class=\"lv\">דרגה {lv}</span>", t) for n, lv, t in MYSTIC_ABILITIES])
        s.append(("mystic-abilities", "יכולות מיסטיקן", body))
        rows = [[str(lv), w] for lv, w in T.MYSTIC_UNARMED]
        s.append(("unarmed", "התקפה בידיים חשופות",
                  note("מדרגה 2 הידיים של המיסטיקן פוגעות ביצורים שרק נשק מיוחד פוגע בהם, כאילו היה זה הנשק בטבלה – "
                       "בלי הבונוסים שלו להתקפה ולנזק. מיסטיקן בדרגה 5 פוגע בגרגויל.")
                  + table(["מדרגה", "פוגע כמו"], rows, "narrow", ["n", ""])))
    return s


# ---------------------------------------------------------------- overview and equipment

def overview_sections():
    rows = []
    for c in CLASSES:
        f = dict(c["facts"])
        prime = f.get("דרישה ראשית") or f.get("דרישות ראשיות")
        hd = f["קוביות פגיעה"].split(" ")[0].removeprefix("1")
        rows.append([f'<a href="{c["file"]}">{c["name"]}</a>' + (" *" if c.get("optional") else ""),
                     prime, dice(hd), fix(f["דרגה מרבית"].split(",")[0]), fix(f["שריון"]), fix(f["נשק"].split(".")[0])])
    s = [("compare", "המקצועות במבט אחד",
          table(["מקצוע", "דרישה ראשית", "קוביית<br>פגיעה", "דרגה<br>מרבית", "שריון", "נשק"], rows, "compare",
                ["", "", "n", "n", "", ""])
          + note("* מקצוע אופציונלי: המנחה מחליטה אם הוא קיים במשחק. דרואיד הוא כוהן נייטרלי מדרגה 9 ומעלה – "
                 "ראו בדף הכוהן."))]
    s.append(("read", "איך קוראים את הטבלאות", bullets([
        "<b>נק״נ:</b> נקודות הניסיון שצריך כדי להגיע לדרגה.",
        "<b>קוביות פגיעה:</b> בכל דרגה מגלגלים קובייה ומוסיפים את בונוס הכושר. אחרי דרגה 9 מוסיפים מספר קבוע "
        "של נקודות, בלי בונוס.",
        "<b>THAC0:</b> " + THAC0_HOW,
        "<b>גלגולי הצלה:</b> " + SAVES_HOW,
        "<b>בונוס ניסיון:</b> ערך גבוה בדרישה הראשית מוסיף אחוזים לכל נק״נ שהדמות מרוויחה.",
        "<b>בני אדם וחצאי-אדם:</b> גמד, אלף וזוטון מגיעים לדרגה מרבית נמוכה, ואחריה צוברים <b>דרגות התקפה</b> "
        "(א–מ) שמשפרות רק את ה-THAC0.",
    ])))
    return s


def weapons_table():
    head = ["נשק", "נזק", "טווח<br>קצר", "טווח<br>בינוני", "טווח<br>ארוך", "מחיר<br>(פ״ז)", "עומס<br>(מט׳)", "גודל", "הערות"]
    rows = []
    for group, items in E.WEAPONS:
        rows.append(("group", group))
        for name, dmg, rng, cost, enc, notes, size in items:
            r = rng or ("", "", "")
            letters = ", ".join(ltr(x) if x[0].isdigit() else x for x in (E.NOTE_LETTERS[n] for n in notes.split()))
            if name in WEAPON_DESC:
                name = f'<a href="{WA_PAGE[4:]}#w-{WEAPON_DESC[name]}">{name}</a>'
            rows.append([name, num(dmg) if dmg != "אין" else "אין", *(str(x) for x in r), num(cost), num(enc),
                         E.SIZES[size], letters])
    out = table(head, rows, "weapons", ["", "n", "n", "n", "n", "n", "n", "", ""]) + note(
        f'שם הנשק מקשר לתיאור שלו ב<a href="{WA_PAGE[4:]}">{WA_TITLE}</a>.')
    legend = "".join(f"<dt>{ltr(k) if k[0].isdigit() else k}</dt><dd>{fix(v)}</dd>" for k, v in E.NOTE_TEXT)
    return out + ('<p class="note">הטווח במטרים. בטווח קצר +1 להתקפה, בטווח ארוך −1; מעבר לטווח הארוך אי אפשר לפגוע. '
                  'בחוץ הטווחים פי שלושה.</p>'
                  f'<dl class="legend">{legend}</dl>')


def equipment_sections():
    coins = table(["", *[f'{a}<br><span class="sub">{n}</span>' for a, n, _ in E.COINS]],
                  [[f'<b class="nw">1 {a}</b>'] + [num(v1 // v2) if v1 >= v2 else "–" for _, _, v2 in E.COINS]
                   for a, _, v1 in E.COINS], "coins", ["", "n", "n", "n", "n", "n"])
    s = [("money", "כסף", note("כל דמות חדשה מתחילה עם 3ק6 × 10 פ״ז, ושניים-שלושה זוגות בגדים פשוטים, נעליים, "
                               "חגורה ופאוץ׳.") + coins
          + note("כמה שווה מטבע אחד מהשורה, במטבעות של העמודה. מטבע אחד שוקל עומס של 1 מט׳."))]
    s.append(("weapons", "כלי נשק", weapons_table()))
    ammo = table(["נשק", "תחמושת", "כמות<br>רגילה", "מחיר<br>(פ״ז)", "יריות<br>למט׳"],
                 [[w, a, str(n), str(c), str(e)] for w, a, n, c, e in E.AMMO], "narrow", ["", "", "n", "n", "n"])
    s.append(("ammo", "תחמושת", ammo + note("המחיר כולל אשפה או נרתיק פשוטים. אותה תחמושת לקשת קצרה וארוכה, "
                                            "ולקנה נשיפה קצר וארוך.")))
    armor = table(["דרג״ש", "שריון", "מחיר (פ״ז)", "עומס (מט׳)", "הערות"],
                  [[num(ac), f'<a href="{WA_PAGE[4:]}#{ARMOR_DESC[n]}">{n}</a>', str(c), num(e), w]
                   for ac, n, c, e, w in E.ARMOR], "", ["n", "", "n", "n", ""])
    s.append(("armor", "שריון", armor + note(f'תיאור כל שריון, חליפת השריון ושריון אוכף לסוסים – '
                                          f'<a href="{WA_PAGE[4:]}">{WA_TITLE}</a>.') + bullets([
        "<b>מגן:</b> מוריד 1 מדירוג השריון, בכל גודל.",
        "<b>אחרי כל שריון בא גם כובע מתאים.</b> שריון של גזע אחר לא מתאים: אלף בשריון גמד מאט, זוטון בשריון אדם "
        "מועד, וגמד לא נכנס לשריון זוטון.",
        "<b>חליפת שריון:</b> דרג״ש 0 (−1 עם מגן). מורידה נקודה אחת לכל קוביית נזק מאש, קור, גז, חומצה ונשיפה "
        "(לפחות 1 לקובייה), ו-+2 לגלגול ההצלה מהם. רועשת (נשמעת עד 40 מ׳), תנועה 10 מ׳ לתור, −5 לירי (חוץ "
        "מרובה-קשת), ולבד −1 להפתעה. נתפרת למידות של לובש אחד; לובשים אותה שני תורים.",
    ])))
    gear = table(["פריט", "תיאור", "מחיר", "עומס (מט׳)"],
                 [[n, fix(d), fix(c), e] for n, d, c, e in E.GEAR], "gear", ["", "", "n", "n"])
    s.append(("gear", "ציוד הרפתקנות", gear + note(
        "* העומס כשהוא ריק; מלא – מוסיפים את עומס התכולה (פאוץ׳ חגורה מלא: 55 מט׳). "
        "** העומס כשהוא ארוז; בגדים שלובשים לא נחשבים. "
        "*** אשפה ריקה; מלאה (20 חיצים או 30 קליעים) – 10 מט׳ בסך הכול.")))
    animals = table(["חיה", "מחיר (פ״ז)"], [[n, num(c)] for n, c in E.RIDING_ANIMALS], "narrow", ["", "n"])
    land = table(["פריט", "מחיר (פ״ז)", "תכולה (מט׳)", "הערה"],
                 [[n, num(c), fix(cap), x] for n, c, cap, x in E.LAND_GEAR], "", ["", "n", "n", "n"])
    s.append(("land", "תחבורה ביבשה", animals + land + note(
        "א – העומס שהפריט עצמו מוסיף למשא של הסוס: שק אוכף מלא הוא 900 מט׳. "
        "ב – התכולה עם סוס עבודה אחד / עם שניים; שתי פרדות במקום סוס אחד. מריצה ועגלה לא עוברות מדבר, יער, הרים או ביצה "
        "בלי דרך, ומעל 20 מ׳ לתור הן עלולות להישבר או להתהפך.")))
    ships = []
    for n, cost, row, sail, mar, cap, km, mr, hull, ac in E.SHIPS:
        ships.append([n, fix(cost), row, sail, mar, num(cap), num(km[0] or "—"), num(km[1] or "—"),
                      num(mr[0] or "—"), num(mr[1] or "—"), fix(hull), ac])
    s.append(("siege", "ציוד מצור", note(f'כלי מצור (בליסטרה, מעוט, מרגמה, קדח, איל ניגוח) וציוד מצור כללי – '
                                           f'<a href="{SIEGE_PAGE[4:]}">{SIEGE_TITLE}</a>.')))
    s.append(("water", "תחבורה במים", table(
        ["כלי שיט", "מחיר<br>(פ״ז)", "חותרים", "מלחים", "נחתים", "תכולה<br>(מט׳)", "ק״מ ליום<br>בחתירה",
         "ק״מ ליום<br>במפרש", "מ׳ לסיבוב<br>בחתירה", "מ׳ לסיבוב<br>במפרש", "נקודות<br>גוף", "דרג״ש"],
        ships, "ships", ["", "n", "n", "n", "n", "n", "n", "n", "n", "n", "n", "n"]) + note(
        "התכולה היא מעבר לצוות: סירת נהר נושאת 8 אנשים ועוד 40,000 מט׳ מטען. בלי רוח, או ברוח נגדית, "
        "כלי שיט בלי חותרים לא זז. רב החובל לא כלול בצוות. "
        "† באוניה ארוכה המלחים הם גם החותרים והנחתים. "
        "†† לכל קטע של 3×3 מ׳ (100 פ״ז לקטע מקצועי). "
        "‡ בספינת מפרש אין נחתים; ספינה שהוסבה למעבורת כוחות נושאת את מספר הנחתים הזה ועולה 1/3 יותר.")))
    move = table(["עומס (מט׳)", "מהירות רגילה<br>(מ׳ לתור)", "מהירות היתקלות<br>(מ׳ לסיבוב)",
                  "מהירות ריצה<br>(מ׳ לסיבוב)"],
                 [[fix(e), str(a), str(b), str(c)] for e, a, b, c in E.MOVEMENT], "narrow", ["n", "n", "n", "n"])
    s.append(("encumbrance", "עומס ותנועה", move + note(
        "מחברים את העומס של כל מה שהדמות נושאת: נשק, שריון, ציוד ומטבעות. 10 מט׳ הם בערך חצי ק״ג. "
        "בחוץ המרחקים פי שלושה. רצים לכל היותר 30 סיבובים, ואז נחים 3 תורים. "
        "קבוצה זזה במהירות של האיטי שבה (עמ׳ 88).")))
    return s


# ---------------------------------------------------------------- chapter 4 descriptions (pp. 63-68, data/weapons_armor.py)
WA_PAGE, WA_TITLE = "ref/weapons-armor.html", "תיאורי נשק ושריון"
WA_LEAD = ("מה כל כלי נשק עושה: בלקג׳ק, בולה, רשת ושוט עם טבלת ההשפעות המיוחדות, קני נשיפה, כלי מוט וכלי מגן, "
           "נשק ביד אחת בשתי ידיים; שריונות, חליפת השריון ושריון אוכף לסוסים ולחיות אחרות.")
WA_LINKS = {"effects": "#effects", "polearms": "#polearms", "shields": "#shields", "nets": "#nets"}
WEAPON_DESC = {n: wid for wid, _he, _en, _t, names in WA.WEAPONS for n in names}
ARMOR_DESC = {"שריון עור": "a-leather", "שריון קשקשים": "a-scale", "שריון שרשראות": "a-chain",
              "שריון רצועות": "a-banded", "שריון לוחות": "a-plate", "חליפת שריון": "suit", "מגן": "a-shield"}


def wa_text(text):
    if isinstance(text, list):
        return '<ul class="bullets">' + "".join(f"<li>{linked(i, WA_LINKS)}</li>" for i in text) + "</ul>"
    return linked(text, WA_LINKS)


def wa_rows(rows, prefix=""):
    out = []
    for r in rows:
        rid, term, text = r if len(r) == 3 else ("", *r)
        out.append((f'<dt id="{prefix}{rid}">' if rid else "<dt>") + f"{term}</dt><dd>{wa_text(text)}</dd>")
    return '<dl class="rules">' + "".join(out) + "</dl>"


def weapons_armor_sections():
    W = WA
    eff = table(["דרגת הקורבן<br>או קב״פ", "בונוס<br>להצלה", "בלקג׳ק", "בולה, רשת<br>או שוט", "קנה נשיפה"],
                [[rich(a), rich(b), c, d, "לפי הרעל"] for a, b, c, d in W.EFFECTS], "rolltbl")
    effects = note(REF_NOTE) + eff + notes([W.EFFECTS_NOTE]) + wa_rows(W.EFFECT_TERMS)
    items = sorted(W.WEAPONS, key=lambda w: w[1].replace("־", " "))
    weapons = (notes([W.TWO_HANDED]) + '<dl class="rules">' + "".join(
        f'<dt id="w-{wid}">{he} <span class="en-name" lang="en">{html.escape(en)}</span></dt><dd>{wa_text(t)}</dd>'
        for wid, he, en, t, _ in items) + "</dl>"
        + note('הנזק, הטווח, המחיר וההערות של כל נשק – <a href="equipment.html#weapons">בטבלת כלי הנשק</a>.'))
    nets = (wa_text(W.NETS) + "<h4>טבלת רשתות</h4>"
            + table(["גודל הקורבן", "אורך", "גודל הרשת"], [[a, rich(b), rich(c)] for a, b, c in W.NET_SIZES],
                    "rolltbl narrow")
            + notes(["או שטח שווה במ״ר. רשת קטנה מתאימה לזוטון, בינונית לאדם, גמד ואלף."]))
    polearms = wa_text(W.POLEARMS) + wa_rows(W.POLEARM_KINDS)
    shields = wa_text(W.SHIELDS) + example(W.SHIELDS_EXAMPLE) + wa_rows(W.SHIELD_KINDS)
    two = notes(["חוק אפשרי."]) + wa_text(W.TWO_HANDS)
    armor = wa_rows(W.ARMOR_RULES) + h3("kinds", "השריונות") + wa_rows(W.ARMOR_KINDS, "a-")
    suit = wa_rows(W.SUIT) + example(W.SUIT_EXAMPLE)
    bard = (table(["דרג״ש", "שריון אוכף", "מחיר (פ״ז)", "עומס (מט׳)"],
                  [[num(a), n, num(c), num(e)] for a, n, c, e in W.BARDING], "rolltbl narrow", ["n", "", "n", "n"])
            + wa_text(W.BARDING_RULES) + "<h4>טבלת עומס שריונות אוכף</h4>"
            + table(["חיה", "תנועה", "עומס במהירות מלאה (מט׳)", "עומס בחצי מהירות (מט׳)"],
                    [[a, fix(move(m)), num(f), num(h)] for a, m, f, h in W.BARDING_ANIMALS], "rolltbl",
                    ["", "n", "n", "n"])
            + h3("barding-other", "שריון אוכף לחיות אחרות") + notes([W.BARDING_OTHER]) + example(W.BARDING_EXAMPLE) + notes(["* " + W.BARDING_MISPRINT]))
    return [("effects", "טבלת ההשפעות המיוחדות", effects),
            ("weapons", "תיאורי כלי נשק", weapons),
            ("nets", "רשתות", nets),
            ("polearms", "כלי מוט", polearms),
            ("shields", "כלי מגן", shields),
            ("two-hands", "נשק ביד אחת בשתי ידיים", two),
            ("armor", "תיאורי שריונות", armor),
            ("suit", "חליפת שריון", suit),
            ("barding", "שריונות אוכף", bard)]


def weapons_armor_rows():
    rows = [[he, en, "תיאור כלי נשק", f"{WA_PAGE}#w-{wid}", plain(wa_text(t))[:200]]
            for wid, he, en, t, _ in WA.WEAPONS if not str(t).startswith("ראו")]
    rows += [[n, "", "תיאור שריון", f"{WA_PAGE}#a-{aid}", plain(rich(t))[:200]] for aid, n, t in WA.ARMOR_KINDS]
    rows.append(["חליפת שריון", "Suit Armor", "תיאור שריון", f"{WA_PAGE}#suit",
                 "דרג״ש 0, פחות נזק מנשיפה, רועשת ואיטית"])
    rows.append(["שריון אוכף", "Barding", "ציוד", f"{WA_PAGE}#barding",
                 "שריון לסוסים ולחיות רכיבה: דרג״ש, מחיר ועומס"])
    rows.append(["טבלת ההשפעות המיוחדות של כלי נשק", "Weapon Special Effects Table", "ציוד", f"{WA_PAGE}#effects",
                 "עילפון, הימום, עיכוב, סיבוך, האטה"])
    rows.append(["כלי מוט", "Polearms", "ציוד", f"{WA_PAGE}#polearms", "הלמן, דקר, גרזן מוט, נשק־מוט"])
    rows.append(["רשתות", "Nets", "ציוד", f"{WA_PAGE}#nets", "טבלת גודל הרשת לפי גודל הקורבן"])
    return rows


# ---------------------------------------------------------------- sieges (chs. 4, 8, 9; data/siege.py)
SIEGE_PAGE, SIEGE_TITLE = "ref/siege.html", "מצור ומכונת המצור"
SIEGE_LEAD = ("כלי מצור וציוד מצור, מומחי מצור, נזק למבנים ושריפות, ומכונת המצור: אפשרויות התוקף והמגן, הכנות, "
              "סדר המאורעות, נפגעים, תחמושת, שכר ומזון, יחידות מיוחדות, בנייה בשטח ונזק לביצורים בסוף המצור.")
SIEGE_LINKS = {"fire": "#fire", "machine": "#machine", "warmachine": "#war-machine",
               "army": "../sheets/army.html", "mercenaries": "npcs.html#mercenaries",
               "fortifications": "strongholds.html#fortifications", "ammo": "#accounting",
               "food": "spells-cleric.html#s-create-food", "water": "spells-cleric.html#s-create-water"}


def sg_text(text):
    if isinstance(text, list):
        return '<ul class="bullets">' + "".join(f"<li>{linked(i, SIEGE_LINKS)}</li>" for i in text) + "</ul>"
    return linked(text, SIEGE_LINKS)


def sg_rows(rows, prefix=""):
    out = []
    for r in rows:
        rid, term, text = r if len(r) == 3 else ("", *r)
        out.append((f'<dt id="{prefix}{rid}">' if rid else "<dt>") + f"{term}</dt><dd>{sg_text(text)}</dd>")
    return '<dl class="rules">' + "".join(out) + "</dl>"


def siege_sections():
    G = SG
    def rng(r):
        if not r:
            return "—"
        return ltr(f"{r[0]}/{r[1]}/{r[2]}") + (f" (מינ׳ {r[3]})" if r[3] else "")
    weapons_tbl = table(["כלי", "מחיר<br>(פ״ז)", "עומס<br>(מט׳)", "דרג״ש", "נק״פ", "צוות<br>מלא", "טווח (מ׳)", "נזק",
                         "קצב<br>אש", "תחמושת<br>לשבוע (פ״ז)"],
                        [[f'<a href="#sw-{w[0]}">{w[1]}</a>' if w[0] not in ("light-catapult", "heavy-catapult")
                          else f'<a href="#sw-catapult">{w[1]}</a>',
                          num(w[3]), num(w[4]) + ("*" if w[13] else ""), num(w[5]), num(w[6]), num(w[7]), rng(w[8]),
                          num(w[9]), w[10], num(w[12]) if w[12] else "—"] for w in G.WEAPONS], "rolltbl",
                        ["", "n", "n", "n", "n", "n", "n", "n", "n", "n"])
    weapons = (note(REF_NOTE) + weapons_tbl + sg_text(G.WEAPON_COLUMNS)
               + "<h3>תיאור כלי המצור</h3>" + sg_rows(G.WEAPON_TEXT, "sw-")
               + h3("ammo-kinds", "תחמושת חלופית") + sg_rows(G.AMMO))
    eq_tbl = table(["ציוד", "מחיר", "גודל רגיל", "עומס<br>(מט׳)", "דרג״ש", "דרג״ש+", "נק״פ"],
                   [[f'<a href="#se-{e[0]}">{e[1]}</a>', rich(e[3]), rich(e[4]), num(e[5]) + "*", num(e[6]),
                     num(e[7]) if e[7] else "0", num(e[8])] for e in G.EQUIPMENT], "rolltbl",
                   ["", "", "", "n", "n", "n", "n"])
    equipment = eq_tbl + sg_text(G.EQUIPMENT_NOTES[:2]) + sg_rows(G.EQUIPMENT_TEXT, "se-")
    specialists = sg_rows([(a, f"{rich(b)}. {c}") for a, b, c in G.SPECIALISTS]) + notes([G.SPECIALISTS_NOTE])
    structural = (f"<p>{sg_text(G.COMBAT_INTRO)}</p>" + "<h3>סוגי התקפות</h3>" + sg_rows(G.ATTACK_KINDS)
                  + "<h3>סוגי מטרות</h3>" + sg_rows(G.TARGET_KINDS)
                  + h3("checklist", "נוהל ההתקפות המיוחדות") + sg_rows(G.CHECKLIST)
                  + h3("special", "סוגי נזק מיוחדים") + sg_rows(G.SPECIAL) + sg_text(G.SPECIAL_NOTES))
    fire = sg_text(G.FIRE)
    war = sg_text(G.WAR_MACHINE_SIEGE) + note('גם בסיכום שב<a href="../sheets/army.html">דף מכונת המלחמה</a>.')
    machine = ("".join(f"<p>{sg_text(t)}</p>" for t in G.MACHINE_INTRO)
               + h3("attacker", "אפשרויות המצור של התוקף") + sg_rows(G.ATTACKER_OPTIONS)
               + h3("defender", "אפשרויות המצור של המגן") + sg_text(G.DEFENDER_OPTIONS))
    prep = '<ol class="steps">' + "".join(f"<li>{sg_text(t)}</li>" for t in G.PREPARATIONS) + "</ol>"
    order = ('<ol class="steps">' + "".join(f"<li><b>{a}.</b> {sg_text(b)}</li>" for a, b in G.ORDER) + "</ol>"
             + h3("tactic-results", "תוצאות לפי הטקטיקה של התוקף") + sg_rows(G.RESULTS) + example(G.BOMBARD_EXAMPLE)
             + h3("casualties", "נפגעים")
             + table(["טקטיקת התוקף", "מהארטילריה של התוקף – אצל המגן", "אצל התוקף"],
                     [[a, ltr(b), ltr(c)] for a, b, c in G.CASUALTY_SPLIT], "rolltbl narrow", ["", "n", "n"])
             + sg_text(G.CASUALTIES))
    br = (table(["כלי", "צוות מלא", "ד״ק+", "תחמושת לשבוע (פ״ז)"],
                [[w[1], num(w[7]), ltr(f"+{w[11]}"), num(w[12]) if w[12] else "—"] for w in G.WEAPONS],
                "rolltbl narrow", ["", "n", "n", "n"])
          + notes([G.CREW])
          + table(["ציוד", "ד״ק+"], [[e[1], rich(e[9])] for e in G.EQUIPMENT], "rolltbl narrow")
          + sg_text(G.EQUIPMENT_NOTES[2:])
          + note('בונוס הד״ק של כל חלק בביצור – בעמודה ד״ק+ של <a href="strongholds.html#fortifications">'
                 'טבלת הביצורים</a>.'))
    food = table(["דרגת הכוהן", "אנשים ללחש", "מקסימום", "דרגת הכוהן", "אנשים ללחש", "מקסימום"],
                 [[num(a[0]), num(a[1]), num(a[2])] + ([num(b[0]), num(b[1]), num(b[2])] if b else ["", "", ""])
                  for a, b in zip(G.CREATE_FOOD[:14], G.CREATE_FOOD[14:] + [None])], "rolltbl",
                 ["n"] * 6)
    accounting = (sg_rows(G.ACCOUNTING) + "<h4>טבלת הכוהנים ולחש יצירת מזון</h4>" + food
                  + notes([G.CREATE_FOOD_NOTE]))
    other = (h3("concealed", "מידע מוסתר ומטעה") + sg_rows(G.CONCEALED)
             + h3("squads", "יחידות מיוחדות") + sg_text(G.SQUADS)
             + h3("field", "בנייה בשטח") + sg_text(G.FIELD) + example(G.FIELD_EXAMPLE)
             + h3("post", "אחרי המצור") + sg_rows(G.POST)
             + h3("notes", "פרטים נוספים") + sg_text(G.ADDITIONAL))
    return [("weapons", "כלי מצור", weapons),
            ("equipment", "ציוד מצור כללי", equipment),
            ("specialists", "דב״שים מומחי מצור", specialists),
            ("structural", "קרב מצור: נזק למבנים", structural),
            ("fire", "אש ושריפות", fire),
            ("war-machine", "מצור במכונת המלחמה (חוקים פשוטים)", war),
            ("machine", "מכונת המצור", machine),
            ("preparations", "הכנות למצור", prep),
            ("order", "סדר המאורעות במכונת המצור", order),
            ("bonuses", "בונוסי ד״ק של ציוד המצור", br),
            ("accounting", "חשבונות המצור: תחמושת, שכר ומחיה", accounting),
            ("other", "פרטים נוספים", other)]


def siege_rows():
    rows = [[w[1], w[2], "כלי מצור", f"{SIEGE_PAGE}#sw-{'catapult' if 'catapult' in w[0] else w[0]}",
             f"נזק {w[9]}, צוות {w[7]}, ד״ק+ {w[11]}"] for w in SG.WEAPONS]
    rows += [[e[1], e[2], "ציוד מצור", f"{SIEGE_PAGE}#se-{e[0]}", plain(rich(t))[:200]]
             for e, (_i, _n, t) in zip(SG.EQUIPMENT, SG.EQUIPMENT_TEXT)]
    rows += [[n, "", "מומחה מצור", f"{SIEGE_PAGE}#specialists", f"{plain(rich(c))} {t}"[:200]]
             for n, c, t in SG.SPECIALISTS]
    for hid, title, en, text in [
            ("machine", "מכונת המצור", "Siege Machine", "עזיבה, הפצצה, הטרדה, תקיפה"),
            ("order", "סדר המאורעות במכונת המצור", "Order of Events in Siege Machine", ""),
            ("structural", "נזק למבנים", "Structural Damage", "עץ ואבן, נוהל ההתקפות המיוחדות"),
            ("fire", "שריפות וכיבוי אש", "Fire", "התלקחות, נזק אש למבנים, כיבוי"),
            ("accounting", "יצירת מזון לצבא", "Clerics and the Create Food Spell Table", "מחיה, מנות, עייפות"),
            ("ammo-kinds", "כדורי זפת", "Pitch Shot", "תחמושת בוערת למעוט ולמרגמה")]:
        rows.append([title, en, "מצור", f"{SIEGE_PAGE}#{hid}", text])
    return rows


# ---------------------------------------------------------------- the War Machine (ch. 9, data/war_machine.py)
WAR_PAGE, WAR_TITLE = "ref/war-machine.html", "חוקי מכונת המלחמה"
WAR_LEAD = ("קרב בין צבאות: דירוג הכוח הבסיסי, רמת היחידה ודירוג הקרב, ההתאמות לקרב וטבלת התוצאות, טקטיקות, "
            "רחמים ומעשי גבורה, ותנועת צבאות עם צעידה מאולצת. החישוב נעשה לבד ב<a href=\"../sheets/army.html\">"
            "דף הצבא</a>.")
WAR_LINKS = {"mercenaries": "npcs.html#mercenaries", "siege": "#siege", "march": "#march", "tactics": "#tactics",
             "xp": "experience.html#exceptional", "move": "movement.html#land"}
BR_GROUPS = {"א": "רכובים", "ג": "קליעים", "ה": "קסם", "ח": "לחשים", "י": "תעופה", "ל": "מהירות"}


def wm(text):
    if isinstance(text, list):
        return '<ul class="bullets">' + "".join(f"<li>{linked(i, WAR_LINKS)}</li>" for i in text) + "</ul>"
    return linked(text, WAR_LINKS)


def wm_rules(rows):
    return '<dl class="rules">' + "".join(f"<dt>{rich(k)}</dt><dd>{wm(v)}</dd>" for k, v in rows) + "</dl>"


def wm_paras(items):
    return "".join(wm(t) if isinstance(t, list) else f"<p>{wm(t)}</p>" for t in items)


def wm_steps(items):
    return '<ol class="steps">' + "".join(f"<li>{wm(t)}</li>" for t in items) + "</ol>"


def mod_table(groups):
    """(id, title, how many, [(modifier, text)], ...) groups as one table with a group row each."""
    rows = []
    for g in groups:
        rows.append(("group", g[1] + (f' <span class="sub">({g[2]})</span>' if g[2] else "")))
        rows += [[ltr(m), wm(t)] for m, t in g[3]]
    return table(["התאמה", "מתי"], rows, "rolltbl narrow", ["n", ""])


def tac(v):
    """One Tactics Table result in Hebrew: נ2, נ−1, +10, תה…"""
    if v.startswith("נ"):
        return "נ" + (ltr(v[1:]) if v[1:].startswith("−") else v[1:])
    return ltr(v) if v[0] in "+−" else v


def tac_cell(c):
    if isinstance(c, str):
        return f'<span class="tac one">{tac(c)}</span>'
    return f'<span class="tac"><span>{tac(c[0])}</span><i>/</i><span>{tac(c[1])}</span></span>'


def war_sections():
    W = WM
    how = (note(REF_NOTE) + wm_paras(W.INTRO) + h3("assumptions", "הנחות") + wm_steps(W.ASSUMPTIONS)
           + h3("steps", "ארבעה צעדים") + wm_steps(W.STEPS) + wm_rules(W.TERMS))
    bfr = ""
    for fid, name, text, formula in W.FACTORS:
        bfr += (h3(fid, name) + f"<p>{wm(text)}</p>"
                + '<p class="formula">' + "<br>".join(rich(l) for l in formula) + f"<br>= {name}</p>")
    bfr += f'<p class="example"><b>דוגמה:</b> {wm(W.SPECIAL_EXAMPLE)}</p>'
    bfr += h3("bfr-sum", "סכום הכול") + f"<p>{wm(W.BFR_SUM)}</p>"
    tclass = table(["דכ״ב", "רמת היחידה"], [[ltr(a), b] for a, b in RU.TROOP_CLASSES], "rolltbl narrow", ["n", ""])
    br_rows = []
    for letter, text in RU.BR_CONDITIONS:
        if letter in BR_GROUPS:
            br_rows.append(("group", BR_GROUPS[letter]))
        br_rows.append([letter, rich(text)])
    br = (wm_steps(W.BR_HOW) + table(["", "הצהרה: מוסיפים את הבונוס אם"], br_rows, "rolltbl narrow", ["n", ""])
          + h3("br-explain", "הסברים") + wm_rules(W.BR_EXPLAIN)
          + f'<p class="example"><b>דוגמה:</b> {wm(W.BR_EXAMPLE)}</p>')
    quick = (f"<p>{wm(W.QUICK_INTRO)}</p>" + wm_steps(W.QUICK_STEPS)
             + table(["קוביות פגיעה ממוצעות", "גורם"], [[fix(a), str(b)] for a, b in W.QUICK_HD],
                     "rolltbl narrow", ["", "n"])
             + note("סיכום מהיר של דירוג הקרב = דרגת המנהיג + גורם קוביות הפגיעה + 10 לכל סוג מיוחד + הנזק המקסימלי."))
    divide = wm_paras(W.DIVIDE) + f'<p class="example"><b>דוגמה:</b> {wm(W.DIVIDE_EXAMPLE)}</p>'
    pairs = W.RATIO
    ratio = table(["יחס", "התאמה", "יחס", "התאמה"],
                  [[ltr(a[0] + ":1"), ltr(f"+{a[1]}"), ltr(b[0] + ":1"), ltr(f"+{b[1]}")]
                   for a, b in zip(pairs[:7], pairs[7:])], "rolltbl narrow", ["n", "n", "n", "n"])
    combat = ("<p>מתחילים בד״ק של כל כוח, ומוסיפים או מחסירים את כל ההתאמות המתאימות.</p>"
              + h3("ratio", "יחס פלוגות") + note("אחת בלבד לכל קרב, ורק לצד הגדול; הלאה בכל 10 נוספים.") + ratio
              + h3("modifiers", "מוראל, סביבה, פני שטח, חסינויות ועייפות") + mod_table(W.MODIFIERS)
              + notes(W.TERRAIN_NOTES) + h3("combat-explain", "הסברים") + wm_rules(W.EXPLAIN))
    crt = table(["פער", "נפגעים<br>מנצח", "נפגעים<br>מפסיד", "עייפות<br>מנצח", "עייפות<br>מפסיד",
                 "מיקום<br>מנצח", "מיקום<br>מפסיד"],
                [[ltr(r[0])] + [ltr(v) if v[:1].isdigit() or v[:1] in "+−" else
                                (v[0] + ltr(v[1:]) if v[1:2] == "+" else v) for v in r[1:]]
                 for r in RU.COMBAT_RESULTS], "rolltbl", ["n"] * 7)
    results = (wm_paras(W.RESULTS) + h3("crt", "טבלת תוצאות הלחימה במכונת המלחמה") + crt
               + wm_rules(W.CRT_LEGEND) + h3("after", "החלת התוצאות") + wm_rules(W.AFTER))
    siege = (sg_text(SG.WAR_MACHINE_SIEGE)
             + note(f'חוקי המצור המורחבים – <a href="{SIEGE_PAGE[4:]}#machine">מכונת המצור</a>.'))
    names = [n for n, _ in W.TACTICS]
    tac_tbl = table(["צד ב׳ \\ צד א׳"] + [f"{i}. {n}" for i, n in enumerate(names, 1)],
                    [[f"{i}. {n}"] + [tac_cell(c) for c in row] for i, (n, row) in
                     enumerate(zip(names, W.TACTICS_TABLE), 1)], "rolltbl tactics", [""] + ["c"] * 6)
    tactics = (wm_paras(W.TACTICS_INTRO) + wm_rules(W.TACTICS) + tac_tbl
               + note("בכל משבצת: מימין – צד א׳ (הטור), משמאל – צד ב׳ (השורה).")
               + notes([WM.TACTICS_HEBREW_NOTE])
               + wm_rules(W.TACTICS_LEGEND) + f"<p>{wm(W.WITHDRAW)}</p>")
    mercy = wm_paras(W.MERCY)
    actions = f"<p>{wm(W.ACTIONS_INTRO)}</p>"
    for aid, name, many, mods, text in W.ACTIONS:
        actions += h3(aid, name) + mod_table([(aid, name, many, mods)]) + f"<p>{wm(text)}</p>"
    march = table(["רמת היחידה"] + [str(i) for i in range(1, 7)],
                  [[cls] + list(row)
                   for (_r, cls), row in zip(RU.TROOP_CLASSES, W.FORCED_MARCH)], "rolltbl", [""] + ["c"] * 6)
    movement = (wm_rules(W.MOVEMENT) + h3("march", "צעידה מאולצת") + f"<p>{wm(W.MARCH_INTRO)}</p>"
                + "<h4>טבלת הצעידות המאולצות (1ק6)</h4>" + march + wm_rules(W.MARCH_LEGEND)
                + h3("maneuver", "תמרונים") + wm_paras(W.MANEUVER))
    order = "".join(f"<h3>{chr(0x05D0 + i)}. {t}</h3>" + wm_steps(s) for i, (t, s) in enumerate(W.ORDER))
    return [("how", "איך זה עובד", how),
            ("bfr", "צעד 1: דירוג הכוח הבסיסי (דכ״ב)", bfr),
            ("troop-class", "צעד 2: רמת היחידה", tclass),
            ("br", "צעד 3: דירוג הקרב (ד״ק)", br),
            ("quick", "דירוגי קרב מהירים", quick),
            ("divide", "חלוקת כוח", divide),
            ("combat", "צעד 4: התאמות לקרב", combat),
            ("battle-results", "תוצאות הקרב", results),
            ("siege", "מצור (חוקים פשוטים)", siege),
            ("tactics", "טקטיקות (אפשרי)", tactics),
            ("mercy", "רחמים (אפשרי)", mercy),
            ("actions", "פעולות הדמויות (אפשרי)", actions),
            ("other", "הערות אחרות", wm_rules(W.OTHER)),
            ("movement", "תנועת פלוגות", movement),
            ("order", "סדר המאורעות במכונת המלחמה", order)]


def war_rows():
    rows = [[n, "", "טקטיקה (מכונת המלחמה)", f"{WAR_PAGE}#tactics", t] for n, t in WM.TACTICS]
    for hid, title, en, text in [
            ("bfr", "דירוג כוח בסיסי (דכ״ב)", "Basic Force Rating", "מנהיגות, ניסיון, אימונים, ציוד, חיילים מיוחדים"),
            ("troop-class", "רמת היחידה", "Troop Class", "חסרת אימון עד עלית"),
            ("br", "דירוג קרב (ד״ק)", "Battle Rating", "רכובים, קליעים, קסם, לחשים, תעופה, מהירות"),
            ("crt", "טבלת תוצאות הלחימה במכונת המלחמה", "War Machine Combat Results Table",
             "נפגעים, עייפות ומיקום לפי הפער"),
            ("march", "צעידה מאולצת", "Forced March", "טבלת הצעידות המאולצות לפי רמת היחידה"),
            ("heroics", "מעשי גבורה של ד״שים", "PC Heroics", "בונוס לד״ק על משימת גבורה"),
            ("mercy", "רחמים", "Mercy", "המנצח מקטין את נפגעי המפסיד")]:
        rows.append([title, en, "מכונת המלחמה", f"{WAR_PAGE}#{hid}", text])
    return rows


# ---------------------------------------------------------------- page shell

# ---------------------------------------------------------------- spells (ch. 3, pp. 33-61)

def slug(en):
    return "s-" + re.sub(r"[^a-z0-9]+", "-", en.lower()).strip("-")


def spell_cell(c):
    """A table cell: a bare number, range or dice keeps num(); text with numbers in it goes through fix()."""
    return num(c) if " " not in c else fix(c)


def spell_body(body):
    """Paragraphs (a reversed form starts with "הפוך:" and gets a bold label) and (head, rows) tables."""
    out = []
    for b in body:
        if isinstance(b, tuple):
            head, rows = b
            out.append(table(head, [[spell_cell(c) for c in r] for r in rows], cls="spell-tbl"))
        elif b.startswith("הפוך:"):
            out.append(f'<p class="reverse"><b>הפוך:</b>{fix(b[len("הפוך:"):])}</p>')
        else:
            out.append(f"<p>{fix(b)}</p>")
    return "".join(out)


def spell_text(body):
    """The description as one line of plain text, for the search index."""
    return " ".join(b if isinstance(b, str) else " ".join(" ".join(r) for r in b[1]) for b in body)


def spell_entry(s, notes):
    rev = ' <span class="rev">הפיך</span>' if s["reversible"] else ""
    effect, body = notes[s["en"]]
    return (f'<div class="spell" id="{slug(s["en"])}">'
            f'<h3>{s["he"]} <span class="sub" lang="en" dir="ltr">{html.escape(s["en"])}</span>{rev}</h3>'
            f'<p class="meta"><span>טווח: {num(s["range"])}</span><span>משך: {num(s["duration"])}</span>'
            f'<span>השפעה: {fix(effect)}</span></p>'
            f'{spell_body(body)}</div>')


def spell_sections(spells, notes, intro, group):
    """One contents block with every spell by level, then a section per level."""
    index = "".join(
        f'<div><h3><a href="#l{lv}">עוצמה {lv}</a></h3><ol>'
        + "".join(f'<li><a href="#{slug(s["en"])}">{s["he"]}</a>{"*" if s["reversible"] else ""}</li>' for s in ss)
        + "</ol></div>"
        for lv, ss in spells.items())
    cards = (f'<p class="note">רוצים את הלחשים על קלפים? <a href="../sheets/spell-cards.html#{group}">קלפי לחשים להדפסה</a>: '
             'בוחרים את הלחשים, ומדפיסים תשעה קלפים בדף.</p>')
    out = [("list", "כל הלחשים", note(intro) + cards + f'<div class="spell-index">{index}</div>')]
    for lv, ss in spells.items():
        out.append((f"l{lv}", f"לחשים מעוצמה {lv}", "".join(spell_entry(s, notes) for s in ss)))
    return out


SPELL_NOTE = ("לכל לחש: טווח, משך, השפעה (על מה ועל כמה הוא פועל) ותיאור של מה שצריך ליד השולחן – גלגולי הצלה, נזק, "
              "גבולות ומה משתנה עם הדרגה. כשיש ספק, התיאור בספר גובר. כוכבית (*) מסמנת לחש הפיך – לחש שאפשר להטיל גם "
              "בצורה ההפוכה, וזו מתוארת בסוף, אחרי \"הפוך:\". גלגולי ההצלה הם מפני לחשים, אלא אם כתוב אחרת. נזק של "
              "לחש הוא בקוביות ק6, ולא יותר מ-20 קוביות (עמ׳ 31). המרחקים במטרים, כמו במהדורה העברית (רגל חלקי 3).")

SPELL_PAGES = [
    ("spells-cleric.html", "לחשי כוהנים", "Clerical Spells",
     "כל 56 לחשי הכוהן, מעוצמה 1 עד 7: טווח, משך, השפעה ותיאור של מה שהלחש עושה.",
     SP.CLERIC, SN.CLERIC,
     SPELL_NOTE + " הדרואיד מטיל גם את הלחשים האלה, חוץ מאלה שקשורים בטוב ורע (כגון הגנה מרוע)."),
    ("spells-druid.html", "לחשי דרואידים", "Druidic Spells",
     "28 הלחשים שרק הדרואיד מטיל, מעוצמה 1 עד 7, נוסף על לחשי הכוהן.",
     SP.DRUID, SN.DRUID, SPELL_NOTE),
    ("spells-magic-user.html", "לחשי קוסמים", "Magical Spells",
     "כל 117 לחשי הקוסם (וגם האלף), מעוצמה 1 עד 9: טווח, משך, השפעה ותיאור של מה שהלחש עושה.",
     SP.MU, SN.MU, SPELL_NOTE + " האלף מטיל את לחשי הקוסם עד עוצמה 5."),
]


# ---------------------------------------------------------------- monsters (chapter 14, data/monsters.py)

STAT_LABELS = ["דירוג שריון", "קוביות פגיעה", "תנועה", "התקפות", "נזק", "מספר מופיעים", "ניצל כמו", "מוראל",
               "סוג אוצר", "תבונה", "נטייה", "ערך נק״נ"]
MOVE_KINDS = {"Fl": "תעופה:", "Sw": "שחייה:", "Bu": "חפירה:", "Cl": "טיפוס:", "Wb": "ברשת:"}
HEBREW = re.compile(r"[֐-׿]")


def metres(feet):
    """Feet in metres as the Hebrew edition does: feet / 3, rounded (120' -> 40, 40' -> 13)."""
    m = int(feet.replace(",", "")) / 3
    return f"{m:.1f}" if 0 < m < 1 else f"{round(m):,}"


def move(v):
    v = re.sub(r"\b(Fl|Sw|Bu|Cl|Wb) ", lambda m: MOVE_KINDS[m.group(1)] + " ", v)
    return re.sub(r"(\d[\d,]*)'", lambda m: metres(m.group(1)) + " מ׳", v)


def stat_value(i, v):
    if i == 2:
        v = move(v)
    v = html.escape(v, quote=False)
    v = fix(v) if HEBREW.search(v) else ltr(v)
    if i == 8:   # treasure type letters link to their row on the treasure page
        v = re.sub(r"\b([A-V])\b", r'<a href="treasure.html#tt-\1">\1</a>', v)
    return v


def mslug(en):
    return "m-" + re.sub(r"[^a-z0-9]+", "-", en.lower()).strip("-")


def plain_name(he):
    """Hebrew name without the asterisk, for sorting and search titles."""
    return he.replace("*", "").strip()


def monster_stats(kinds):
    if not kinds:
        return ""
    if len(kinds) == 1 and not kinds[0][0]:
        vals = [x.strip() for x in kinds[0][2].split("|")]
        return '<dl class="stats">' + "".join(
            f"<div><dt>{l}</dt><dd>{stat_value(i, v)}</dd></div>" for i, (l, v) in enumerate(zip(STAT_LABELS, vals))) + "</dl>"
    out = []
    for c in range(0, len(kinds), 4):           # at most four kinds side by side, as the book does
        chunk = kinds[c:c + 4]
        vals = [[x.strip() for x in k[2].split("|")] for k in chunk]
        rows = [[f"<b>{l}</b>"] + [stat_value(i, v[i]) for v in vals] for i, l in enumerate(STAT_LABELS)]
        out.append(table([""] + [k[1] for k in chunk], rows, "mstats"))
    return "".join(out)


def monster_entry(m):
    en, he, en_page, he_page, kinds, summary = m
    return (f'<div class="monster" id="{mslug(en)}">'
            f'<h3>{he} <span class="sub" lang="en" dir="ltr">{html.escape(en)}</span>'
            f'<span class="pg">עמ׳ {he_page}</span></h3>'
            f'{monster_stats(kinds)}<p>{fix(html.escape(summary, quote=False))}</p></div>')


def sorted_monsters():
    return sorted(MO.M, key=lambda m: plain_name(m[1]))


MONSTER_LEAD = "כל המפלצות של אוגדן הכללים לפי סדר האלף-בית: נתוני הקרב של כל סוג וסיכום קצר לשימוש ליד השולחן."
MONSTER_INTRO = ("הנתונים מהספר האנגלי, השמות והמונחים מהמהדורה העברית, והסיכום הקצר נכתב לשימוש ליד השולחן – "
                 "התיאור המלא בספר גובר. המרחקים במטרים (רגל חלקי 3), כמו במהדורה העברית.")
MONSTER_LEGEND = [
    ("*", "אחרי שם המפלצת: רק נשק קסום או מיוחד פוגע בה. אחרי קוביות הפגיעה: יכולת מיוחדת, שמוסיפה לערך הנק״נ."),
    ("ק ב ג", "גודל: קטן, בינוני (בגודל אדם), גדול."),
    ("( )", "בתנועה: המהירות בסיבוב קרב. במספר מופיעים: במאורה או במרחבים."),
    ("ניצל", "ל לוחם, כ כוהן, ק קוסם, גנ גנב, ג גמד, א אלף, ז זוטון; המספר הוא הדרגה."),
]


def monster_sections():
    ms = sorted_monsters()
    letters = []
    for m in ms:
        first = plain_name(m[1])[0]
        if not letters or letters[-1][0] != first:
            letters.append((first, []))
        letters[-1][1].append(m)
    index = "".join(f'<div><h3><a href="#ml{n}">{l}</a></h3><ol>'
                    + "".join(f'<li><a href="#{mslug(m[0])}">{m[1]}</a></li>' for m in group) + "</ol></div>"
                    for n, (l, group) in enumerate(letters))
    legend = '<dl class="legend">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in MONSTER_LEGEND) + "</dl>"
    legend += note(f'מה כל נתון אומר, ההתקפות וההגנות המיוחדות וסוגי המפלצות – <a href="{MRULES_PAGE[4:]}">'
                   f'{MRULES_TITLE}</a>. שינוי מפלצות, שאמאנים ושליטת אל־מתים – <a href="{VAR_PAGE[4:]}">'
                   f'{VAR_TITLE}</a>. כל הסוגים בטבלה אחת, ממוינים לפי קוביות פגיעה – <a href="{BYHD_PAGE[4:]}">{BYHD_TITLE}</a>.')
    cards = (f'<p class="note">רוצים את המפלצות על קלפים? <a href="../sheets/monster-cards.html">קלפי מפלצות להדפסה</a>: '
             'בוחרים את המפלצות של ההרפתקה, ומדפיסים תשעה קלפים בדף.</p>')
    out = [("list", "כל המפלצות", note(MONSTER_INTRO) + cards + legend + f'<div class="spell-index">{index}</div>')]
    for n, (l, group) in enumerate(letters):
        out.append((f"ml{n}", l, "".join(monster_entry(m) for m in group)))
    return out


def monster_rows():
    rows = []
    for en, he, _ep, hp, kinds, summary in MO.M:
        path = f"ref/monsters.html#{mslug(en)}"
        names = " · ".join(k[1] for k in kinds if k[1])
        rows.append([plain_name(he), en, "מפלצת", path, (names + ". " if names else "") + summary])
        if len(kinds) > 1:
            base = re.sub(r"\s*\(.*?\)", "", plain_name(he))
            for k_en, k_he, _ in kinds:
                k = plain_name(k_he)
                title = k if "-" in k else f"{base} {k}"
                rows.append([title, k_en, f"מפלצת · {plain_name(he)}", path, summary])
    return rows


# ---------------------------------------------------------------- chapter 14 opening (pp. 152-156, data/monster_rules.py)
MRULES_PAGE, MRULES_TITLE = "ref/monster-rules.html", "קריאת תיאורי המפלצות"
MRULES_LEAD = ("איך קוראים את נתוני המפלצת, ההתקפות המיוחדות (איבון, בליעה, ניקוז אנרגיה, רעל, שיתוק ועוד), "
               "ההגנות המיוחדות, סוגי המפלצות, וטבלאות לבני אדם שהחבורה פוגשת.")
MONSTER_RULE_LINKS = {
    "reactions": "encounters.html#reactions", "xp": "experience.html#xp-table", "morale": "combat.html#morale",
    "treasure": "treasure.html", "types": "#types", "barding": "equipment.html#armor",
    "pfe": "spells-cleric.html#s-protection-from-evil-10-radius", "stone": "spells-magic-user.html#s-stone-to-flesh",
    "charm": "spells-magic-user.html#s-charm-person", "cure": "spells-cleric.html#s-cure-disease",
    "restore": "spells-cleric.html#s-restore", "silence": "spells-cleric.html#s-silence-15-radius",
    "blind": "procedures.html#c-blind", "paralysis": "procedures.html#c-paralysis",
    "constructs": "magic-making.html#constructs",
}


def linked(text, links=None):
    """rich() with «label|key» links (keys in `links`, MONSTER_RULE_LINKS by default, or m:English for a chapter 14
    entry)."""
    found = []
    def hold(m):
        found.append(m.groups())
        return chr(0xE000 + len(found) - 1)    # a placeholder fix() leaves alone
    out = rich(re.sub(r"«([^|»]+)\|([^»]+)»", hold, text))
    for n, (label, key) in enumerate(found):
        if key.startswith("m:"):
            assert key[2:] in _MONSTER_NAMES, key
            href = "monsters.html#" + mslug(key[2:])
        else:
            href = (links or MONSTER_RULE_LINKS)[key]
        out = out.replace(chr(0xE000 + n), f'<a href="{href}">{fix(html.escape(label, quote=False))}</a>')
    return out


def linked_rules(rows, prefix=""):
    """(term, text) or (id, term, text) rows as a definition list; a list as the text becomes bullets."""
    out = []
    for r in rows:
        rid, term, text = r if len(r) == 3 else ("", *r)
        dd = ('<ul class="bullets">' + "".join(f"<li>{linked(i)}</li>" for i in text) + "</ul>"
              if isinstance(text, list) else linked(text))
        out.append((f'<dt id="{prefix}{rid}">' if rid else "<dt>") + f"{term}</dt><dd>{dd}</dd>")
    return '<dl class="rules">' + "".join(out) + "</dl>"


def monster_rule_sections():
    R = MR
    stats = [(f"{n} ({a})" if a else n, t) for n, a, t in R.STATS]
    read = (note(REF_NOTE) + "".join(f"<p>{linked(t)}</p>" for t in R.INTRO)
            + h3("name", "שם המפלצת") + linked_rules(R.NAME)
            + h3("stats", "נתוני המפלצות") + linked_rules(stats)
            + note('המפלצות עצמן – <a href="monsters.html">בדף המפלצות</a>.'))
    short = (notes([R.SHORT_NOTE]) + example(R.SHORT_EXAMPLE)
             + table(["קיצור", "פירוש"], [[a, rich(b)] for a, b in R.SHORT_ABBR], "rolltbl narrow"))
    description = (linked_rules(R.DESCRIPTION) + h3("terrain", "סביבה")
                   + notes(["המפלצת נפוצה בעיקר בסביבה הזאת, אבל לא מוגבלת אליה."]) + linked_rules(R.TERRAIN)
                   + h3("short", "רשימות מפלצות מקוצרות") + short)
    attacks = notes([R.ATTACKS_LEAD]) + linked_rules(R.ATTACKS, "sa-")
    defenses = linked_rules(R.DEFENSES, "sd-")
    types = notes([R.TYPES_LEAD]) + linked_rules(R.TYPES, "mt-")
    humans = (h3("human-type", "טבלת סוג האדם") + steps(R.HUMAN_STEPS)
              + '<div class="pair">'
              + table([dice("1ק12"), "מקצוע"], [[ltr(a), b] for a, b in R.HUMAN_CLASS], "rolltbl narrow")
              + table([dice("1ק6"), "נטייה"], [[ltr(a), b] for a, b in R.HUMAN_ALIGNMENT], "rolltbl narrow")
              + "</div>"
              + h3("reasons", "טבלת הסיבות להופעת הדב״שים")
              + table([dice("1ק8"), "סיבה", ""], [[str(n), f"<b>{a}</b>", rich(b)] for n, (a, b) in
                                                   enumerate(R.REASONS, 1)], "rolltbl")
              + notes([R.REASONS_NOTE]))
    return [("read", "כיצד לקרוא את תיאורי המפלצות", read),
            ("description", "תיאור המפלצת וסביבתה", description),
            ("attacks", "התקפות מיוחדות", attacks),
            ("defenses", "הגנות מיוחדות", defenses),
            ("types", "סוגי מפלצות", types),
            ("humans", "בני אדם ודב״שים", humans)]


def monster_rule_rows():
    rows = []
    for kind, prefix, items in [("התקפה מיוחדת", "sa-", MR.ATTACKS), ("הגנה מיוחדת", "sd-", MR.DEFENSES),
                                ("סוג מפלצת", "mt-", MR.TYPES)]:
        for rid, name, text in items:
            body = " ".join(text) if isinstance(text, list) else text
            rows.append([name, "", kind, f"{MRULES_PAGE}#{prefix}{rid}",
                         plain(linked(body))[:200]])
    rows.append(["טבלת סוג האדם", "Type of Human Checklist", "מפלצות", f"{MRULES_PAGE}#human-type",
                 "מקצוע ונטייה של דב״שים אנושיים"])
    rows.append(["טבלת הסיבות להופעת הדב״שים", "NPC Reasons for Appearing", "מפלצות", f"{MRULES_PAGE}#reasons",
                 "למה החבורה פוגשת דב״שים במבוך"])
    rows.append(["סביבה (סוגי שטח)", "Terrain", "מפלצות", f"{MRULES_PAGE}#terrain",
                 " · ".join(t for t, _ in MR.TERRAIN)])
    return rows


# ---------------------------------------------------------------- chapter 14 end (pp. 214-218, data/monster_variants.py)
VAR_PAGE, VAR_TITLE = "ref/monster-variants.html", "שינוי מפלצות, שאמאנים ואל־מתים"
VAR_LEAD = ("איך משנים מפלצות (תבונה, גודל, גיל, סביבה), מפלצות שמטילות לחשים – שאמאנים וווקאנים, הדרגות "
            "והלחשים שלהם – ואל־מתים ששולטים באל־מתים אחרים.")
VARIANT_LINKS = dict(MONSTER_RULE_LINKS, **{
    "charm": "procedures.html#charm", "mt-lowlife": "monster-rules.html#mt-lowlife", "undead": "#undead",
    "warmachine": "../sheets/army.html", "charm-person": "spells-magic-user.html#s-charm-person",
    "remove-curse": "spells-cleric.html#s-remove-curse", "cureall": "spells-cleric.html#s-cureall",
    "raise-dead": "spells-cleric.html#s-raise-dead",
})


def vlinked(text):
    return linked(text, VARIANT_LINKS)


def vrules(rows):
    out = []
    for term, text in rows:
        dd = ('<ul class="bullets">' + "".join(f"<li>{vlinked(i)}</li>" for i in text) + "</ul>"
              if isinstance(text, list) else vlinked(text))
        out.append(f"<dt>{vlinked(term)}</dt><dd>{dd}</dd>")
    return '<dl class="rules">' + "".join(out) + "</dl>"


def vparas(items):
    return "".join("<p>" + vlinked(t).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>") + "</p>"
                   for t in items)


def vsteps(items):
    return '<ol class="steps">' + "".join(f"<li>{vlinked(i)}</li>" for i in items) + "</ol>"


def control_cell(pawn, col):
    """Undead Attempts to Control Other Undead Table, p. 217: each pawn row moves one liege column to the right of
    the row above, 3-5-7-9-11 along the diagonal, automatic before it and impossible after it."""
    d = pawn - col
    return "א" if d < -2 else "—" if d > 2 else str(7 + 2 * d)


def spell_list(spells, levels, title):
    """Shaman / wokan spell lists, linked to the spell pages, * after reversible spells."""
    found = {}
    for file, book in (("spells-cleric.html", SP.CLERIC), ("spells-magic-user.html", SP.MU)):
        for lv, ss in book.items():
            for s in ss:
                found[(file, lv, s["en"])] = s
    file = "spells-cleric.html" if title == "cleric" else "spells-magic-user.html"
    word = "כוהן" if title == "cleric" else "קוסם"
    blocks = []
    for lv, names in levels.items():
        items = []
        for en in names:
            s = found[(file, lv, en)]
            items.append(f'<li><a href="{file}#{slug(en)}">{fix(s["he"])}</a>{"*" if s["reversible"] else ""}</li>')
        blocks.append(f"<div><h3>לחשי {word} בעוצמה {lv}</h3><ol>{''.join(items)}</ol></div>")
    return f'<div class="spell-index">{"".join(blocks)}</div>'


def variant_sections():
    V = MV_
    ways = "".join(f'<h3>{n}. {head}</h3><ul class="bullets">' + "".join(f"<li>{vlinked(i)}</li>" for i in items)
                   + "</ul>" for n, (head, items) in enumerate(V.WAYS, 1))
    change = (note(REF_NOTE) + vparas(V.INTRO) + ways + f"<p>{rich(V.WAYS_END)}</p>" + notes([V.OPTIONAL]))
    int_rows = [[ltr(avg), str(mx)] + [str(v) for v in vs] for avg, mx, vs in V.INTELLIGENCE_TABLE]
    intelligence = (vparas(V.INTELLIGENCE) + vsteps(V.INTELLIGENCE_STEPS)
                    + h3("int-table", "טבלת תבונת המפלצות")
                    + table(["תבונה ממוצעת לגזע", "שינוי מרבי"] + [f"{dice('1ק6')}: {n}" for n in range(1, 7)],
                            int_rows, "rolltbl")
                    + f'<p class="example"><b>דוגמה:</b> {vlinked(V.INTELLIGENCE_EXAMPLE)}</p>')
    gorgon = table(["", "דרג״ש", "קב״פ", "THAC0", "נזק", "ניצל כמו", "ערך נק״נ"],
                   [[rich(g[0])] + [ltr(g[1]), ltr(g[2]), ltr(g[3]), rich("⟦" + g[4] + "⟧"), rich(g[5]),
                                    fix(g[6])] for g in V.GORGON], "rolltbl")
    size = (vparas(V.SIZE) + '<div class="pair">'
            + table(["התאמה", "גודל"], [[rich(a), fix(b)] for a, b in V.SIZE_TABLE], "rolltbl narrow")
            + "</div>" + h3("size-use", "שימוש בהתאמת הגודל") + vrules(V.SIZE_USE) + notes([V.SIZE_MIN])
            + f"<p>{vlinked(V.SIZE_XP)}</p>" + h3("gorgon", "דוגמה: גורגון") + gorgon + notes([V.GORGON_NOTE])
            + vrules(V.SIZE_MORE))
    age = (vparas(V.AGE) + h3("environment", "שינויים סביבתיים") + vparas(V.ENVIRONMENT))

    def lv(v, letter):
        return "" if v is None else ltr(f"{letter}{v}")
    def caster_name(en, he):
        key = "Giant" if en.startswith("Giant/") else en
        return f'<a href="monsters.html#{mslug(key)}">{he}</a>'
    caster_rows = [[caster_name(en, he), lv(c, "ש"), lv(d, "ד"),
                    "" if w is None else ltr(("ו" if w[0] == "W" else "ק") + w[1:]), n]
                   for en, he, c, d, w, n in V.SPELLCASTER_TABLE]
    casters = (vparas(V.SPELLCASTERS) + vrules(V.SPELLCASTER_RULES) + notes([V.SPELLCASTER_NOTE])
               + h3("caster-table", "טבלת יכולת הטלת לחשים מרבית")
               + table(["סוג המפלצת", "כוהן (שאמאן)", "דרואיד (שאמאן)", "קוסם (ווקאני)", "הערה"], caster_rows,
                       "rolltbl")
               + notes(["ש – דרגת שאמאן כוהן, ד – שאמאן דרואיד, ו – ווקאני, ק – קוסם מלא (לא מוגבל לרשימת "
                        "הווקאני)."])
               + '<dl class="rules">' + "".join(f"<dt>{a}</dt><dd>{rich(b)}</dd>" for a, b in V.SPELLCASTER_NOTES)
               + "</dl>" + example(V.SPELLCASTER_EXAMPLE))
    lists = (notes(["* הלחש הפיך. כל שם מקשר לתיאור הלחש."])
             + h3("shaman-spells", "לחשי השאמאן") + spell_list(SP.CLERIC, V.SHAMAN_SPELLS, "cleric")
             + notes([V.SHAMAN_DRUID])
             + h3("wokan-spells", "לחשי הווקאני") + spell_list(SP.MU, V.WOKAN_SPELLS, "mu")
             + h3("special-casters", "מפלצות מטילות לחשים מיוחדות") + vrules(V.SPECIAL_CASTERS))
    head = ["כלי־שרת מיועד"] + [ltr(h) for h in V.CONTROL_LIEGE_HD]
    ctl_rows = [[f'<a href="monsters.html#{mslug(en)}">{fix(he)}</a>']
                + [control_cell(r, c) for c in range(len(V.CONTROL_LIEGE_HD))]
                for r, (he, en) in enumerate(V.CONTROL_PAWNS)]
    undead = (vparas(V.UNDEAD) + vrules(V.UNDEAD_LIMITS) + h3("control", "הנוהל") + vsteps(V.UNDEAD_STEPS)
              + vrules(V.UNDEAD_SPECIAL)
              + h3("control-table", "טבלת ניסיונות השליטה של אל־מתים באל־מתים אחרים")
              + notes(["הכותרות: קוביות הפגיעה של האדון. גלגול ⟦2ק6⟧ שווה למספר או גבוה ממנו – האדון השתלט."])
              + table(head, ctl_rows, "rolltbl") + notes(V.CONTROL_NOTES))
    liege = vrules(V.LIEGE) + h3("war-machine", "צבא אל־מתים במכונת המלחמה") + notes(
        ["כשמחשבים את דירוג הכוח הבסיסי (דכ״ב) של צבא אל־מתים:"]) + vrules(V.WAR_MACHINE)
    drain = vrules(V.TURNING) + h3("drainers", "מנקזי אנרגיה") + vrules(V.DRAINERS)
    return [("change", "שינוי מפלצות", change),
            ("intelligence", "תבונת המפלצות", intelligence),
            ("size", "גודל", size),
            ("age", "גיל", age),
            ("spellcasters", "מפלצות מטילות לחשים", casters),
            ("spell-lists", "לחשי השאמאן והווקאני", lists),
            ("undead", "אדונים וכלי־שרת אל־מתים", undead),
            ("liege", "יתרונות האדון", liege),
            ("turning", "גירוש, משך השליטה ומנקזי אנרגיה", drain)]


def variant_rows():
    rows = [[he, "", "שאמאן / ווקאני", f"{VAR_PAGE}#caster-table",
             " · ".join(x for x in [f"שאמאן כוהן {c}" if c else "", f"שאמאן דרואיד {d}" if d else "",
                                    f"ווקאני {w[1:]}" if w and w[0] == "W" else "קוסם " + w[1:] if w else ""] if x)]
            for _en, he, c, d, w, _n in MV_.SPELLCASTER_TABLE]
    for hid, title, en, text in [
            ("change", "שינוי מפלצות", "Changing Monsters", "שמונה דרכים לשנות מפלצות ולהפתיע את החבורה"),
            ("int-table", "טבלת תבונת המפלצות", "Monster Intelligence Table", "תבונה של מפלצת בודדת לפי ממוצע הגזע"),
            ("size", "גודל המפלצת", "Size", "התאמות לנק״פ, התקפה, נזק, הצלה ודרג״ש לפי גודל; ערך נק״נ"),
            ("age", "גיל המפלצת", "Age", "נקודות פגיעה וגודל לפי גיל"),
            ("environment", "שינויים סביבתיים", "Environmental Variations", "מפלצות בסביבות אחרות"),
            ("spellcasters", "שאמאן וווקאני", "Shaman, Wokan", "מפלצות מטילות לחשים: כוהן/דרואיד וקוסם שאינם בני אדם"),
            ("shaman-spells", "לחשי השאמאן", "Spells Usable by Shamans", "לחשי כוהן שהשאמאן מכיר"),
            ("wokan-spells", "לחשי הווקאני", "Spells Usable by Wokani", "לחשי קוסם שהווקאני מכיר"),
            ("undead", "אדונים וכלי־שרת אל־מתים", "Undead Lieges and Pawns", "אל־מתים ששולטים באל־מתים אחרים"),
            ("control-table", "טבלת שליטת אל־מתים", "Undead Attempts to Control Other Undead",
             "גלגול 2ק6 לפי קוביות הפגיעה של האדון וסוג כלי־השרת"),
            ("drainers", "מנקזי אנרגיה", "Energy Drainers", "קורבנות של ספקטר, ערפד, נקזן ורפא קמים ככלי־שרת")]:
        rows.append([title, en, "מפלצות", f"{VAR_PAGE}#{hid}", text])
    return rows


# ---------------------------------------------------------------- chapter 19, variant rules (data/variant_rules.py)
VR_PAGE, VR_TITLE = "ref/variant-rules.html", "חוקים משתנים"
VR_LEAD = ("חוקים אפשריים: התאמות תכונה לגלגולי הצלה, מוות בלי החייאה ושמירת דמויות בחיים, דמויי אדם ומיסטיקנים "
           "עד דרגה 36 עם טבלת ניסיון מורחבת, וקרב לא־קטלני.")
VARIANT_RULE_LINKS = {
    "abilities": "creation.html#bonus", "raise-dead": "spells-cleric.html#s-raise-dead",
    "raise-dead-fully": "spells-cleric.html#s-raise-dead-fully", "reincarnation": "spells-magic-user.html#s-reincarnation",
    "clone": "spells-magic-user.html#s-clone", "healing": "skills.html#skill-healing", "ranks": "dwarf.html#levels",
    "maneuvers": "combat.html#maneuvers", "unarmed": "combat.html#unarmed",
}


def vr(text):
    return linked(text, VARIANT_RULE_LINKS).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def vr_rules(rows):
    return '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{vr(v)}</dd>" for k, v in rows) + "</dl>"


def vr_steps(items):
    return '<ol class="steps">' + "".join(f"<li>{vr(i)}</li>" for i in items) + "</ol>"


def variant_rule_sections():
    V = VR
    xp_cols = [("dwarf", V.DWARF_XP), ("elf", V.ELF_XP), ("halfling", V.HALFLING_XP), ("mystic", V.MYSTIC_XP)]
    def cell(k, xs, lv):
        mark = V.MARKS[k].get(lv, "")
        return ltr(f"{xs[lv - 1]:,}") + (f'<sup>{mark}</sup>' if mark else "")
    xp_rows = [[str(lv)] + [cell(k, xs, lv) for k, xs in xp_cols] for lv in range(1, 37)]
    levels = ("".join(f"<p>{vr(t)}</p>" for t in V.LEVELS)
              + h3("xp-table", "טבלת ניסיון מורחבת")
              + table(["דרגה", "גמד", "אלף", "זוטון", "מיסטיקן"], xp_rows, "rolltbl")
              + '<dl class="rules">' + "".join(f"<dt>{a}</dt><dd>{vr(b)}</dd>" for a, b in V.MARK_NOTES) + "</dl>"
              + "".join(h3(cid, name) + vr_rules(rows) for cid, name, rows in V.CLASS_RULES))
    saves = f"<p>{vr(V.SAVES_INTRO)}</p>" + vr_rules(V.SAVES) + notes([V.SAVES_NOTE])
    death = ("".join(f"<p>{vr(t)}</p>" for t in V.DEATH)
             + h3("alive", "שמירת הדמויות בחיים") + f"<p>{vr(V.ALIVE_INTRO)}</p>" + vr_steps(V.ALIVE_STEPS))
    nonlethal = (f"<p>{vr(V.NONLETHAL_INTRO)}</p>" + h3("nonlethal-how", "הליכים") + vr_steps(V.NONLETHAL_STEPS)
                 + h3("nonlethal-forms", "צורות התקפה לא־קטלניות")
                 + '<ol class="steps">' + "".join(f"<li>{vr(i)}</li>" for i in V.NONLETHAL_FORMS) + "</ol>"
                 + f"<p>{vr(V.NONLETHAL_PENALTY)}</p>")
    intro = note(REF_NOTE) + "".join(f"<p>{vr(t)}</p>" for t in V.INTRO)
    return [("saves", "ערכי תכונה וגלגולי הצלה", intro + saves),
            ("death", "מוות במערכה", death),
            ("levels", "דרגות ניסיון של דמויי אדם ומיסטיקנים", levels),
            ("nonlethal", "קרב לא־קטלני", nonlethal)]


def variant_rule_rows():
    return [[t, en, "חוק משתנה", f"{VR_PAGE}#{hid}", d] for hid, t, en, d in [
        ("saves", "ערכי תכונה וגלגולי הצלה", "Ability Scores and Saving Throws",
         "כוח, תבונה, זריזות וכושר משנים גלגולי הצלה"),
        ("death", "מוות במערכה", "Death in the Campaign", "בלי לחשי החייאה"),
        ("alive", "שמירת הדמויות בחיים", "Keeping Characters Alive",
         "ב־0 נקודות פגיעה: גלגול הצלה מפני קרן מוות כל תור עד שמגיע ריפוי"),
        ("levels", "דמויי אדם ומיסטיקנים עד דרגה 36", "Demihuman and Mystic Experience Levels",
         "גמד, אלף, זוטון ומיסטיקן עד דרגה 36"),
        ("xp-table", "טבלת ניסיון מורחבת", "Extended Experience Table", "נק״נ לדרגות 1–36 של גמד, אלף, זוטון ומיסטיקן"),
        ("nonlethal", "קרב לא־קטלני", "Nonlethal Combat", "נזק ממשי ונזק לא־קטלני; דו־קרב ולכידת אויבים")]]


# ---------------------------------------------------------------- appendix 2, race and class (data/adnd.py)
AD_PAGE, AD_TITLE = "ref/race-class.html", "גזע ומקצוע בנפרד"


# ---------------------------------------------------------------- long prose pages (ch. 18, appendix 1)

class ProseLinks(dict):
    """«label|key» targets for prose pages: smu:/scl:/sdr: spell, i: magic item, w: magic weapon anchors."""
    PAGES = {"smu": "spells-magic-user.html#", "scl": "spells-cleric.html#", "sdr": "spells-druid.html#"}

    def __bool__(self):   # linked() falls back to MONSTER_RULE_LINKS on an empty (false) mapping
        return True

    def __missing__(self, key):
        kind, _, name = key.partition(":")
        if kind in self.PAGES:
            return self.PAGES[kind] + slug(name)
        return {"i": "magic-items.html#", "w": "magic-weapons.html#"}[kind] + name


PROSE_LINKS = ProseLinks()


def prose_text(text):
    return linked(text, PROSE_LINKS)


def prose(blocks):
    """Paragraphs and ("h3", id, title), ("rules", rows), ("table", head, rows), ("bullets", items), ("note", text),
    ("en", English name) blocks (see data/planes.py). Terms and cells that start with "<" are HTML already."""
    def cell(c):
        return c if c.startswith("<") else prose_text(c)
    def bullets(items):
        return '<ul class="bullets">' + "".join(f"<li>{prose_text(i)}</li>" for i in items) + "</ul>"
    out = []
    for b in blocks:
        if isinstance(b, str):
            out.append(f"<p>{prose_text(b)}</p>")
            continue
        kind = b[0]
        if kind == "h3":
            out.append(h3(b[1], b[2]))
        elif kind == "en":
            out.append(f'<p class="sub"><span lang="en" dir="ltr">{html.escape(b[1])}</span></p>')
        elif kind == "kwmap":
            out.append(known_world_map("../"))
        elif kind == "note":
            out.append(f'<p class="note">{prose_text(b[1])}</p>')
        elif kind == "bullets":
            out.append(bullets(b[1]))
        elif kind == "table":
            out.append(table(b[1], [[cell(c) for c in r] for r in b[2]], "rolltbl"))
        elif kind == "rules":
            dl = []
            for term, text in b[1]:
                if not term:   # more of the entry above: another paragraph or a list in the same column
                    more = bullets(text) if isinstance(text, list) else f'<p class="more">{prose_text(text)}</p>'
                    if dl:
                        dl[-1] = dl[-1][:-len("</dd>")] + more + "</dd>"
                    else:
                        out.append(more)
                    continue
                dd = bullets(text) if isinstance(text, list) else prose_text(text)
                dl.append(f"<dt>{cell(term)}</dt><dd>{dd}</dd>")
            if dl:
                out.append('<dl class="rules">' + "".join(dl) + "</dl>")
    return "".join(out)


def prose_plain(blocks):
    """The text of some blocks as one line, for search descriptions."""
    parts = []
    for b in blocks:
        if isinstance(b, str):
            parts.append(b)
        elif b[0] == "rules":
            parts += [t if isinstance(t, str) else " ".join(t) for _, t in b[1]]
    text = re.sub(r"«([^|»]+)\|[^»]+»", r"\1", " ".join(parts))
    return text[:150].rsplit(" ", 1)[0] + "…" if len(text) > 150 else text


def prose_sections(data_sections, intro="", maps=""):
    """maps: a Gazetteer page's id in data/maps.py; its maps become a section after the first one."""
    out = [(sid, title, (intro if i == 0 else "") + prose(blocks))
           for i, (sid, title, blocks) in enumerate(data_sections)]
    figures = [gaz_map(m) for m in GMAPS.MAPS if m.get("page", m["id"]) == maps] if maps else []
    if figures:
        out.insert(1, ("map", "מפה" if len(figures) == 1 else "מפות", "".join(figures)))
    return out


MAP_LICENSE = "https://creativecommons.org/licenses/by-nc-sa/4.0/"


def gaz_map(m):
    """One of Thorfinn Tait's maps with our Hebrew labels (tools/maps.py), with the credit its license asks for."""
    from PIL import Image
    path = f"images/maps/{m['id']}.webp"
    with Image.open(HERE / path) as im:
        w, h = im.size
    title = m.get("title", "")
    return (f'<figure class="gmap"><a href="../{path}" target="_blank" rel="noopener">'
            f'<img src="../{path}" width="{w}" height="{h}" loading="lazy" '
            f'alt="מפת {html.escape(title or m["gaz"])} עם שמות המקומות בעברית"></a>'
            f'<figcaption>{title + " · " if title else ""}משושה = 8 מייל (13 ק״מ). לחצו על המפה כדי לפתוח אותה בגודל מלא. '
            f'המפה: <a href="{m["post"]}" lang="en" dir="ltr">Atlas of Mystara</a> מאת '
            f'<bdi lang="en">Thorfinn Tait</bdi>, העתק של מפת הרשומון <bdi>{m["gaz"]}</bdi>; השמות בעברית הוספו כאן. '
            f'ברישיון <a href="{MAP_LICENSE}" lang="en" dir="ltr">CC BY-NC-SA 4.0</a>, וכך גם המפה בעברית: '
            f'מותר לשתף ולשנות, עם קרדיט ובלי שימוש מסחרי.</figcaption></figure>')


# The Known World map (the RC's, pp. 270-271, in Tait's replica): each country a link to its Gazetteer page, or to its
# entry on the world page when we have no Gazetteer for it. Areas from tools/maps.py regions.
KW_LINKS = {
    "karameikos": ("karameikos.html", "GAZ1"), "ylaruam": ("ylaruam.html", "GAZ2"), "glantri": ("glantri.html", "GAZ3"),
    "ierendi": ("ierendi.html", "GAZ4"), "alfheim": ("alfheim.html", "GAZ5"), "rockhome": ("rockhome.html", "GAZ6"),
    "vestland": ("northern-reaches.html#vestland", "GAZ7"), "ostland": ("northern-reaches.html#ostland", "GAZ7"),
    "soderfjord": ("northern-reaches.html#soderfjord", "GAZ7"), "shires": ("five-shires.html", "GAZ8"),
    "minrothad": ("minrothad.html", "GAZ9"), "thar": ("orcs-of-thar.html", "GAZ10"), "darokin": ("darokin.html", "GAZ11"),
    "ethengar": ("ethengar.html", "GAZ12"), "heldann": ("world.html#heldann-freeholds", ""),
    "atruaghin": ("world.html#atruaghin-clans", ""), "thyatis": ("world.html#thyatis", ""),
}
KW_NAMES = {
    "karameikos": "הדוכסות הגדולה של קרמאיקוס", "ylaruam": "האמירויות של ילארום", "glantri": "נסיכויות גלאנטרי",
    "ierendi": "ממלכת אירנדי", "alfheim": "אלפהיים", "rockhome": "בית־סלע", "vestland": "ממלכת וסטלנד",
    "ostland": "ממלכת אוסטלנד", "soderfjord": "יארלויות סודרפיורד", "shires": "חמשת המחוזות",
    "minrothad": "גילדות מינרותאד", "thar": "האדמות השבורות", "darokin": "הרפובליקה של דרוקין",
    "ethengar": "חאנויות אתנגר", "heldann": "מאחזי הלדאן", "atruaghin": "שבטי אטרוחין", "thyatis": "קיסרות תיאטיס",
}


def known_world_map(root):
    """The Known World with clickable countries. root: "../" from ref/, "" from the home page."""
    import json
    m = next(x for x in GMAPS.MAPS if x["id"] == "known-world")
    reg = json.loads((HERE / "data" / "map_labels" / "known-world-regions.json").read_text(encoding="utf-8"))
    from PIL import Image
    path = "images/maps/known-world.webp"
    with Image.open(HERE / path) as im:
        w, h = im.size
    areas = []
    sea = ("ierendi", "minrothad", "thyatis", "ostland")   # their areas take in the water: drawn first, under the land
    for key, d in sorted(reg["regions"].items(), key=lambda kv: kv[0] not in sea):
        href, gaz = KW_LINKS[key]
        href = (root + "ref/" if root == "" else "") + href
        name = KW_NAMES[key] + (f" ({gaz})" if gaz else " (באוגדן הכללים)")
        areas.append(f'<a href="{href}" aria-label="{html.escape(name)}"><title>{html.escape(name)}</title>'
                     f'<path d="{d}"/></a>')
    ref = "" if root == "../" else "ref/"
    gaz_list = " · ".join(f'<a href="{ref}{KW_LINKS[k][0]}">{KW_NAMES[k]}</a> <bdi>{KW_LINKS[k][1]}</bdi>'
                          for k in ("karameikos", "ylaruam", "glantri", "ierendi", "alfheim", "rockhome", "vestland",
                                    "shires", "minrothad", "thar", "darokin", "ethengar"))
    return (f'<figure class="gmap kwmap"><div class="kw-wrap">'
            f'<img src="{root}{path}" width="{w}" height="{h}" loading="lazy" '
            f'alt="מפת העולם המוכר עם שמות המקומות בעברית; כל ארץ היא קישור לסיכום הרשומון שלה">'
            f'<svg viewBox="0 0 {reg["w"]} {reg["h"]}" preserveAspectRatio="none" role="group" '
            f'aria-label="ארצות העולם המוכר">{"".join(areas)}</svg></div>'
            f'<figcaption>לחצו על ארץ כדי לעבור לסיכום הרשומון שלה; לארצות שאין לנו עליהן רשומון – לתיאור באוגדן הכללים. '
            f'הרשומונים: {gaz_list} (אלפי הצללים, <a href="{ref}shadow-elves.html">GAZ13</a>, חיים מתחת לאדמות השבורות '
            f'ולאלפהיים). משושה = 24 מייל (38 ק״מ). '
            f'<a href="{root}{path}" target="_blank" rel="noopener">המפה בגודל מלא</a>. '
            f'המפה: <a href="{m["post"]}" lang="en" dir="ltr">Atlas of Mystara</a> מאת '
            f'<bdi lang="en">Thorfinn Tait</bdi>, העתק צבעוני של מפת אוגדן הכללים (עמ׳ 270–271), חתוך מתחת לאיי תיאטיס; '
            f'השמות בעברית והקישורים הוספו כאן. ברישיון <a href="{MAP_LICENSE}" lang="en" dir="ltr">CC BY-NC-SA 4.0</a>, '
            f'וכך גם המפה בעברית: מותר לשתף ולשנות, עם קרדיט ובלי שימוש מסחרי.</figcaption></figure>')


def prose_rows(data_sections, page, kind):
    """Search rows for the headings inside sections (search_index() already adds one per section)."""
    rows = []
    for sid, title, blocks in data_sections:
        for i, b in enumerate(blocks):
            if isinstance(b, tuple) and b[0] == "h3":
                en = re.search(r'dir="ltr">([^<]+)<', b[2])
                name = re.sub(r"<span.*?</span>", "", b[2]).strip()
                rows.append([name, en.group(1) if en else "", kind, f"{page}#{b[1]}", prose_plain(blocks[i + 1:i + 2])])
    return rows


CH18 = "פרק 18 · מישורי הקיום"
PLANES_PAGE, PLANES_TITLE = "ref/planes.html", "מישורי הקיום"
PLANES_LEAD = ("המישור הראשוני, האתר, מישורי היסוד, המישור האסטרלי והמישורים החיצוניים: מערבולות ומחילות תולעים, "
               "תנועה ונשימה בכל מישור, עליונות וניגוד בין היסודות, ומה קורה ללחשים מחוץ למישור הראשוני.")
APP1 = "נספח 1 · עולם המשחק של מו״ד"
WORLD_PAGE, WORLD_TITLE = "ref/world.html", "עולם המשחק של מו״ד"
WORLD_LEAD = ("מיסטארה: העולם המוכר – קרמאיקוס, ילארום, גלאנטרי, אלפהיים, בית־סלע, הצפון, חמשת המחוזות, תיאטיס, "
              "אלפאתיה ועוד – והעולם החלול שבתוכו, עם השליטים, הערים וההזדמנויות להרפתקה בכל ארץ.")
PROSE_NOTE = ("כמעט כל הטקסט של המהדורה העברית, בניסוח מתוקן; המספרים מהספר האנגלי. "
              "איפה שהמהדורה העברית סותרת את הספר האנגלי, תוקן לפי האנגלי.")


def planes_sections():
    return prose_sections(PL.SECTIONS, note(PROSE_NOTE))


def world_sections():
    return prose_sections(WO.SECTIONS, note(PROSE_NOTE) + note(
        'הנספח לא נותן לוח שנה. את החודשים והימים של העולם המוכר, ומעקב אחרי התאריך של המערכה – '
        '<a href="calendar.html">בלוח השנה</a>. סיכום של הרשומון על קרמאיקוס (GAZ1) – '
        f'<a href="karameikos.html">{GK_TITLE}</a>; על ילארום (GAZ2) – <a href="ylaruam.html">{GY_TITLE}</a>; '
        f'על גלאנטרי (GAZ3) – <a href="glantri.html">{GL_TITLE}</a>; '
        f'על אירנדי (GAZ4) – <a href="ierendi.html">{GI_TITLE}</a>; '
        f'על אלפהיים (GAZ5) – <a href="alfheim.html">{GA_TITLE}</a>; '
        f'על בית־סלע (GAZ6) – <a href="rockhome.html">{GR_TITLE}</a>; '
        f'על המרחבים הצפוניים (GAZ7) – <a href="northern-reaches.html">{GN_TITLE}</a>; '
        f'על חמשת המחוזות (GAZ8) – <a href="five-shires.html">{GS_TITLE}</a>; '
        f'על גילדות מינרותאד (GAZ9) – <a href="minrothad.html">{GM_TITLE}</a>; '
        f'על האדמות השבורות ושבטי האורקים (GAZ10) – <a href="orcs-of-thar.html">{GT_TITLE}</a>; '
        f'על דרוקין (GAZ11) – <a href="darokin.html">{GD_TITLE}</a>; '
        f'על חאנויות אתנגר (GAZ12) – <a href="ethengar.html">{GE_TITLE}</a>; '
        f'על אלפי הצללים (GAZ13) – <a href="shadow-elves.html">{GH_TITLE}</a>.'))


def planes_rows():
    return prose_rows(PL.SECTIONS, PLANES_PAGE, PLANES_TITLE)


def world_rows():
    return prose_rows(WO.SECTIONS, WORLD_PAGE, WORLD_TITLE)


# ---------------------------------------------------------------- Gazetteers (additions, not from the RC)
GK_PAGE, GK_TITLE = "ref/karameikos.html", "הדוכסות הגדולה של קרמאיקוס"
GK_LINKS = ProseLinks(calendar="calendar.html", world="world.html#karameikos", skills="skills.html",
                      war="war-machine.html", adventures="adventures.html", nosferatu="#nosferatu")


def gk_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GK_LINKS
    try:
        return prose_sections(GK.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ1, <span lang=\"en\" dir=\"ltr\">The Grand Duchy of "
            "Karameikos</span> (TSR 9193, Aaron Allston, 1987). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="karameikos")
    finally:
        PROSE_LINKS = keep


def gk_rows():
    return prose_rows(GK.SECTIONS, GK_PAGE, GK_TITLE)


GY_PAGE, GY_TITLE = "ref/ylaruam.html", "אמירויות ילארום"
GY_LINKS = ProseLinks(calendar="calendar.html", world="world.html#ylaruam", adventures="adventures.html",
                      strongholds="strongholds.html", dervishes="#dervishes", storytelling="#storytelling",
                      **{"detect-water": "#detect-water", "truthtelling": "#truthtelling",
                         "know-destiny": "#know-destiny", "shift-sand": "#shift-sand"})


def gy_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GY_LINKS
    try:
        return prose_sections(GY.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ2, <span lang=\"en\" dir=\"ltr\">The Emirates of "
            "Ylaruam</span> (TSR 9194, Ken Rolston, 1987). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="ylaruam")
    finally:
        PROSE_LINKS = keep


def gy_rows():
    return prose_rows(GY.SECTIONS, GY_PAGE, GY_TITLE)


GL_PAGE, GL_TITLE = "ref/glantri.html", "נסיכויות גלאנטרי"
GL_LINKS = ProseLinks(calendar="calendar.html", world="world.html#glantri", adventures="adventures.html",
                      strongholds="strongholds.html", war="war-machine.html", making="magic-making.html#making",
                      nosferatu="karameikos.html#nosferatu",
                      **{k: "#" + k for k in ("crafts", "graduation", "guilds", "holidays", "laws", "manikin",
                                              "offices", "people", "red-moon", "thugs", "h-alhambra", "h-crownguard",
                                              "h-ellerovyn", "h-igorov", "h-linden", "h-ritterburg", "h-silverston",
                                              "h-singhabad", "h-sirecchia", "h-sylaire")})


def gl_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GL_LINKS
    try:
        return prose_sections(GL.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ3, <span lang=\"en\" dir=\"ltr\">The Principalities "
            "of Glantri</span> (TSR 9208, Bruce Heard, 1987). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="glantri")
    finally:
        PROSE_LINKS = keep


def gl_rows():
    return prose_rows(GL.SECTIONS, GL_PAGE, GL_TITLE)


GI_PAGE, GI_TITLE = "ref/ierendi.html", "ממלכת אירנדי"
GI_LINKS = ProseLinks(calendar="calendar.html", world="world.html#kingdom-of-ierendi", adventures="adventures.html",
                      war="war-machine.html", br="war-machine.html#br", **{"troop-class": "war-machine.html#troop-class"},
                      naval="combat.html#naval", ships="equipment.html#water", money="equipment.html#money",
                      encumbrance="equipment.html#encumbrance", swimming="movement.html#water",
                      weather="movement.html#water", elemental="planes.html#elemental",
                      ethereal="planes.html#ethereal", malpheggi="world.html#malpheggi-swamp",
                      thanegioth="world.html#thanegioth-archipelago", nithians="ylaruam.html#p-nithians",
                      ylaruam="ylaruam.html", glantri="glantri.html", elementalists="glantri.html#elementalists",
                      belcadiz="glantri.html#h-alhambra", scrutina="glantri.html#people",
                      **{"al-kalim": "ylaruam.html#al-kalim", "black-eagle": "karameikos.html#c-black-eagle"},
                      **{k: "#" + k for k in ("rc", "breakwater", "chance", "fireship", "fireships", "military",
                                              "north-wall", "treasure", "ierendi-island", "safari", "alcove",
                                              "utter", "white", "roister", "aloysius", "elegy", "fletcher",
                                              "honor")})


def gi_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GI_LINKS
    try:
        return prose_sections(GI.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ4, <span lang=\"en\" dir=\"ltr\">The Kingdom "
            "of Ierendi</span> (TSR 9215, Anne Gray McCready, 1987). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="ierendi")
    finally:
        PROSE_LINKS = keep


def gi_rows():
    return prose_rows(GI.SECTIONS, GI_PAGE, GI_TITLE)


GA_PAGE, GA_TITLE = "ref/alfheim.html", "האלפים של אלפהיים"
GA_LINKS = ProseLinks(calendar="calendar.html", world="world.html#alfheim", adventures="adventures.html",
                      war="war-machine.html", dominion="strongholds.html", relics="procedures.html#relics",
                      encounters="encounters.html", siege="siege.html", skills="skills.html",
                      glantri="glantri.html", belcadiz="glantri.html#h-alhambra", nithians="ylaruam.html#p-nithians",
                      barimoor="ylaruam.html#barimoor",
                      **{"elf-levels": "elf.html#levels", "karameikos-skills": "karameikos.html#skills",
                         "world-shadowelves": "world.html#caverns-of-the-shadow-elves"},
                      **{k: "#" + k for k in (
                          "rc", "magic", "magic-points", "chevall", "elf-horse", "shadowelves", "wyrd", "half-elves",
                          "use-names", "command-word", "skill-hiding", "skill-tracking", "skill-treewalking",
                          "p-arloen", "p-beasthunter", "p-brendian", "p-carlisan", "p-durifern", "p-dyradyl",
                          "p-edrecort", "p-gilfronden", "p-lynnwyl", "p-mealidan", "p-redsword", "p-taragin",
                          "sp-analyze", "sp-ceremony", "sp-cure-disease", "sp-cure-light", "sp-dispel-evil",
                          "sp-enchanted-weapon", "sp-entangle", "sp-faerie-lights", "sp-fear", "sp-fellowship",
                          "sp-insect-plague", "sp-know-alignment", "sp-longstride", "sp-neutralize-poison",
                          "sp-polymorph-natural", "sp-precipitation", "sp-purify", "sp-rock", "sp-rock-to-mud",
                          "sp-silence", "sp-stone-to-flesh", "sp-summon-animals", "sp-sword", "sp-watcher")})


def ga_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GA_LINKS
    try:
        return prose_sections(GA.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ5, <span lang=\"en\" dir=\"ltr\">The Elves "
            "of Alfheim</span> (TSR 9223, Steve Perrin, 1988). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="alfheim")
    finally:
        PROSE_LINKS = keep


def ga_rows():
    return prose_rows(GA.SECTIONS, GA_PAGE, GA_TITLE)


GR_PAGE, GR_TITLE = "ref/rockhome.html", "הגמדים של בית־סלע"
GR_LINKS = ProseLinks(calendar="calendar.html", world="world.html#rockhome", adventures="adventures.html",
                      war="war-machine.html", strongholds="strongholds.html", making="magic-making.html",
                      siege="siege.html", skills="skills.html", dwarf="dwarf.html", cleric="cleric.html",
                      mastery="mastery.html", titles="titles.html", alfheim="alfheim.html", thorns="#groups",
                      **{"sheet-dwarf-cleric": "../sheets/dwarf-cleric.html"},
                      **{"dwarf-levels": "dwarf.html#levels", "fighter-options": "fighter.html#abilities",
                         "glantri-crafts": "glantri.html#crafts", "w-halberd": "mastery.html#w-halberd",
                         "kidnaping": "#p-kidnaping", "underside": "#p-underside", "metal-amok": "#p-metal-amok"},
                      **{k: "#" + k for k in (
                          "rc", "dwarf-cleric", "craft", "jobs", "law", "choker", "rockhome-lizard", "race",
                          "p-balin", "p-duris", "p-throic", "p-irena")})


def gr_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GR_LINKS
    try:
        return prose_sections(GR.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ6, <span lang=\"en\" dir=\"ltr\">The Dwarves "
            "of Rockhome</span> (TSR 9227, Aaron Allston, 1988). הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="rockhome")
    finally:
        PROSE_LINKS = keep


def gr_rows():
    return prose_rows(GR.SECTIONS, GR_PAGE, GR_TITLE)


GN_PAGE, GN_TITLE = "ref/northern-reaches.html", "המרחבים הצפוניים"
GN_LINKS = ProseLinks(calendar="calendar.html", world="world.html#north", adventures="adventures.html",
                      war="war-machine.html", skills="skills.html", creation="creation.html",
                      variants="monster-variants.html#wokan-spells", druid="cleric.html#druid",
                      alfheim="alfheim.html", code="#society",
                      **{k: "#" + k for k in (
                          "afflictions", "background", "building", "clans", "clerics", "combat-past", "court",
                          "dwarves", "experiences", "family", "holmgang", "kobolds", "names", "ost-events", "ostland",
                          "past", "power-runes", "rituals", "rune-spells", "shining-one", "soderfjord",
                          "trade-route", "traits", "vestland", "wise-women")})


def gn_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GN_LINKS
    try:
        return prose_sections(GN.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ7, <span lang=\"en\" dir=\"ltr\">The Northern "
            "Reaches</span> (TSR 9230, Ken Rolston and Elizabeth Danforth, 1988). הטבלאות והחוקים מתורגמים, השאר "
            "מקוצר; מספרי העמודים בקוד הם של הרשומון."), maps="northern-reaches")
    finally:
        PROSE_LINKS = keep


def gn_rows():
    return prose_rows(GN.SECTIONS, GN_PAGE, GN_TITLE)


GS_PAGE, GS_TITLE = "ref/five-shires.html", "חמשת המחוזות"
GS_LINKS = ProseLinks(**{"sheet-master": "../sheets/halfling-master.html"}, calendar="calendar.html", world="world.html#shires", adventures="adventures.html",
                      war="war-machine.html", siege="siege.html", mastery="mastery.html",
                      experience="experience.html", relics="procedures.html#relics", titles="titles.html",
                      druid="cleric.html#druid", ylaruam="ylaruam.html", **{"ylaruam-story": "ylaruam.html#storytelling",
                      "karameikos": "karameikos.html", "karameikos-black-eagle": "karameikos.html#c-black-eagle",
                      "karameikos-fort-doom": "karameikos.html#t-fort-doom", "ierendi-naval": "ierendi.html#naval",
                      "glantri-crafts": "glantri.html#crafts"},
                      **{k: "#" + k for k in (
                          "blackflame", "dragging", "masters", "monsters", "people", "siege-shireton", "deep-glaurant",
                          "feywing", "nightgleet", "rockfang", "seergar", "wychlamp", "npcs", "guide", "clans",
                          "denial", "influence", "ranks", "storytelling", "new-spells", "master-spells", "crafting")})


def gs_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GS_LINKS
    try:
        return prose_sections(GS.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ8, <span lang=\"en\" dir=\"ltr\">The Five "
            "Shires</span> (TSR 9232, Ed Greenwood, 1988). הטבלאות והחוקים מתורגמים, השאר מקוצר; מספרי העמודים "
            "בקוד הם של הרשומון."), maps="five-shires")
    finally:
        PROSE_LINKS = keep


def gs_rows():
    return prose_rows(GS.SECTIONS, GS_PAGE, GS_TITLE)


GM_PAGE, GM_TITLE = "ref/minrothad.html", "גילדות מינרותאד"
GM_LINKS = ProseLinks(calendar="calendar.html", world="world.html#minrothad-guilds", adventures="adventures.html",
                      war="war-machine.html", skills="skills.html", elf="elf.html", relics="procedures.html#relics",
                      artifacts="magic-making.html#artifacts", naval="combat.html#naval", ships="equipment.html#water",
                      equipment="equipment.html", evasion="encounters.html#evasion", karameikos="karameikos.html",
                      ierendi="ierendi.html", glantri="glantri.html", alfheim="alfheim.html", rockhome="rockhome.html",
                      shires="five-shires.html", nithia="world.html#kingdom-of-nithia",
                      **{"shadow-elves": "world.html#caverns-of-the-shadow-elves", "ierendi-naval": "ierendi.html#naval",
                         "encounter-ships": "encounters.html#ships", "tutorial": "#political-guilds",
                         "sailors": "#political-guilds", "mercenary": "#political-guilds", "blue-eels": "#thieves",
                         "trade": "#speculative"},
                      **{k: "#" + k for k in (
                          "thieves", "pirates", "merchant-princes", "skills-gaz", "guild-trade", "speculative",
                          "port-rules", "weather", "sailing", "sea-encounters", "elf-secrets", "pearl",
                          "immortals-home", "welcome-aboard", "too-hot", "simple-wish", "guild-master-service")})


def gm_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GM_LINKS
    try:
        return prose_sections(GM.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ9, <span lang=\"en\" dir=\"ltr\">The Minrothad "
            "Guilds</span> (TSR 9236, Deborah Christian and Kimber Eastland, 1988). הטבלאות והחוקים מתורגמים, השאר "
            "מקוצר; מספרי העמודים בקוד הם של הרשומון."), maps="minrothad")
    finally:
        PROSE_LINKS = keep


def gm_rows():
    return prose_rows(GM.SECTIONS, GM_PAGE, GM_TITLE)


GT_PAGE, GT_TITLE = "ref/orcs-of-thar.html", "האורקים של ת'אר"
GT_LINKS = ProseLinks(calendar="calendar.html", world="world.html#the-broken-lands", adventures="adventures.html",
                      war="war-machine.html", skills="skills.html", equipment="equipment.html", creation="creation.html",
                      mastery="mastery.html", siege="siege.html", strongholds="strongholds.html",
                      dominion="strongholds.html", glantri="glantri.html", alfheim="alfheim.html",
                      darokin="darokin.html", rockhome="rockhome.html#adventures",
                      nosferatu="karameikos.html#nosferatu", spellcasters="monster-variants.html#spellcasters",
                      **{"dominion-growth": "../sheets/dominion.html", "immortality-paths": "experience.html#immortality",
                         "humanoid-levels": "#humanoid-levels", "war-machines": "#war-machines",
                         "oenkmar-areas": "#oenkmar-areas"},
                      **{"skill-" + k: "skills.html#skill-" + k for k in (
                          "alertness", "animal-training", "artillery", "blind-shooting", "bravery", "caving", "craft",
                          "endurance", "fire-building", "gambling", "healing", "intimidation", "knowledge", "mapping",
                          "muscle", "mysticism", "signaling", "snares", "stealth", "storytelling", "survival",
                          "tracking")},
                      **{k: "#" + k for k in (
                          "about", "legend", "land", "tribes", "heroes", "looks", "command", "skills-h", "standing",
                          "gear", "manual", "truth", "history", "shamans", "oenkmar", "orcwars", "npcs", "campaign",
                          "temple", "immortality", "tlachtli")})


def gt_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GT_LINKS
    try:
        return prose_sections(GT.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ10, <span lang=\"en\" dir=\"ltr\">The Orcs of "
            "Thar</span> (TSR 9241, Bruce Heard, 1988). הטבלאות והחוקים מתורגמים, השאר מקוצר; מספרי העמודים בקוד "
            "הם של הרשומון."), maps="orcs-of-thar")
    finally:
        PROSE_LINKS = keep


def gt_rows():
    return prose_rows(GT.SECTIONS, GT_PAGE, GT_TITLE)


GD_PAGE, GD_TITLE = "ref/darokin.html", "רפובליקת דרוקין"
GD_LINKS = ProseLinks(calendar="calendar.html", world="world.html#republic-of-darokin", adventures="adventures.html",
                      war="war-machine.html", skills="skills.html", equipment="equipment.html",
                      karameikos="karameikos.html", alfheim="alfheim.html", minrothad="minrothad.html",
                      **{"karameikos-doom": "karameikos.html#t-fort-doom", "minrothad-trade": "minrothad.html#speculative",
                         "minrothad-supply": "minrothad.html#supply", "indenture": "#courts", "rapier": "#military",
                         "travel": "#road"},
                      **{k: "#" + k for k in (
                          "about", "economy", "society", "climate", "merchant-spells", "guild-hall", "itheldown",
                          "orcland", "akorros-thieves", "ckag", "grukk", "xorg", "dast", "darokin-city")})


def gd_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GD_LINKS
    try:
        return prose_sections(GD.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ11, <span lang=\"en\" dir=\"ltr\">The Republic of "
            "Darokin</span> (TSR 9250, Scott Haring and William W. Connors, 1989). הטבלאות והחוקים מתורגמים, השאר "
            "מקוצר; מספרי העמודים בקוד הם של הרשומון."), maps="darokin")
    finally:
        PROSE_LINKS = keep


def gd_rows():
    return prose_rows(GD.SECTIONS, GD_PAGE, GD_TITLE)


GE_PAGE, GE_TITLE = "ref/ethengar.html", "החאן המוזהב של אתנגר"
GE_LINKS = ProseLinks(**{"sheet-shaman": "../sheets/ethengar-shaman.html"}, calendar="calendar.html", world="world.html#the-ethengar-khanates", adventures="adventures.html",
                      war="war-machine.html", skills="skills.html", creation="creation.html", combat="combat.html",
                      mastery="mastery.html", siege="siege.html", planes="planes.html", turn="cleric.html#turn",
                      ylaruam="ylaruam.html", glantri="glantri.html", rockhome="rockhome.html",
                      northern="northern-reaches.html", darokin="darokin.html", thar="orcs-of-thar.html",
                      renew="#sp-renew", feast="#sp-feast", lie="#sp-detect-lie",
                      **{"detect-lie": "#sp-detect-lie", "wind-blast": "#sp-wind-blast",
                         "command-word": "#sp-command-word", "summon-lesser": "#sp-summon-lesser"},
                      **{"skill-" + k: "skills.html#skill-" + k for k in (
                          "alertness", "bargaining", "danger-sense", "deceiving", "detect-deception", "disguise",
                          "endurance", "escape", "gambling", "law-and-justice", "leadership", "mountaineering",
                          "muscle", "mysticism", "nature-lore", "navigation", "persuasion", "quick-draw", "riding",
                          "storytelling", "survival", "tracking", "wrestling")},
                      **{k: "#" + k for k in (
                          "about", "knows", "tribes", "status", "start-gear", "tablets", "eskills", "training", "names",
                          "shaman", "politics", "humanoids", "spirit-world", "horses", "campaign", "e-calendar",
                          "welcome", "box-of-rain", "service", "ideas", "keen-eyesight", "keen-hearing",
                          "murkit", "bortak", "kaerut", "kiyat", "taijit", "uighur", "yakka", "yugatai")},
                      **{k: "#" + k for k in [b[1] for _, _, bs in GE.SECTIONS for b in bs
                                               if isinstance(b, tuple) and b[0] == "h3"
                                               and b[1].startswith("sp-")]},
                      **{"es-" + k: "#es-" + k for k in (
                          "deceive", "detect-deception", "disguise", "equestrian", "falconry", "fighting-instinct",
                          "gain-trust", "grovel", "honor", "mysticism", "outdoor-stealth", "read-write", "sigil-lore",
                          "spirit-lore", "storyteller", "terrorize")})


def ge_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GE_LINKS
    try:
        return prose_sections(GE.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ12, <span lang=\"en\" dir=\"ltr\">The Golden Khan of "
            "Ethengar</span> (TSR 9246, Jim Bambra, 1989). הטבלאות והחוקים מתורגמים, השאר מקוצר; מספרי העמודים "
            "בקוד הם של הרשומון."), maps="ethengar")
    finally:
        PROSE_LINKS = keep


def ge_rows():
    return prose_rows(GE.SECTIONS, GE_PAGE, GE_TITLE)


GH_PAGE, GH_TITLE = "ref/shadow-elves.html", "אלפי הצללים"
GH_LINKS = ProseLinks(calendar="calendar.html", world="world.html#caverns-of-the-shadow-elves",
                      adventures="adventures.html", war="war-machine.html", movement="movement.html",
                      mastery="mastery.html", climbing="procedures.html#climbing", elf="elf.html",
                      **{"sheet-shadow-elf": "../sheets/shadow-elf.html",
                         "sheet-shaman": "../sheets/shadow-elf-shaman.html"},
                      ranks="elf.html#levels", options="fighter.html#abilities", thief="thief.html#abilities",
                      **{"strongholds-se": "strongholds.html#authorities", "alfheim-magic": "alfheim.html#magic",
                         "hollow-world": "world.html#hollow", "radiance-glantri": "glantri.html#radiance",
                         "nucleus": "glantri.html#nucleus"},
                      alfheim="alfheim.html", glantri="glantri.html", rockhome="rockhome.html",
                      darokin="darokin.html", thar="orcs-of-thar.html", ethengar="ethengar.html",
                      rafiel="#npc-rafiel", sixhand="#npc-firnafel", maflarel="#npc-maflarel",
                      quanafel="#npc-quanafel", xatapechdi="#npc-xatapechtli", slug="#vehicles",
                      warrens="#places", wanderers="#more", **{
                          "soul-crystals": "#secrets", "giant-shroud-spider": "#places",
                          "gravity-artillery": "#army", "hidden-city": "#intrigues", "lava-tunnels": "#places",
                          "memory-gourd": "#fauna", "se-geography": "#geography",
                          "#sp-rock-to-lava": "#sp-rock-to-lava", "#sp-rock-to-mud": "#sp-rock-to-mud",
                          "#sp-stone-door": "#sp-stone-door"},
                      **{"skill-" + k: "skills.html#skill-" + k for k in (
                          "acting", "alchemy", "alertness", "alternate-magics", "animal-training", "artillery",
                          "bargaining", "blind-shooting", "bravery", "craft", "danger-sense", "deceiving",
                          "detect-deception", "disguise", "endurance", "law-and-justice", "leadership", "mapping",
                          "military-tactics", "mimicry", "muscle", "music", "nature-lore", "navigation",
                          "persuasion", "profession", "quick-draw", "riding", "signaling", "singing", "snares",
                          "storytelling", "survival", "tracking")},
                      **{k: "#" + k for k in (
                          "about", "knows", "boneless", "darksnap", "skinwing", "city-key", "crown", "plot",
                          "radiance", "se-calendar", "se-xp", "second-shadow", "secrets", "serpents-eyes", "shaman",
                          "temple", "travel", "way", "way-of-shaman")},
                      **{i: "#" + i for _, _, bs in GH.SECTIONS for b in bs
                         if isinstance(b, tuple) and b[0] == "h3" for i in [b[1]] if i.startswith("sp-")},
                      **{"ss-" + k: "#ss-" + k for k in (
                          "ancient-history", "know-terrain", "orientation", "skinwing", "snares")})


def gh_sections():
    global PROSE_LINKS
    keep, PROSE_LINKS = PROSE_LINKS, GH_LINKS
    try:
        return prose_sections(GH.SECTIONS, note(
            "לא מתוך אוגדן הכללים: סיכום שלנו של הרשומון GAZ13, <span lang=\"en\" dir=\"ltr\">The Shadow "
            "Elves (TSR 9287, Carl Sargent and Gary Thomas, 1990)</span>. הטבלאות והחוקים מתורגמים, השאר מקוצר; "
            "מספרי העמודים בקוד הם של הרשומון."), maps="shadow-elves")
    finally:
        PROSE_LINKS = keep


def gh_rows():
    return prose_rows(GH.SECTIONS, GH_PAGE, GH_TITLE)


APP2 = "נספח 2 · המרה למשחק מו״ד מורחב"
AD_LEAD = ("במו״ד המורחב הגזע והמקצוע נפרדים (גמד כוהן, אלף גנב, זוטון לוחם/גנב). ההמרות האפשריות של הנספח: "
           "דמויי אדם חד־סוגיים, רב־סוגיים ובני אדם דו־סוגיים, דרואידים ופלאדינים, ננסים – וטבלת המרת המקצועות.")
ADND_LINKS = {"dwarf": "dwarf.html", "elf": "elf.html", "halfling": "halfling.html", "ranks": "dwarf.html#levels"}


def ad(text):
    return linked(text, ADND_LINKS)


def race_class_sections():
    intro = note(REF_NOTE) + "".join(f"<p>{ad(t)}</p>" for t in AD.DIFFERENCE) + "".join(
        f"<p>{ad(t)}</p>" for t in AD.PRINCIPLE)
    options = f"<p>{ad(AD.OPTIONAL_INTRO)}</p>"
    for oid, title, lead, items in AD.OPTIONS:
        options += h3(oid, title) + f"<p>{ad(lead)}</p>"
        if items:
            options += '<ul class="bullets">' + "".join(f"<li>{ad(i)}</li>" for i in items) + "</ul>"
    rows = [[n, rich(a) if a else "—", rich(b) if b else "—"] for n, a, b in AD.CLASS_RACE]
    tbl = (table(["מקצוע / גזע", "למערכת מו״ד", "למערכת מו״ד מורחב"], rows, "rolltbl")
           + notes(AD.CLASS_RACE_NOTES))
    combos = table(["גזע", "חד־סוגי", "רב־סוגי"], [[a, rich(b), rich(c)] for a, b, c in AD.COMBOS], "rolltbl")
    reading = (note("לא מתוך הספר: הספר מפנה לחוקי מו״ד המורחב ומשאיר כמה דברים פתוחים. זו הקריאה שאנחנו מציעים; "
                    "השופט מחליט.")
               + h3("combos", "השילובים האפשריים")
               + note("לפי ספר השחקן של מו״ד המורחב (מהדורה שנייה), במקצועות של אוגדן הכללים. לוחם גמד, אלף או זוטון "
                      "הוא פשוט המקצוע של הגזע. לקוסם מאחז עיניים ולסייר של מו״ד המורחב אין מקצוע כאן.")
               + combos + h3("ruling", "מה הספר משאיר פתוח")
               + '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{ad(v)}</dd>" for k, v in AD.READING) + "</dl>")
    return [("about", "גזע ומקצוע", intro),
            ("options", "המרות אפשריות של סוגי דמויות", options),
            ("table", "טבלת המרת המקצועות", tbl),
            ("reading", "קריאה מוצעת", reading)]


def race_class_rows():
    return [[t, en, "גזע ומקצוע", f"{AD_PAGE}#{hid}", d] for hid, t, en, d in [
        ("about", "גזע ומקצוע בנפרד", "AD&D Game Conversions", "גמד כוהן, אלף גנב, זוטון לוחם/גנב"),
        ("single", "דמויי אדם חד־סוגיים", "Combination Single Classes",
         "גמד, אלף או זוטון שהוא כוהן, קוסם או גנב"),
        ("multi", "דמויי אדם רב־סוגיים", "Multiclass Demihumans", "ממוצע קוביות פגיעה, חצי נק״נ"),
        ("dual", "בני אדם דו־סוגיים", "Dual-Class Humans", "מתקדמים רק במקצוע הפעיל"),
        ("gnomes", "ננסים", "Gnomes", "ננס כזוטון, תוקף ומציל כגמד")]]


# ---------------------------------------------------------------- chapter 17, campaigning (data/campaign.py)
CAMP_PAGE, CAMP_TITLE = "ref/campaign.html", "ניהול מערכה"
CH17 = "פרק 17 · ניהול מערכה"
CAMP_LEAD = ("גוון המערכה ומטרותיה, מטרות הדמויות, בניית העולם (מפה, עיר המוצא, היסטוריה, שפות, שלטון), התאמת "
             "המשחק, תכנון הרפתקות ומבוכים עם מילוי אקראי, מלכודות ו״מיוחדים״, וניהול המשחק ליד השולחן.")
CAMPAIGN_LINKS = {
    "terrain": "monster-rules.html#terrain", "name-level": "strongholds.html#authorities",
    "languages": "creation.html#languages", "sleep": "spells-magic-user.html#s-sleep",
    "raise-dead": "spells-cleric.html#s-raise-dead", "death": "variant-rules.html#death",
    "variants": "monster-variants.html#change", "mastery": "mastery.html", "skills": "skills.html",
    "variant": "variant-rules.html", "dungeon-table": "encounters.html#dungeon", "stocking": "#stocking",
    "balance": "encounters.html#balance", "treasure-types": "treasure.html#lair", "thief": "thief.html#skills",
    "phantasmal": "spells-magic-user.html#s-phantasmal-force", "surprise": "encounters.html#surprise",
    "wilderness": "encounters.html#wilderness", "reactions": "encounters.html#reactions",
    "morale": "combat.html#morale", "round": "combat.html#round", "dividing": "treasure.html#dividing",
    "xp": "experience.html#ways",
}


def cp(text):
    return linked(text, CAMPAIGN_LINKS)


def cp_paras(items):
    return "".join(f"<p>{cp(t)}</p>" for t in items)


def cp_rules(rows):
    return '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{cp(v)}</dd>" for k, v in rows) + "</dl>"


def cp_cell(text):
    """'50%: 1ק6 × 10' → amount (chance); arithmetic stays left to right."""
    chance, _, amount = text.rpartition(": ")
    amt = amount if re.search("[א-ת]", amount.replace("ק", "")) else f"⟦{amount}⟧"
    return rich(amt + (f" (⟦{chance}⟧)" if chance else ""))


def campaign_sections():
    C = CA
    tone = (note(REF_NOTE + " בפרק הזה רוב הטקסט נשמר כמו בספר.") + cp_paras(C.INTRO)
            + h3("tone", "גוון המערכה") + cp_paras(C.TONE)
            + h3("goals", "מטרות המערכה") + cp_paras(C.GOALS) + cp_rules(C.GOAL_LEVELS) + cp_paras(C.GOALS_ADVICE))
    pc = cp_paras(C.PC_GOALS)
    map_steps = "".join(h3(f"map-{i}", f"{i}. {name}") + cp_paras(text)
                        + (table(["סוג הקהילה", "אוכלוסייה"], [[a, ltr(b.split(" ")[0]) + (" ומעלה" if " " in b else "")]
                                                               for a, b in C.TOWN_SIZES], "rolltbl")
                           if i == 6 else "")
                        for i, (name, text) in enumerate(zip(C.MAP_STEPS, C.MAP_TEXT), 1))
    setting = (cp_paras(C.SETTING) + h3("map", "תכנון המפה") + "<p>אפשר לתכנן את מפת האזור המרכזי של המערכה "
               "בצעדים האלה:</p>" + steps(C.MAP_STEPS) + map_steps)
    towns = (cp_paras(C.TOWNS) + cp_rules(C.TOWN_PLACES) + f"<p>{cp(C.TOWN_MORE)}</p>"
             + '<ul class="cols">' + "".join(f"<li>{b}</li>" for b in C.BUSINESSES) + "</ul>"
             + f"<p>{cp(C.TOWN_END)}</p>"
             + note(f'תוספת שלנו: <a href="{SETTLE_PAGE[4:]}">{SETTLE_TITLE}</a> בונה כפר, עיירה או עיר לפי '
                    'העצות שלמעלה, בלחיצה.')
             + h3("history", "היסטוריה") + cp_paras(C.HISTORY)
             + h3("languages", "שפות") + cp_paras(C.LANGUAGES)
             + h3("common-languages", "רשימת שפות נפוצות")
             + '<ol class="rolls">' + "".join(f'<li><span class="roll">{n}.</span>{l}</li>'
                                              for n, l in enumerate(C.COMMON_LANGUAGES, 1)) + "</ol>"
             + h3("npcs", "דב״שים חשובים") + f"<p>{cp(C.NPCS_INTRO)}</p>" + steps(C.NPC_FIELDS)
             + f"<p>{cp(C.NPCS_WHO)}</p>"
             + note(f'תוספת שלנו: <a href="{NPCGEN_PAGE[4:]}">{NPCGEN_TITLE}</a> נותן שם, מראה, אישיות וסוד בלחיצה.')
             + h3("government", "שלטון") + cp_paras(C.GOVERNMENT) + cp_rules(C.GOVERNMENTS)
             + h3("immortals", "בני האלמוות") + cp_paras(C.IMMORTALS))
    adapt = f"<p>{cp(C.ADAPT_INTRO)}</p>" + "".join(h3(i, t) + cp_paras(ps) for i, t, ps in C.ADAPT)
    adventures = (f"<p>{cp(C.ADVENTURE_INTRO)}</p>" + steps(C.ADVENTURE_STEPS)
                  + h3("scenario", "1. בחר עלילה") + cp_paras(C.SCENARIO) + cp_rules(C.SCENARIOS)
                  + h3("site", "2. בחר אתר") + f"<p>{cp(C.SETTING_STEP)}</p>"
                  + '<ul class="cols">' + "".join(f"<li>{s}</li>" for s in C.SITES) + "</ul>"
                  + h3("special-monsters", "3. בחר מפלצות מיוחדות") + cp_paras(C.SPECIAL_MONSTERS)
                  + h3("adventure-map", "4. צייר את המפה") + cp_paras(C.MAP_STEP)
                  + h3("stock", "5. מלא את האתר") + f"<p>{cp(C.STOCK_STEP)}</p>"
                  + h3("final", "6. השלם פרטים אחרונים") + cp_paras(C.DETAILS_STEP)
                  + h3("planning", "תכנון ההרפתקה") + cp_paras(C.PLANNING))
    d6 = dice("1ק6")
    room_rows = [[ltr(r), c] + ["א" if n in t else "–" for n in range(1, 7)] for r, c, t in C.ROOM_CONTENTS]
    unguarded = [[ltr(lv)] + [cp_cell(x) for x in cells] for lv, *cells in C.UNGUARDED]
    dungeons = (cp_paras(C.DUNGEONS)
                + h3("dungeon-types", "סוגי מבוכים") + cp_rules(C.DUNGEON_TYPES) + f"<p>{cp(C.DUNGEON_ADVICE)}</p>"
                + h3("stocking", "מילוי אקראי") + cp_paras(C.STOCKING)
                + h3("room-contents", "טבלת תכולת החדרים")
                + table([f"גלגול ראשון ({d6})", "תוכן"] + [f"שני: {n}" for n in range(1, 7)], room_rows, "rolltbl")
                + cp_paras(C.ROOM_NOTE)
                + h3("unguarded", "טבלת האוצר הלא שמור")
                + table(["קומת המבוך", "פיסות כסף", "פיסות זהב", "אבני חן", "תכשיטים", "חפצי קסם"], unguarded,
                        "rolltbl")
                + notes([C.UNGUARDED_NOTE])
                + h3("traps", "מלכודות") + cp_paras(C.TRAPS_INTRO) + "<p>כמה מלכודות טיפוסיות:</p>"
                + cp_rules(C.TRAPS)
                + h3("specials", "מיוחדים") + f"<p>{cp(C.SPECIALS_INTRO)}</p>" + cp_rules(C.SPECIALS)
                + h3("wandering", "מפלצות משוטטות") + cp_paras(C.WANDERING))
    running = (cp_paras(C.GROUP)
               + h3("levels", "דרגות המשחק") + cp_paras(C.LEVELS)
               + h3("checklist", "רשימת בדיקה לפני המשחק") + steps(C.CHECKLIST) + f"<p>{cp(C.CHECKLIST_END)}</p>"
               + h3("fair", "הכלל החשוב ביותר: היה הוגן") + cp_paras(C.FAIR)
               + h3("job", "תפקידו של שליט המבוך") + cp_paras(C.JOB)
               + h3("roles", "התפקידים ששה״מ משחק") + cp_paras(C.ROLES)
               + h3("reactions", "תגובות") + cp_paras(C.REACTIONS)
               + h3("running-game", "ניהול המשחק") + cp_paras(C.RUNNING)
               + h3("ending", "סיום הרפתקה") + cp_paras(C.ENDING) + notes([C.ENDING_NOTE]))
    return [("campaign", "גוון המערכה ומטרותיה", tone),
            ("pc-goals", "מטרות הדמויות", pc),
            ("setting", "תכנון הרקע", setting),
            ("towns", "ערים ועיירות", towns),
            ("adapt", "התאמת המשחק לעולם", adapt),
            ("adventures", "תכנון הרפתקות", adventures),
            ("dungeons", "תכנון מבוכים", dungeons),
            ("running", "ניהול הרפתקות", running)]


def campaign_rows():
    C = CA
    k = "ניהול מערכה"
    rows = [[t, en, k, f"{CAMP_PAGE}#{hid}", d] for hid, t, en, d in [
        ("tone", "גוון המערכה", "Campaign Tone", "הניחוח של המערכה: שודדי ים עליזים, מרגלים חשדנים"),
        ("goals", "מטרות המערכה", "Campaign Goals", "מטרת מערכה, מטרות אסטרטגיות ומטרות טקטיות"),
        ("map", "תכנון המפה", "Designing the Map", "שמונה צעדים: שטח, מפה, עיר המוצא, שליטה, מאורות"),
        ("map-6", "גודל ערים", "Town Sizes", "כפר, עיירה קטנה, עיירה גדולה, עיר"),
        ("government", "צורות שלטון", "Government", "אוליגרכיה, דיקטטורה, דמוקרטיה, מגוקרטיה, תיאוקרטיה…"),
        ("common-languages", "רשימת שפות נפוצות", "List of Common Languages", "20 שפות"),
        ("scenario", "עלילות להרפתקה", "Scenarios", "חקירה, חורבות, רשע עתיק, מקדש אבוד, שער קסום…"),
        ("stocking", "מילוי מבוך אקראי", "Random Stocking", "גלגול 1ק6 פעמיים לכל חדר"),
        ("room-contents", "טבלת תכולת החדרים", "Room Contents Table", "ריק, מלכודת, מפלצת, מיוחד, אוצר"),
        ("unguarded", "טבלת האוצר הלא שמור", "Unguarded Treasure Table", "אוצר בחדר בלי מפלצות, לפי קומת המבוך"),
        ("traps", "מלכודות", "Traps", "בור, גז רעיל, מחט מורעלת, להב, ערפל…"),
        ("specials", "מיוחדים במבוך", "Specials", "אזעקה, בריכה, פסל, שינוי מפה, מפלצת מפתיעה…"),
        ("checklist", "רשימת בדיקה לפני המשחק", "Pre-Game Checklist", "חמש שאלות לפני שמתחילים"),
        ("fair", "היה הוגן", "The Most Important Rule", "הכלל החשוב ביותר לשה״מ"),
        ("ending", "סיום הרפתקה", "Ending an Adventure", "חלוקת אוצר וחישוב ניסיון")]]
    rows += [[name, "", "מלכודת", f"{CAMP_PAGE}#traps", plain(cp(text))[:200]] for name, text in C.TRAPS]
    rows += [[name, "", "מיוחד במבוך", f"{CAMP_PAGE}#specials", plain(cp(text))[:200]] for name, text in C.SPECIALS]
    rows += [[name, "", "עלילה להרפתקה", f"{CAMP_PAGE}#scenario", plain(cp(text))[:200]] for name, text in C.SCENARIOS]
    return rows


# ---------------------------------------------------------------- magic items (chapter 16, data/magic_items.py)

CLASS_WORDS = {"כ": "כוהן", "ד": "דרואיד", "ג": "גמד", "א": "אלף", "ל": "לוחם", "ז": "זוטון", "ק": "קוסם",
               "גנ": "גנב", "למ": "לא־מטיל לחשים", "מ": "מטיל לחשים"}
D100 = dice("1ק100")
ITEMS_PAGE, WEAPONS_PAGE = "ref/magic-items.html", "ref/magic-weapons.html"
MI_TITLE, MW_TITLE = "חפצי קסם", "נשק ושריון קסומים"
MI_LEAD = ("שיקויים, מגילות, בדידים, מטות וקנים, טבעות וחפצי קסם שונים: טבלאות הגלגול ומה כל חפץ עושה, "
           "בקיצור.")
MW_LEAD = ("שריון, כלי קליעים, חרבות וכלי נשק שונים: טבלאות היצירה, הבונוסים, הכוחות המיוחדים והכשרונות.")
MI_NOTE = ("סיכום קצר לשימוש ליד השולחן, לא נוסח הספר – התיאור המלא בספר גובר. המספרים מהספר האנגלי, השמות "
           "מהמהדורה העברית, המרחקים במטרים (רגל חלקי 3). עמוד = העמוד של התיאור במהדורה העברית, שבה התיאורים "
           "של כל קבוצה מסודרים לפי האלף-בית.")


def mi_id(prefix, en):
    return prefix + "-" + re.sub(r"[^a-z0-9]+", "-", en.lower()).strip("-")


def who(code):
    return " או ".join(CLASS_WORDS[c.strip()] for c in code.split(",")) + " בלבד" if code else ""


def rich(text):
    """Escaped Hebrew text made bidi-safe; arithmetic between ⟦ ⟧ is shown left to right as one piece."""
    parts = re.split(r"⟦(.*?)⟧", html.escape(text, quote=False))
    return "".join(ltr(dice_in(p)) if i % 2 else fix(p) for i, p in enumerate(parts))


def rules(rows):
    """(term, text) rows as a definition list; a list as the text becomes bullets."""
    def dd(v):
        return ('<ul class="bullets">' + "".join(f"<li>{rich(i)}</li>" for i in v) + "</ul>"
                if isinstance(v, list) else rich(v))
    return '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{dd(v)}</dd>" for k, v in rows) + "</dl>"


def roll_index(prefix, items):
    """Compact 1d100 list in columns, each name linking to its entry."""
    die = roll_die(D100, [it[0] for it in items])
    return (roll_button(*die) if die else "") + '<ol class="rolls">' + "".join(
        f'<li><span class="roll">{ltr(it[0])}</span><a href="#{mi_id(prefix, it[1])}">{fix(it[2])}</a>'
        + (f' <span class="code">({it[3]})</span>' if len(it) > 5 and it[3] else "") + "</li>"
        for it in items) + "</ol>"


def item_entry(prefix, it):
    roll, en, he, code, page, summary = it
    meta = [f"{D100}: {ltr(roll)}"] + ([who(code)] if code else []) + [f"עמ׳ {page}"]
    return (f'<div class="spell" id="{mi_id(prefix, en)}">'
            f'<h3>{fix(he)} <span class="sub" lang="en" dir="ltr">{html.escape(en)}</span></h3>'
            f'<p class="meta">{"".join(f"<span>{m}</span>" for m in meta)}</p>'
            f'<p>{fix(html.escape(summary, quote=False))}</p></div>')


def roll_button(count, sides):
    """A button that rolls countקsides and marks the row of the table right after it (ROLL_JS). The table's first
    column holds the rolls: a number or a range like 6–8."""
    return (f'<p class="roll-ctl"><button type="button" data-roll="{count},{sides}">גלגול '
            f'{dice(f"{count}ק{sides}")}</button> <span class="roll-out" aria-live="polite"></span></p>')


def roll_table(head, rows, cls="rolltbl"):
    """Small roll table: every cell made bidi-safe (ranges, dice, signs)."""
    def cell(v):
        v = html.escape(str(v), quote=False)
        return fix(v) if HEBREW.search(v) else ltr(v)
    return table(head, [[cell(v) for v in r] for r in rows], cls)


def described(prefix, rows, page_col=True):
    """Table of (roll, English, Hebrew, [page,] description) with an anchor per row."""
    body = []
    for r in rows:
        roll, en, he = r[:3]
        page, desc = (r[3], r[4]) if page_col else ("", r[3])
        name = f'<b>{fix(he)}</b> <span class="sub" lang="en" dir="ltr">{html.escape(en)}</span>'
        pg = f'<td class="pg">{page}</td>' if page_col else ""
        body.append(f'<tr id="{mi_id(prefix, en)}"><td class="r">{ltr(roll)}</td><td>{name}</td>'
                    f'<td>{fix(html.escape(desc, quote=False))}</td>{pg}</tr>')
    head = f"<th>{D100}</th><th>שם</th><th>מה זה עושה</th>" + ("<th>עמ׳</th>" if page_col else "")
    die = roll_die(D100, [r[0] for r in rows])
    return ((roll_button(*die) if die else "") + f'<div class="tbl"><table class="desc"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def magic_item_sections():
    here = {g["id"]: "#" + g["id"] for g in MI.GROUPS}
    rows = []
    for roll, he, gid in MI.MAIN:
        href = here.get(gid, "magic-weapons.html#" + gid)
        rows.append([ltr(roll), f'<a href="{href}">{he}</a>'])
    main = table([D100, "סוג החפץ"], rows, "rolltbl")
    codes = '<dl class="legend">' + "".join(f"<dt>({k})</dt><dd>{v}</dd>" for k, v in MI.CODES) + "</dl>"
    out = [("rules", "כללים", note(MI_NOTE) + rules(MI.GENERAL)
            + f"<h3>טבלה ראשית לחפצי קסם</h3>{main}<h3>הגבלות בטבלאות המשנה</h3>{codes}")]
    for g in MI.GROUPS:
        body = rules(g["rules"])
        if g["id"] == "scrolls":
            body += "<h3>מגילות לחשים: עוצמת כל לחש</h3>" + roll_table(
                ["עוצמה", "כוהן או דרואיד", "קוסם"], [(lv, c or "–", m) for lv, c, m in MI.SPELL_SCROLL_LEVELS])
        body += f'<h3>טבלת משנה ({D100}), עמ׳ {g["table_page"]}</h3>' + roll_index(g["id"], g["items"])
        body += "".join(item_entry(g["id"], it) for it in g["items"])
        out.append((g["id"], g["he"], body))
    return out


def magic_weapon_sections():
    gen = '<div class="gen">' + "".join(
        f"<div><h3>{t}</h3>{roll_table([D100, 'כלי'], rows)}</div>"
        for t, rows in [("כלי קליעים וקליעים", MI.GEN_MISSILES), ("חרבות", MI.GEN_SWORDS),
                        ("כלי נשק שונים", MI.GEN_MISC)]) + "</div>"
    gen_note = note("השיטה הפשוטה, מומלצת לדמויות בדרגות 1–10: בוחרים או מגלגלים 1ק6 – 1–2 כלי קליעים, 3–4 חרב, "
                    "5–6 כלי נשק שונה – ואז 1ק100 בטור. לדרגות גבוהות יותר – טבלאות המשנה בהמשך.")
    ac_rows = [[n, str(b)] + [str(b - k) for k in range(1, 6)] for n, b in MI.ARMOR_BASE]
    ac_rows.append(["מגן", "−1"] + [f"−{k + 1}" for k in range(1, 6)])
    armor = (rules(MI.ARMOR_RULES)
             + '<div class="gen">'
             + f"<div><h3>גודל</h3>{roll_table([D100, 'גודל'], MI.ARMOR_SIZE)}</div>"
             + f"<div><h3>סוג</h3>{roll_table([D100, 'סוג'], MI.ARMOR_TYPE)}</div></div>"
             + "<h3>שינוי הדרג״ש וסיכוי לכוח מיוחד</h3>"
             + roll_table(["בונוס", "רצועות, קשקשים או עור", "שרשראות", "לוחות או חליפת שריון", "מגן",
                           "סיכוי לכוח מיוחד"], MI.ARMOR_BONUS)
             + "<h3>דרג״ש סופי</h3>"
             + note("הדרג״ש של השריון אחרי הבונוס; למגן – כמה הוא מוריד מהדרג״ש. שריון שרשראות +3 עם מגן +2: "
                    "2 − 3 = −1.")
             + roll_table(["", "רגיל", "+1", "+2", "+3", "+4", "+5"], ac_rows)
             + "<h3>כוחות מיוחדים</h3>" + described("ap", MI.ARMOR_POWERS))
    missiles = (rules(MI.MISSILE_RULES)
                + roll_table([D100, "פריט", "סוג הכלי"], MI.MISSILE_ITEMS)
                + '<div class="gen">'
                + f"<div><h3>כלי קליעים (סוג ד׳)</h3>"
                + roll_table(["בונוס", D100, "סיכוי להתאמה נוספת"], [(b, r, c) for b, r, c in MI.MISSILE_WEAPON_BONUS])
                + roll_table(["1ק4 + בונוס", "מכפלת טווח"], MI.MISSILE_RANGE) + "</div>"
                + f"<div><h3>קליעים (סוג א׳)</h3>"
                + roll_table(["בונוס", D100, "מספר שנמצא", "סיכוי לכשרון"], MI.MISSILE_BONUS) + "</div></div>"
                + "<h3>כשרונות קליעים</h3>" + described("mt", MI.MISSILE_TALENTS))
    swords = (rules(MI.SWORD_RULES)
              + '<div class="gen">'
              + f"<div><h3>סוג</h3>{roll_table([D100, 'סוג', 'סוג הכלי'], MI.SWORD_TYPES)}</div>"
              + f"<div><h3>בונוס</h3>{roll_table(['בונוס', 'סוג ג׳', 'סוג ד׳', 'סיכוי להתאמה נוספת'], MI.SWORD_BONUS)}"
              + "</div></div>"
              + "<h3>תבונת החרב</h3>"
              + roll_table([D100, "תבונה", "תקשורת", "שפות", "כוחות"], MI.SWORD_INT)
              + note("ר – כוח ראשוני; ח – כוח חריג; קק – קורא קסם על־פי פקודה.")
              + "<h3>כוחות ראשוניים</h3>" + described("pp", MI.PRIMARY_POWERS, page_col=False)
              + "<h3>כוחות חריגים</h3>" + described("ep", MI.EXTRA_POWERS, page_col=False))
    weapons = (rules(MI.WEAPON_RULES)
               + roll_table([D100, "כלי הנשק", "סוג הכלי"], MI.MISC_WEAPONS)
               + "<h3>בונוסים קסומים והתאמות</h3>"
               + roll_table(["בונוס", "סוג ב׳", "סוג ג׳", "סוג ד׳", "סיכוי להתאמה נוספת"], MI.WEAPON_BONUS)
               + note("* בהצלחה – טבלת ההתאמות הנוספות, בונוס נגד יריב. ** בהצלחה – ישר לכשרונות."))
    mods = (rules(MI.MODIFIER_RULES)
            + roll_table(["חרבות", "כלי נשק שונים", "התאמה נוספת"], MI.EXTRA_MODIFIERS)
            + "<h3>יריבים</h3>" + described("op", MI.OPPONENTS, page_col=False)
            + "<h3>כשרונות</h3>" + described("wt", MI.TALENTS))
    return [("generation", "טבלת יצירת כלי־נשק קסומים", gen_note + gen),
            ("armor", "שריון ומגינים", armor),
            ("missiles", "כלי קליעים וקליעים", missiles),
            ("swords", "חרבות", swords),
            ("weapons", "כלי נשק שונים", weapons),
            ("modifiers", "התאמות נוספות לכלי נשק", mods)]


def magic_rows():
    rows = []
    for g in MI.GROUPS:
        for roll, en, he, code, page, summary in g["items"]:
            rows.append([he, en, f"חפץ קסם · {g['he']}", f"{ITEMS_PAGE}#{mi_id(g['id'], en)}", summary])
    for prefix, kind, lst in [("ap", "כוח מיוחד של שריון", MI.ARMOR_POWERS),
                              ("mt", "כשרון של קליעים", MI.MISSILE_TALENTS),
                              ("wt", "כשרון של כלי נשק", MI.TALENTS)]:
        for roll, en, he, page, desc in lst:
            rows.append([he, en, kind, f"{WEAPONS_PAGE}#{mi_id(prefix, en)}", desc])
    for prefix, kind, lst in [("pp", "כוח ראשוני של חרב", MI.PRIMARY_POWERS),
                              ("ep", "כוח חריג של חרב", MI.EXTRA_POWERS)]:
        for roll, en, he, desc in lst:
            if desc and not he.startswith("גלגל"):
                rows.append([he, en, kind, f"{WEAPONS_PAGE}#{mi_id(prefix, en)}", desc])
    return rows


MAKING_PAGE, MAKING_TITLE = "ref/magic-making.html", "עתקים ויצירת קסם"
MAKING_LEAD = ("עתקים של בני האלמוות, ואיך דמויות יוצרות חפצי קסם, שריון ונשק קסומים, קונסטרוקטים, חפצים ענקיים "
               "ולחשים חדשים: הדרישות, העלויות, הזמן וסיכויי ההצלחה.")
MAKING_NOTE = ("סיכום לשימוש ליד השולחן, לא נוסח הספר – הספר גובר. המספרים מהספר האנגלי, המונחים מהמהדורה העברית; "
               "שני הספרים באותם עמודים (249–255).")


def formula(text, after=""):
    return f'<p class="formula">{rich(text)}</p>' + (note(after) if after else "")


def example(text):
    return f'<p class="example"><b>דוגמה:</b> {rich(text)}</p>'


def making_sections():
    art_head = ["", "פחות", "משני", "חזק", "עיקרי"]
    art_rows = [r if r[0] == "group" else [r[0]] + [str(v) for v in r[1:]] for r in EN.ARTIFACT_TABLE]
    artifacts = (note(MAKING_NOTE) + rules(EN.ARTIFACT_RULES)
                 + "<h3>טבלת עתקים</h3>" + table(art_head, art_rows, "rolltbl")
                 + note("השורה הראשונה – כמה כוחות יש לעתק בסך הכול; השורות הבאות – כמה מכל סוג לכל היותר.")
                 + '<h3 id="mask">עתק לדוגמה: מסכת בקראוס <span class="sub">(עתק פחות: אנטרופיה, רוע)</span></h3>'
                 + rules(EN.MASK))
    making = (rules(EN.MAKING_RULES) + "<h3>הנוסחה</h3>" + formula(EN.CHANCE, EN.CHANCE_NOTE)
              + example(EN.CHANCE_EXAMPLE))
    arms = (rules(EN.ARMS_RULES)
            + "<h3>סיכום העלויות</h3>" + table(["רכיב", "חישוב"], [[k, rich(v)] for k, v in EN.ARMS_COSTS], "rolltbl")
            + "<h3>דוגמאות מהספר</h3>" + rules(EN.ARMS_EXAMPLES)
            + '<p class="note">' + rich("בדוגמת המגן הספר לא מוסיף עלות קביעות להקסמת איש, אבל בדוגמת הדריאדות "
                                        "ובסיכום העלויות היא נוספת. לפי הסיכום המגן עולה "
                                        "⟦3,000 + 1,000 + 5,000 = 9,000⟧ פ״ז – החלטת השופט.") + "</p>")
    misc = (rules(EN.MISC_RULES)
            + "<h3>סיכום העלויות</h3>" + table(["רכיב", "חישוב"], [[k, rich(v)] for k, v in EN.MISC_COSTS], "rolltbl")
            + "<h3>דוגמאות מהספר</h3>" + rules(EN.MISC_EXAMPLES))
    constructs = (rules(EN.CONSTRUCT_RULES) + example(EN.CONSTRUCT_EXAMPLE)
                  + "<h3>הנחיות לקונסטרוקטים חדשים</h3>" + rules(EN.CONSTRUCT_GUIDES))
    return [("artifacts", "עתקים", artifacts),
            ("making", "יצירת חפצי קסם", making),
            ("arms", "שריון וכלי נשק קסומים", arms),
            ("misc", "חפצי קסם שונים", misc),
            ("constructs", "קונסטרוקטים קסומים", constructs),
            ("huge", "חפצי קסם ענקיים", rules(EN.HUGE_RULES) + example(EN.HUGE_EXAMPLE)),
            ("research", "מחקר לחשים", rules(EN.RESEARCH_RULES) + example(EN.RESEARCH_EXAMPLE)),
            ("xp", "ניסיון מיצירה ומחקר", rules(EN.XP_RULES))]


# ---------------------------------------------------------------- referee screen: chapters 7 and 8

ENC_PAGE, ENC_TITLE = "ref/encounters.html", "היתקלויות והתחמקות"
ENC_LEAD = ("נוהלי התור, היום וההיתקלות, הפתעה, מרחק ותגובה, טבלאות המפלצות המשוטטות במבוך, במרחבים, בטירה ובעיר, "
            "התחמקות ומרדף, ואיזון היתקלויות.")
COMBAT_PAGE, COMBAT_TITLE = "ref/combat.html", "קרב"
COMBAT_LEAD = ("סדר הקרב, יוזמה, מוראל, תמרונים, טבלאות גלגולי ההתקפה של הדמויות והמפלצות, קליעים ומחסה, לחשים, "
               "קרב בלתי חמוש (הכאה והיאבקות), וקרב באוויר, בים ומתחת למים.")
REF_NOTE = ("סיכום לשימוש ליד השולחן, לא נוסח הספר – הספר גובר. המספרים מהספר האנגלי, המונחים מהמהדורה העברית; "
            "העמודים זהים בשני הספרים. מרחקים במטרים, כמו במהדורה העברית.")
_MONSTER_NAMES = {m[0] for m in MO.M}


def steps(items):
    return '<ol class="steps">' + "".join(f"<li>{rich(i)}</li>" for i in items) + "</ol>"


def notes(items):
    return "".join(f'<p class="note">{rich(t)}</p>' for t in items)


def mlink(key):
    """A monster from the encounter tables, in Hebrew, linked to its chapter 14 entry (or a class page)."""
    link, he = ENC.NAMES[key]
    if link is None:
        return fix(he)
    if not link.endswith(".html"):
        assert link in _MONSTER_NAMES, link
        link = "monsters.html#" + mslug(link)
    return f'<a href="{link}">{fix(he)}</a>'


def cells(row):
    return [rich(v) for v in row]


def encounter_sections():
    checklist = (note(REF_NOTE) + steps(ENC.ENCOUNTER_STEPS)
                 + "<h3>נוהל תור המשחק (במבוך ובשטח מסוכן)</h3>" + steps(ENC.TURN_STEPS)
                 + "<h3>נוהל יום המשחק (במסע)</h3>" + steps(ENC.DAY_STEPS)
                 + "<h3>מפלצות משוטטות</h3>" + rules(ENC.WANDERING_RULES)
                 + '<p class="note">המפלצות שעשויות להופיע בהרפתקה – על קלפים, עם נתוני הקרב ומקום לנקודות הפגיעה: '
                 '<a href="../sheets/monster-cards.html">קלפי מפלצות להדפסה</a>.</p>')
    chance = (table(["סוג ההיתקלות", "איך מגלגלים", "היתקלות ב־"], [cells(r) for r in ENC.CHANCE], "rolltbl")
              + notes(ENC.CHANCE_NOTES))
    surprise = (rules(ENC.SURPRISE) + "<h3>טבלת מרחקי ההיתקלויות</h3><p class=\"cap\">כשאף צד לא מופתע.</p>"
                + table(["סביבה", "ראות", "היתקלות", "מרחק"], [cells(r) for r in ENC.DISTANCES], "rolltbl")
                + notes(ENC.DISTANCE_NOTES))
    reactions = (table(["2ק6", "תגובת המפלצת"], [[ltr(a), rich(b)] for a, b in ENC.REACTIONS], "rolltbl")
                 + rules(ENC.REACTION_RULES))
    levels = "".join(
        f'<div><h3>{lv}</h3>' + table(["1ק20", "מפלצת", "מספר"], [
            [ltr(r), mlink(k) + (f' <span class="sub">({fix(n)})</span>' if n else ""), num(c)]
            for r, k, n, c in rows], "rolltbl") + "</div>" for lv, rows in ENC.DUNGEON)
    dungeon = (rules(ENC.DUNGEON_RULES) + note(f'לגלגול היתקלות במבוך או במרחבים, עם מספר, מרחק, הפתעה, תגובה '
                                               f'ונתוני המפלצת – <a href="{EROLL_PAGE[4:]}">{EROLL_TITLE}</a>.')
               + f'<div class="gen">{levels}</div>' + note(ENC.DUNGEON_NOTE))

    def sub_link(kind):
        if kind in ENC.SUBTABLE_OF:
            return f'<a href="#sub{ENC.SUBTABLE_OF[kind]}">{kind}</a>'
        return f'<a href="#{"castle" if kind.startswith("טירה") else "city"}">{kind}</a>'
    main = table(["1ק8"] + ENC.TERRAINS,
                 [[ltr(str(i + 1))] + [sub_link(col[i]) for col in ENC.WILDERNESS] for i in range(8)], "rolltbl wild")
    subs = ""
    for n, title, heads, cols in ENC.SUBTABLES:
        die = "1ק12*" if n == 6 else "1ק12"
        subs += (f'<h3 id="sub{n}">תת־טבלה {n}. {title}</h3>'
                 + table([die] + heads, [[ltr(str(i + 1))] + [mlink(c[i]) for c in cols] for i in range(12)],
                         "rolltbl wild")
                 + (note(ENC.SUBTABLE_NOTES[n]) if n in ENC.SUBTABLE_NOTES else ""))
    wilderness = (rules(ENC.WILDERNESS_RULES) + "<h3>טבלת ההיתקלויות במרחבים</h3>" + main
                  + notes(ENC.WILDERNESS_NOTES) + subs)
    castle = (rules(ENC.CASTLE_RULES) + '<div class="gen"><div><h3>תת־טבלה 10. היתקלויות טירה</h3>'
              + table(["1ק6", "בעל הטירה", "דרגה"], [cells(r) for r in ENC.CASTLE_OWNER], "rolltbl")
              + "</div><div><h3>נטיית בעל הטירה</h3>"
              + table(["1ק6", "נטייה"], [cells(r) for r in ENC.CASTLE_ALIGNMENT], "rolltbl") + "</div></div>"
              + "<h3>טבלת תגובות הטירה</h3>"
              + table(["בעל הטירה", "סוג וגודל הפטרול", "רדיפה", "התעלמות", "ידידות"],
                      [cells(r) for r in ENC.CASTLE_REACTIONS], "rolltbl"))
    city = rules(ENC.CITY_RULES)
    for start in (0, 4):
        city += table(["1ק20"] + [f"חלק {start + j + 1}" for j in range(4)],
                      [[ltr(str(i + 1))] + [fix(ENC.CITY[start + j][i]) for j in range(4)] for i in range(20)],
                      "rolltbl wild")
    ev_rows = []
    for party, rows in ENC.EVASION:
        for i, (mon, pct) in enumerate(rows):
            ev_rows.append([ltr(party) if i == 0 else "", ltr(mon), ltr(pct)])
    evasion = (steps(ENC.EVASION_STEPS) + '<div class="gen"><div><h3>טבלת סיכויי ההתחמקות</h3>'
               + table(["גודל החבורה", "מספר המפלצות", "הסיכוי"], ev_rows, "rolltbl") + "</div><div><h3>התאמות</h3>"
               + table(["מצב", "שינוי בסיכוי"], [cells(r) for r in ENC.EVASION_MODS], "rolltbl")
               + note("בטקסט הספר הגששים הם −10%; בטבלה −15%.") + "</div></div>"
               + rules(ENC.EVASION_RULES) + '<h3 id="ships">התחמקות ספינות</h3>'
               + table(["מהירות המתחמקת לעומת הרודפת", "הסיכוי"], [cells(r) for r in ENC.SHIP_EVASION], "rolltbl")
               + rules(ENC.SHIP_RULES))
    balance = (note("חוק אפשרי, לשימוש בהיתקלויות מתוכננות.") + steps(ENC.BALANCE_STEPS) + rules(ENC.BALANCE_RULES)
               + "<h3>טבלת אתגרי ההיתקלויות</h3>"
               + table(["אחוז האתגר", "ההיתקלות", "מה זה אומר"], [cells(r) for r in ENC.CHALLENGE], "rolltbl"))
    return [("checklist", "נוהל ההיתקלות", checklist),
            ("chance", "סיכויי היתקלות", chance),
            ("surprise", "הפתעה ומרחק", surprise),
            ("reactions", "תגובת המפלצות", reactions),
            ("dungeon", "היתקלויות במבוך", dungeon),
            ("wilderness", "היתקלויות במרחבים", wilderness),
            ("castle", "היתקלויות טירה", castle),
            ("city", "היתקלויות עירוניות", city),
            ("evasion", "התחמקות ומרדף", evasion),
            ("balance", "איזון היתקלויות", balance)]


def need(raw, mark):
    """Roll needed on the Attack Rolls Tables (pp. 106-107) for raw = THAC0 - AC: 20 and 30 hold five times,
    2 holds for raw 2 to -2, then 1, then extra damage with a dagger (or * for monsters), 10 holding five times."""
    if raw >= 3:
        return str(raw if raw <= 19 else 20 if raw <= 24 else raw - 4 if raw <= 33 else 30 if raw <= 38 else raw - 8)
    if raw >= -2:
        return "2"
    if raw == -3:
        return "1"
    d = -raw - 4
    return f"{d if d < 10 else 10 if d <= 14 else d - 4}{mark}"


def ac(v):
    return ltr(f"−{-v}") if v < 0 else str(v)


def attack_tables(rows, mark, head):
    """rows: (raw THAC0, label); split into AC 19..0 and -1..-20, as the book prints them."""
    out = ""
    for acs in (range(19, -1, -1), range(-1, -21, -1)):
        out += table([head] + [ac(a) for a in acs],
                     [[fix(label)] + [need(raw - a, mark) for a in acs] for raw, label in rows], "atk")
    return out


# ---------------------------------------------------------------- additions (not from the book): ascending AC

EXTRAS = "תוספות · לא מתוך הספר"
AAC_PAGE, AAC_TITLE = "ref/ascending-ac.html", "דרג״ש עולה"


def bonus(raw):
    """Attack bonus for a raw THAC0 row of the Attack Rolls Tables: 19 - THAC0."""
    b = 19 - raw
    return ltr(f"+{b}") if b >= 0 else ltr(f"−{-b}")


def gap_rows():
    """Where the plain ascending sum differs from the tables (pp. 106-107), checked against need() below."""
    rows = [("39 ומעלה", "הפער פחות 8"), ("34–38", "30"), ("25–33", "הפער פחות 4 (21–29)"), ("20–24", "20"),
            ("3–19", "הפער עצמו – כמו החשבון הפשוט"), ("−2 עד 2", "2"), ("−3", "1"),
            ("−4 ומטה", "פוגע בכל גלגול חוץ מ-1 טבעי, עם נזק נוסף (אפשרי)")]
    assert [need(g, "") for g in (39, 34, 38, 25, 33, 20, 24, 3, 19, 2, -2, -3)] == \
        ["31", "30", "30", "21", "29", "20", "20", "3", "19", "2", "2", "1"]
    return [[fix(g), fix(t)] for g, t in rows]


def aac_sheet_links(aac_rows, here):
    """Links to the ascending AC character sheets (sheets/<class>-aac.html, built by make_sheets.py)."""
    return " · ".join(f'<a href="{rel(path, here)}">{name}</a>' for path, name in aac_rows)


ADV_PAGE, ADV_TITLE = "ref/adventures.html", "הרפתקאות קלסיות"


def adventure_sections():
    """The classic modules by boxed set (data/adventures.py): code, title, levels, year, Hebrew edition, summary."""
    def en(t):
        return f'<span lang="en" dir="ltr">{html.escape(t)}</span>'

    def he(t, y):
        return "—" if not t else f"<b>{fix(t)}</b>" + (f" · {y}" if y else "")

    def code(c):
        return fix(c) if re.search("[א-ת]", c) else ltr(c)

    out = [("about", "על הרשימה", "".join(f"<p>{fix(p)}</p>" for p in ADV.INTRO))]
    for sid, head, rows in ADV.SETS:
        body = table(["קוד", "שם", "דרגות", "שנה", "בעברית", "תקציר"],
                     [[code(c), en(e), fix(lv) if lv else "?", str(y), he(t, hy), fix(s)]
                      for c, e, lv, y, t, hy, s in rows], "rolltbl")
        out.append((sid, head, body))
    out.append(("gazetteers", "הרפתקאות בתוך הרשומונים", note(ADV.GAZETTEER_NOTE) + table(
        ["קוד", "שם", "דרגות", "שנה", "בדף שלנו", "תקציר"],
        [[code(c), en(e), fix(lv), str(y), f'<a href="{u}">{fix(t)}</a>', fix(s)]
         for c, e, lv, y, t, u, s in ADV.GAZETTEER], "rolltbl")))
    translated = [r for _, _, rows in ADV.SETS for r in rows if r[4]]
    out.append(("hebrew", "בעברית", "".join(f"<p>{fix(p)}</p>" for p in ADV.HEBREW)
                + table(["קוד", "שם בעברית", "שנה"], [[code(c), fix(t), str(hy or "?")] for c, _, _, _, t, hy, _ in translated],
                        "rolltbl narrow")))
    out.append(("sources", "מקורות", note("השנים, הדרגות והתרגומים מהמקורות האלה; התקצירים שלנו.")
                + '<ul class="bullets">' + "".join(f'<li><a href="{u}" lang="en" dir="ltr">{html.escape(t)}</a></li>'
                                                   for t, u in ADV.SOURCES) + "</ul>"))
    return out


def adventure_rows():
    return [[f"{c} · {e}", e, ADV_TITLE, f"{ADV_PAGE}#{sid}", f"{t or ''} דרגות {lv}, {y}. {s}"]
            for sid, _, rows in ADV.SETS for c, e, lv, y, t, _, s in rows] + [
        [f"{c} · {e}", e, ADV_TITLE, f"{ADV_PAGE}#gazetteers", f"{t} דרגות {lv}, {y}. {s}"]
        for c, e, lv, y, t, _, s in ADV.GAZETTEER]


TI_PAGE, TI_TITLE = "ref/titles.html", "תארי דרגות"


def title_sections():
    """Level titles of the BECMI books by class (data/titles.py): an overview, a table per class, notes."""
    def name(t):
        return fix(t)

    classes = TI.CLASSES
    over = []
    for lv in range(1, 10):
        cells = []
        for _, _, _, top, _, rows, _ in classes:
            t = next((t for l, t, _ in rows if l == lv), None)
            cells.append(name(t) if t else "—")
        over.append([str(lv)] + cells)
    def span(top):
        return "10" if top == 10 else f"10–{top}"

    over.append([fix("10 ומעלה"), *[fix(f"{rows[-1][1]} בדרגה {span(top)}") if top > rows[-1][0] else "—"
                                    for _, _, _, top, _, rows, _ in classes]])
    head = ["דרגה"] + [f'<a href="#{cid}">{he}</a>' for cid, he, *_ in classes]
    out = [("about", "על התארים", "".join(f"<p>{fix(p)}</p>" for p in TI.INTRO)),
           ("all", "כל המקצועות", table(head, over, "rolltbl wide", ["n"] + [""] * len(classes))
            + note("מעבר לדרגה 9 התואר הוא תואר דרגה 9 עם הדרגה: «לורד בדרגה 12». הדרגות הן עד המקסימום של "
                   "החוברת למתקדם; הזוטון נעצר בדרגה 8."))]
    for cid, he, page, top, src, rows, extra in classes:
        body = [[str(l), f"<b>{name(t)}</b>",
                 f'<span lang="en" dir="ltr">{html.escape(en)}</span>' if en else "—"] for l, t, en in rows]
        if top > rows[-1][0]:
            body.append([fix(span(top)), fix(f"{rows[-1][1]} בדרגה {span(top)}"), "—"])
        text = (table(["דרגה", "תואר", "באנגלית"], body, "rolltbl narrow", ["n", "", ""])
                + (f"<p>{fix(extra)}</p>" if extra else "")
                + f'<p class="note">החוברת למתקדם, עמ׳ {src}. המקצוע באוגדן: <a href="{page[4:]}">{he}</a>.</p>')
        out.append((cid, he, text))
    out.append(("notes", "הערות", '<dl class="rules">' + "".join(
        f"<dt>{fix(k)}</dt><dd>{fix(v)}</dd>" for k, v in TI.NOTES) + "</dl>"
        + note('תארי האצולה של אוגדן הכללים – <a href="strongholds.html#titles">בדף המבצרים</a>.')))
    out.append(("sources", "מקורות", bullets([
        "מבוכים ודרקונים – מדריך לשחקן המתחיל (מיצוב), עמ׳ 30: דרגות 1–3 של כל המקצועות.",
        "מבוכים ודרקונים – החוברת למתקדם (מיצוב), עמ׳ 3 (תארים), 4, 10, 17, 18, 19: דרגות 1–14.",
        "Dungeons & Dragons Basic Set, Player's Manual (TSR, 1983): השמות האנגליים של דרגות 1–3."])))
    return out


def title_rows():
    return [[f"{TI_TITLE} · {he}", "Level titles", TI_TITLE, f"{TI_PAGE}#{cid}",
             " · ".join(f"{l} {t}" for l, t, _ in rows)] for cid, he, _, _, _, rows, _ in TI.CLASSES]


TO_PAGE, TO_TITLE = "ref/thief-options.html", "חיזוק הגנב"
TO_LINKS = {"stealth": "skills.html#skill-stealth", "mastery": "mastery.html", "skills": "skills.html", "rows": "#o-rows", "calc": "#calc"}
TP_JS = (HERE / "thiefpoints.js").read_text(encoding="utf-8")
TO_LABELS = ["מה משתנה", "מאיפה", "בעד", "נגד"]


def to_options(rows):
    """(id, name, what, source, for, against) rows: a heading and a definition list each."""
    return "".join(h3("o-" + oid, fix(name)) + '<dl class="rules">'
                   + "".join(f"<dt>{k}</dt><dd>{linked(v, TO_LINKS)}</dd>" for k, v in zip(TO_LABELS, texts))
                   + "</dl>" for oid, name, *texts in rows)


def tp_data():
    """Data for thiefpoints.js: skill names in the book's order, level 1 start, Climb Walls and book rows by level."""
    lv1 = T.THIEF_SKILLS[1]
    points = {lv: n for lo, hi, n in TO.POINTS for lv in range(lo, hi + 1)}
    return {"names": T.THIEF_SKILL_NAMES, "climbIndex": 3,
            "base": [v if i == 3 else v - 5 for i, v in enumerate(lv1)],
            "climb": {lv: r[3] for lv, r in T.THIEF_SKILLS.items()}, "book": T.THIEF_SKILLS,
            "points": points, "cap": TO.POINTS_CAP, "first": TO.POINTS_FIRST, "hands": [0, 2, 3, 4, 5, 6]}


def tp_sections():
    assert sum(T.THIEF_SKILLS[1][i] - v for i, v in enumerate(tp_data()["base"])) == TO.POINTS_FIRST
    pts = table(["דרגה חדשה", "נקודות"], [[ltr(f"{lo}–{hi}"), str(n)] for lo, hi, n in TO.POINTS], "rolltbl narrow")
    dex = [("", "לא משחקים בבונוס זריזות"), ("-3", "3 (−15%)"), ("-2", "4–5 (−10%)"), ("-1", "6–8 (−5%)"),
           ("0", "9–12 (בלי)"), ("1", "13–15 (+5%)"), ("2", "16–17 (+10%)"), ("3", "18 (+15%)")]
    ctl = ('<div class="npc-ctl">'
           '<label>דרגה <select id="tp-level"></select></label>'
           '<label>זריזות <select id="tp-dex">' + "".join(f'<option value="{v}">{fix(t)}</option>' for v, t in dex)
           + '</select></label><button type="button" id="tp-clear">ניקוי</button></div>')
    data = json.dumps(tp_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    calc = (note(TO.CALC_NOTE) + f'<div id="tp">{ctl}'
            + '<h3>האחוזים בדרגה <span id="tp-now-lv">1</span></h3>'
            + '<div class="tbl"><table id="tp-now" class="rolltbl narrow"><thead><tr><th>מיומנות</th><th>שלי</th>'
              '<th>בטבלת הספר</th></tr></thead><tbody></tbody></table></div>'
            + '<h3>הנקודות בכל דרגה</h3><div class="tbl"><table id="tp-alloc" class="tp-alloc"></table></div></div>'
            + f"<script>window.TP_DATA={data};</script><script>{TP_JS}</script>")
    rules_html = rules(TO.POINTS_RULES) + pts + f"<p>{rich(TO.POINTS_EXAMPLE)}</p>"
    return rules_html, calc


def thief_option_sections():
    names = T.THIEF_SKILL_NAMES
    hands = {0, 2, 3, 4, 5, 6}      # the skills the Dexterity bonus applies to (data/thief_options.py)
    lv1 = T.THIEF_SKILLS[1]
    rows = [[n] + [f"{v}%"] + [f"{v + b}%" if i in hands else f"{v}%" for b in (5, 10, 15)] + [f"{lv1[7]}%" if i != 3 else f"{v}%"]
            for i, (n, v) in enumerate(zip(names, lv1))]
    compare = (table(["מיומנות", "בספר", "זריזות 13–15", "זריזות 16–17", "זריזות 18", "אחוז אחד"], rows, "rolltbl")
               + note("גנב בדרגה 1. «אחוז אחד» – כל המיומנויות באחוז של שמיעת רחשים, חוץ מטיפוס. "
                      'הטבלה המלאה עד דרגה 36 – <a href="thief.html#skills">בדף הגנב</a>.'))
    sources = '<ul class="bullets">' + "".join(
        f'<li><a href="{u}" lang="en" dir="ltr">{html.escape(t)}</a></li>' for t, u in TO.SOURCES) + "</ul>"
    return [("problem", "מה הטענה", '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{linked(v, TO_LINKS)}</dd>" for k, v in TO.PROBLEM)
             + "</dl><h3>ומה עונים</h3>" + rules(TO.DEFENSE)),
            ("skills", "מיומנויות הגנב", to_options(TO.SKILLS)),
            ("compare", "דרגה 1 בהשוואה", compare),
            ("calc", "הגנב בוחר במה להשתפר", tp_sections()[0]),
            ("calc-tool", "מחשבון הנקודות", tp_sections()[1]),
            ("combat", "קרב ושרידות", to_options(TO.COMBAT)),
            ("other", "עוד רעיונות", to_options(TO.OTHER)),
            ("package", "חבילה מוצעת", f"<p>{rich(TO.PACKAGE_INTRO)}</p>" + rules(TO.PACKAGE)
             + f'<p class="note">{linked(TO.PACKAGE_WHY, TO_LINKS)}</p>'),
            ("sources", "מקורות", note("דיונים ובלוגים באנגלית. הסיכום והתרגום שלנו.") + sources)]


def thief_option_rows():
    return [[name, "", TO_TITLE, f"{TO_PAGE}#o-{oid}", plain(what)[:200]]
            for oid, name, what, *_ in TO.SKILLS + TO.COMBAT + TO.OTHER]


HR_PAGE, HR_TITLE = "ref/house-rules.html", "חוקי הבית"
HR_LINKS = {"aac": "ascending-ac.html", "xp": "experience.html", "xpgoals": "experience.html#goals", "enc": "encumbrance.html", "vr": "variant-rules.html", "saves": "combat.html#magic", "rate": "experience.html#rate", "magic": "treasure.html#magic", "troll": "treasure-roller.html", "npc": "npc-generator.html", "shops": "shops.html", "gk": "karameikos.html#guilds", "luck": "#luck", "carousing": "#carousing", "death": "#death", "reputation": "#reputation", "xp-treasure": "#xp-treasure", "xp-tenth": "#xp-tenth", "xprole": "experience.html#role-playing", "bonds": "#bonds"}
HR_JS = (HERE / "houserules.js").read_text(encoding="utf-8")


def hr_box(rid, label):
    """A rule's checkbox; a rule in HR.PROPOSED (not yet approved) starts off and is marked data-proposed."""
    on = ' data-proposed=""' if rid in HR.PROPOSED else " checked"
    return f'<label class="hr-pick"><input type="checkbox" data-rule="{rid}"{on}> {label}</label>'


def house_rule_sections():
    """data/house_rules.py: the principles, a list of checkboxes, a section per rule (each with its own checkbox),
    the updates. "XP", "HP", "ARMOR", "MOVE" and "SLEEP" blocks are tables computed from the book's tables."""
    xp = table(["מקצוע"] + [f"דרגה {lv}" for lv in HR.XP_LEVELS],
               [[c] + [f"{getattr(T, k)[lv - 1] // 10:,}" if lv <= len(getattr(T, k)) else "—" for lv in HR.XP_LEVELS]
                for c, k in HR.XP_CLASSES], "rolltbl", [""] + ["n"] * len(HR.XP_LEVELS))
    hp = table(["מקצוע", "קוביית פגיעה", "נק״פ בדרגה 1"],
               [[c, dice(f"1ק{d}"), fix(f"{d} + התאמת הכושר")] for c, d in HR.HP_CLASSES], "rolltbl narrow")
    move = table(["עומס כולל (מט׳)", "תנועה לתור חקירה", "תנועה לסיבוב קרב"],
                 [[fix(e.replace("0–400", "עד 400").replace("2,401+", "מעל 2,400")),
                   f"{a} מ׳" if a else "ללא תנועה", f"{b} מ׳" if b else "ללא תנועה"] for e, a, b, _ in E.MOVEMENT],
                 "rolltbl narrow", ["", "n", "n"])
    sleep = table(["מקצוע", "קובייה לשנת לילה"], [[c, dice(f"1ק{d}")] for c, d in HR.HP_CLASSES], "rolltbl narrow")
    shield = next(w for _, n, _, w, _ in E.ARMOR if n == "מגן")
    armor = table(["סוג השריון", "משקל השריון", "עומס בסיסי כולל", "כולל מגן"],
                  [[n, str(w), str(HR.BASE_LOAD + w), f"{HR.BASE_LOAD + w + shield:,}"]
                   for n, w in [("ללא שריון", 0)] + [(n, w) for _, n, _, w, _ in E.ARMOR if n != "מגן"]],
                  "rolltbl narrow", ["", "n", "n", "n"])
    computed = {"XP": xp, "HP": hp, "ARMOR": armor, "MOVE": move, "SLEEP": sleep}
    links = ProseLinks(HR_LINKS)
    global PROSE_LINKS
    saved, PROSE_LINKS = PROSE_LINKS, links
    try:
        bodies = [(rid, title, "".join(computed[b] if isinstance(b, str) and b in computed
                                       else prose([b]).replace('class="rolltbl"', 'class="rolltbl narrow"') for b in blocks))
                  for rid, title, blocks in HR.RULES]
    finally:
        PROSE_LINKS = saved
    pick = ('<ol class="hr-list">' + "".join(f'<li>{hr_box(rid, "")}<a href="#{rid}">{t}</a>{" (הצעה)" if rid in HR.PROPOSED else ""}</li>'
                                             for rid, t, _ in HR.RULES) + "</ol>"
            + '<div class="npc-ctl hr-ctl"><button type="button" data-hr-all="on">הכול בתוקף</button>'
              '<button type="button" data-hr-all="off">ניקוי הכול</button>'
              '<button type="button" id="hr-copy" class="primary">העתקת קישור עם הבחירה</button>'
              '<label class="tr-check"><input type="checkbox" id="hr-only"> להציג רק את החוקים שבתוקף</label></div>'
            + '<p class="note"><span id="hr-count"></span>. <span id="hr-status"></span></p>'
            + note("הבחירה נשמרת בדפדפן הזה. כדי שכל החבורה תראה אותה בחירה, המנחה שולח את הקישור; מי שפותח אותו "
                   "מקבל את הבחירה שבו. בהדפסה יוצאים רק החוקים שבתוקף."))
    return ([("principles", "עקרונות", "".join(f"<p>{fix(p)}</p>" for p in HR.PRINCIPLES)
              + note(f"גרסה {HR.VERSION}. חוקי הבית של המערכה שלנו, לא מתוך אוגדן הכללים.")),
             ("choose", "אילו חוקים בתוקף", pick)]
            + [(rid, title, hr_box(rid, "בתוקף אצלנו")
                + (note("הצעה, עוד לא אושרה: החוק כבוי עד שהמנחה יחליט להפעיל אותו.") if rid in HR.PROPOSED else "")
                + body) for rid, title, body in bodies]
            + [("updates", "עדכון חוקי הבית", "".join(f"<p>{fix(p)}</p>" for p in HR.UPDATES)
                + f"<script>{HR_JS}</script>")])


def aac_sections(aac_rows=()):
    acs = (range(19, -1, -1), range(-1, -21, -1))
    conv = "".join(table(["דרג״ש"] + [ac(a) for a in r], [["דרג״ש עולה"] + [str(19 - a) for a in r]], "atk")
                   for r in acs)
    chars = table(["לוחם", "כוהן, גנב, דרואיד", "קוסם", "דרגת התקפה", "תלד0", "תוסף התקפה"],
                  [[fix(f), fix(c), fix(m), fix(r), need(raw, "†"), bonus(raw)] for raw, f, c, m, r in CB.CHAR_ROWS],
                  "rolltbl")
    monsters = table(["קוביות פגיעה", "תלד0", "תוסף התקפה"],
                     [[fix(hd), need(raw, "*"), bonus(raw)] for raw, hd in CB.MONSTER_ROWS], "rolltbl narrow")
    bonus_html = ("<h3>דמויות</h3>" + chars
                  + note(CB.CHAR_NOTE + " בדרגות הגבוהות הספר מראה תלד0 2 או 1, אבל השורה ממשיכה להשתפר, "
                         "ולכן גם התוסף.")
                  + "<h3>מפלצות</h3>" + monsters)
    book = (f"<p>{rich(AAC.TABLE_NOTE)}</p>"
            + table(["הפער (דרג״ש עולה − תוסף)", "מה צריך בגלגול לפי הספר (1ק20 עם ההתאמות, בלי התוסף)"],
                    gap_rows(), "rolltbl")
            + "<h3>שתי דרכים לשחק</h3>" + rules(AAC.WAYS) + note(AAC.WAYS_NOTE))
    return [("how", "החשבון", rules(AAC.HOW)),
            ("adjust", "התאמות לשריון", rules(AAC.ADJUST)),
            ("table", "טבלת ההמרה", conv),
            ("bonus", "תוסף ההתקפה", bonus_html),
            ("book", "איפה זה שונה מהספר", book)] + ([
        ("sheets", "דפי דמות",
         note("לכל מקצוע יש עותק של דף הדמות עם דרג״ש עולה ותוסף התקפה במקום THAC0: התוסף בטבלת הדרגות, "
              "ובעמוד 1 משבצות לתוסף ולבונוס הכוח או הזריזות. מה שמוקלד משותף לשני העותקים של אותו מקצוע.")
         + f"<p>{aac_sheet_links(aac_rows, AAC_PAGE)}</p>")] if aac_rows else [])


# ---------------------------------------------------------------- chapter 14: monsters sorted by hit dice

BYHD_PAGE, BYHD_TITLE = "ref/monsters-by-hd.html", "מפלצות לפי קוביות פגיעה"
BYHD_LEAD = ("כל סוגי המפלצות של פרק 14 בטבלה אחת, מהחלשה לחזקה לפי קוביות הפגיעה: דירוג שריון, תנועה, "
             "התקפות, נזק, מוראל וערך נק״נ, עם קישור לערך המלא.")
BYHD_INTRO = ("אותם נתונים כמו בדף המפלצות, ממוינים לפי קוביות פגיעה: קודם המספר, אחריו התוספת (1−1 לפני 1, "
              "1+1 אחריו), ובאותן קוביות – מי שיש לו פחות כוכביות (יכולות מיוחדות) קודם. טווח כמו 3–8 ממוין לפי "
              "הקצה הנמוך. מפלצת עם כמה סוגים מופיעה פעם לכל סוג.")
HD_NUM = re.compile(r"^(\d+)(?:\s*([+−-])\s*(\d+))?(\**)")


def hd_key(hd):
    """Sort key and group for a Hebrew HD value: ((number, modifier, stars), group); group None = no number."""
    v = re.sub(r"\s*\([^)]*\)\s*$", "", hd).strip()     # the size, e.g. "(ג)"
    stars = v.count("*")
    if v.startswith("1/4"):
        return (0.25, 0, stars), 0
    if v.startswith("1/2"):
        return (0.5, 0, stars), 0
    if v.startswith("1 נק״פ"):
        return (0.2, 0, stars), 0
    m = HD_NUM.match(v)
    if not m:
        return (999, 0, 0), None
    n, sign, mod, st = m.groups()
    mod = (int(mod) if sign == "+" else -int(mod)) if mod else 0
    return (int(n), mod, len(st)), int(n)


def hd_group_title(g):
    return "משתנה" if g is None else "פחות מ־1" if g == 0 else ltr(g) if g <= 20 else "21 ומעלה"


def byhd_sections():
    rows = []
    for en, he, _ep, _hp, kinds, _summary in MO.M:
        base = re.sub(r"\s*\(.*?\)", "", plain_name(he))
        for _k_en, k_he, stats in kinds:
            vals = [x.strip() for x in stats.split("|")]
            key, group = hd_key(vals[1])
            if group is not None and group > 20:
                group = 21
            k = plain_name(k_he)
            name = he if not k else (k if "-" in k else f"{base} – {k}")
            link = f'<a href="monsters.html#{mslug(en)}">{fix(html.escape(name, quote=False))}</a>'
            cells = [link] + [stat_value(i, vals[i]) for i in (1, 0, 2, 3, 4, 7, 11)]
            rows.append(((group is None, group or 0), key, plain_name(name), group, cells))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    head = ["מפלצת", "קוביות פגיעה", "דרג״ש", "תנועה", "התקפות", "נזק", "מוראל", "נק״נ"]
    out, groups = [], []
    for r in rows:
        if not groups or groups[-1][0] != r[3]:
            groups.append((r[3], []))
        groups[-1][1].append(r[4])
    index = " · ".join(f'<a href="#hd{"x" if g is None else g}">{hd_group_title(g)}</a>' for g, _ in groups)
    out.append(("about", "על הטבלה", note(BYHD_INTRO)
                + note(f'הכוכביות וסימני הגודל מוסברים <a href="monsters.html#list">בראש דף המפלצות</a>; '
                       f'המרחקים במטרים (רגל חלקי 3). {len(rows)} סוגים.')
                + f'<p class="hd-index">{index}</p>'))
    for g, group in groups:
        title = "קוביות פגיעה: " + hd_group_title(g) if g is not None else "קוביות פגיעה משתנות"
        out.append((f'hd{"x" if g is None else g}', title, table(head, group, "byhd")))
    return out


# ---------------------------------------------------------------- additions: NPC generator (npcgen.js)

NPCGEN_PAGE, NPCGEN_TITLE = "ref/npc-generator.html", "מחולל דב״שים"
NPCGEN_LEAD = ("דמות בלא שחקן בלחיצה: שם, מראה, סימן היכר, הרגל, אופי, מה היא רוצה וממה היא פוחדת, סוד, שמועה "
               "ומה יש לה בכיס. מה שיש לו טבלה בספר – מקצוע, נטייה, תכונות, גובה ומשקל ותגובה – מגולגל לפי הספר.")
NPCGEN_JS = (HERE / "npcgen.js").read_text(encoding="utf-8")
# Reaction bands of the Monster Reactions Table (p. 92), worded for a person met in town.
NPC_REACTIONS = [(2, 3, "{עוין|עוינת}: {מחפש|מחפשת} ריב, או {קורא|קוראת} לשומרים"),
                 (4, 6, "{חשדן|חשדנית} ולא {ידידותי|ידידותית}; {מאיים|מאיימת} או {מסלק|מסלקת}"),
                 (7, 9, "{זהיר|זהירה}, {מחכה|מחכה} לראות מה יקרה"), (10, 11, "{נייטרלי|נייטרלית}, {מוכן|מוכנה} לדבר"),
                 (12, 12, "{ידידותי|ידידותית} מהרגע הראשון")]
assert [(int(a.split("–")[0]), int(a.split("–")[-1])) for a, _ in ENC.REACTIONS] == [r[:2] for r in NPC_REACTIONS]


def npcgen_data():
    return {
        "races": [{"key": k, "he": he, "w": w, "cls": cls, "hd": hd, "max": mx, "heights": hi}
                  for k, he, w, cls, hd, mx, hi in NG.RACES],
        "heights": [rows for _, rows in CR.HEIGHTS],
        "humanClass": NG.HUMAN_CLASS, "alignment": NG.ALIGNMENT, "adjust": NG.ADJUST, "abilities": NG.ABILITIES,
        "ages": [{"he": he, "w": w, "years": y} for he, w, y in NG.AGES],
        "names": NG.NAMES, "occupations": NG.OCCUPATIONS, "build": NG.BUILD, "hairColor": NG.HAIR_COLOR,
        "hairOld": NG.HAIR_OLD, "hairStyle": NG.HAIR_STYLE, "beard": NG.BEARD, "eyes": NG.EYES, "face": NG.FACE,
        "marks": NG.MARKS, "habits": NG.HABITS, "traits": NG.TRAITS, "wants": NG.WANTS, "fears": NG.FEARS,
        "secrets": NG.SECRETS, "rumours": NG.RUMOURS, "truth": NG.TRUTH, "pocket": NG.POCKET,
        "reactions": NPC_REACTIONS,
    }


def npcgen_sections():
    def select(sid, label, opts):
        return (f'<label>{label} <select id="{sid}">'
                + "".join(f'<option value="{v}">{t}</option>' for v, t in opts) + "</select></label>")
    controls = ('<div class="npc-ctl">'
                + select("npc-race", "גזע", [("", "אקראי"), ("human", "אדם"), ("dwarf", "גמד"), ("elf", "אלף"),
                                             ("halfling", "זוטון")])
                + select("npc-sex", "מין", [("", "אקראי"), ("m", "זכר"), ("f", "נקבה")])
                + select("npc-kind", "מי", [("", "אקראי"), ("folk", "אדם מן השורה"), ("adv", "הרפתקן")])
                + '<button type="button" id="npc-new" class="primary">דב״ש חדש</button>'
                + '<button type="button" id="npc-save">שמירה ברשימה</button>'
                + '<button type="button" id="npc-copy">העתקה כטקסט</button></div>'
                + note("<b>↻</b> ליד כל שורה מגלגל רק אותה. הסוד מוסתר עד שלוחצים עליו, כדי שאפשר להראות את המסך "
                       "לשחקנים. הדמות האחרונה והרשימה נשמרות בדפדפן הזה."))
    data = json.dumps(npcgen_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gen = (controls + '<div id="npc-out" aria-live="polite"></div>'
           + f"<script>window.NPC_DATA={data};</script>")
    saved = '<ol id="npc-saved" class="npc-list"></ol>' + f"<script>{NPCGEN_JS}</script>"
    source = rules([
        ("מקצוע ונטייה", "לאדם הרפתקן – 1ק12 בטבלת סוגי בני האדם, ונטייה 1ק6 (סדר 1–3, נייטרלי 4–5, תוהו 6), "
                         "עמ׳ 155. גמד, אלף וזוטון הם גם המקצוע. הדרגה 1ק6 – שלנו."),
        ("נקודות פגיעה", "קוביית הפגיעה של המקצוע בכל דרגה, ועוד התאמת הכושר, לפחות נקודה לקוביה (עמ׳ 7)."),
        ("תכונות", "3ק6 לכל תכונה לפי הסדר (עמ׳ 6), וההתאמה מטבלת הבונוסים (עמ׳ 9)."),
        ("גובה ומשקל", "שורה אקראית מטבלת הגובה והמשקל של הגזע (עמ׳ 12, בדף יצירת הדמות); המשקל במטבעות, "
                       "50 גרם למטבע."),
        ("גיל", "פסי הגיל שלנו, לפי הגיל המרבי של כל גזע (עמ׳ 143): בני אדם 100, זוטונים 200, גמדים 400, אלפים 800."),
        ("תגובה ראשונה", "2ק6 בטבלת תגובת המפלצות (עמ׳ 92), בלי כריזמה – כמו הגלגול הראשון. מהגלגול השני "
                         "מוסיפים את התאמת הכריזמה של הדובר."),
        ("השאר", "שמות, מראה, סימני היכר, הרגלים, אופי, רצונות, פחדים, סודות, שמועות ותכולת הכיס – שלנו. "
                 "השמות לפי עצת הספר (עמ׳ 11): הברות עם צליל מעניין, ולאלפים גם מילות תיאור. "
                 "לכל שמועה מגולגל גם אם היא נכונה; זה מוסתר יחד עם הסוד."),
    ])
    return [("gen", "הדמות", gen), ("saved", "הרשימה השמורה", saved), ("source", "מאיפה זה בא", source)]


# ---------------------------------------------------------------- additions: tavern games (minigames.js)

MG_PAGE, MG_TITLE = "ref/mini-games.html", "משחקי פונדק ותחרויות"
MG_LEAD = ("שמונה משחקים קצרים לפונדק, ליריד ולפגישות בדרך: הורדות ידיים, משחק קוביות, תחרות שתייה, הטלת סכינים, קרב "
           "עלבונות, חידות, משחק לוח ומרוץ. לכל משחק כללים בכמה שורות, שלושה יריבים מוכנים וכפתורים שמגלגלים עבורם.")
MG_JS = (HERE / "minigames.js").read_text(encoding="utf-8")
MG_LINKS = {"skills": "skills.html#rules", "gambling": "skills.html#skill-gambling",
            "cheating": "skills.html#skill-cheating", "riding": "skills.html#skill-riding",
            "endurance": "skills.html#skill-endurance", "mastery": "mastery.html"}
# The buttons of each game: (action, label, primary).
MG_BUTTONS = {
    "arm": [("roll", "סיבוב", 1), ("all", "הכול או כלום", 0)],
    "twelve": [("deal", "יד חדשה", 1), ("raise", "השחקן מעלה", 0), ("reveal", "חשיפה", 0)],
    "drink": [("cup", "עוד כוס", 1), ("quit", "השחקן פורש", 0)],
    "knives": [("easy", "מטרה קלה", 1), ("hard", "מטרה קשה", 0)],
    "insults": [("roll", "סיבוב", 1)],
    "riddles": [("ask", "חידה", 1), ("hint", "גלגול לרמז", 0), ("right", "החבורה פתרה", 0),
                ("wrong", "לא פתרה", 0), ("back", "חידה בחזרה", 0)],
    "board": [("0", "התקפה", 0), ("1", "הגנה", 0), ("2", "מלכודת", 0)],
    "race": [("safe", "דרך בטוחה", 1), ("short", "קיצור מסוכן", 0), ("sprint", "הכרעה", 0)],
}


def mg_text(text):
    """linked() with our links, keeping <b>."""
    return linked(text, MG_LINKS).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def mg_data():
    return {"games": {g["id"]: {"foes": [{"name": n, "score": score, **x} for n, _, score, _, x in g["foes"]]}
                      for g in MG.GAMES},
            "riddles": MG.RIDDLES, "retorts": MG.RETORTS}


def mg_game(g):
    def select(cls, label, opts):
        return (f'<label>{label} <select class="{cls}">'
                + "".join(f'<option value="{v}">{t}</option>' for v, t in opts) + "</select></label>")
    ability = g["ability"]
    ctl = select("mg-foe", "יריב", [(i, f[0]) for i, f in enumerate(g["foes"])])
    if ability:
        ctl += (f'<label>{ability} של השחקן <input class="mg-score" type="number" min="3" max="20" value="12" '
                'inputmode="numeric"></label>'
                '<label>הגלגול של השחקן <input class="mg-roll" type="number" min="1" max="20" placeholder="אקראי" '
                'inputmode="numeric"></label>')
    if g["id"] == "insults":
        ctl += select("mg-kind", "סוג", [(k, k) for k in MG.RETORTS])
        ctl += select("mg-bonus", "בונוס לשורה", [(i, i) for i in range(4)])
    if g["id"] == "riddles":
        ctl += select("mg-diff", "חידה בחזרה", [(0, "רגילה"), (2, "טובה"), (4, "מצוינת")])
    buttons = "".join(f'<button type="button" data-act="{a}"{" class=primary" if main else ""}>{t}</button>'
                      for a, t, main in MG_BUTTONS[g["id"]])
    widget = (f'<div class="mg" data-game="{g["id"]}"><div class="npc-ctl">{ctl}</div>'
              '<p class="mg-state" aria-live="polite"></p><div class="mg-extra"></div>'
              f'<div class="npc-ctl mg-act">{buttons}<button type="button" data-act="new">מההתחלה</button></div>'
              '<ol class="mg-log"></ol></div>')
    head = ["יריב", "מי זה"] + ([ability] if ability else []) + ["על מה משחקים"]
    foes = [[f"<b>{n}</b>", fix(who)] + ([str(score)] if ability else []) + [fix(stake)]
            for n, who, score, stake, _ in g["foes"]]
    more = ""
    if g["id"] == "riddles":
        more = ('<details class="npc-secret"><summary>כל החידות, הרמזים והתשובות (למנחה)</summary>'
                + table(["חידה", "רמז", "תשובה"], [[fix(q), fix(h), f"<b>{a}</b>"] for q, a, h in MG.RIDDLES])
                + "</details>")
    return (f'<p>{mg_text(g["lead"])}</p><ul class="bullets">'
            + "".join(f"<li>{mg_text(r)}</li>" for r in g["rules"]) + "</ul>" + table(head, foes) + widget + more)


def mg_sections():
    how = (note("משחקים כאלה טובים מדי פעם, כשיש על מה לשחק. אם התוצאה לא תשנה כלום, מספיק לספר מה קרה.")
           + '<dl class="rules">' + "".join(f"<dt>{t}</dt><dd>{mg_text(x)}</dd>" for t, x in MG.HOW) + "</dl>")
    stakes = ("<p>זהב הוא ההימור הפשוט ביותר. אלה מקדמים את ההרפתקה:</p>"
              + table(["1ק8", "ההימור"], [[str(i), fix(t)] for i, t in enumerate(MG.STAKES, 1)]))
    source = rules([
        ("מהספר", "גלגול מול תכונה או מיומנות, 1 ו־20 טבעיים, שתי מיומנויות זו מול זו, מיומנות ההימורים והרמאות "
                  "(פרק 5, מיומנויות כלליות). הספר משתמש בכלל הזה למיומנויות; ההרחבה לתכונות עצמן בתחרויות – שלנו."),
        ("שלנו", "שמונת המשחקים, הצעדים, הנקודות והעונשים, היריבים והסגנון שלהם, העלבונות וההימורים. החידות "
                 "ברובן עממיות, בניסוח שלנו."),
    ])
    data = json.dumps(mg_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return ([("how", "איך משחקים", how)] + [(g["id"], g["title"], mg_game(g)) for g in MG.GAMES]
            + [("stakes", "על מה מהמרים", stakes),
               ("source", "מאיפה זה בא", source + f"<script>window.MG_DATA={data};</script><script>{MG_JS}</script>")])


# ---------------------------------------------------------------- additions: settlement generator (settlement.js)

SETTLE_PAGE, SETTLE_TITLE = "ref/settlement-generator.html", "מחולל יישובים"
SETTLE_LEAD = ("כפר, עיירה או עיר בלחיצה: גודל ואוכלוסייה, מקור מים, חומות, שלטון ושליט, מקומות, עסקים, שפות, "
               "תולדות, דב״שים חשובים, מומחים לשכירה, שמועות ומי עובר ברחוב. מה שיש לו טבלה או עצה בספר "
               "(פרק 17 ועוד) – לפי הספר.")
SETTLE_JS = (HERE / "settlement.js").read_text(encoding="utf-8")


def settle_data():
    assert len(ST.GOV_WEIGHTS) == len(CA.GOVERNMENTS) and set(ST.RULERS) == {"feudal", *range(len(CA.GOVERNMENTS))}
    assert set(ST.LANGUAGE_WEIGHTS) <= set(CA.COMMON_LANGUAGES)
    assert ST.WATER_ONLY | set(ST.ALWAYS) | ST.NOT_IN_VILLAGE <= set(CA.BUSINESSES)
    pay = {name: gp for name, gp, *_ in NPC.SPECIALISTS}
    assert all(name in pay for name, *_ in ST.SPECIALIST_CHANCE)
    return {
        "sizes": [name for name, _ in CA.TOWN_SIZES], "sizeWeight": ST.SIZE_WEIGHT, "population": ST.POPULATION,
        "nameHead": ST.NAME_HEAD, "nameTail": ST.NAME_TAIL, "nameForeign": ST.NAME_FOREIGN,
        "water": ST.WATER, "farms": ST.FARMS, "age": ST.AGE, "buildNew": ST.BUILDINGS_NEW, "buildOld": ST.BUILDINGS_OLD,
        "streets": ST.STREETS, "quarters": ST.QUARTERS,
        "wallChance": ST.WALL_CHANCE, "walls": ST.WALLS, "siege": ST.SIEGE, "extraGates": ST.EXTRA_GATES,
        "moat": ST.MOAT_CHANCE,
        "feudal": ST.FEUDAL, "feudalWeight": ST.FEUDAL_WEIGHT, "govs": CA.GOVERNMENTS, "govWeights": ST.GOV_WEIGHTS,
        "rulers": {str(k): v for k, v in ST.RULERS.items()},
        "guilds": ST.GUILDS, "temples": ST.TEMPLES, "mageGuild": ST.MAGE_GUILD, "caravanWeeks": ST.CARAVAN_WEEKS,
        "businesses": CA.BUSINESSES, "bizCount": ST.BUSINESS_COUNT, "waterOnly": sorted(ST.WATER_ONLY),
        "notInVillage": sorted(ST.NOT_IN_VILLAGE), "always": ST.ALWAYS,
        "tavernA": ST.TAVERN_A, "tavernB": ST.TAVERN_B, "tavernC": ST.TAVERN_C,
        "langCount": ST.LANGUAGE_COUNT, "langWeights": ST.LANGUAGE_WEIGHTS, "langNames": ST.LANGUAGE_NAMES,
        "wars": ST.WARS, "recent": ST.RECENT, "notableCount": ST.NOTABLE_COUNT, "roles": ST.ROLES,
        "specialists": ST.SPECIALIST_CHANCE, "specPay": pay,
        "rumourCount": ST.RUMOUR_COUNT, "streetCount": ST.STREET_COUNT, "city": ENC.CITY,
        "npc": {"races": [{"key": k, "he": he, "w": w} for k, he, w, *_ in NG.RACES],
                "names": NG.NAMES, "ages": [{"he": he, "w": w} for he, w, _ in NG.AGES],
                "traits": NG.TRAITS, "wants": NG.WANTS, "secrets": NG.SECRETS,
                "rumours": NG.RUMOURS, "truth": NG.TRUTH},
    }


SETTLE_RULES = [
    ("גודל ואוכלוסייה", "טבלת סוגי היישובים (עמ׳ 257): כפר 50–999, עיירה קטנה 1,000–4,999, עיירה גדולה "
                        "5,000–14,999, עיר 15,000 ומעלה. הגבול העליון של עיר, 50,000, שלנו. גודל אקראי – שלנו: "
                        "חצי מהיישובים כפרים, רבע עיירות קטנות."),
    ("מים, בנייה וחומות", "לפי העצות בעמ׳ 258: כל יישוב ליד מקור מים, עם חוות מסביב; ביישוב חדש רוב הבניינים מעץ "
                          "ודרכי עפר, בגדול גם רחובות מרוצפים; ליד שטח פראי מסוכן – חומה בגובה 3–10 מ׳ עם שני "
                          "שערים לפחות וצריח לכל שער, ואולי ציוד מצור וחפיר. הסיכויים לחומה, לחפיר ולשערים נוספים, "
                          "וגיל היישוב – שלנו."),
    ("שלטון", "צורות השלטון מעמ׳ 259; פיאודלי ברוב המקרים, כמו במערכה הרגילה. השליט ותוארו לפי גודל היישוב – שלנו, "
              "בשמות התארים של עמ׳ 135. דרגת שליט קוסם, לוחם או כוהן: 9 ומעלה, דרגת השם (עמ׳ 134)."),
    ("מקומות", "כיכר השוק, חנות כל־בו, שוק מסחרי, גילדות, שיירות של 1–100 עגלות ואוצר שגובה עשירית מהערך – עמ׳ 258. "
               "גילדת הגנבים: בכפר ובעיירה קטנה אין מחבוא, ביישוב גדול שלוחה לכל 1,000 תושבים (עמ׳ 134). מספר "
               "הגילדות והמקדשים – שלנו."),
    ("אנשים ועסקים", "מרשימת עמ׳ 258. כמה מהם יש ביישוב, ושבכפר אין למשל עורך דין או תכשיטן ושמזח רק ליד מים "
                     "פתוחים – שלנו. בכל יישוב יש איכרים ומסבאה, כי בה אוספים שמועות (עמ׳ 258)."),
    ("שפות", "מרשימת השפות הנפוצות (עמ׳ 258); לשפה הנפוצה של האזור יש שם לפי העם שמדבר בה. כמה שפות – שלנו."),
    ("תולדות", "הספר מבקש מתי היישוב יושב, מלחמות והיסטוריה קרובה – נבלים, שליטים רעים, פושטים (עמ׳ 257). "
               "האירועים עצמם שלנו."),
    ("דב״שים", "התפקידים מרשימת הדב״שים שכדאי להכין (עמ׳ 258). השמות, האופי, הרצונות והסודות – מטבלאות "
               "מחולל הדב״שים (שלנו)."),
    ("מומחים", "המומחים והשכר מטבלת המומחים (עמ׳ 133); הספר אומר שזה תלוי בגודל האוכלוסייה. הסיכויים – שלנו."),
    ("ברחוב", "שלושה גלגולים בטבלת ההיתקלויות העירוניות (עמ׳ 98): 1ק8 לחלק, ואז 1ק20. המספרים בסוגריים הם "
              "הגלגולים."),
    ("שמועות", "מטבלת השמועות של מחולל הדב״שים (שלנו), עם גלגול אם היא נכונה."),
]


def settle_sections():
    def select(sid, label, opts):
        return (f'<label>{label} <select id="{sid}">'
                + "".join(f'<option value="{v}">{t}</option>' for v, t in opts) + "</select></label>")
    controls = ('<div class="npc-ctl">'
                + select("set-size", "גודל", [("", "אקראי")] + [(i, n) for i, (n, _) in enumerate(CA.TOWN_SIZES)])
                + select("set-where", "איפה", [("", "אקראי"), ("wild", "ליד שטח פראי מסוכן"),
                                               ("settled", "באזור מיושב")])
                + select("set-trade", "דרך מסחר", [("", "אקראי"), ("yes", "כן"), ("no", "לא")])
                + '<button type="button" id="set-new" class="primary">יישוב חדש</button>'
                + '<button type="button" id="set-save">שמירה ברשימה</button>'
                + '<button type="button" id="set-copy">העתקה כטקסט</button></div>'
                + note("<b>↻</b> ליד כל שורה מגלגל רק אותה. הסודות והאמת על השמועות מוסתרים עד שלוחצים עליהם. "
                       "היישוב האחרון והרשימה נשמרים בדפדפן הזה."))
    data = json.dumps(settle_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gen = (controls + '<div id="set-out" aria-live="polite"></div>'
           + f"<script>window.SET_DATA={data};</script>")
    saved = '<ol id="set-saved" class="npc-list"></ol>' + f"<script>{SETTLE_JS}</script>"
    source = (rules(SETTLE_RULES)
              + note(f'העצות המלאות – <a href="{CAMP_PAGE[4:]}#towns">בדף ניהול המערכה</a>; שכר המומחים – '
                     f'<a href="npcs.html#specialists">בדף הדב״שים</a>; טבלת בני העיר – '
                     f'<a href="encounters.html#city">בדף ההיתקלויות</a>; חומות ושערים ומחירם – '
                     f'<a href="strongholds.html#fortifications-table">בטבלת הביצורים</a>; דב״ש מלא – '
                     f'<a href="{NPCGEN_PAGE[4:]}">{NPCGEN_TITLE}</a>.'))
    return [("gen", "היישוב", gen), ("saved", "הרשימה השמורה", saved), ("source", "מאיפה זה בא", source)]


# ---------------------------------------------------------------- additions: adventure seed generator (advgen.js)

AG_PAGE, AG_TITLE = "ref/adventure-generator.html", "מחולל הרפתקאות"
AG_LEAD = ("רעיון להרפתקה בלחיצה, לפי צעדי תכנון ההרפתקה בספר: עלילה ואתר, הצעות למפלצות מיוחדות שמתאימות לאתר "
           "ולדרגת החבורה, מפה, טבלת משוטטים להרפתקה, פטרון, שכר, לחץ זמן וטוויסט.")
AG_JS = (HERE / "advgen.js").read_text(encoding="utf-8")


def advgen_data():
    assert len(AS.SCENARIO_DETAILS) == len(CA.SCENARIOS)
    assert len(AS.SITE_TABLE) == len(AS.SITE_DETAILS) == len(CA.SITES)
    by = {m[0]: m for m in MO.M}
    monsters, index = [], {}

    def mon(key):
        """Index into monsters of [Hebrew, link, HD, number appearing, lowest HD as a number, HD and number
        appearing as bidi-safe HTML (stat_value)]."""
        if key not in index:
            link, he = ENC.NAMES[key]
            if link is None or link.endswith(".html"):
                row = [plain_name(he), link or "", "", "", 1, "", ""]
            else:
                kinds = by[link][4]
                vals = [[x.strip() for x in k[2].split("|")] for k in kinds]
                hds = [re.sub(r"\s*\(.*?\)", "", v[1]) for v in vals]
                nums = [int(m.group(1)) if (m := re.match(r"(\d+)", h)) and "ק" not in h.split()[0] else 1 for h in hds]
                hds = list(dict.fromkeys(hds))
                hd = hds[0] if len(hds) == 1 else f"{hds[0]} עד {hds[-1]}"
                nas = {v[5] for v in vals}
                na = vals[0][5] if len(nas) == 1 else ""
                hd_html = (stat_value(1, hds[0]) if len(hds) == 1
                           else stat_value(1, hds[0]) + " עד " + stat_value(1, hds[-1]))
                row = [plain_name(he), "monsters.html#" + mslug(link), hd, na, min(nums), hd_html,
                       stat_value(5, na) if na else ""]
            index[key] = len(monsters)
            monsters.append(row)
        return index[key]

    def keys(key):
        return EROLL_DRAGONS if key == "Dragon" else [] if key == "Human" else [key]

    dungeon = [[mon(k) for _r, key, *_ in rows for k in keys(key)] for _label, rows in ENC.DUNGEON]
    terrain = {}
    for t in sorted({x for x, _ in AS.SITE_TABLE if x != "dungeon"}):
        cells = []
        for kind in ENC.WILDERNESS[t]:
            if kind not in ENC.SUBTABLE_OF:
                continue                                    # castle and city encounters are people, not monsters
            n = ENC.SUBTABLE_OF[kind]
            col = EROLL_COLS.get(n, {}).get(t, 2 if n == 4 else 0)
            cells += [mon(k) for key in ENC.SUBTABLES[n - 1][3][col] for k in keys(key)]
        terrain[t] = cells
    return {
        "scenarios": CA.SCENARIOS, "details": AS.SCENARIO_DETAILS, "sites": CA.SITES, "siteTable": AS.SITE_TABLE,
        "siteDetails": AS.SITE_DETAILS, "byLevel": AS.DUNGEON_BY_LEVEL, "typeWeights": AS.DUNGEON_TYPE_WEIGHTS,
        "dtypes": CA.DUNGEON_TYPES, "dungeon": dungeon, "terrain": terrain, "monsters": monsters,
        "dungeonNames": [label for label, _ in ENC.DUNGEON], "terrainNames": [t.rstrip("*") for t in ENC.TERRAINS],
        "specialCount": AS.SPECIAL_COUNT, "wanderCount": AS.WANDER_COUNT,
        "patrons": AS.PATRONS, "rewards": AS.REWARDS, "twists": AS.TWISTS, "urgency": AS.URGENCY,
        "races": [[k, he, w] for k, he, w, *_ in NG.RACES], "names": NG.NAMES,
    }


AG_RULES = [
    ("עלילה ואתר", "עשר העלילות וארבעה־עשר סוגי האתרים – מצעדי תכנון ההרפתקה (עמ׳ 259–260). השורה ״כאן״ מפרטת "
                   "את העלילה: חלק מהשורות הן הדוגמאות של הספר עצמו, והשאר שלנו."),
    ("מפלצות מיוחדות", "הספר אומר לבחור אותן, לא לגלגל (עמ׳ 260), ולכן המחולל רק מציע שלוש. הן נלקחות מטבלאות "
                       "המפלצות המשוטטות (עמ׳ 93–97): באתר תת־קרקעי – טבלת המבוך של הרמה שמתאימה לדרגת החבורה "
                       "(רמה 1 לדרגה 1, רמות 4–5 לדרגות 4–5 וכן הלאה, ורמות 8–10 מדרגה 8); בחוץ – הטבלה "
                       "הראשית ותת־הטבלאות של סוג השטח, בלי היתקלויות טירה ועיר, ורק מפלצות שקוביות הפגיעה "
                       "שלהן בין מחצית דרגת החבורה פחות 1 לדרגה ועוד 3 (שלנו). איזה שטח לכל אתר – שלנו."),
    ("מפה", "בחוץ – נייר משושים; מתחת לאדמה – נייר משבצות של 3 × 3 מ׳ (עמ׳ 260). סוג המבוך מעמ׳ 261; "
            "הסיכוי לכל סוג באתר – שלנו (מגדל עולה למעלה, מערות אופקיות)."),
    ("משוטטים", "הספר מציע טבלת משוטטים להרפתקה של 4–10 מפלצות שמתאימות לעלילה, לאתר ולמפה, ובהן גם המפלצות "
                "המיוחדות (עמ׳ 260). כאן – שש, הראשונה המפלצת המיוחדת, והשאר מאותה טבלה."),
    ("השאר", "פרטי האתר, הפטרון, השכר (100 פ״ז × דרגת החבורה × 1ק4 לכל דמות), לחץ הזמן והטוויסט – שלנו."),
]


def advgen_sections():
    def select(sid, label, opts):
        return (f'<label>{label} <select id="{sid}">'
                + "".join(f'<option value="{v}">{t}</option>' for v, t in opts) + "</select></label>")
    controls = ('<div class="npc-ctl">'
                + select("ag-scen", "עלילה", [("", "אקראית")] + [(i, n) for i, (n, _) in enumerate(CA.SCENARIOS)])
                + select("ag-site", "אתר", [("", "אקראי")] + [(i, n) for i, n in enumerate(CA.SITES)])
                + '<label>דרגת החבורה <input id="ag-level" type="number" min="1" max="36" step="1" value="1" '
                  'inputmode="numeric"></label>'
                + '<button type="button" id="ag-new" class="primary">הרפתקה חדשה</button>'
                + '<button type="button" id="ag-save">שמירה ברשימה</button>'
                + '<button type="button" id="ag-copy">העתקה כטקסט</button></div>'
                + note("<b>↻</b> ליד כל שורה מגלגל רק אותה. הטוויסט מוסתר עד שלוחצים עליו. ההרפתקה האחרונה "
                       "והרשימה נשמרות בדפדפן הזה."))
    data = json.dumps(advgen_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gen = controls + '<div id="ag-out" aria-live="polite"></div>' + f"<script>window.AG_DATA={data};</script>"
    saved = '<ol id="ag-saved" class="npc-list"></ol>' + f"<script>{AG_JS}</script>"
    plan = (cp_paras(CA.PLANNING)
            + note(f'הצעדים הבאים – מילוי האתר והפרטים האחרונים – <a href="{CAMP_PAGE[4:]}#adventures">בדף ניהול '
                   f'המערכה</a>; אוצר – <a href="{TROLL_PAGE[4:]}">{TROLL_TITLE}</a>; היתקלות בזמן המשחק – '
                   f'<a href="{EROLL_PAGE[4:]}">{EROLL_TITLE}</a>; עיר המוצא – '
                   f'<a href="{SETTLE_PAGE[4:]}">{SETTLE_TITLE}</a>.'))
    return [("gen", "ההרפתקה", gen), ("saved", "הרשימה השמורה", saved),
            ("plan", "לפני שמשחקים", plan), ("source", "מאיפה זה בא", rules(AG_RULES))]


# ---------------------------------------------------------------- additions: dungeon stocker (dungeon.js)

DG_PAGE, DG_TITLE = "ref/dungeon-stocker.html", "ממלא מבוכים"
DG_LEAD = ("ממלאים קומת מבוך לפי טבלת תכולת החדרים של הספר: לכל חדר – ריק, מלכודת, מפלצת או מיוחד, ואם יש בו "
           "אוצר. המפלצות מטבלת המבוך של הקומה, עם מספר ונתונים; האוצר הלא שמור מהטבלה שלו; ובסוף טבלת משוטטים "
           "לקומה.")
DG_JS = (HERE / "dungeon.js").read_text(encoding="utf-8")
DG_KINDS = {"ריק": "empty", "מלכודת": "trap", "מפלצת": "monster", "מיוחד": "special"}


def dg_data():
    er = eroll_data()
    used = set()

    def walk(c):
        if isinstance(c, dict):
            for x in c.get("pick", []):
                walk(x)
        elif c[1]:
            used.add(c[1])

    human = er["subs"][3]["cols"][5]
    for rows in er["dungeon"]:
        for row in rows[1]:
            walk(row[2])
    for c in human:
        walk(c)
    assert {t for t, _ in CA.TRAPS} >= DS.DEADLY | set(DS.TRAP_FIXED)
    return {
        "dungeon": [rows for _label, rows in er["dungeon"]], "human": human,
        "monsters": {k: v for k, v in er["monsters"].items() if k in used},
        "contents": [rr(r) + [he, DG_KINDS[he], list(t)] for r, he, t in CA.ROOM_CONTENTS],
        "kindNames": {v: k for k, v in DG_KINDS.items()},
        "unguarded": [list(row) for row in CA.UNGUARDED],
        "traps": [[t, cp(x)] for t, x in CA.TRAPS], "specials": [[t, cp(x)] for t, x in CA.SPECIALS],
        "trapPlaces": DS.TRAP_PLACES, "trapFixed": DS.TRAP_FIXED, "trapOnTreasure": DS.TRAP_ON_TREASURE, "deadly": sorted(DS.DEADLY),
        "deadlyNote": DS.DEADLY_NOTE, "hiding": DS.HIDING, "dressing": DS.DRESSING, "wanderCount": DS.WANDER_COUNT,
        "links": {"gems": "treasure.html#gems", "jewels": "treasure.html#jewelry", "magic": "treasure.html#magic",
                  "troll": TROLL_PAGE[4:], "traps": CAMP_PAGE[4:] + "#traps", "specials": CAMP_PAGE[4:] + "#specials"},
    }


DG_RULES = [
    ("החדרים", "לכל חדר שני גלגולי 1ק6 בטבלת תכולת החדרים (עמ׳ 260): הראשון – ריק (1–2), מלכודת (3), מפלצת "
               "(4–5) או מיוחד (6); השני – אם יש אוצר (בחדר ריק ב־1, במלכודת ב־1–2, במפלצת ב־1–3, במיוחד אף "
               "פעם). המספרים בסוגריים הם שני הגלגולים."),
    ("מפלצות", "1ק20 בטבלת המבוך של הקומה (עמ׳ 93–94): קומה 1, 2, 3, 4–5, 6–7, ו־8 ומעלה בטבלת רמות 8–10. המספר "
               "מגולגל לפי הטבלה, והנתונים מפרק 14. ״בני־אדם״ – מתת־טבלה 3, טור האזור המיושב, כמו במגלגל "
               "ההיתקלויות."),
    ("אוצר", "בחדר עם מפלצת – לפי סוג האוצר שלה (פרק 16). בחדר אחר – טבלת האוצר הלא שמור של הקומה (עמ׳ 260), "
             "כל סוג בגלגול ק% משלו. הספר: האוצר כמעט אף פעם לא מונח על הרצפה – בתיבה נעולה, ברגל שולחן חלולה; "
             "שאר המחבואים שלנו."),
    ("מלכודות", "אחת מאחת־עשרה המלכודות של הספר, על דלת, קיר, תקרה, רהיט או האוצר עצמו (עמ׳ 260); כשיש אוצר – "
                "חצי מהפעמים עליו (שלנו). בקומה הראשונה גז רעיל ומחט מורעלת מסומנים לא קטלניים: הספר לא ממליץ "
                "על מלכודות קטלניות לפני הקומה השנייה."),
    ("מיוחדים", "אחד מעשרת המיוחדים של הספר (עמ׳ 260)."),
    ("משוטטים", "הספר ממליץ על טבלת משוטטים לכל המבוך או לכל קומה (עמ׳ 260–261). כאן – שש מפלצות שונות מטבלת "
                "המבוך של הקומה."),
    ("השאר", "הפרט בכל חדר (מה רואים, שומעים או מריחים) – שלנו, לפי העצה להוסיף פרטים אחרי המילוי (עמ׳ 260)."),
]


def dg_sections():
    controls = ('<div class="npc-ctl">'
                '<label>קומת המבוך <input id="dg-level" type="number" min="1" max="36" step="1" value="1" '
                'inputmode="numeric"></label>'
                '<label>מספר חדרים <input id="dg-rooms" type="number" min="1" max="200" step="1" value="12" '
                'inputmode="numeric"></label>'
                '<button type="button" id="dg-new" class="primary">מילוי הקומה</button>'
                '<button type="button" id="dg-save">שמירה ברשימה</button>'
                '<button type="button" id="dg-copy">העתקה כטקסט</button>'
                '<button type="button" id="dg-print">הדפסה</button></div>'
                + note("<b>↻</b> ליד חדר ממלא רק אותו מחדש. ״נתונים״ פותח את נתוני המפלצת. הקומה האחרונה והרשימה "
                       "נשמרות בדפדפן הזה. המפלצות המיוחדות של ההרפתקה מוצבות קודם, ביד (עמ׳ 260)."))
    data = json.dumps(dg_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    gen = controls + '<div id="dg-out" aria-live="polite"></div>' + f"<script>window.DG_DATA={data};</script>"
    saved = '<ol id="dg-saved" class="npc-list"></ol>' + f"<script>{DG_JS}</script>"
    advice = (cp_paras(CA.STOCKING[:2])
              + note(f'הטבלאות המלאות – <a href="{CAMP_PAGE[4:]}#stocking">בדף ניהול המערכה</a>; רעיון להרפתקה ולמפלצות '
                     f'המיוחדות – <a href="{AG_PAGE[4:]}">{AG_TITLE}</a>; אוצר המפלצות – '
                     f'<a href="{TROLL_PAGE[4:]}">{TROLL_TITLE}</a>.'))
    return [("gen", "הקומה", gen), ("saved", "הרשימה השמורה", saved), ("advice", "לפני שממלאים", advice),
            ("source", "מאיפה זה בא", rules(DG_RULES))]


# ---------------------------------------------------------------- additions: shop and tavern generators (shops.js)

SH_PAGE, SH_TITLE = "ref/shops.html", "חנויות ומסבאות"
SH_LEAD = ("חנות או מסבאה בלחיצה, לפי גודל היישוב. בחנות – בעלים, מה יש במלאי ובכמה, לפי מחירי פרק 4. במסבאה – "
           "בעלים, תפריט ומחירים, מי יושב שם הערב, מה קורה, מי מחפש עבודה כמלווה ומה השמועות.")
SH_JS = (HERE / "shops.js").read_text(encoding="utf-8")


def shop_data():
    items, index = [], {}

    def add(name, cp, cat, note_=""):
        index.setdefault(cat, []).append(len(items))
        items.append([name, cp, cat, note_])

    for group, rows in E.WEAPONS:                                      # p. 62
        for name, dmg, _rng, cost, enc, _notes, _size in rows:
            if name in ENC_SKIP or name.startswith("חרב ממזרית, בשתי") or name.startswith("אבן"):
                continue
            try:
                cp = wz_cp(cost)
            except (AttributeError, TypeError):
                continue
            show = ("חרב " + name if group == "חרבות" and not name.startswith("חרב") else name)
            show = show.replace("חרב ממזרית, ביד אחת", "חרב ממזרית")
            cat = "bow" if group == "קשתות" else "shield" if group == "מגינים" else "weapon"
            add(show, cp, cat, dice_in(f"נזק {dmg}") if dmg not in ("אין", None) else "")
    for w, name, load, cost, _per in E.AMMO:                           # p. 63
        add(f"{load} {ENC_AMMO_PLURAL[name]}" if load > 1 else name, round(cost * 100), "ammo")
    for ac, name, cost, _enc, _ in E.ARMOR:                            # p. 67
        add(name, cost * 100, "shield" if name == "מגן" else "armor", f"דרג״ש {ac}" if name != "מגן" else "")
    gear = {}
    for name, desc, cost, _enc in E.GEAR:                              # p. 69
        gear[name] = len(items)
        add(name, wz_cp(cost), "gear", html.escape(desc) if desc and len(desc) <= 30 else "")
    for name, gp in E.RIDING_ANIMALS:                                  # p. 70
        add(name, gp * 100, "animal")
    for name, gp, _cap, _n in E.LAND_GEAR:
        add(name, gp * 100, "land")
    shops = []
    assert len(SHP.SHOP_NAME_A) == len(SHP.SHOPS)
    for key, he, size, sells in SHP.SHOPS:
        ids = []
        for rule in sells:
            if rule == "weapons":
                ids += index["weapon"] + index["shield"]
            elif rule == "bows":
                ids += index["bow"]
            elif rule == "ammo":
                ids += index["ammo"]
            elif rule == "armor":
                ids += index["armor"] + index["shield"]
            elif rule == "animals":
                ids += index["animal"]
            elif rule == "land":
                ids += index["land"]
            elif rule == "gear:*":
                ids += [i for n, i in gear.items() if n not in SHP.GENERAL_SKIP]
            else:
                ids += [gear[n] for n in rule[5:].split("|")]
        assert ids, key
        shops.append([key, he, size, list(dict.fromkeys(ids))])
    return {
        "sizes": [n for n, _ in CA.TOWN_SIZES], "shops": shops, "items": items, "stock": SHP.STOCK, "dear": SHP.DEAR,
        "priceLevels": SHP.PRICE_LEVELS, "order": SHP.ORDER, "haggle": fix(SHP.HAGGLE),
        "secretItem": SHP.SECRET_ITEM, "secretChance": SHP.SECRET_CHANCE, "secretCp": items[gear[SHP.SECRET_ITEM[0]]][1],
        "shopNameA": SHP.SHOP_NAME_A, "shopNameB": SHP.SHOP_NAME_B, "shopOwner": SHP.SHOP_NAME_OWNER,
        "curios": SHP.CURIOS,
        "kinds": SHP.KINDS, "quality": SHP.QUALITY, "menu": SHP.MENU, "dishes": SHP.DISHES, "features": SHP.FEATURES,
        "featureMonsters": SHP.FEATURE_MONSTERS, "events": SHP.EVENTS, "staff": SHP.TAVERN_STAFF,
        "patrons": SHP.PATRONS, "patronsShown": SHP.PATRONS_SHOWN, "applicants": SHP.APPLICANTS,
        "applicantLevel": SHP.APPLICANT_LEVEL_CHANCE, "city": ENC.CITY,
        "tavA": ST.TAVERN_A, "tavB": ST.TAVERN_B, "tavC": ST.TAVERN_C,
        "npc": {"races": [{"key": k, "he": he, "w": w} for k, he, w, *_ in NG.RACES], "names": NG.NAMES,
                "traits": NG.TRAITS, "wants": NG.WANTS, "secrets": NG.SECRETS, "rumours": NG.RUMOURS,
                "truth": NG.TRUTH, "occupations": NG.OCCUPATIONS, "humanClass": NG.HUMAN_CLASS},
    }


SH_RULES = [
    ("מחירים", "כל המחירים מפרק 4 (עמ׳ 62–70): כלי נשק, תחמושת, שריון, ציוד, בהמות רכיבה ותחבורה יבשתית. רמת "
               "המחירים של החנות (זול 90%, רגיל, יקר 120%, יקר מאוד 150%) – שלנו."),
    ("מה כל חנות מוכרת", "סוגי החנויות משמות העסקים ברשימת עמ׳ 258 (נפח, בונה קשתות, בונה שריונות, חייט, "
                         "אורוות) וחנות הכל־בו שהספר מזכיר שם. מה כל אחת מוכרת, ומאיזה גודל יישוב יש אותה – "
                         "שלנו. כלי פריצה לגנב לא מונחים על המדף: לפעמים מתחת לדלפק (שלנו)."),
    ("מלאי", "הסיכוי שפריט במלאי לפי גודל היישוב: 45%, 65%, 85%, 97%; פריט של 50 פ״ז ומעלה – חצי. הכמות – שלנו. "
             "פריט שאזל: שריון, מגינים וכלי נשק מזמינים בקצב של שריונאי – חליפה, 3 מגינים או 5 כלי נשק בחודש "
             "(עמ׳ 133); השאר – כשבוע (שלנו)."),
    ("מסבאה", "בספר אין מחירי פונדק. המחירים שלנו, לפי מחירי הספר: מנות רגילות לשבוע (21 ארוחות) עולות 5 פ״ז – "
              "בערך 2 פ״כ לארוחה – וליטר יין 1 פ״ז (עמ׳ 69). מסבאה עלובה – חצי מחיר, טובה – כפול, מפוארת – פי 5."),
    ("מי בחדר", "עד חמישה מהאנשים בחדר – מטבלת ההיתקלויות העירוניות (עמ׳ 98): 1ק8 לחלק, ואז 1ק20. המספרים "
                "בסוגריים הם הגלגולים. כמה אנשים בחדר – שלנו."),
    ("מחפשי עבודה", "את המלווים מחפשים בפונדק המקומי (עמ׳ 132). רובם אנשים רגילים; על כל כמה – אחד בדרגה 1 ומעלה, "
                    "ולעולם לא יותר ממחצית דרגת החבורה. כאן – 30% עם מקצוע (המקצוע לפי טבלת עמ׳ 155), ומספר "
                    "המחפשים לפי גודל היישוב (שלנו). השכירה עצמה – בדף הדב״שים."),
    ("השאר", "שמות, פריטים מוזרים, איכות, מה רואים, מנת הבית, אירועים ומספר העובדים – שלנו. הבעלים, האנשים "
             "המעניינים והשמועות – מטבלאות מחולל הדב״שים. המיקוח שלנו, בדומה לגלגול תגובה."),
]


def shop_sections():
    sizes = "".join(f'<option value="{i}">{n}</option>' for i, (n, _) in enumerate(CA.TOWN_SIZES))
    shop = ('<div class="npc-ctl">'
            f'<label>גודל היישוב <select id="sh-size">{sizes}</select></label>'
            '<label>חנות <select id="sh-type"></select></label>'
            '<button type="button" id="sh-new" class="primary">חנות חדשה</button>'
            '<button type="button" id="sh-save">שמירה ברשימה</button>'
            '<button type="button" id="sh-copy">העתקה כטקסט</button></div>'
            '<div id="sh-out" aria-live="polite"></div>')
    tavern = ('<div class="npc-ctl">'
              f'<label>גודל היישוב <select id="tv-size">{sizes}</select></label>'
              '<label>סוג <select id="tv-kind"><option value="">אקראי</option>'
              + "".join(f'<option value="{i}">{k}</option>' for i, (k, _) in enumerate(SHP.KINDS)) + "</select></label>"
              '<label>דרגת החבורה <input id="tv-level" type="number" min="1" max="36" step="1" value="1" '
              'inputmode="numeric"></label>'
              '<button type="button" id="tv-new" class="primary">מסבאה חדשה</button>'
              '<button type="button" id="tv-save">שמירה ברשימה</button>'
              '<button type="button" id="tv-copy">העתקה כטקסט</button></div>'
              '<div id="tv-out" aria-live="polite"></div>')
    data = json.dumps(shop_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    head = note(f"<b>↻</b> ליד כל שורה מגלגל רק אותה. גודל היישוב מתחיל מהיישוב האחרון של "
                f'<a href="{SETTLE_PAGE[4:]}">{SETTLE_TITLE}</a>. הסודות והאמת על השמועות מוסתרים עד שלוחצים '
                "עליהם. הכול נשמר בדפדפן הזה.")
    saved = ('<ol id="sh-saved" class="npc-list"></ol>' + f"<script>window.SH_DATA={data};</script>"
             + f"<script>{SH_JS}</script>")
    source = (rules(SH_RULES)
              + note('המחירים המלאים – <a href="equipment.html">בדף הציוד</a>; שכירת מלווים – '
                     '<a href="npcs.html#retainers">בדף הדב״שים</a>; מכירת אבני חן ותכשיטים – '
                     '<a href="treasure.html#cashing">בדף האוצר</a>.'))
    return [("shop", "חנות", head + shop), ("tavern", "מסבאה", tavern), ("saved", "הרשימה השמורה", saved),
            ("source", "מאיפה זה בא", source)]


# ---------------------------------------------------------------- additions: encumbrance calculator (encumbrance.js)

ENCCALC_PAGE, ENCCALC_TITLE = "ref/encumbrance.html", "מחשבון עומס"
ENCCALC_LEAD = ("מה הדמות נושאת וכמה היא שוקלת: בוחרים פריטים מטבלאות הציוד או מוסיפים פריט עם עומס במט׳, "
                "רושמים את המטבעות, והמחשבון מראה את העומס הכולל, את המהירות ואת המרחק ליום.")
ENCCALC_JS = (HERE / "encumbrance.js").read_text(encoding="utf-8")
ENC_COIN_KEYS = ["pp", "gp", "ep", "sp", "cp"]                         # order of E.COINS
ENC_AMMO_PLURAL = {"חץ": "חיצים", "קליע": "קליעים", "אבן קלע": "אבני קלע", "חץ מעוף": "חיצי מעוף"}
ENC_SKIP = {"לפיד", "מים קדושים", "שמן בוער"}                          # in the gear list too


def enc_data():
    """Catalogue for encumbrance.js: groups of [name, cn, note, worn] and the movement bands (p. 88)."""
    weapons = []
    for group, rows in E.WEAPONS:
        for name, _, _, _, enc, notes, _ in rows:
            if name in ENC_SKIP or name.startswith("חרב ממזרית, בשתי"):
                continue
            if group == "חרבות" and not name.startswith("חרב"):
                name = "חרב " + name
            name = name.replace("חרב ממזרית, ביד אחת", "חרב ממזרית")
            if enc.isdigit():                                           # net and whip go by size, below
                weapons.append([name, int(enc), "עם התחמושת הרגילה" if "a" in notes.split() else "", 0])
    weapons += [["רשת בינונית (2×2 מ׳)", 36, "", 0], ["שוט (3 מ׳)", 10, "", 0]]   # p. 63, note n
    ammo, weapon = [], ""
    for w, name, load, _, per_cn in E.AMMO:                              # p. 63: shots per cn
        weapon = w or weapon
        ammo.append([f"{load} {ENC_AMMO_PLURAL[name]}" if load > 1 else name, load / per_cn, "ל" + weapon, 0])
    armor = [[name, enc, "", 0] for _, name, _, enc, _ in E.ARMOR]
    gear = []
    for name, desc, _, enc in E.GEAR:                                   # p. 69 marks: * ** ***
        stars = len(enc) - len(enc.rstrip("*"))
        note_ = {1: "ריק", 3: "ריקה; עם 20 חיצים או 30 קליעים – 10 מט׳"}.get(stars, desc if len(desc) <= 24 else "")
        if stars == 1 and desc:
            note_ = f"ריק; {desc}"
        gear.append([name, int(enc.rstrip("*")), note_, 1 if stars == 2 else 0])
    bands = {}
    for _, value, cn in TR.JEWELRY_VALUE:                                # p. 227
        bands.setdefault(cn, []).append(int(value.replace(",", "")))
    jewels = [[f"תכשיט, עד {max(v):,} פ״ז" if min(v) == 100 else f"תכשיט, {min(v):,} עד {max(v):,} פ״ז"
               if max(v) < 50000 else f"תכשיט, {min(v):,} פ״ז ומעלה", cn, "", 0] for cn, v in bands.items()]
    treasure = [["אבן חן", 1, "כל אבן, בלי קשר לגודל", 0]] + jewels   # p. 226
    limits = [400, 800, 1200, 1600, 2400, None]
    move = [[lim, n, e, r, km(n * 3 / 5)] for lim, (_, n, e, r) in zip(limits, E.MOVEMENT)]   # p. 88: feet/turn ÷ 5
    return {"groups": [{"label": "כלי נשק", "items": weapons}, {"label": "תחמושת", "items": ammo},
                       {"label": "שריון ומגן", "items": armor}, {"label": "ציוד הרפתקנות", "items": gear},
                       {"label": "אוצר", "items": treasure}],
            "coins": [[k, abbr, name, cp] for k, (abbr, name, cp) in zip(ENC_COIN_KEYS, E.COINS)],
            "bands": move}


ENC_RULES = [
    ("מט׳", "העומס נמדד במט׳ – משקל ומגושמות של מטבע אחד, כ־1/20 ק״ג. 600 מט׳ הם כ־30 ק״ג (עמ׳ 88)."),
    ("מטבעות", "כל מטבע, מכל סוג – 1 מט׳ (עמ׳ 62, 226)."),
    ("אבנים ותכשיטים", "אבן חן – 1 מט׳, גם אבן גדולה. תכשיט – 10, 25 או 50 מט׳, לפי הערך (עמ׳ 226–227)."),
    ("בגדים", "העומס של בגדים, גלימה, חגורה, מגפיים ונעליים הוא כשהם ארוזים. מה שלובשים – לא נספר (עמ׳ 69)."),
    ("כלים", "פאוץ׳, שק ותיק גב – העומס כשהם ריקים; מה שבתוכם נספר בנפרד (עמ׳ 69)."),
    ("תחמושת", "העומס של קשת, רובה-קשת, קלע וקנה נשיפה כבר כולל את התחמושת הרגילה. אשפה עם 20 חיצים או 30 "
               "קליעים – 10 מט׳ (עמ׳ 63, 69)."),
    ("חבורה", "חבורה שנעה יחד נעה במהירות של האיטי שבה (עמ׳ 88)."),
]


def enccalc_sections():
    lists = ('<div class="npc-ctl enc-lists">'
             '<label>רשימה <select id="enc-list"></select></label>'
             '<label>שם הדמות <input id="enc-name" autocomplete="off"></label>'
             '<button type="button" id="enc-new">רשימה חדשה</button>'
             '<button type="button" id="enc-del">מחיקת הרשימה</button>'
             '<button type="button" id="enc-export">ייצוא לקובץ</button>'
             '<button type="button" id="enc-import">ייבוא מקובץ</button>'
             '<input type="file" id="enc-file" accept=".json,application/json" hidden></div>'
             + note("הרשימות נשמרות בדפדפן הזה בלבד. כדי להעביר רשימה למחשב או לטלפון אחר, או לשמור עותק – "
                    "ייצוא לקובץ, ושם ייבוא מקובץ."))
    add = ('<div class="npc-ctl">'
           '<label class="enc-wide">מטבלאות הציוד <select id="enc-pick"></select></label>'
           '<label>כמות <input id="enc-pick-q" type="number" min="1" step="1" value="1" inputmode="numeric"></label>'
           '<button type="button" id="enc-pick-add" class="primary">הוספה</button></div>'
           '<div class="npc-ctl">'
           '<label class="enc-wide">פריט אחר <input id="enc-own-n" autocomplete="off" placeholder="למשל: שיקוי ריפוי"></label>'
           '<label>מט׳ ליחידה <input id="enc-own-w" type="number" min="0" step="any" inputmode="decimal"></label>'
           '<label>כמות <input id="enc-own-q" type="number" min="1" step="1" value="1" inputmode="numeric"></label>'
           '<button type="button" id="enc-own-add" class="primary">הוספה</button></div>'
           '<p id="enc-msg" class="note" aria-live="polite"></p>')
    items = ('<div class="tbl"><table id="enc-items" class="rolltbl enc-items"><thead><tr><th>פריט</th>'
             '<th>כמות</th><th>מט׳ ליחידה</th><th>מט׳</th><th>לבוש</th><th></th></tr>'
             '</thead><tbody></tbody></table></div><p id="enc-empty" class="note">עוד אין פריטים ברשימה.</p>')
    coins = ('<div class="tbl"><table class="rolltbl narrow enc-coins"><thead><tr><th>מטבע</th><th>כמה</th>'
             '<th>מט׳</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{name} ({abbr})</td><td><input type="number" min="0" step="1" inputmode="numeric" '
                       f'data-coin="{k}" aria-label="{name}"></td><td data-coin-cn="{k}">0</td></tr>'
                       for k, (abbr, name, _) in zip(ENC_COIN_KEYS, E.COINS))
             + '</tbody></table></div><p class="note">כל מטבע – 1 מט׳. השווי של כל המטבעות: '
               '<b id="enc-value">0</b> פ״ז.</p>')
    band_rows = "".join(f'<tr data-band="{i}"><td>{fix(e)}</td><td>{n}</td><td>{c}</td><td>{r}</td><td>{d[4]}</td></tr>'
                        for i, ((e, n, c, r), d) in enumerate(zip(E.MOVEMENT, enc_data()["bands"])))
    total = ('<dl class="facts enc-sum">'
             '<dt>פריטים</dt><dd><b id="enc-t-items">0</b> מט׳</dd>'
             '<dt>מטבעות</dt><dd><b id="enc-t-coins">0</b> מט׳</dd>'
             '<dt>עומס כולל</dt><dd><b id="enc-t-all" class="enc-big">0</b> מט׳ '
             '<span id="enc-t-kg" class="muted"></span></dd>'
             '<dt>מהירות</dt><dd id="enc-t-speed"></dd>'
             '<dt>מדרגה הבאה</dt><dd id="enc-t-next"></dd></dl>'
             '<div class="tbl"><table id="enc-bands" class="rolltbl narrow"><thead><tr><th>עומס (מט׳)</th>'
             '<th>מהירות רגילה<br>(מ׳ לתור)</th><th>מהירות היתקלות<br>(מ׳ לסיבוב)</th><th>מהירות ריצה<br>(מ׳ לסיבוב)</th>'
             f'<th>ק״מ ליום<br>(שטח פתוח)</th></tr></thead><tbody>{band_rows}</tbody></table></div>'
             + note(f'הטבלה מעמ׳ 88; הק״מ ליום – המהירות הרגילה ברגל לתור חלקי 5, במילין, כמו ב<a href="{MOVE_PAGE[4:]}#land">'
                    "טבלת המסע</a>. גבעות, יער והרים מאטים."))
    data = json.dumps(enc_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    script = f"<script>window.ENC_DATA={data};</script><script>{ENCCALC_JS}</script>"
    return [("lists", "הרשימה", lists), ("add", "הוספת פריט", add), ("items", "מה הדמות נושאת", items),
            ("coins", "מטבעות", coins), ("total", "העומס והמהירות", total + script),
            ("rules", "החוקים", rules(ENC_RULES)
             + note(f'כל העומסים – <a href="equipment.html">בדף הציוד</a>. לבהמות ולעגלות יש עומס משלהן, שם.'))]


# ---------------------------------------------------------------- additions: character creation wizard (wizard.js)

WZ_PAGE, WZ_TITLE = "ref/character-wizard.html", "אשף יצירת דמות"
WZ_LEAD = ("יוצרים דמות לפי צעדי הספר: מגלגלים תכונות, רואים אילו מקצועות פתוחים, מתאימים תכונות, מגלגלים נקודות "
           "פגיעה וכסף וקונים ציוד. בסוף האשף ממלא את דף הדמות, שומר את הציוד במחשבון העומס ומדפיס כרטיס עם כל "
           "מה שכותבים בעיפרון.")
WZ_JS = (HERE / "wizard.js").read_text(encoding="utf-8")
WZ_SAVES = {"cleric": T.CLERIC_SAVES, "fighter": T.FIGHTER_SAVES, "mu": T.MU_SAVES, "thief": T.THIEF_SAVES,
            "dwarf": T.DWARF_SAVES, "elf": T.ELF_SAVES, "halfling": T.HALFLING_SAVES, "mystic": T.MYSTIC_SAVES}
WZ_XP = {"cleric": T.CLERIC_XP, "fighter": T.FIGHTER_XP, "mu": T.MU_XP, "thief": T.THIEF_XP, "dwarf": T.DWARF_XP,
         "elf": T.ELF_XP, "halfling": T.HALFLING_XP, "mystic": T.MYSTIC_XP}
WZ_BLUNT = {"Blackjack", "Club or Torch", "Hammer, War", "Hammer, Throwing", "Mace", "Staff", "Sling"}  # note c, p. 63
WZ_MU_LEAVE = {"Staff", "Blowgun, up to 2'", "Blowgun, over 2'", "Net", "Sling", "Whip"}               # note w, p. 63
WZ_SHORT_BOWS = {"קשת קצרה", "Bow, Short"}
WZ_CROSSBOWS = {"רובה-קשת קל", "רובה-קשת כבד", "Crossbow, Light", "Crossbow, Heavy"}
WZ_LIGHT_XBOW = {"רובה-קשת קל", "Crossbow, Light"}
WZ_DAGGERS = {"פגיון רגיל", "פגיון כסף", "Dagger"}


def wz_allowed(rule, name, sizes, missile, two_hands, blunt, mu_leave):
    """1 = the class may use the weapon, 2 = only with the referee's leave (magic-user, note w), 0 = not allowed.
    Class weapon lines: cleric p. 14, magic-user p. 18, thief p. 19, dwarf p. 22, halfling p. 26."""
    if rule == "any":
        return 1
    if rule == "blunt":
        return 1 if blunt else 0
    if rule == "mu":
        return 1 if name in WZ_DAGGERS else 2 if mu_leave else 0
    if rule == "thief":                                    # any missile weapon, any one-handed melee weapon
        return 1 if missile or not two_hands else 0
    if rule == "dwarf":                                    # small or medium melee; short bows and crossbows
        return 1 if (not missile and sizes & {"S", "M"}) or name in WZ_SHORT_BOWS | WZ_CROSSBOWS else 0
    if rule == "halfling":                                 # small melee; short bow; light crossbow
        return 1 if (not missile and "S" in sizes) or name in WZ_SHORT_BOWS | WZ_LIGHT_XBOW else 0
    raise ValueError(rule)


def wz_cp(cost):
    """'5 פ״כ', '50 פ״ז ומעלה', '7' (gp) -> copper pieces (p. 62)."""
    m = re.match(r"([\d.]+)\s*(פ״\S)?", cost)
    value = {abbr: cp for abbr, _, cp in E.COINS}.get(m.group(2) or "פ״ז")
    return round(float(m.group(1)) * value)


def wz_data():
    classes = []
    for c in CR.WIZARD_CLASSES:
        c = dict(c, need={str(k): v for k, v in c["need"].items()})
        c["saves"] = T.by_range(WZ_SAVES[c["key"]], 1)
        c["note"] = fix(CR.WIZARD_CLASS_NOTES.get(c["key"], ""))
        c["aac"] = c["file"].replace(".html", "-aac.html")
        c["next"] = WZ_XP[c["key"]][1]                    # XP for level 2
        classes.append(c)
    rules_ = {c["key"]: c["weapons"] for c in CR.WIZARD_CLASSES}
    # The shop: weapons (p. 62), ammunition (p. 63), armor (p. 67), gear (p. 69). [name, cp, cn, note, {class: 1|2}]
    weapons = []
    for group, rows in E.WEAPONS:
        for name, dmg, rng, cost, enc, notes, size in rows:
            if name in ENC_SKIP or name.startswith("חרב ממזרית, בשתי") or name.startswith("אבן") \
                    or not enc.isdigit():
                continue
            show = ("חרב " + name if group == "חרבות" and not name.startswith("חרב") else name)
            show = show.replace("חרב ממזרית, ביד אחת", "חרב ממזרית")
            tags = notes.split()
            ok = {k: wz_allowed(r, name, {size}, "m" in tags, "2H" in tags, "c" in tags, "w" in tags)
                  for k, r in rules_.items()}
            weapons.append([show, wz_cp(cost), int(enc), f"נזק {dmg}" if dmg != "אין" else "", ok])
    net_ok = {k: wz_allowed(r, "רשת", {"M"}, False, False, False, True) for k, r in rules_.items()}
    whip_ok = {k: wz_allowed(r, "שוט", {"M"}, False, False, False, True) for k, r in rules_.items()}
    weapons += [["רשת בינונית (2×2 מ׳)", 360, 36, "", net_ok], ["שוט (3 מ׳)", 100, 10, "נזק 1ק2", whip_ok]]
    ammo, weapon = [], ""
    for w, name, load, cost, per_cn in E.AMMO:
        weapon = w or weapon
        ammo.append([f"{load} {ENC_AMMO_PLURAL[name]}" if load > 1 else name, cost * 100, load / per_cn,
                     "ל" + weapon, {}])
    armor_rule = {c["key"]: c["armor"] for c in CR.WIZARD_CLASSES}
    armor = []
    for ac, name, cost, enc, _ in E.ARMOR:
        ok = {k: 1 if r == "any" or (r == "leather" and name == "שריון עור") else 0 for k, r in armor_rule.items()}
        armor.append([name, cost * 100, enc, "דרג״ש " + ac, ok, int(ac.replace("−", "-"))])
    gear = [[name, wz_cp(cost), int(enc.rstrip("*")), desc if len(desc) <= 30 else "", {}]
            for name, desc, cost, enc in E.GEAR]
    # Weapon choices (p. 75): the Weapons Mastery Table's weapons, allowed by class.
    mastery = []
    for _k, _t, ws in MA.GROUPS:
        for en, he, _p, tags, *_ in ws:
            t = tags.split()
            sizes = {s for s in t if s in ("S", "M", "L")}
            ok = {k: wz_allowed(r, en, sizes, "m" in t, "2" in t and "1" not in t, en in WZ_BLUNT, en in WZ_MU_LEAVE)
                  for k, r in rules_.items()}
            mastery.append([he, ok])
    return {
        "abilities": [a for a, _, _ in CR.ABILITIES], "short": [b for _, b, _ in CR.ABILITIES],
        "classes": classes, "saveNames": T.SAVE_NAMES,
        "mysticAc": T.MYSTIC_TABLE[1][0],
        "thiefNames": T.THIEF_SKILL_NAMES, "thief1": T.THIEF_SKILLS[1],
        "shop": [{"label": "כלי נשק", "items": weapons}, {"label": "תחמושת", "items": ammo},
                 {"label": "שריון ומגן", "items": armor}, {"label": "ציוד הרפתקנות", "items": gear}],
        "mastery": mastery,
        "spells": [s["he"] for s in SP.MU[1]],
        "skills": [[he, ab] for _en, he, ab, _t in MA.SKILLS],
        "languages": CA.COMMON_LANGUAGES,
        "literacy": [[ltr(a), b] for a, b in CR.LANGUAGES],
        "heights": {race: rows for race, rows in CR.HEIGHTS},
        "names": NG.NAMES,
        "race": {"גמדים": "dwarf", "אלפים": "elf", "זוטונים": "halfling", "דמויות אנושיות": "human"},
        "bands": enc_data()["bands"],
        "alignments": ["סדר", "נייטרלי", "תוהו"],
    }


def wz_sections():
    data = json.dumps(wz_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    script = f"<script>window.WZ_DATA={data};</script><script>{WZ_JS}</script>"
    roll = ('<div class="er-where" role="group" aria-label="דרך הגלגול">'
            f'<button type="button" data-method="order">{dice("3ק6")} לפי הסדר</button>'
            f'<button type="button" data-method="arrange">{dice("3ק6")} ולסדר</button>'
            f'<button type="button" data-method="4d6">{dice("4ק6")}, בלי הנמוכה</button></div>'
            '<p class="note" id="wz-method-note"></p>'
            '<div class="npc-ctl"><button type="button" class="primary" id="wz-roll">גלגול התכונות</button>'
            '<button type="button" id="wz-restart">התחלה מחדש</button></div>'
            '<div id="wz-abilities"></div>')
    return [
        ("roll", "1. גלגול התכונות", roll),
        ("class", "2. בחירת מקצוע", '<div id="wz-classes"></div>'),
        ("adjust", "3. התאמת התכונות", '<div id="wz-adjust"></div>'),
        ("hp", "4. נקודות פגיעה וכסף", '<div id="wz-hp"></div>'),
        ("shop", "5. ציוד", '<div id="wz-shop"></div>'),
        ("extras", "6. נשק, לחשים, שפות ומיומנויות", '<div id="wz-extras"></div>'),
        ("details", "7. שם, נטייה ומראה", '<div id="wz-details"></div>'),
        ("finish", "8. סיום", '<div id="wz-finish"></div>'),
        ("card", "הכרטיס", '<div id="wz-card"></div>'),
        ("log", "יומן הגלגולים", '<ol id="wz-log" class="wz-log"></ol>' + script),
        ("rules", "מאיפה זה בא", rules(CR.WIZARD_RULES)
         + note(f'כל הטבלאות – <a href="creation.html">בדף יצירת הדמות</a>, <a href="equipment.html">בדף הציוד</a> '
                f'ו<a href="classes.html">בדפי המקצועות</a>.')),
    ]


# ---------------------------------------------------------------- additions: retainer generator (retainers.js)

RT_PAGE, RT_TITLE = "ref/retainer-generator.html", "מחולל מלווים"
RT_LEAD = ("בוחרים מקצוע ודרגה, והמחולל נותן מלווה שלם: שם, מין, גזע, גיל ומראה, אופי, תכונות, נקודות פגיעה, "
           "דירוג שריון, גלגולי הצלה ויכולות לפי הדרגה, לחשים, שריון ונשק, שפות, מוראל, תגובה להצעה והשכר "
           "שיבקש. הכרטיס מודפס, ואפשר לשמור מלווים ברשימה ולמלא בעזרתם את דף הדמות.")
RT_JS = (HERE / "retainers.js").read_text(encoding="utf-8")
RT_SPELLS = {"cleric": T.CLERIC_SPELLS, "mu": T.MU_SPELLS, "elf": T.ELF_SPELLS}
RT_THAC0 = {"cleric": T.THAC0_CTD, "thief": T.THAC0_CTD, "mu": T.THAC0_MU}      # the rest: fighter column (p. 106)


def rt_data():
    wz = wz_data()
    shop = {it[0]: it for g in wz["shop"][:3] for it in g["items"]}    # weapons, ammunition, armor
    classes = []
    for c in wz["classes"]:
        k = c["key"]
        top = len(WZ_XP[k]) if k in ("dwarf", "elf", "halfling", "mystic") else 36
        for name, _w in RET.WEAPONS[k][0] + RET.WEAPONS[k][1]:          # every kit weapon is allowed to the class
            assert shop[name][4][k] == 1, (k, name)
        lv = range(1, top + 1)
        classes.append({
            "key": k, "he": RET.CLASS_HE[k], "name": c["name"], "file": c["file"], "aac": c["aac"], "page": c["page"],
            "race": RET.RACE.get(k, "human"), "hd": c["hd"], "after9": RET.HP_AFTER_9[k], "max": top,
            "prime": c["prime"], "need": c["need"], "xp": c["xp"], "armor": c["armor"], "langs": c["langs"],
            "note": c["note"],
            "xpTable": WZ_XP[k][:top] + ([None] if len(WZ_XP[k]) <= top else [WZ_XP[k][top]]),
            "saves": [T.by_range(WZ_SAVES[k], n) for n in lv],
            "thac0": [T.by_range(RT_THAC0.get(k, T.THAC0_FIGHTER), n) for n in lv],
            "spells": [RT_SPELLS[k].get(n, []) for n in lv] if k in RT_SPELLS else None,
            "main": RET.WEAPONS[k][0], "second": RET.WEAPONS[k][1], "secondChance": RET.SECOND[k],
            "levelNotes": [[a, b, fix(rich(t))] for ck, a, b, t in RET.LEVEL_NOTES if ck == k],
        })
    turn_cols = []
    for col in T.TURN_LEVELS:                                             # "9–10" -> [9, 10]
        a, _, b = col.partition("–")
        turn_cols.append([int(a), int(b or a)])
    races = {k: {"he": he, "heights": [list(r) for r in CR.HEIGHTS[hi][1]], "max": mx}
             for k, he, _w, _c, _hd, mx, hi in NG.RACES}
    assert all(len(w) == len(NG.AGES) for _a, _b, w in RET.AGE_WEIGHTS)
    assert [a for a, _b, _w in RET.AGE_WEIGHTS] == [1] + [b + 1 for _a, b, _w in RET.AGE_WEIGHTS[:-1]]
    return {
        "abilities": wz["abilities"], "short": wz["short"], "saveNames": wz["saveNames"], "classes": classes,
        "shop": {n: [it[1], it[2], it[3]] for n, it in shop.items()},
        "armor": RET.ARMOR, "shield": RET.SHIELD, "twoHanded": sorted(RET.TWO_HANDED),
        "acOf": {it[0]: it[5] for it in wz["shop"][2]["items"]},
        "thiefNames": T.THIEF_SKILL_NAMES, "thief": [T.THIEF_SKILLS[n] for n in range(1, 37)],
        "mystic": [list(T.MYSTIC_TABLE[n][:5]) for n in range(1, 17)],
        "turnUndead": T.TURN_UNDEAD, "turnCols": turn_cols, "turn": [T.TURN[u] for u in T.TURN_UNDEAD],
        "muSpells": {str(n): [[s["he"], slug(s["en"])] for s in SP.MU[n]] for n in SP.MU},
        "alignment": NG.ALIGNMENT, "races": races,
        "ages": [{"he": he, "w": w, "years": y} for he, w, y in NG.AGES],
        "ageWeights": [[a, b, w] for a, b, w in RET.AGE_WEIGHTS],
        "names": NG.NAMES, "build": NG.BUILD, "hairColor": NG.HAIR_COLOR, "hairOld": NG.HAIR_OLD,
        "hairStyle": NG.HAIR_STYLE, "beard": NG.BEARD, "eyes": NG.EYES, "face": NG.FACE, "marks": NG.MARKS,
        "habits": NG.HABITS, "traits": NG.TRAITS, "wants": NG.WANTS, "fears": NG.FEARS,
        "languages": CA.COMMON_LANGUAGES, "literacy": [[rr(a), b.strip()] for a, b in CR.LANGUAGES],
        # Charisma Adjustment Table, p. 10: [low, high, reaction adjustment, retainers, morale]
        "charisma": [rr(a) + [int(b.replace("−", "-")) if b != "אין" else 0, int(n), int(m)]
                     for a, b, n, m in CR.CHARISMA],
        "reaction": [rr(a) + [t] for a, t in NPC.REACTION],               # p. 132
        "wage": RET.WAGE, "share": RET.SHARE, "bands": wz["bands"],
    }


def rt_sections():
    data = json.dumps(rt_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    classes = "".join(f'<option value="{c["key"]}">{c["name"]}</option>' for c in CR.WIZARD_CLASSES)
    controls = (
        '<div class="npc-ctl">'
        f'<label>מקצוע <select id="rt-class"><option value="">אקראי</option>{classes}</select></label>'
        '<label>דרגה <input type="number" id="rt-level" min="1" max="36" value="1"></label>'
        '<label>מין <select id="rt-sex"><option value="">אקראי</option><option value="m">זכר</option>'
        '<option value="f">נקבה</option></select></label></div>'
        '<div class="npc-ctl">'
        '<label>כריזמת המעסיק <input type="number" id="rt-cha" min="3" max="18" placeholder="—"></label>'
        '<label>דרגת המעסיק <input type="number" id="rt-emp" min="1" max="36" placeholder="—"></label></div>'
        '<div class="npc-ctl"><button type="button" id="rt-new" class="primary">מלווה חדש</button>'
        '<button type="button" id="rt-save">שמירה ברשימה</button>'
        '<button type="button" id="rt-fill">מילוי דף הדמות</button>'
        '<button type="button" id="rt-print">הדפסת הכרטיס</button></div>'
        '<p class="note" id="rt-msg" aria-live="polite"></p>'
        + note("כריזמת המעסיק – בשביל המוראל והתגובה להצעה; דרגת המעסיק – כדי לבדוק שהמלווה לא בדרגה גבוהה "
               "מדי. שניהם לא חובה. <b>↻</b> ליד שורה מגלגל רק אותה. המלווה האחרון והרשימה נשמרים בדפדפן הזה."))
    gen = controls + '<div id="rt-offer" aria-live="polite"></div>'
    card = '<div id="rt-card"></div>'
    saved = ('<ol id="rt-saved" class="npc-list"></ol>'
             f"<script>window.RT_DATA={data};</script><script>{RT_JS}</script>")
    source = (rules(RET.RULES)
              + note(f'החוקים על מלווים – <a href="npcs.html">בדף הדמויות בלא שחקן</a>; הטבלאות של כל מקצוע '
                     f'<a href="classes.html">בדפי המקצועות</a>; השמות והמראה מ<a href="{NPCGEN_PAGE[4:]}">'
                     f'{NPCGEN_TITLE}</a>.'))
    return [("gen", "המלווה", gen), ("card", "הכרטיס", card), ("saved", "הרשימה השמורה", saved),
            ("source", "מאיפה זה בא", source)]


# ---------------------------------------------------------------- additions: treasure roller (treasureroll.js)

TROLL_PAGE, TROLL_TITLE = "ref/treasure-roller.html", "מגלגל אוצר"
TROLL_LEAD = ("בוחרים סוג אוצר, A עד V, והמגלגל עובר על טבלאות הספר: מטבעות, אבני חן, תכשיטים, אוצר מיוחד וחפצי "
              "קסם. כל חפץ קסם מקושר לתיאור שלו, וכל גלגול מוצג – כדי שאפשר לבדוק.")
TROLL_JS = (HERE / "treasureroll.js").read_text(encoding="utf-8")

# "כל" items in the magic column of the treasure types (data/treasure.py), as [count, kind]. Kinds: any (main table),
# potions / scrolls (that subtable), weapon (main table 63-00: armor, missiles, sword or misc weapon, our reading of
# "1 sword, armor, or weapon"), noweapon (main table, rerolled on missiles, swords and misc weapons; p. 225).
TROLL_MAGIC = {
    "כל 1": [["1", "any"]], "כל 2": [["2", "any"]], "כל 3": [["3", "any"]],
    "1 חרב, כלי נשק שונה או שריון": [["1", "weapon"]],
    "כל 2 + 1 שיקוי": [["2", "any"], ["1", "potions"]],
    "כל 3 + 1 מגילה": [["3", "any"], ["1", "scrolls"]],
    "1 שיקוי, 1 מגילה + 3 כלשהם, לא נשק": [["1", "potions"], ["1", "scrolls"], ["3", "noweapon"]],
    "כל 4 + 1 מגילה": [["4", "any"], ["1", "scrolls"]],
    "1 שיקוי + 1 מגילה + כל 4": [["1", "potions"], ["1", "scrolls"], ["4", "any"]],
    "2ק4 שיקויים": [["2ק4", "potions"]], "1ק4 מגילות": [["1ק4", "scrolls"]],
}
# p. 229, Spell Scrolls: 01-70 magical, 71-95 clerical, 96-00 druidic (also in MI.SCROLL_RULES).
TROLL_SCROLL_TYPES = [[1, 70, "m", "קסומה"], [71, 95, "c", "כוהנית"], [96, 100, "d", "דרואידית"]]


def rr(r):
    """A roll range as [low, high]: "01–03" -> [1, 3], "00" -> [100, 100], "98–00" -> [98, 100]."""
    a, _, b = str(r).partition("–")
    return [int(a) or 100, int(b or a) or 100]


def troll_data():
    def h(text):
        return fix(html.escape(text, quote=False))

    def cell(v, lair):
        if v is None:
            return None
        return [v[0], v[1]] if isinstance(v, tuple) else [100, v]

    types = {}
    for table_, lair in ((TR.LAIR, True), (TR.CARRIED, False)):
        for t, (coins, extras) in table_.items():
            gems, jewels, special, magic = (cell(v, lair) for v in extras)
            if special:
                special[1] = special[1].replace("כל ", "")       # U, V: "כל 1" special item = one
            if magic:
                magic = [magic[0], TROLL_MAGIC[magic[1]]]
            types[t] = {"lair": lair, "coins": [cell(v, lair) for v in coins], "gems": gems, "jewels": jewels,
                        "special": special, "magic": magic}
    cols = {"עור": 0, "קשקשים": 0, "רצועות": 0, "שרשראות": 1, "לוחות": 2, "חליפת": 2}
    bases = dict(MI.ARMOR_BASE)

    def piece(word):
        if word == "מגן":
            return ["מגן", 3, None]
        name = next(n for n in bases if word in n)
        return [name, cols[name.split()[-1] if "חליפת" not in name else "חליפת"], bases[name]]

    armor_types = []
    for r, he in MI.ARMOR_TYPE:
        words = he.replace("שריון ", "").split(" ומגן")
        pieces = [piece(words[0])] + ([piece("מגן")] if he.endswith("ומגן") else [])
        armor_types.append(rr(r) + [he, pieces])
    wcol = {"א׳": "A", "ב׳": 0, "ג׳": 1, "ד׳": 2}

    def described_rows(prefix, rows):
        return [rr(row[0]) + [h(row[2]), f"magic-weapons.html#{mi_id(prefix, row[1])}"] for row in rows]

    def powers(rows, prefix):
        out = []
        for r, en, he, _desc in rows:
            kind = ("extra1" if en.startswith("Roll for 1") else "more2" if en == "Roll 2 times more"
                    else "more3" if en == "Roll 3 times more" else "stack" if en in ("Extra damage", "Healing") else "")
            out.append(rr(r) + [h(he), "" if kind.startswith(("extra", "more")) else
                                f"magic-weapons.html#{mi_id(prefix, en)}", kind])
        return out

    def sword_int(p):
        m = re.match(r"ר (\d)( \+ קק)?( \+ ח (\d))?", p)
        return {"p": int(m.group(1)), "rm": bool(m.group(2)), "e": int(m.group(4) or 0)} if m else None

    spells = {}
    for key, book, file in (("m", SP.MU, "spells-magic-user.html"), ("c", SP.CLERIC, "spells-cleric.html"),
                            ("d", SP.DRUID, "spells-druid.html")):
        spells[key] = {lv: [[s["he"], f"{file}#{slug(s['en'])}"] for s in ss] for lv, ss in book.items()}
    groups = {}
    for g in MI.GROUPS:
        items = []
        for roll, en, he, code, _page, _summary in g["items"]:
            extra = {}
            if g["id"] == "wands":
                extra["charges"] = "2ק10" if en.startswith("Wand") else "3ק10" if en.startswith("Staff") else None
            if en == "Spell Scroll":
                extra["spells"] = True
            items.append(rr(roll) + [h(he), who(code), f"magic-items.html#{mi_id(g['id'], en)}", extra])
        groups[g["id"]] = items
    return {
        "types": types, "coins": TR.COINS, "coinGp": [0.01, 0.1, 0.5, 1, 5],      # p. 226, exchange rates
        "gems": [rr(r) + [None if v == "מיוחד" else int(v.replace(",", "")),
                          [n.strip("*") for n in names.split(", ")]] for r, v, names in TR.GEMS],
        "jewelValue": [rr(r) + [int(v.replace(",", "")), enc] for r, v, enc in TR.JEWELRY_VALUE],
        "jewelTypes": [[int(x.replace(",", "")) for x in rng.split("–")] + [name, [n for n, _ in items]]
                       for name, rng, items in TR.JEWELRY_TYPES],
        "special": [rr(r[0]) + [h(group + ": " + r[1] if group else r[1]), r[2], r[3]]
                    for group, r in _special_rows()],
        "main": [rr(r) + [he, gid] for r, he, gid in MI.MAIN],
        "groups": groups,
        "scrollTypes": TROLL_SCROLL_TYPES,
        "scrollLevels": {"c": [rr(c) + [lv] for lv, c, _m in MI.SPELL_SCROLL_LEVELS if c],
                         "m": [rr(m) + [lv] for lv, _c, m in MI.SPELL_SCROLL_LEVELS if m]},
        "spells": spells,
        "armor": {"size": [rr(r) + [he] for r, he in MI.ARMOR_SIZE], "type": armor_types,
                  "bonus": [[int(b[0][1]), [rr(x) for x in b[1:5]], int(b[5].rstrip("%"))] for b in MI.ARMOR_BONUS],
                  "powers": [rr(r) + [h(he), f"magic-weapons.html#{mi_id('ap', en)}"]
                             for r, en, he, _p, _d in MI.ARMOR_POWERS]},
        "missiles": {"items": [rr(r) + [he, wcol[c]] for r, he, c in MI.MISSILE_ITEMS],
                     "weaponBonus": [[int(b[1]), rr(r), int(p.rstrip("%"))] for b, r, p in MI.MISSILE_WEAPON_BONUS],
                     "range": [[int(x) for x in r.split("–")] + [h(v)] for r, v in MI.MISSILE_RANGE],
                     "ammoBonus": [[int(b[1]), rr(r), n, int(p.rstrip("%"))] for b, r, n, p in MI.MISSILE_BONUS],
                     "talents": [rr(r) + [h(he), f"magic-weapons.html#{mi_id('mt', en)}"]
                                 for r, en, he, _p, _d in MI.MISSILE_TALENTS]},
        "swords": {"types": [rr(r) + ["חרב " + he, wcol[c] - 1] for r, he, c in MI.SWORD_TYPES],
                   "bonus": [[int(b[1]), [rr(c), rr(d)], int(p.rstrip("%"))] for b, c, d, p in MI.SWORD_BONUS],
                   "int": [rr(r) + [None if i == "אין" else int(i), c, None if l == "אין" else l, sword_int(p)]
                           for r, i, c, l, p in MI.SWORD_INT],
                   "primary": powers(MI.PRIMARY_POWERS, "pp"), "extra": powers(MI.EXTRA_POWERS, "ep")},
        "weapons": {"items": [rr(r) + [he, wcol[c]] for r, he, c in MI.MISC_WEAPONS],
                    "bonus": [[int(b[1]), [rr(x) for x in (bb, cc, dd)], int(p.strip("%*")), p.endswith("**")]
                              for b, bb, cc, dd, p in MI.WEAPON_BONUS]},
        "mods": [[rr(s), rr(m), int(t.split("+")[1].split()[0]) if "+" in t else 0] for s, m, t in MI.EXTRA_MODIFIERS],
        "opponents": described_rows("op", [(r, en, he) for r, en, he, _d in MI.OPPONENTS]),
        "talents": described_rows("wt", [(r, en, he) for r, en, he, _p, _d in MI.TALENTS]),
        "gen": {"missiles": [rr(r) + [he] for r, he in MI.GEN_MISSILES],
                "swords": [rr(r) + [he] for r, he in MI.GEN_SWORDS],
                "weapons": [rr(r) + [he] for r, he in MI.GEN_MISC]},
    }


def _special_rows():
    """Special Treasure Value Table rows with the fur group ("פרווה, נפוצה") each row belongs to."""
    group, out = "", []
    for r in TR.SPECIAL:
        if r[0] == "group":
            group = r[1].rstrip("*")
            continue
        if not r[1].startswith(("פרוות", "שכמיה", "מעיל")):
            group = ""
        out.append((group, r))
    return out


def troll_sections():
    letters = (
        '<div class="tr-letters" role="group" aria-label="סוג האוצר">'
        + "".join(f'<div class="tr-row"><span class="tr-lab">{lab}</span>'
                  + "".join(f'<button type="button" data-t="{t}" aria-pressed="false">{t}</button>' for t in ts)
                  + "</div>" for lab, ts in (("במאורה", TR.LAIR), ("נישא", TR.CARRIED)))
        + "</div>")
    controls = (letters + '<div class="npc-ctl">'
                '<label>נושאים (P–V) <input id="tr-people" type="number" min="1" max="500" step="1" value="1" '
                'inputmode="numeric"></label>'
                '<label>נשק קסום <select id="tr-method"><option value="full">טבלאות המשנה המלאות</option>'
                '<option value="simple">השיטה הפשוטה (דרגות 1–10)</option></select></label>'
                '<label class="tr-check"><input id="tr-low" type="checkbox"> דרגה ממוצעת של החבורה נמוכה מ־9</label>'
                '<button type="button" id="tr-roll" class="primary">גלגול</button>'
                '<button type="button" id="tr-copy">העתקה כטקסט</button></div>'
                + note("לחיצה על אות מגלגלת אוצר מהסוג הזה; „גלגול” מגלגל שוב. באוצר נישא (P עד V) מגלגלים לכל נושא "
                       "בנפרד. דרגה נמוכה מ־9: מורידים 10 מגלגולי הערך של אבני החן והתכשיטים (עמ׳ 226–227). "
                       "הגלגולים האחרונים נשמרים בדפדפן הזה."))
    data = json.dumps(troll_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    roll = controls + '<div id="tr-out" aria-live="polite"></div>' + f"<script>window.TR_DATA={data};</script>"
    history = ('<ol id="tr-hist" class="npc-list"></ol><p class="npc-tools"><button type="button" class="link" '
               'id="tr-clear">ניקוי הרשימה</button></p>' + f"<script>{TROLL_JS}</script>")
    how = rules([
        ("סוג האוצר", "האות בתיאור המפלצת (פרק 14); אות בסוגריים היא אוצר נישא. אות כפולה (H×2) – לוחצים פעמיים."),
        ("מטבעות", "בכל עמודה ⟦1ק100⟧ מול האחוז; באוצר במאורה הכמות באלפים (עמ׳ 225)."),
        ("אבני חן", "⟦1ק100⟧ לכל אבן בטבלת הערכים, ושם האבן אקראי מהדוגמאות בשורה. בתוצאה „מיוחד” (98–00): "
                    "⟦1ק2⟧ – 1 אבן כוכבית: אבן מהשורות של 1,000 פ״ז ומעלה, לא יהלום, בערך כפול; 2 טריסטאל: "
                    "⟦1ק100 × 1,000⟧ פ״ז (עמ׳ 226). את טבלת הגודל והאיכות לא מגלגלים – היא לשיקול השופט."),
        ("תכשיטים", "⟦1ק100⟧ לערך, סטייה של עד 15% (⟦1ק6⟧ לכיוון, ⟦1ק6⟧ לגודל), ו־⟦1ק10⟧ לסוג בעמודה של "
                    "הערך לפני הסטייה (עמ׳ 227). כל תכשיט בנפרד, לא בקבוצות."),
        ("אוצר מיוחד", "⟦1ק100⟧ בטבלה; העומס והערך מגולגלים. ערך „למקל”, „לבקבוקון” ו„למ״ר” הוא ליחידה אחת, "
                       "ולא נכנס לסכום; תבלין – הערך לכל מט׳ כפול העומס."),
        ("חפצי קסם", "„כל” – הטבלה הראשית לחפצי קסם ואז טבלת המשנה. „חרב, כלי נשק שונה או שריון” – ⟦1ק100⟧ "
                     "בטווח 63–00 של הטבלה הראשית (שריון, קליעים, חרב, נשק). „לא נשק” – גלגול חוזר על כלי קליעים, "
                     "חרב וכלי נשק שונה."),
        ("נשק ושריון", "שריון: גודל, סוג, בונוס, סיכוי לכוח מיוחד, מקולל ב־1 על ⟦1ק8⟧; „קשקשים ומגן” – שני חפצים, "
                       "לכל אחד גלגולים משלו. חרב: מקוללת ב־1–2 על ⟦1ק20⟧, התאמה נוספת ותבונה עם כוחות; כפילויות "
                       "בכוחות מגולגלות מחדש, חוץ מנזק נוסף וריפוי. כלי נשק שונה: מקולל ב־1 על ⟦1ק20⟧. קליעים "
                       "וכלי ירי אינם מקוללים. השיטה הפשוטה – טבלת יצירת כלי־נשק קסומים, עמ׳ 230."),
        ("מגילת לחשים", "סוג ⟦1ק100⟧, ⟦1ק3⟧ לחשים, ועוצמת כל לחש בטבלה (עמ׳ 229). איזה לחש – בחירה אקראית "
                        "שלנו מרשימת הלחשים של העוצמה; השופט רשאי לבחור אחר."),
        ("מטענים", "בדיד ⟦2ק10⟧, מטה ⟦3ק10⟧, לקנה אין (עמ׳ 229). השופט שומר את המספר לעצמו."),
        ("השופט מחליט", "אפשר תמיד לגלגל מחדש, לבחור, או להחליף חפץ חזק מדי למערכה (עמ׳ 224, 228)."),
    ])
    how += note('הטבלאות עצמן – <a href="treasure.html#lair">בדף סוגי האוצר</a>; חפצי הקסם – '
                '<a href="magic-items.html">בדף חפצי הקסם</a> <a href="magic-weapons.html">ובדף הנשק הקסום</a>.')
    return [("roll", "הגלגול", roll), ("history", "גלגולים קודמים", history), ("how", "איך זה מגלגל", how)]


# ---------------------------------------------------------------- additions: Known World calendar (calendar.js)

CAL_PAGE, CAL_TITLE = "ref/calendar.html", "לוח השנה של העולם המוכר"
CAL_LEAD = ("התאריך של המערכה בלוח התיאטי: חודשים, ימים ועונות, מופעי הירח, מזג האוויר של כל יום, ומתי מגיע חשבון הדומיניון – "
            "בסוף כל חודש ובתחילת כל שנה. הלוח עצמו אינו באוגדן הכללים; הוא מספרי ה־Gazetteer של העולם המוכר.")
CAL_JS = (HERE / "calendar.js").read_text(encoding="utf-8")


def cal_data():
    def span(r):
        lo, _, hi = r.partition("–")
        return int(lo), int(hi or lo)
    return {
        "months": [[he, en, season] for en, he, season in CAL.MONTHS],
        "days": [[he, en] for en, he in CAL.DAYS],
        "seasons": CAL.SEASONS, "startYear": CAL.START_YEAR, "yearWord": CAL.YEAR_WORD,
        "weather": [[k, he, fix(eff)] for k, he, eff in CAL.WEATHER],
        "land": [[[hi, k] for hi, k in rows] for rows in CAL.LAND],
        "climates": [[k, he] for k, he, _ in CAL.CLIMATES], "cont": CAL.CONTINUE,
        "water": [list(span(r)) + [he, rich(t)] for r, he, t in MV.WATER],
        "natural": [[he, en, c, dis] for en, he, c, dis in CAL.NATURAL],
        "unnatural": [[he, en, c, False] for en, he, c in CAL.UNNATURAL],
        "holidays": [[m, d1, d2, he, list(ns), cal_who(ns, who), cal_link(t), k]
                     for m, d1, d2, he, ns, who, t, k in CAL.HOLIDAYS],
        "nations": CAL.NATIONS, "defNat": CAL.DEFAULT_NATIONS,
        "hkinds": CAL.HOLIDAY_KINDS,
        "moon": CAL.MOON_NAME, "phases": [[lo, hi, he, key] for lo, hi, he, key in CAL.PHASES],
        "fullMoon": [f"{cal_link(t)} <span class=\"cal-kind\">(עמ׳ {pg})</span>" for t, pg in CAL.FULL_MOON],
    }


def cal_who(nations, who):
    """Who keeps a holiday: its own wording, or the names of its nations."""
    names = dict(CAL.NATIONS)
    return who or ", ".join(names[n] for n in nations)


CAL_LINKS = {"control": "monster-variants.html#control", "relics": "procedures.html#relics",
             "red-moon": "glantri.html#red-moon", "ierendi": "ierendi.html#holidays",
             "rockhome": "rockhome.html#holidays",
             "shires": "five-shires.html#calendar", "shires-dragging": "five-shires.html#dragging",
             "minrothad": "minrothad.html#calendar",
             "darokin": "darokin.html#holidays", "darokin-taxes": "darokin.html#taxes",
             "darokin-reckoning": "darokin.html#reckoning",
             "shadow-elves": "shadow-elves.html#se-calendar", "memory-gourd": "shadow-elves.html#fauna"}


def cal_link(text):
    """«label|key» links in the full moon rules and holidays: a key from CAL_LINKS, or m:English for a monster."""
    def one(m):
        label, key = m.group(1), m.group(2)
        href = "monsters.html#" + mslug(key[2:]) if key.startswith("m:") else CAL_LINKS[key]
        return f'<a href="{href}">{label}</a>'
    return re.sub(r"«([^|»]+)\|([^»]+)»", one, fix(text))


def cal_sections():
    months = "".join(f'<option value="{i}">{he}</option>' for i, (_en, he, _s) in enumerate(CAL.MONTHS))
    days = "".join(f'<option value="{i}">{i}</option>' for i in range(1, CAL.MONTH_DAYS + 1))
    climates = "".join(f'<option value="{k}" title="{where}">{he}</option>' for k, he, where in CAL.CLIMATES)
    date = (
        '<p id="cal-date" class="cal-date" aria-live="polite"></p><p id="cal-sub" class="cal-sub"></p>'
        '<p id="cal-w" class="cal-w"></p><div id="cal-moon" class="cal-moon"></div>'
        '<div id="cal-hday" class="cal-hday"></div>'
        '<div class="npc-ctl cal-steps">'
        '<button type="button" data-step="-1">יום אחורה</button>'
        '<button type="button" data-step="1" class="primary">יום קדימה</button>'
        '<button type="button" data-step="7">שבוע קדימה</button>'
        '<button type="button" data-step="28">חודש קדימה</button></div>'
        '<ul id="cal-notices" class="cal-notices" aria-live="polite"></ul>'
        '<div class="npc-ctl">'
        f'<label>יום <select id="cal-go-d">{days}</select></label>'
        f'<label>חודש <select id="cal-go-m">{months}</select></label>'
        f'<label>שנה ({CAL.YEAR_WORD}) <input id="cal-go-y" type="number" min="0" step="1" inputmode="numeric"></label>'
        '<button type="button" id="cal-go">מעבר לתאריך</button>'
        '<button type="button" id="cal-start">היום הוא תחילת המערכה</button></div>'
        '<div class="npc-ctl">'
        f'<label>אקלים <select id="cal-climate">{climates}</select></label>'
        '<label class="tr-check"><input id="cal-auto" type="checkbox"> מזג אוויר לכל יום חדש</label>'
        '<label class="tr-check"><input id="cal-dread" type="checkbox"> יום האימה</label></div>'
        '<details class="cal-nat"><summary>חגים של… <span id="cal-nat-sum"></span></summary><div class="cal-nats">'
        + "".join(f'<label class="tr-check"><input type="checkbox" data-nat="{k}"> {he}</label>' for k, he in CAL.NATIONS)
        + '</div></details>'
        + note("כל מעבר קדימה מסמן את החודשים שנגמרו: אז מגיע חשבון הדומיניון. התאריך, מזג האוויר והרשומות "
               "נשמרים בדפדפן הזה; כדי להעביר אותם לשולחן אחר – ייצוא לקובץ, בסוף הדף."))
    head = "".join(f'<th scope="col">{he}</th>' for _en, he in CAL.DAYS)
    month = (
        '<div class="cal-mhead"><button type="button" data-view="-1">החודש הקודם</button>'
        '<div><h3 id="cal-month"></h3><p id="cal-month-sub" class="cal-sub"></p></div>'
        '<button type="button" data-view="1">החודש הבא</button></div>'
        f'<div class="tbl"><table id="cal-grid" class="cal-grid"><thead><tr>{head}</tr></thead><tbody></tbody></table></div>'
        '<p class="npc-tools"><button type="button" class="link" data-view="today">לחודש של היום</button></p>'
        '<div class="cal-day"><h3 id="cal-sel"></h3><div id="cal-sel-moon" class="cal-moon"></div>'
        '<div id="cal-sel-hol" class="cal-hday"></div>'
        '<div class="npc-ctl">'
        '<label>מזג האוויר <select id="cal-wsel"><option value="">—</option>'
        + "".join(f'<option value="{k}">{he}</option>' for k, he, _ in CAL.WEATHER) + '</select></label>'
        '<button type="button" id="cal-wroll">גלגול</button>'
        '<button type="button" id="cal-searoll">גלגול בים</button>'
        '<button type="button" id="cal-sel-today">זה היום</button></div>'
        '<p id="cal-weff" class="cal-eff"></p><p id="cal-sea" class="cal-eff"></p>'
        '<label class="cal-note-l">רשומה ליום הזה<textarea id="cal-note" rows="3" '
        'placeholder="מה קרה, איפה החבורה, מה הובטח"></textarea></label>'
        '<label class="tr-check cal-hol"><input id="cal-hol" type="checkbox"> חג בדומיניון</label></div>')
    ev_opts = ('<option value="">אירוע…</option><optgroup label="טבעיים">'
               + "".join(f'<option value="n{i}">{he}{" (אסון)" if dis else ""}</option>'
                         for i, (_en, he, _c, dis) in enumerate(CAL.NATURAL))
               + '</optgroup><optgroup label="לא טבעיים">'
               + "".join(f'<option value="u{i}">{he}</option>' for i, (_en, he, _c) in enumerate(CAL.UNNATURAL))
               + "</optgroup>")
    dominion = (
        '<p id="cal-dom-left"></p>'
        '<div id="cal-monthend" class="cal-when"><h3>בסוף כל חודש</h3>' + rules(CAL.MONTH_END) + "</div>"
        '<div id="cal-yearstart" class="cal-when"><h3>בתחילת כל שנה</h3>' + rules(CAL.YEAR_START) + "</div>"
        '<h3>אירועי השנה – <span id="cal-dom-year"></span></h3>'
        '<ol id="cal-events" class="cal-events"></ol><p id="cal-ev-warn" class="cal-warn" aria-live="polite"></p>'
        '<div class="npc-ctl"><button type="button" id="cal-ev-roll" class="primary">גלגול אירועי השנה</button>'
        f'<label>הוספה ביד <select id="cal-ev-pick">{ev_opts}</select></label>'
        f'<label>בחודש <select id="cal-ev-month">{months}</select></label>'
        '<button type="button" id="cal-ev-add">הוספה</button></div>'
        '<p id="cal-hols" class="cal-sub"></p>'
        + note('את החשבון עצמו עושים <a href="../sheets/dominion.html">בדף הדומיניון</a>; החוקים – '
               f'<a href="{STRONG_PAGE[4:]}">בדף המבצרים והשליטה</a>. חג מסמנים ביום שלו, בלוח החודש.'))
    log = ('<ol id="cal-log" class="cal-log"></ol><p id="cal-log-empty" class="note">עוד אין רשומות. בוחרים יום '
           'בלוח החודש וכותבים מה קרה בו.</p>'
           '<div class="npc-ctl"><button type="button" id="cal-export">ייצוא לקובץ</button>'
           '<button type="button" id="cal-import">ייבוא מקובץ</button>'
           '<button type="button" id="cal-clear">ניקוי הלוח</button>'
           '<input type="file" id="cal-file" accept=".json,application/json" hidden></div>'
           '<p id="cal-msg" class="note" aria-live="polite"></p>')
    data = json.dumps(cal_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    log += f"<script>window.CAL_DATA={data};</script><script>{CAL_JS}</script>"
    season_of = {i: [he for _en, he, s in CAL.MONTHS if s == i] for i in range(4)}
    calendar = ("".join(f"<p>{fix(t)}</p>" for t in CAL.ABOUT)
                + table(["", "חודש", "", "עונה"],
                        [[ltr(str(i + 1)), f"<b>{he}</b>", f'<span lang="en" dir="ltr">{en}</span>', CAL.SEASONS[s]]
                         for i, (en, he, s) in enumerate(CAL.MONTHS)], "rolltbl narrow")
                + table(["", "יום בשבוע", "", "ימים בחודש"],
                        [[ltr(str(i + 1)), f"<b>{he}</b>", f'<span lang="en" dir="ltr">{en}</span>',
                          ltr(", ".join(str(i + 1 + 7 * w) for w in range(4)))]
                         for i, (en, he) in enumerate(CAL.DAYS)], "rolltbl narrow")
                + "<h3>חגים ומועדים בעולם המוכר</h3>"
                + table(["תאריך", "מועד", "מי", "מה"],
                        [[ltr(f"{d1}–{d2}" if d2 > d1 else str(d1)) + " ב" + CAL.MONTHS[m][1], f"<b>{he}</b>",
                          cal_who(ns, who), cal_link(t) if t else "—"]
                         for m, d1, d2, he, ns, who, t, _k in CAL.HOLIDAYS], "rolltbl")
                + "".join(note(t) for t in CAL.HOLIDAY_ABOUT)
                + "<h3>הירח</h3>" + "".join(f"<p>{fix(t)}</p>" for t in CAL.MOON_ABOUT)
                + table(["ימים בחודש", "מופע"], [[ltr(f"{lo}–{hi}" if hi > lo else str(lo)), f"<b>{he}</b>"]
                                                 for lo, hi, he, _k in CAL.PHASES], "rolltbl narrow")
                + "<p>בליל ירח מלא, לפי אוגדן הכללים:</p><ul class=\"bullets\">"
                + "".join(f"<li>{cal_link(t)} (עמ׳ {pg})</li>" for t, pg in CAL.FULL_MOON) + "</ul>"
                + note("העונות לפי ספר קרמאיקוס: החורף מתחיל בקאלדמונט והאביב בתאומונט. "
                       + " · ".join(f"{CAL.SEASONS[i]}: {', '.join(season_of[i])}" for i in range(4)) + "."))

    def band(rows):
        out, lo = [], 1
        for hi, k in rows:
            out.append((f"{lo}–{hi}" if hi > lo else str(lo), k))
            lo = hi + 1
        return out
    land_rows = []
    for k, he, eff in CAL.WEATHER:
        cells = []
        for rows in CAL.LAND:
            hit = [r for r, kk in band(rows) if kk == k]
            cells.append(ltr(hit[0]) if hit else "—")
        land_rows.append([f"<b>{he}</b>"] + cells + [fix(eff) if eff else "—"])
    weather = (note("לאוגדן הכללים אין טבלת מזג אוויר ליבשה. הטבלה כאן שלנו; ההשפעות הן של הלחש שליטה במזג "
                    "האוויר (עמ׳ 42, 53). שה״מ יכול תמיד לבחור במקום לגלגל.")
               + table(["מזג האוויר"] + [f"{s} ({ltr('1ק20')})" for s in CAL.SEASONS] + ["השפעה"], land_rows, "rolltbl")
               + rules([("האקלים", [f"{he}: {where}." for _k, he, where in CAL.CLIMATES])] + CAL.WEATHER_RULES)
               + "<h3>בים: טבלת שינויי התנועה במים (עמ׳ 90)</h3>"
               + table([ltr("2ק6"), "רוח", "תנועה"], [[ltr(r), f"<b>{he}</b>", rich(t)] for r, he, t in MV.WATER],
                       "rolltbl")
               + note(MV.WATER_NOTE))
    events = (rules(CAL.EVENT_RULES)
              + '<div class="cal-two">'
              + table(["אירוע טבעי", "סיכוי"], [[fix(he) + (" <b>(אסון)</b>" if dis else ""), ltr(f"{c}%")]
                                                for _en, he, c, dis in CAL.NATURAL], "rolltbl narrow")
              + table(["אירוע לא טבעי", "סיכוי"], [[fix(he), ltr(f"{c}%")] for _en, he, c in CAL.UNNATURAL],
                      "rolltbl narrow")
              + "</div>" + note("שטפון: 10–50% בספר, לפי המקום. הספר לא מתאר את האירועים; הם נועדו לעורר את דמיונו "
                                "של שה״מ (עמ׳ 142)."))
    return [("date", "התאריך", date), ("month", "לוח החודש", month), ("dominion", "הדומיניון לאורך השנה", dominion),
            ("log", "יומן המערכה", log), ("calendar", "הלוח התיאטי", calendar), ("weather", "מזג האוויר", weather),
            ("events", "אירועים בדומיניון", events)]


# ---------------------------------------------------------------- additions: encounter roller (encounterroll.js)

EROLL_PAGE, EROLL_TITLE = "ref/encounter-roller.html", "מגלגל היתקלויות"
EROLL_LEAD = ("בוחרים רמת מבוך או סוג שטח, והמגלגל עובר על טבלאות פרק 7: איזו מפלצת, כמה, באיזה מרחק, מי מופתע ואיך "
              "המפלצות מגיבות – עם נתוני הקרב וקישור לתיאור המלא.")
EROLL_JS = (HERE / "encounterroll.js").read_text(encoding="utf-8")

# The kind of a chapter 14 entry an encounter key means (English kind names in data/monsters.py). Keys not here
# whose entry has several kinds get one at random (EROLL_ANY limits which).
EROLL_KIND = {
    "Beetle, Fire": "Fire", "Beetle, Oil": "Oil", "Beetle, Tiger": "Tiger",
    "Lizard, Gecko": "Gecko", "Lizard, Draco": "Draco", "Lizard, Tuatara": "Tuatara", "Lizard, Horned": "Horned Chameleon",
    "Snake, Racer": "Giant Racer", "Snake, Pit Viper": "Pit Viper", "Snake, Rattler": "Giant Rattler",
    "Snake, Python": "Rock Python", "Snake, Spitting": "Spitting Cobra", "Snake, Sea": "Sea Snake",
    "Spider, Crab": "Crab Spider", "Spider, Black Widow": "Black Widow", "Spider, Tarantella": "Tarantella",
    "Living Statue, Crystal": "Crystal", "Wererat": "Wererat", "Werewolf": "Werewolf", "Weretiger": "Weretiger",
    "Werebear": "Werebear", "Wereboar": "Wereboar", "Devil Swine": "Devil Swine",
    "Salamander, Flame": "Flame", "Salamander, Frost": "Frost",
    "Boar": "Normal", "Cat, Lion": "Lion", "Cat, Panther": "Panther", "Cat, Tiger": "Tiger",
    "Cat, Mountain Lion": "Mountain Lion", "Cat, Sabre-tooth": "Sabre-Tooth Tiger",
    "Elephant": "Normal", "Elephant, Mastodon": "Prehistoric (Mastodon)", "Horse, Riding": "Riding Horse",
    "Wolf": "Normal Wolf", "Wolf, Dire": "Dire Wolf",
    "Crocodile": "Normal", "Crocodile, Large": "Large", "Crocodile, Giant": "Giant",
    "Fish, Rock": "Giant Rockfish", "Fish, Giant Bass": "Giant Bass", "Fish, Sturgeon": "Giant Sturgeon",
    "Rat, Giant": "Giant", "Toad, Giant": "Giant", "Bear, Cave": "Cave", "Bear, Grizzly": "Grizzly",
    "Pterodactyl": "Small (Pterodactyl)", "Pteranodon": "Medium (Pteranodon)",
    "Giant, Hill": "Hill", "Giant, Stone": "Stone", "Giant, Frost": "Frost", "Giant, Fire": "Fire",
    "Giant, Cloud": "Cloud", "Giant, Storm": "Storm",
    "Brigand": "Brigand", "Buccaneer": "Buccaneer/Pirate", "Pirate": "Buccaneer/Pirate", "Dervish": "Dervish",
    "Noble": "Noble", "Nomad": "Nomad", "Trader": "Trader",
    "Roc, Small": "Small", "Roc, Large": "Large", "Roc, Giant": "Giant",
    "Dragon, Black": "Small", "Dragon, Blue": "Small", "Dragon, Gold": "Small", "Dragon, Green": "Small",
    "Dragon, Red": "Small", "Dragon, White": "Small",
}
# "Select any one type" (p. 93, levels 8-10) and the other open keys: the kinds a random pick is made from.
EROLL_ANY = {
    "Giant": ["Hill", "Stone", "Frost", "Fire", "Cloud", "Storm"],
    "Lycanthrope": ["Wererat", "Werewolf", "Wereboar", "Weretiger", "Werebear", "Werebat", "Werefox"],
    "Snake": ["Spitting Cobra", "Giant Racer", "Pit Viper", "Giant Rattler", "Rock Python"],
}
EROLL_DRAGONS = ["Dragon, Black", "Dragon, Blue", "Dragon, Gold", "Dragon, Green", "Dragon, Red", "Dragon, White"]
# Number appearing where the book gives none in the stat block: a level title gives 6-15 of that level (p. 96).
EROLL_NA = {"Acolyte": "1ק10+5", "Veteran": "1ק10+5"}
# Chance of Encounter Table (p. 92) per terrain of ENC.TERRAINS, then the air: encounter on 1..n of 1d6.
EROLL_CHANCE = [1, 2, 2, 3, 2, 2, 1, 1, 2, 3, 2]
# The column of each subtable used for each terrain of ENC.TERRAINS (index), our reading where the names differ.
EROLL_COLS = {
    1: {0: 0, 1: 1, 2: 2, 4: 3, 5: 4, 6: 5, 9: 6},
    2: {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 6, 9: 7},
    3: {0: 0, 1: 1, 2: 2, 4: 3, 5: 4, 6: 5, 7: 5, 8: 6, 9: 7, 3: 8},
    4: {4: 0, 5: 1},
    5: {2: 0, 8: 1, 3: 2},
}
EROLL_TERMITE = ["Fresh Water", "Salt Water", "Swamp"]      # subtable 5 columns: river/lake, ocean, swamp


def eroll_data():
    by = {m[0]: m for m in MO.M}
    monsters = {}

    def h(text):
        return fix(html.escape(text, quote=False))

    def monster(en):
        if en not in monsters:
            _en, he, _ep, hp, kinds, summary = by[en]
            ks = []
            for kind_en, kind_he, stats in kinds:
                vals = [x.strip() for x in stats.split("|")]
                dl = '<dl class="stats">' + "".join(
                    f"<div><dt>{l}</dt><dd>{stat_value(i, v)}</dd></div>"
                    for i, (l, v) in enumerate(zip(STAT_LABELS, vals)) if i not in (5, 9)) + "</dl>"
                ks.append([plain_name(kind_he), dl, vals[5], vals[1]])
            clauses = [c.strip() for c in re.split(r"[.;]", summary) if re.search(r"מפתיע|מופתע", c)]
            monsters[en] = {"he": plain_name(he), "href": "monsters.html#" + mslug(en), "pg": hp, "kinds": ks,
                            "sum": h(summary), "surprise": h("; ".join(clauses)) if clauses else ""}
        return monsters[en]

    def kind_index(en, name):
        return next(i for i, k in enumerate(by[en][4]) if k[0] == name)

    def cell(key, kind=None, only=None):
        """[Hebrew, monster key or None, link or None, kind indices to pick from, number appearing override]."""
        if key == "Dragon":
            return {"pick": [cell(k) for k in EROLL_DRAGONS], "he": "דרקון"}
        link, he = ENC.NAMES[key]
        if link is None or link.endswith(".html"):
            return [fix(he), None, link, [], EROLL_NA.get(key)]
        monster(link)
        kinds = by[link][4]
        if len(kinds) == 1:
            ks = [0]
        elif kind or key in EROLL_KIND:
            ks = [kind_index(link, kind or EROLL_KIND[key])]
        else:
            ks = [kind_index(link, k) for k in (only or EROLL_ANY.get(key) or [k[0] for k in kinds])]
        return [fix(he), link, None, ks, EROLL_NA.get(key)]

    dungeon = []
    for label, rows in ENC.DUNGEON:
        out = []
        for r, key, note_, na in rows:
            if key == "Human":         # our reading: a human from subtable 3, settled column
                c = {"sub": 3, "col": 5, "he": "בני־אדם"}
            elif key == "Lycanthrope" and "או" in note_:
                c = cell(key, only=["Weretiger", "Werebear"])
            else:
                c = cell(key)
            out.append(rr(r) + [c, na, h(note_) if note_ and note_ != "*" else ""])
        dungeon.append([label, out])
    subs = {}
    for n, title, heads, cols in ENC.SUBTABLES:
        out = []
        for ci, col in enumerate(cols):
            out.append([cell(k, EROLL_TERMITE[ci] if k == "Termite, Water" else None) for k in col])
        subs[n] = {"title": title, "heads": [x.rstrip("*") for x in heads], "cols": out}
    main = []
    for t, col in enumerate(ENC.WILDERNESS):
        row = []
        for kind in col:
            if kind in ENC.SUBTABLE_OF:
                n = ENC.SUBTABLE_OF[kind]
                row.append([n, EROLL_COLS.get(n, {}).get(t, 2 if n == 4 else 0), kind])
            else:
                row.append(["castle" if kind.startswith("טירה") else "city", 0, kind.rstrip("*†")])
        main.append(row)
    main.append([[4, 2, "מעופף"]] * 8)       # in the air: always subtable 4 (p. 92)
    castle = {"owners": [[1, 1, "כוהן", "1ק20+8", "כוהן"], [2, 2, "קוסם", "1ק20+8", "קוסם"],
                         [4, 6, "לוחם", "1ק20+8", "לוחם"]],
              "demi": [[1, 2, "גמד", 12], [3, 4, "אלף", 10], [5, 6, "זוטון", 8]],
              "align": [rr(r) + [a] for r, a in ENC.CASTLE_ALIGNMENT],
              "react": {o: [p.replace("2–12 ", ""), rr(a), rr(b), rr(c)] for o, p, a, b, c in ENC.CASTLE_REACTIONS}}
    return {
        "monsters": monsters, "dungeon": dungeon, "terrains": ENC.TERRAINS + ["באוויר"], "main": main,
        "subs": subs, "chance": EROLL_CHANCE, "castle": castle, "city": ENC.CITY,
        "reactions": [rr(r) + [t] for r, t in ENC.REACTIONS],
        "partyNote": h(ENC.SUBTABLE_NOTES[3]),
    }


def eroll_sections():
    levels = "".join(f'<option value="{i}">{lv}</option>' for i, (lv, _rows) in enumerate(ENC.DUNGEON))
    terrains = "".join(f'<option value="{i}">{t}</option>' for i, t in enumerate(ENC.TERRAINS + ["באוויר"]))
    controls = (
        '<div class="er-where" role="group" aria-label="איפה">'
        '<button type="button" data-mode="dungeon" aria-pressed="true">מבוך</button>'
        '<button type="button" data-mode="wild" aria-pressed="false">מרחבים</button></div>'
        '<div class="npc-ctl">'
        f'<label data-for="dungeon">רמת המבוך <select id="er-level">{levels}</select></label>'
        f'<label data-for="wild" hidden>סוג השטח <select id="er-terrain">{terrains}</select></label>'
        '<label>תאורה <select id="er-light"><option value="0">אור טוב / אור יום</option>'
        '<option value="1" selected>אור עמום (לפידים)</option><option value="2">אין אור / ראות גרועה</option></select></label>'
        '<label>בדיקה קודם <select id="er-check"><option value="">לא – יש היתקלות</option>'
        '<option value="6">ביום / בתנועה (1ק6)</option><option value="12">בלילה (1ק12)</option></select></label>'
        '<label class="tr-check" data-for="wild" hidden><input id="er-pre" type="checkbox"> חיות פרה־היסטוריות</label>'
        '<button type="button" id="er-roll" class="primary">גלגול</button>'
        '<button type="button" id="er-copy">העתקה כטקסט</button></div>'
        + note("כל גלגול מוצג, כדי שאפשר לבדוק. „בדיקה קודם” מגלגלת את סיכויי ההיתקלות (עמ׳ 92) לפני המפלצת. "
               "הגלגולים האחרונים נשמרים בדפדפן הזה."))
    data = json.dumps(eroll_data(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    roll = controls + '<div id="er-out" aria-live="polite"></div>' + f"<script>window.ER_DATA={data};</script>"
    history = ('<ol id="er-hist" class="npc-list"></ol><p class="npc-tools"><button type="button" class="link" '
               'id="er-clear">ניקוי הרשימה</button></p>' + f"<script>{EROLL_JS}</script>")
    how = rules([
        ("המפלצת", "במבוך ⟦1ק20⟧ בטבלת הרמה (עמ׳ 93–94). במרחבים ⟦1ק8⟧ בטבלה הראשית לפי סוג השטח, ואז ⟦1ק12⟧ "
                   "בתת־הטבלה, בעמודה של השטח (עמ׳ 95–97); דרקונים בים – ⟦1ק10⟧. באוויר – תמיד תת־טבלה 4."),
        ("כמה", "במבוך – הקובייה שבטבלה. במרחבים – „מספר מופיעים” של המפלצת, המספר שבסוגריים (במרחבים); אם הוא 0, "
                "המספר שלפניו. מספר שאי אפשר לגלגל („מיוחד”, „ראה תיאור”) מוצג כמו שהוא. תואר דרגה (פרח כהונה, "
                "חייל משוחרר): ⟦1ק10 + 5⟧ (6–15, עמ׳ 96)."),
        ("נקודות פגיעה", "לכל מפלצת ⟦1ק8⟧ לכל קוביית פגיעה, ועוד התוספת (4+1 – ⟦4ק8 + 1⟧), לפחות 1."),
        ("הפתעה", "כל צד ⟦1ק6⟧, ו־1–2 מופתע (עמ׳ 92). כשבתיאור המפלצת כתוב משהו על הפתעה, הוא מוצג – "
                  "שה״מ מחליט אם הוא חל."),
        ("מרחק", "טבלת מרחקי ההיתקלויות לפי התאורה: במבוך ⟦4ק6⟧, ⟦2ק6⟧ או ⟦1ק4⟧ × 3 מ׳; בחוץ ובים אותן קוביות "
                 "× 10 מ׳. כשמישהו מופתע – ⟦1ק4 × 3⟧ מ׳ במבוך (⟦1ק4 × 10⟧ בחוץ), והמופתעים מבחינים רק במחצית."),
        ("תגובה", "⟦2ק6⟧ בטבלת תגובת המפלצות, בלי כריזמה בגלגול הראשון. „גלגול נוסף” מוסיף את ההתאמה של התוצאה "
                  "הקודמת (−4, 0, +4), את הכריזמה של הדובר ואת התנהגות החבורה; אחרי שלושה גלגולים בלי 10 ומעלה "
                  "המפלצת תוקפת או הולכת."),
        ("קריאות שלנו", ["„אדם” בטבלאות המבוך – גלגול בתת־טבלה 3 (בני־אדם), עמודת „איזור מיושב”, עם המספר שבטבלת "
                         "המבוך (1ק3).",
                         "ברמות 8–10 („בוחרים סוג אחד”) הסוג אקראי: ענק מששת הסוגים הרגילים, חיית־אדם מהיבשתיות, "
                         "נחש בלי נחש הים, גולם, פסל חי, סלמנדרה ועכביש מכל הסוגים, ודרקון מששת הצבעים. „דרקון” "
                         "תמיד קטן.",
                         "בעיר: בני־אדם בעמודת „איזור מיושב” של תת־טבלה 3. „אדמת טרשים, הר, גבעה”: היתקלות ב־1–2 "
                         "(גבעות; בהרים הספר אומר 1–3).",
                         "טרמיט מים לפי השטח: מים מתוקים בנהר, מלוחים באוקינוס, ביצה בביצה."]),
        ("שה״מ מחליט", "אפשר תמיד לגלגל שוב, לבחור, או להתאים את המספר לחבורה (עמ׳ 92, 100)."),
    ])
    how += note(f'הטבלאות עצמן – <a href="{ENC_PAGE[4:]}#dungeon">בדף ההיתקלויות</a>; המפלצות – '
                '<a href="monsters.html">בדף המפלצות</a>.')
    return [("roll", "הגלגול", roll), ("history", "גלגולים קודמים", history), ("how", "איך זה מגלגל", how)]


def combat_sections():
    round_ = note(REF_NOTE) + rules(CB.ROUND) + "<h3>נוהל סדר הקרב</h3>" + rules(CB.SEQUENCE)
    morale = (rules(CB.MORALE) + "<h3>טבלת ערכי המוראל</h3>"
              + table(["סוג האישיות", "ערך המוראל"], [cells(r) for r in CB.MORALE_SCORES], "rolltbl narrow")
              + note(CB.MORALE_NOTE))
    maneuvers = (table(["תמרון הקרב", "מתי מבוצע", "מי יכול לבצע"], [cells(r) for r in CB.MANEUVERS], "rolltbl")
                 + note(CB.MANEUVERS_NOTE) + rules(CB.MANEUVER_RULES))
    attack = (steps(CB.ATTACK_STEPS) + rules(CB.THAC0_RULES)
              + note(f'משחקים בדרג״ש עולה ובתוסף התקפה? ההמרה ב<a href="{AAC_PAGE[4:]}">{AAC_TITLE}</a> '
                     "(תוספת, לא מתוך הספר).")
              + "<h3>טבלת הגורמים המשפיעים על גלגולי התקפה</h3>"
              + table(["גורם", "התאמה לגלגול"], [cells(r) for r in CB.MODIFIERS], "rolltbl narrow")
              + note(CB.MODIFIERS_NOTE))
    who = table(["לוחם", "כוהן, גנב, דרואיד", "קוסם", "דרגת התקפה", "תלד0"],
                [[fix(f), fix(c), fix(m), fix(r), need(raw, "†")] for raw, f, c, m, r in CB.CHAR_ROWS], "rolltbl")
    chars = (who + note(CB.CHAR_NOTE) + "<h3>המספר הדרוש לפגיעה, לפי דרג״ש המטרה</h3>"
             + attack_tables([(raw, " · ".join(x for x in (f, r) if x)) for raw, f, c, m, r in CB.CHAR_ROWS],
                             "†", "לוחם · ד״ה")
             + note("השורות לפי דרגת הלוחם או דרגת ההתקפה; כוהן, גנב, דרואיד וקוסם – באותה שורה בטבלה שלמעלה. "
                    "† – נזק נוסף (אפשרי)."))
    monsters = (attack_tables(CB.MONSTER_ROWS, "*", "קוביות פגיעה")
                + note("* – נזק נוסף (אפשרי). מפלצת עם תוספת לקוביות הפגיעה (⟦3+1⟧) – בשורה של \"3+ עד 4\"."))
    missile = (rules(CB.MISSILE) + '<div class="gen"><div><h3>טבלת מחסה המטרה</h3>'
               + table(["המטרה מוסתרת", "מחסה רך", "מחסה נוקשה"], [cells(r) for r in CB.COVER], "rolltbl")
               + note(CB.COVER_NOTE) + "</div><div><h3>מטרות חלקיות</h3>"
               + table(["שניות חשיפה", "תוספת הגנה"], [[str(s), ltr(f"+{b}")] for s, b in CB.PARTIAL], "rolltbl")
               + note(CB.PARTIAL_NOTE) + "</div></div>")
    unarmed = (rules(CB.UNARMED) + '<h3 id="striking">הכאה (אפשרי)</h3>' + steps(CB.STRIKE_STEPS)
               + rules(CB.STRIKE_RULES) + "<h3>איגרוף: טבלת שליטה בקרב בלתי חמוש</h3>"
               + table(["רמה", "נזק", "השפעה מיוחדת"], [cells(r) for r in CB.BOXING], "rolltbl")
               + note(CB.MASTERY_NOTE)
               + note(f'להילחם בלי להרוג: <a href="{VR_PAGE[4:]}#nonlethal">קרב לא־קטלני</a> (חוק משתנה).'))
    wrestling = (rules(CB.WRESTLE_RULES) + "<h3>היאבקות: טבלת שליטה בקרב בלתי חמוש</h3>"
                 + table(["רמה", "נזק", "הגנה", "השפעה מיוחדת"], [cells(r) for r in CB.WRESTLING], "rolltbl"))
    naval = (rules(CB.NAVAL) + "<h3>טבלת התקפות ניגוח</h3>"
             + table(["הספינה המנגחת", "נגד ספינה (נקודות גוף)", "נגד יצור"], [cells(r) for r in CB.RAM], "rolltbl"))
    return [("round", "סיבוב הקרב", round_),
            ("initiative", "יוזמה", rules(CB.INITIATIVE)),
            ("morale", "מוראל", morale),
            ("movement", "תנועה בקרב", rules(CB.MOVEMENT)),
            ("maneuvers", "תמרוני קרב", maneuvers),
            ("attack", "גלגול ההתקפה", attack),
            ("attack-characters", "טבלת גלגולי ההתקפה: כל הדמויות", chars),
            ("attack-monsters", "טבלת גלגולי ההתקפה: כל המפלצות", monsters),
            ("missile", "קרב קליעים", missile),
            ("magic", "קסם וגלגולי הצלה", rules(CB.MAGIC)),
            ("melee", "קפא״פ ולחימה בשני כלי נשק", rules(CB.MELEE)),
            ("unarmed", "קרב בלתי חמוש והכאה", unarmed),
            ("wrestling", "היאבקות (אפשרי)", wrestling),
            ("aerial", "קרב אווירי", rules(CB.AERIAL)),
            ("naval", "קרב ימי", naval),
            ("underwater", "קרב תת־מימי", rules(CB.UNDERWATER)),
            ("siege", "קרב מצור", note(f'נזק למבנים, שריפות, כלי מצור ומכונת המצור – '
                                       f'<a href="{SIEGE_PAGE[4:]}">{SIEGE_TITLE}</a>.'))]


# ---------------------------------------------------------------- chapter 1: character creation

CREATE_PAGE, CREATE_TITLE = "ref/creation.html", "יצירת דמות"
CREATE_LEAD = ("שנים־עשר הצעדים של יצירת דמות: תכונות והבונוסים שלהן, דרישות סוגי הדמויות, נקודות פגיעה, כסף, "
               "דירוג שריון, שפות, כריזמה, נטייה, גובה ומשקל, ובונוסים לניסיון.")


def creation_sections():
    C = CR
    steps_ = (note(REF_NOTE) + '<ol class="steps">'
              + "".join(f"<li><b>{t}</b> – {rich(x)}</li>" for t, x in C.STEPS) + "</ol>" + note(C.STEPS_NOTE))
    abilities = (table(["תכונה", "קיצור", "מה היא"], [[a, b, rich(c)] for a, b, c in C.ABILITIES], "rolltbl")
                 + notes(["מגלגלים ⟦3ק6⟧ לכל תכונה, לפי הסדר: כוח, תבונה, חוכמה, זריזות, כושר, כריזמה."])
                 + '<div class="gen"><div><h3 id="bonus">טבלת הבונוסים והעונשים למידות התכונה</h3>'
                 + table(["מידת התכונה", "התאמה"], [[ltr(a), rich(b)] for a, b in C.BONUS], "rolltbl")
                 + "</div><div><h3>טבלת תכונות והתאמות</h3>"
                 + table(["תכונה", "התאמות ל־"], [[a, rich(b)] for a, b in C.ADJUSTMENTS], "rolltbl")
                 + "</div></div>" + rules(C.ABILITY_RULES))
    classes = (table(["סוג הדמות", "דרישה ראשית", "דרישות אחרות"],
                     [[f'<a href="{f}">{n}</a>', a, rich(b)] for n, a, b, f in C.CLASSES], "rolltbl")
               + note(C.CLASSES_NOTE))
    adjust = ('<ul class="bullets">' + "".join(f"<li>{rich(t)}</li>" for t in C.ADJUST) + "</ul>"
              + "".join(note("<b>דוגמה:</b> " + t) for t in C.ADJUST_EXAMPLES))
    hits = (table(["סוג הדמות", "קוביה לנקודות פגיעה"], [[a, rich(b)] for a, b in C.HIT_DICE], "rolltbl narrow")
            + note(C.HIT_NOTE))
    armor = (table(["סוג השריון", "דירוג השריון"], [[a, rich(b)] for a, b in C.ARMOR], "rolltbl narrow")
             + notes([C.ARMOR_NOTE]))
    attack = (rules(C.ATTACK) + note(f'הטבלאות המלאות: <a href="combat.html#attack-characters">גלגולי ההתקפה</a>; '
                                     "גלגולי ההצלה – בדף של כל מקצוע."))
    languages = (table(["תבונה", "שימוש בשפות"], [[ltr(a), rich(b)] for a, b in C.LANGUAGES], "rolltbl")
                 + note(C.LANGUAGES_NOTE))
    charisma = (table(["כריזמה", "התאמת התגובה", "מספר שכירים מרבי", "מוראל השכירים"],
                      [[ltr(a), rich(b), c, d] for a, b, c, d in C.CHARISMA], "rolltbl")
                + note(C.CHARISMA_NOTE))
    heights = '<div class="gen">' + "".join(
        f"<div><h3>{kind}</h3>" + table(
            [f"גובה ({rows[0][0].split()[1]})"]
            + (["משקל לשני המינים (מט׳)"] if kind == "זוטונים" else ["משקל זכר (מט׳)", "משקל נקבה (מט׳)"]),
            [[h.split()[0], m] + ([] if kind == "זוטונים" else [f]) for h, m, f in rows], "rolltbl") + "</div>"
        for kind, rows in C.HEIGHTS) + "</div>" + note(C.HEIGHTS_NOTE)
    xp = (rules(C.EXPERIENCE) + "<h3>טבלת בונוסים ועונשים לניסיון</h3>"
          + table(["סוג הדמות", "דרישה ראשית"] + [ltr(a) for a, _ in C.XP_STEPS],
                  [[a, b] + [rich(v) for _, v in C.XP_STEPS] for a, b in C.XP_BONUS], "rolltbl")
          + rules(C.XP_OTHER))
    return [("steps", "הצעדים ביצירת דמות", steps_),
            ("abilities", "מידות התכונה", abilities),
            ("classes", "סוג הדמות ודרישות לתכונות", classes),
            ("adjust", "התאמת מידות התכונה", adjust),
            ("hit-points", "נקודות פגיעה", hits),
            ("money", "כסף, ציוד ולחשים", rules(C.MONEY)),
            ("armor", "דירוג השריון", armor),
            ("attack", "גלגולי התקפה וגלגולי הצלה", attack),
            ("languages", "תבונה ושפות", languages),
            ("charisma", "התאמות הכריזמה", charisma),
            ("alignment", "נטייה", rules(C.ALIGNMENT)),
            ("background", "שם, אישיות ורקע", rules(C.BACKGROUND)),
            ("height", "גובה ומשקל", heights),
            ("experience", "צבירת ניסיון", xp)]


# ---------------------------------------------------------------- chapter 5: weapon mastery and general skills

MASTERY_PAGE, MASTERY_TITLE = "ref/mastery.html", "מומחיות בנשק"
MASTERY_LEAD = ("אפשרויות נשק, רמות המומחיות, אימון וסיכויי הצלחה, טבלת המומחיות בנשק המלאה לכל כלי, ההשפעות "
                "המיוחדות והשפעת היאוש.")
SKILLS_PAGE, SKILLS_TITLE = "ref/skills.html", "מיומנויות כלליות"
SKILLS_LEAD = ("חריצי מיומנות, גלגול מיומנות, שיפור ולימוד, וכל המיומנויות לדוגמה של הספר לפי התכונה, עם תיאור "
               "קצר של כל אחת.")
CH5 = "פרק 5 · יכולות נוספות לדמויות"
WHO = {"H": "י", "M": "ק", "A": "כ"}
SIZES = {"S": "קטן", "M": "בינוני", "L": "גדול"}


def feet_m(v):
    """A range in feet as the Hebrew edition writes it: feet / 3, 5' = 1.5 m."""
    return "—" if v == "—" else "1.5" if v == "5" else str(round(int(v) / 3))


def m_range(r):
    return ltr("/".join(feet_m(v) for v in r.split("/"))) if r else "—"


def m_dice(d):
    star = d.endswith("✱")
    d = d.rstrip("✱")
    return dice(d.replace("d", "ק")) + (' <span class="star" title="כלי לקרב מגע, ניתן להטלה">✱</span>' if star else "")


def m_damage(d):
    if d == "nil":
        return "אפס"
    if d.startswith("P="):
        p, s = d[2:].split(";S=")
        return f'<span class="ps">ר = {m_dice(p)}</span><span class="ps">מ = {m_dice(s)}</span>'
    return m_dice(d)


def m_defense(d):
    if not d:
        return "—"
    return f'<span class="def">{WHO[d[0]]}: ' + ltr(d[1:].replace("-", "−")) + "</span>"


def m_tags(en, tags):
    t = tags.split()
    if en == "Net":
        words = ["ביד אחת עם מגן (בינונית) או בשתי ידיים (גדולה)"]
    else:
        words = ["ביד אחת" + (", עם מגן" if "s" in t else "") if "1" in t else "בשתי ידיים"]
        words.append(next(SIZES[x] for x in t if x in SIZES))
    if "c" in t:
        words.append("רק בהסתערות רכובה")
    if "v" in t:
        words.append("אפשר לכוון כנגד הסתערות")
    if "*" in t:
        words.append('<a href="equipment.html#weapons">פרק 4</a>')
    if "**" in t:
        words.append('<a href="#notes">הערות</a>')
    return " · ".join(words)


def m_unit(v, unit):
    return f"{fix(v)} {unit}" if v.replace(",", "").isdigit() else fix(v)


def m_head(w):
    en, he, p, tags, cost, enc = w[:6]
    return (f'<span id="w-{mslug(en)[2:]}"></span><b>{he}</b> <span class="sub">{en} · [ר = {WHO[p]}] · {m_tags(en, tags)} · '
            f'{m_unit(cost, "פ״ז")} · {m_unit(enc, "מט׳")}</span>')


def mastery_table(key, weapons):
    ranged = key != "hand"
    head = ["רמה"] + (["טווח (מ׳)"] if ranged else []) + ["נזק", "הגנה", "השפעות מיוחדות"]
    rows = []
    for w in sorted(weapons, key=lambda w: w[1]):
        rows.append(("group", m_head(w)))
        for lv, (r, d, df, ef) in zip(MA.LV, w[6]):
            rows.append([lv] + ([m_range(r)] if ranged else []) + [m_damage(d), m_defense(df), rich(ef) if ef else "—"])
    if key == "thrown":
        en, he, p, tags, r, items = MA.TOSSED
        rows.append(("group", m_head((en, he, p, tags, "—", "—"))))
        for name, d, ef in items:
            rows.append(["בס", m_range(r), f"{name} {m_dice(d.replace('d', 'ק'))}", "—", rich(ef) if ef else "—"])
    return table(head, rows, "mastery")


def band(b):
    """A hit-dice band such as "1+ עד 3": each number kept in order."""
    return " ".join(ltr(w) if w[0].isdigit() else w for w in b.split())


def mastery_sections():
    choices = table(["דרגה"] + [str(x) for x in MA.CHOICE_LEVELS],
                    [["לוחם"] + [str(x) for x in MA.CHOICES_FIGHTER], ["כל השאר"] + [str(x) for x in MA.CHOICES_OTHER]],
                    "rolltbl")
    intro = note(REF_NOTE) + rules(MA.INTRO) + "<h3>אפשרויות הנשק לפי דרגת ניסיון</h3>" + choices + notes([MA.CHOICES_NOTE])
    levels = ('<div class="gen"><div><h3>רמות המומחיות</h3>'
              + table(["רמה", "קיצור", "אפשרויות נשק"], [[a, b or "—", c] for a, b, c in MA.LEVELS], "rolltbl")
              + "</div><div><h3>בונוסים לגלגולי ההתקפה</h3>"
              + table(["רמה", "נגד מטרה ראשית", "נגד מטרה משנית"], [[a, rich(b), rich(c)] for a, b, c in MA.ATTACK_BONUS],
                      "rolltbl") + "</div></div>" + rules(MA.ATTACK_RULES))
    success = table(["רמת המאמן"] + MA.SUCCESS_HEAD,
                    [[t] + [ltr(v) if v else "—" for v in vs] for t, vs in MA.SUCCESS], "rolltbl")
    training = ('<div class="gen"><div><h3>משך ועלות האימונים</h3>'
                + table(["הרמה המבוקשת", "שבועות", "פ״ז לשבוע"], [list(r) for r in MA.TRAINING], "rolltbl")
                + "</div><div><h3>סיכויי ההצלחה באימון</h3>" + success
                + note("השורות: רמת המאמן. העמודות: הרמה הנוכחית של התלמיד.") + "</div></div>"
                + rules(MA.TRAINING_RULES))
    legend = rules([
        ("רמה", "בס – בסיסי, ממנ – מיומן, ממח – מומחה, אש – אשף, רא – רב אשף."),
        ("[ר = י]", "סוג המטרה הראשית: י – תוקפת בנשק ידני או מוטל; ק – בקליעים או במפלצת (נשק גוף); כ – כל "
                    "המטרות. ר – הנזק נגד המטרה הראשית, מ – נגד המשנית."),
        ("טווח", "קצר/בינוני/ארוך במטרים (רגל ÷ 3); — – אין טווח זה. (קצ/ב) בהשפעות – רק בטווח קצר ובינוני."),
        ("הגנה", "י: ⟦−2/2⟧ – בונוס ⟦−2⟧ לדרג״ש נגד שתי ההתקפות הראשונות בסיבוב מסוג י. בלי מספר אחרי הקו – "
                 "כל עוד המגן מורם."),
        ("§", "ראו טבלאות ההשפעות המיוחדות."),
        ("✱", "כך מסומנים בספר חלק מערכי הנזק, בלי הסבר; במקרא הסימן הוא \"כלי לקרב מגע, ניתן להטלה\"."),
        ("אפס", "נזק חסר משמעות – כאילו אין נזק."),
    ])
    groups = "".join(f'<h3 id="{key}">{title}</h3>' + mastery_table(key, ws) for key, title, ws in MA.GROUPS)
    fx_head = ["דרגה / קב״פ", "בונוס להצלה"]
    fx = ""
    for title, cols, saves, results in MA.FX_TABLES:
        rows = [[band(b), rich(sb)] + [rich(r[i]) for r in results] for i, (b, sb) in enumerate(zip(MA.HD_BANDS, MA.SAVE_BONUS))]
        rows.append(["הצלה מול", ""] + saves)
        fx += f"<h3>{title}</h3>" + table(fx_head + cols, rows, "rolltbl")
    effects = (rules(MA.EFFECTS) + '<h3 id="fx-tables">טבלאות ההשפעות המיוחדות</h3>'
               + note("לכלים המסומנים § (בלקג׳ק, קנה נשיפה, בולה, רשת, שוט): הקורבן מגלגל הצלה עם הבונוס לפי "
                      "הדרגה או קוביות הפגיעה שלו; אם נכשל – התוצאה בטבלה.") + fx)
    notes_ = (rules([(f"{he} <span class=\"sub\">{en}</span>", t) for en, he, t in MA.POLEARMS])
              + note("כלי מוט אחרים – חוק אפשרי: הנתונים של ההלמן, הדקר וגרזן המוט, עם תכונה ייחודית לכל אחד.")
              + "<h3>קני נשיפה</h3>" + notes(["הקורבן של חץ מורעל שירה מיומן ומעלה מגלגל את ההצלה בעונש (בטבלה)."])
              + "<h3>הטלת כלי נשק שמוטלים לעיתים רחוקות</h3>" + notes([MA.THROWING]))
    despair = rules(MA.DESPAIR)
    monsters = (table(["תבונת המפלצת", "הרמה המרבית"], [[ltr(a) if a[0].isdigit() and " " not in a else fix(a), b]
                                                       for a, b in MA.MONSTERS], "rolltbl narrow")
                + note(MA.MONSTER_NOTE) + "<h3>מומחיות רטרואקטיבית</h3>" + notes(MA.RETROACTIVE))
    return [("choices", "אפשרויות נשק", intro),
            ("levels", "רמות המומחיות ויתרונותיהן", levels),
            ("training", "אימון", training),
            ("table", "טבלת המומחיות בנשק", legend + groups),
            ("effects", "ההשפעות המיוחדות", effects),
            ("notes", "תיאורי כלי נשק אחדים", notes_),
            ("despair", "השפעת היאוש", despair),
            ("monsters", "מפלצות ומומחיות רטרואקטיבית", monsters)]


def skill_id(en):
    return "skill-" + mslug(en)[2:]


def skills_sections():
    by_ability = {}
    for en, he, ab, _ in MA.SKILLS:
        for a in ab.split(", "):
            by_ability.setdefault(a, []).append((he, en))
    sample = '<div class="gen">' + "".join(
        f"<div><h3>מיומנויות {MA.ABILITY_NAMES[a]}</h3><ul class=\"skills\">"
        + "".join(f'<li><a href="#{skill_id(en)}">{he}</a></li>' for he, en in sorted(by_ability[a])) + "</ul></div>"
        for a in ["Str", "Int", "Wis", "Dex", "Con", "Cha"]) + "</div>"
    rules_ = note(REF_NOTE) + rules(MA.SKILL_RULES)
    slots = (table(["דרגה", "1", "5", "9", "13", "17", "21", "25", "29", "33"],
                   [["חריצים חדשים", "4*", "1", "1", "1", "1", "1", "1", "1", "1"]], "rolltbl")
             + note("* בלי הבונוס לתבונה גבוהה. דמויי אדם:")
             + table(["גזע", "חריצים"], [[a, rich(b)] for a, b in MA.DEMI_SLOTS], "rolltbl"))
    desc = '<dl class="rules">' + "".join(
        f'<dt id="{skill_id(en)}">{he}<span class="lv">{" / ".join(MA.ABILITY_NAMES[a] for a in ab.split(", "))}'
        f' · <span class="en-name">{en}</span></span></dt><dd>{rich(t)}</dd>'
        for en, he, ab, t in sorted(MA.SKILLS, key=lambda s: s[1])) + "</dl>"
    languages = (notes([MA.LANGUAGES]) + "<h3 id=\"vessels\">ניווט כלי תחבורה: סוגי כלי השייט</h3>"
                 + table(["סוג", "כלים בקטגוריה"], [list(r) for r in MA.VESSELS], "rolltbl"))
    return [("rules", "חריצים וגלגול מיומנות", rules_),
            ("slots", "רכישת חריצי מיומנות", slots),
            ("sample", "מיומנויות לדוגמה", sample + note("אמנות – לפי בחירת השחקן, תבונה או חוכמה. שה״מ "
                                                         "והשחקנים יכולים להוסיף מיומנויות; שה״מ קובע את התכונה.")),
            ("skills", "תיאורי המיומנויות", desc),
            ("languages", "שפות וכלי שייט", languages),
            ("dm", "מיומנויות ושה״מ", rules(MA.SKILL_DM))]


# ---------------------------------------------------------------- chapter 16: treasure; chapter 10: experience

TREASURE_PAGE, TREASURE_TITLE = "ref/treasure.html", "סוגי אוצר וערכים"
TREASURE_LEAD = ("חלוקת אוצר, טבלאות סוגי האוצר (במאורות ונישא), ערכים ממוצעים, מטבעות, אבני חן, תכשיטים, "
                 "אוצר מיוחד, ופדיית אוצר בכסף.")
XP_PAGE, XP_TITLE = "ref/experience.html", "ניסיון"
XP_LEAD = ("חמש הדרכים לצבור נקודות ניסיון, טבלת נקודות הניסיון למפלצות, אוצר, קצב העלייה בדרגות, נקודות פגיעה "
           "מרביות, שבילים לאלמוות ויצירת דמויות מדרגה גבוהה.")
CH10 = "פרק 10 · ניסיון"
HEB_START = re.compile(r"^[א-ת]")


def amount(s):
    """A treasure amount: arithmetic (×, +, brackets) left to right as one piece, a trailing Hebrew word after it."""
    if HEB_START.match(s):
        return rich(s)
    m = re.match(r"^(.*?)(\s+[א-ת][א-ת׳״ ,]+.*)?$", s)
    head, tail = m.group(1), m.group(2) or ""
    head = ltr(dice_in(head)) if re.search(r"[×+(]", head) else rich(head)
    return head + (" " + rich(tail.strip()) if tail else "")


def tcell(v):
    if v is None:
        return '<span class="nil">אין</span>'
    if isinstance(v, tuple):
        return f'{ltr(f"{v[0]}%")} {amount(v[1])}'
    return amount(v)


def type_tables(types, coins_head):
    letters = list(types)
    coins = table(["סוג"] + TR.COINS, [[f'<b id="tt-{t}">{t}</b>'] + [tcell(v) for v in types[t][0]]
                                     for t in letters], "rolltbl ttypes")
    extras = table(["סוג"] + TR.EXTRAS, [[f"<b>{t}</b>"] + [tcell(v) for v in types[t][1]] for t in letters],
                   "rolltbl ttypes")
    return f"<h3>חלק 1: {coins_head}</h3>{coins}<h3>חלק 2: אבני חן, תכשיטים, אוצר מיוחד וחפצי קסם</h3>{extras}"


def treasure_sections():
    choosing = (rules(TR.CHOOSING) + "<h3>טבלת חלוקה אקראית של אוצר</h3>" + steps(TR.CHECKLIST)
                + f'<p class="note"><b>דוגמה:</b> {rich(TR.EXAMPLE)}</p>')
    lair = (note(f'לגלגול אוצר מסוג מסוים – <a href="{TROLL_PAGE[4:]}">{TROLL_TITLE}</a>.')
            + type_tables(TR.LAIR, "מטבעות (באלפים)") + notes([TR.TYPES_NOTE]))
    carried = (type_tables(TR.CARRIED, "מטבעות (פיסות ליחיד)")
               + note("סכום בלי אחוז – תמיד נמצא. סוגים P עד V נמצאים על כל יחיד, לא במאורה."))
    half = (len(TR.AVERAGE) + 1) // 2
    average = ('<div class="gen">' + "".join(
        "<div>" + table(["סוג", "ערך ממוצע (פ״ז)"], [[f'<a href="#tt-{t}">{t}</a>', num(v)] for t, v in part],
                        "rolltbl narrow") + "</div>"
        for part in (TR.AVERAGE[:half], TR.AVERAGE[half:])) + "</div>" + note(TR.AVERAGE_NOTE))
    gems = (rules(TR.GEM_RULES) + "<h3>טבלת הערכים לאבני חן</h3>"
            + table([D100, "ערך (פ״ז)", "דוגמאות"], [[ltr(r), fix(v), e] for r, v, e in TR.GEMS], "rolltbl")
            + notes(TR.GEM_SPECIAL)
            + "<h3>טבלת הגדלים והאיכויות המשתנים לאבני חן</h3>"
            + '<div class="gen"><div>'
            + table([dice("1ק10"), "התאמה"], [[ltr(r), k] for r, k in TR.VARIABLE_KIND],
                    "rolltbl narrow")
            + "</div><div>"
            + table([dice("1ק10"), "גודל", "איכות", "ערך האבן"],
                    [[ltr(r), a, b, rich(c)] for r, a, b, c in TR.VARIABLE], "rolltbl")
            + "</div></div>" + rules(TR.VARIABLE_RULES))
    half = (len(TR.JEWELRY_VALUE) + 1) // 2
    # one 1ק100 table in two columns: one button for both (ROLL_JS looks at every row of the next element)
    value = roll_button(*roll_die(D100, [r for r, _, _ in TR.JEWELRY_VALUE])) + '<div class="gen">' + "".join(
        "<div>" + table([D100, "ערך (פ״ז)", "עומס (מט׳)"], [[ltr(r), v, e] for r, v, e in part], "rolltbl") + "</div>"
        for part in (TR.JEWELRY_VALUE[:half], TR.JEWELRY_VALUE[half:])) + "</div>"
    kinds = table([dice("1ק10")] + [f"{ltr(rng)} פ״ז<br>({name})" for name, rng, _ in TR.JEWELRY_TYPES],
                  [[str(i + 1)] + [col[2][i][0] for col in TR.JEWELRY_TYPES] for i in range(10)], "rolltbl")
    defs = '<div class="gen">' + "".join(
        f"<div><h3>{name}</h3>" + rules(items) + "</div>" for name, _, items in TR.JEWELRY_TYPES) + "</div>"
    jewelry = (rules(TR.JEWELRY_RULES) + "<h3>טבלת ערכי תכשיטים</h3>" + value
               + "<h3>טבלת סוגי תכשיטים</h3>" + kinds + "<h3>הגדרות תכשיטים</h3>" + defs)
    special = (rules(TR.SPECIAL_RULES) + "<h3>טבלת הערכים לאוצר מיוחד</h3>"
               + table([D100, "פריט", "עומס (מט׳)", "ערך (פ״ז)"],
                       [r if r[0] == "group" else [ltr(r[0]), r[1], amount(r[2]), amount(r[3])]
                        for r in TR.SPECIAL], "rolltbl")
               + notes(TR.SPECIAL_NOTES))
    magic = note('כשיוצאים חפצי קסם מגלגלים <a href="magic-items.html#rules">בטבלה הראשית לחפצי קסם</a>, ואחר כך '
                 'בטבלת המשנה של הסוג. שם גם הכללים: זיהוי בניסוי, שימוש, טווח ומשך, בידוד וחפצים מקוללים; '
                 'הנשק והשריון – <a href="magic-weapons.html">בדף הנשק הקסום</a>.')
    return [("dividing", "חלוקת האוצר", note(REF_NOTE) + rules(TR.DIVIDING)),
            ("choosing", "בחירת אוצרות", choosing),
            ("lair", "טבלת סוגי האוצר: אוצר במאורות", lair),
            ("carried", "טבלת סוגי האוצר: אוצר נישא", carried),
            ("average", "ערכי אוצר ממוצעים", average),
            ("coins", "מטבעות", rules(TR.COINS_RULES)),
            ("gems", "אבני חן", gems),
            ("jewelry", "תכשיטים", jewelry),
            ("special", "אוצר מיוחד", special),
            ("magic", "חפצי קסם", magic),
            ("cashing", "פדיית אוצר", rules(TR.CASHING))]


def step_list(items):
    """(title, text or list) as a numbered list: bold title, then the text or bullets."""
    def body(v):
        return ('<ul class="bullets">' + "".join(f"<li>{rich(i)}</li>" for i in v) + "</ul>"
                if isinstance(v, list) else " – " + rich(v))
    return '<ol class="steps">' + "".join(f"<li><b>{t}</b>{body(x)}</li>" for t, x in items) + "</ol>"


def experience_sections():
    X = XP
    ways = (note(REF_NOTE) + '<ol class="steps">' + "".join(
        f'<li><a href="#{a}">{w}</a></li>'
        for w, a in zip(X.WAYS, ["role-playing", "goals", "monsters", "treasure", "exceptional"])) + "</ol>"
        + notes([X.WAYS_NOTE]))
    monsters = (notes([X.DEFEAT]) + steps(X.MONSTER_STEPS) + "<h3>מפלצת שאינה מופיעה בפרק 14</h3>"
                + steps(X.UNLISTED_STEPS) + "<h3>כוכביות ויכולות מיוחדות</h3>" + rules(X.ASTERISKS))
    half = len(X.XP_TABLE) // 2
    xp_table = ('<div class="gen">' + "".join(
        "<div>" + table(["קוביות הפגיעה", "ערך נק״נ בסיסי", "בונוס לכוכבית"],
                        [[re.sub(r"\d+\+", lambda m: ltr(m.group(0)), h), num(b), num(s)] for h, b, s in part], "rolltbl") + "</div>"
        for part in (X.XP_TABLE[:half], X.XP_TABLE[half:])) + "</div>"
        + notes([X.XP_TABLE_NOTE]) + rules(X.MODIFYING))
    treasure = rules(X.TREASURE) + note(f'הטבלאות: <a href="treasure.html">סוגי אוצר וערכים</a>.')
    max_hp = (rules(X.MAX_HP_RULES)
              + "<h3>טבלת נקודות הפגיעה המרביות (בני אדם)</h3>"
              + table(["סוג", "גלגולי הקוביות", "בונוס כושר", "דרגה 15", "דרגה 25", "דרגה 36"],
                      [[c] + [num(v) for v in r] for c, *r in X.MAX_HP_HUMANS], "rolltbl")
              + "<h3>טבלת נקודות הפגיעה המרביות (דמויי אדם)</h3>"
              + table(["סוג", "גלגולי הקוביות", "בונוס כושר", "דרגות 10–12", "סכום מרבי כולל"],
                      [[c, num(d), num(b), ltr(x), num(t)] for c, d, b, x, t in X.MAX_HP_DEMI], "rolltbl")
              + notes(X.MAX_HP_NOTES))
    high = (steps(X.HIGH_WHEN) + notes([X.HIGH_WARNING]) + "<h3>הצעדים</h3>" + step_list(X.HIGH_STEPS))
    magic = (rules(X.MAGIC_BUY) + "<h3>טבלת טווחי המחירים עבור פריטי קסם</h3>"
             + table(["פריט", "מחיר (פ״ז)"], [[a, ltr(b)] for a, b in X.MAGIC_PRICES], "rolltbl narrow")
             + notes([X.MAGIC_PRICES_NOTE]))
    return [("ways", "דרכים לצבירת ניסיון", ways),
            ("role-playing", "ניסיון ממשחק תפקידים", rules(X.ROLE_PLAYING)),
            ("goals", "ניסיון מהשגת מטרות", notes([X.GOALS])),
            ("monsters", "ניסיון ממפלצות", monsters),
            ("xp-table", "טבלת נקודות ניסיון למפלצות", xp_table),
            ("treasure", "ניסיון מאוצר", treasure),
            ("exceptional", "ניסיון ממעשים יוצאי דופן", rules(X.EXCEPTIONAL)),
            ("rate", "קצב צבירת הניסיון", rules(X.RATE)),
            ("max-hp", "נקודות פגיעה מרביות", max_hp),
            ("immortality", "שבילים לאלמוות", rules(X.IMMORTAL)),
            ("high-level", "יצירת ד״שים מדרגה גבוהה", high),
            ("magic-equipment", "ציוד קסום לדמות חדשה", magic),
            ("extras", "ספר לחשים, שכירים וחיילים", rules(X.HIGH_EXTRA))]


# ---------------------------------------------------------------- chapter 6: movement; chapter 11: NPCs

MOVE_PAGE, MOVE_TITLE = "ref/movement.html", "תנועה"
MOVE_LEAD = ("זמן משחק, מרחקים בפנים ובחוץ, מהירות רגילה, היתקלות וריצה, תשישות, מסעות ביבשה, איבוד הדרך ומזון, "
             "שחייה וטביעה, ספינות ומזג אוויר, ומסע באוויר.")
CH6 = "פרק 6 · תנועה"
NPC_PAGE, NPC_TITLE = "ref/npcs.html", "מלווים, שכירי חרב ומומחים"
NPC_LEAD = ("שכירת מלווים, טבלת תגובת המלווה, מוראל, אוצר וניסיון של מלווים, טבלת שכירי החרב, והמומחים: מה הם "
            "עושים, כמה הם עולים ואילו מיומנויות יש להם.")
CH11 = "פרק 11 · דמויות בלא שחקן"


def km(miles):
    """Miles per day in km, as the Hebrew edition rounds them (× 1.6 to the nearest 5)."""
    return int(round(miles * 1.609 / 5) * 5)


def movement_sections():
    V = MV
    time = (note(REF_NOTE) + rules(V.TIME) + "<h3>טבלת מדידת זמן המשחק</h3>"
            + table(["מידה", "שווה", "מה נמדד כך"], [[a, fix(b), c] for a, b, c in V.TIME_TABLE], "rolltbl"))
    enc = table(["עומס (מט׳)", "מהירות רגילה<br>(מ׳ לתור)", "מהירות היתקלות<br>(מ׳ לסיבוב)",
                 "מהירות ריצה<br>(מ׳ לסיבוב)"],
                [[fix(e), str(a), str(b), str(c)] for e, a, b, c in E.MOVEMENT], "rolltbl narrow")
    moving = (rules(V.MOVEMENT) + "<h3>טבלת מהירות תנועת הדמות והעומס</h3>" + enc
              + note('מה שוקל כמה – <a href="equipment.html">בדף הציוד</a>.'))
    land = (rules(V.OVERLAND) + "<h3>טבלת השפעות הסביבה על התנועה</h3>"
            + table(["סביבה", "תנועה"], [[a, rich(b)] for a, b in V.TERRAIN], "rolltbl narrow") + notes([V.TERRAIN_NOTE])
            + "<h3>טבלת מהירויות התנועה לפי הסביבה (ק״מ ליום)</h3>"
            + table(["סוג מסע", "שביל", "שטח פתוח", "גבעות", "הרים", "מדבר"],
                    [[a] + [str(km(m)) for m in ms] for a, ms in V.TRAVEL], "rolltbl")
            + notes(V.TRAVEL_NOTES) + rules(V.TRAVEL_RULES))
    water = (rules(V.SWIMMING) + "<h3>ספינות</h3>" + rules(V.SHIPS)
             + "<h3>טבלת ההשפעות על התנועה במים (אפשרית)</h3>"
             + notes(["חוק אפשרי: מגלגלים ⟦2ק6⟧ בתחילת כל יום של מסע במים."])
             + table([dice("2ק6"), "מזג האוויר", "השפעה"], [[ltr(r), w, rich(e)] for r, w, e in V.WATER], "rolltbl")
             + notes([V.WATER_NOTE]))
    return [("time", "זמן", time),
            ("distance", "מרחקים, מפות ומיניאטורות", rules(V.DISTANCE)),
            ("movement", "מהירות התנועה", moving),
            ("land", "תנועה ביבשה", land),
            ("water", "תנועה במים ובאוויר", water)]


def npc_sections():
    N = NPC
    retainers = (note(REF_NOTE) + rules(N.RETAINERS) + "<h3>שכירת מלווים</h3>" + steps(N.HIRING)
                 + "<h3>טבלת תגובת המלווה</h3>"
                 + table([dice("2ק6"), "תגובת המלווה"], [[ltr(r), t] for r, t in N.REACTION], "rolltbl narrow")
                 + notes(N.REACTION_NOTES) + rules(N.RETAINER_RULES)
                 + note('מספר המלווים והמוראל שלהם: <a href="creation.html#charisma">טבלת התאמות הכריזמה</a>.')
                 + note(f'תוספת שלנו: <a href="{RT_PAGE[4:]}">{RT_TITLE}</a> נותן מלווה שלם לפי מקצוע ודרגה, '
                        'עם כרטיס להדפסה.'))
    def pay(v):
        return '<span class="nil">–</span>' if v is None else ltr(v)
    mercs = (rules(N.MERCENARY_RULES) + "<h3>טבלת שכירי החרב</h3>"
             + notes(["כולם בדרגה 1, עם הציוד המינימלי שבסוגריים. פ״ז לחודש; כפול בזמן מלחמה."])
             + table(["סוג שכיר החרב"] + N.MERCENARY_HEAD, [[a] + [pay(v) for v in vs] for a, *vs in N.MERCENARIES],
                     "rolltbl"))
    specialists = (rules(N.SPECIALIST_RULES) + "<h3>טבלת מומחים</h3>"
                   + table(["מומחה", "פ״ז לחודש", "מה עושה", "מיומנויות כלליות"],
                           [[f"<b>{a}</b>", fix(b), rich(c), d] for a, b, c, d in N.SPECIALISTS], "rolltbl")
                   + notes(N.SPECIALIST_NOTES)
                   + note(N.STRONGHOLD.replace("בדף הדומיניון", '<a href="../sheets/dominion.html">בדף הדומיניון</a>')))
    return [("retainers", "מלווים", retainers),
            ("mercenaries", "שכירי חרב", mercs),
            ("specialists", "מומחים", specialists)]


# ---------------------------------------------------------------- chapter 12: strongholds (pp. 134-139)
STRONG_PAGE, STRONG_TITLE = "ref/strongholds.html", "בניית מבצרים"
STRONG_LEAD = ("מי מקבל רשות לבנות מבצר ואיך, מבצר עצמאי וטבלת תגובות השליט, תארי אצולה ומלוכה, תהליך הבנייה וטבלת "
               "הביצורים, המלווים שמגיעים למבצר לפי סוג הדמות, וסגל המבצר: שרתים, איכרים, יועצים ופקידים.")
CH12 = "פרק 12 · מבצרים ושליטה"


def dims(text):
    """rich(), with sizes such as '7 × 1.5 × 30' kept left to right as written."""
    return rich(re.sub(r"(\d[\d.,]*(?: × \d[\d.,]*)+)", r"⟦\1⟧", text))


def stronghold_sections():
    S = SH
    authorities = (note(REF_NOTE) + f"<p>{rich(S.INTRO)}</p>" + rules(S.AUTHORITIES)
                   + h3("independent", "מבצרים עצמאיים") + rules(S.INDEPENDENT)
                   + h3("reactions", "טבלת תגובות השליט")
                   + notes(["אחוז הסיכוי שהשליט הקרוב יגיב, לפי התואר שהד״ש לקח (שורה) ותואר השליט הקרוב (טור)."])
                   + table(["התואר שנלקח"] + S.REACTION_COLS,
                           [[t] + [ltr(f"{v}%") for v in vs] for t, vs in S.REACTIONS], "rolltbl",
                           [""] + ["n"] * len(S.REACTION_COLS)))
    titles = (rules(S.TITLE_RULES) + h3("nobles", "תארי אצולה")
              + table(["תואר", "הדומיניון", "איך משיגים", "רשאי למנות"], [list(r) for r in S.NOBLES], "rolltbl")
              + notes([S.NOBLES_NOTE]) + h3("royals", "תארי מלוכה") + rules(S.ROYALS)
              + h3("address", "צורות פנייה")
              + table(["למי", "פונים"], [[a, f"\"{b}\""] for a, b in S.ADDRESS], "rolltbl narrow")
              + notes([S.ADDRESS_NOTE]))
    construction = steps(S.CONSTRUCTION) + h3("plans", "תכניות, עלויות וזמן") + rules(S.PLANS)
    forts = (rules(S.TABLE_NOTES) + h3("fortifications", "טבלת הביצורים")
             + table(["פריט הביצור", "מחיר (פ״ז)", "דרג״ש", "נק״פ", "ד״ק+", "תיאור"],
                     [[a, ltr(b), ltr(c), ltr(d), ltr(e), dims(f)] for a, b, c, d, e, f in S.FORTIFICATIONS],
                     "rolltbl wide", ["", "n", "n", "n", "n", ""])
             + h3("finishing", "פרטים אחרים")
             + table(["פרט", "מחיר (פ״ז)", "נק״פ", "תיאור"],
                     [("group", a) if b is None else [a, rich(b) if "×" in b or "כמו" in b else ltr(b), ltr(c), dims(d)]
                      for a, b, c, d in S.FINISHING], "rolltbl", ["", "n", "n", ""])
             + notes(S.FOOTNOTES) + h3("details", "הערות על פרטי המבנה")
             + '<dl class="rules">' + "".join(f"<dt>{k}</dt><dd>{dims(v)}</dd>" for k, v in S.DETAILS) + "</dl>")
    retainers = rules(S.RETAINERS) + note('שכר שכירי חרב ומומחים – <a href="npcs.html">בדף המלווים</a>.')
    staff = (rules(S.STAFF_RULES) + h3("advisors", "יועצים ופקידים")
             + table(["תפקיד", "פ״ז לחודש", "מה עושה", "כפוף ל"],
                     [[f'{a} <span class="sub" lang="en" dir="ltr">{b}</span>', ltr(c), rich(d), e]
                      for a, b, c, d, e in S.ADVISORS], "rolltbl wide", ["", "n", "", ""])
             + notes(["כשלא נאמר אחרת – 5 פ״ז לחודש."])
             + h3("special", "משרות מיוחדות") + rules(S.SPECIAL)
             + h3("after", "לאחר שנבנה המבצר") + rules(S.AFTER)
             + note('הכנסות הדומיניון, האוכלוסייה ורמת האמון (עמ׳ 139–142) – <a href="../sheets/dominion.html">'
                    'בדף הדומיניון</a>, שמחשב אותם.'))
    return [("authorities", "התמודדות עם השלטונות", authorities),
            ("titles", "תארים", titles),
            ("construction", "תהליך הבנייה", construction),
            ("fortifications-table", "טבלת הביצורים", forts),
            ("retainers", "מלווי המבצר", retainers),
            ("staff", "סגל המבצר", staff)]


# ---------------------------------------------------------------- chapter 13: DM procedures (pp. 143-151)
PROC_PAGE, PROC_TITLE = "ref/procedures.html", "בדיקות, מצבים מיוחדים ונהלים"
PROC_LEAD = ("בדיקות תכונה, טיפוס, דלתות, האזנה ויכולות הגנב; עיוורון, שיתוק, הימום, שינה, נפילה ורעב; מהירות "
             "כפולה, הקסמת איש, אנטי־קסם ונזק לפריטי קסם; הזדקנות, שינוי נטייה ופרישה; השרידים הקדושים של "
             "החמולות; וניהול המשחק.")
CH13 = "פרק 13 · הוראות לשליט המבוך"
SPELL_LINKS = {"haste": ("spells-magic-user.html#s-haste", "האצה"),
               "charm": ("spells-magic-user.html#s-charm-person", "הקסמת איש"),
               "knock": ("spells-magic-user.html#s-knock", "פריצה")}


def h3(hid, text):
    return f'<h3 id="{hid}">{text}</h3>'


def procedure_sections():
    P = PR
    checks = (note(REF_NOTE) + h3("ability-check", "בדיקות תכונה") + rules(P.ABILITY_CHECK)
              + h3("climbing", "טיפוס") + rules(P.CLIMBING)
              + h3("doors", "דלתות") + rules(P.DOORS)
              + h3("listening", "האזנה") + rules(P.LISTENING)
              + h3("thief-abilities", "יכולות הגנב") + rules(P.THIEF)
              + note('האחוזים לפי דרגה – <a href="thief.html">בדף הגנב</a>.'))
    summary = table(["מצב", "גלגולי התקפה", "דירוג שריון", "גלגולי הצלה", "תנועה"],
                    [[rich(c) for c in r] for r in P.CONDITIONS_SUMMARY], "rolltbl")
    conds = "".join(h3("c-" + cid, name) + '<ul class="bullets">' + "".join(f"<li>{rich(t)}</li>" for t in items)
                    + "</ul>" for cid, name, items in P.CONDITIONS)
    starve = (h3("c-starvation", "רעב והתייבשות") + rules(P.STARVATION)
              + table(["לדמות", "איבוד נק״פ"], [[a, dice(b) + " ליום"] for a, b in P.STARVE_LOSS], "rolltbl narrow")
              + "<h4>טבלת רעב</h4>"
              + table(["נק״פ שאבדו ברעב", "חייב לנוח (ליום)", "קצב התנועה", "עונש לגלגולי ההתקפה"],
                      [[ltr(a), b, rich(c), rich(d)] for a, b, c, d in P.STARVE_EFFECTS], "rolltbl")
              + notes([P.STARVE_NOTE]))
    conditions = (notes(["סיכום. ⟦+4⟧ לדירוג השריון פירושו גרוע יותר (5 נעשה 9)."]) + summary + conds + starve)
    magic = (h3("haste", "מהירות כפולה (לחש האצה ודומיו)") + steps(P.HASTE)
             + h3("charm", "הקסמת איש") + rules(P.CHARM)
             + "<h4>טבלת משך ההקסמה (מתי גלגול הצלה חדש)</h4>"
             + table(["תבונה", "גלגול הצלה אחרי"], [[ltr(a), b] for a, b in P.CHARM_TABLE], "rolltbl narrow")
             + note("הלחשים: " + ", ".join(f'<a href="{h}">{t}</a>' for h, t in SPELL_LINKS.values()) + ".")
             + h3("anti-magic", "אנטי־קסם") + rules(P.ANTI_MAGIC)
             + h3("item-damage", "נזק לפריטי קסם") + rules(P.ITEM_DAMAGE))
    character = (h3("aging", "הזדקנות") + rules(P.AGING)
                 + "<h4>גיל מרבי מומלץ</h4>"
                 + table(["גזע", "גיל מרבי", "או בגלגול"], [[a, ltr(b), rich("⟦" + c + "⟧")] for a, b, c in P.MAX_AGE],
                         "rolltbl narrow")
                 + h3("alignment", "שינויי נטייה") + rules(P.ALIGNMENT)
                 + h3("creating", "יצירת דמויות וכמה דמויות") + rules(P.CREATING)
                 + h3("spell-choice", "בחירת הלחשים של הקוסם") + rules(P.SPELL_CHOICE)
                 + h3("retiring", "דמויות פורשות ודמויות ממערכה אחרת") + rules(P.RETIRING))
    relics = rules(P.RELICS)
    running = rules(P.RUNNING) + h3("records", "ניהול רישומים") + rules(P.RECORDS)
    return [("checks", "בדיקות בזמן ההרפתקה", checks),
            ("conditions", "תנאי דמות מיוחדים", conditions),
            ("magic", "קסם: מהירות, הקסמה, אנטי־קסם ונזק לפריטים", magic),
            ("character", "הדמות לאורך זמן", character),
            ("relics", "השרידים הקדושים של החמולות", relics),
            ("running", "ניהול המשחק", running)]


CSS = """
:root { color-scheme:light; --ink:#1b1b1b; --muted:#5f5f5f; --paper:#fdfdfb; --line:#dcdcd6; --rule:#1b1b1b; --accent:#7b2a1c; --hover:#f3f2ee; --band:#f6f5f1; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  color-scheme:dark; --ink:#ececea; --muted:#a3a3a0; --paper:#141414; --line:#323230; --rule:#8a8a86; --accent:#e0937c; --hover:#1d1d1c; --band:#1a1a19;
} }
:root[data-theme="dark"] { color-scheme:dark; --ink:#ececea; --muted:#a3a3a0; --paper:#141414; --line:#323230; --rule:#8a8a86; --accent:#e0937c; --hover:#1d1d1c; --band:#1a1a19; }
* { box-sizing:border-box; }
html { scroll-padding-top:1rem; }
body { margin:0; background:var(--paper); color:var(--ink); font-family:Assistant, "Segoe UI", Arial, sans-serif; line-height:1.55; font-size:1.02rem; }
a { color:var(--accent); }
.num-ltr { direction:ltr; unicode-bidi:isolate; }
.dice { direction:rtl; unicode-bidi:isolate; white-space:nowrap; }
.layout { display:grid; grid-template-columns:15rem minmax(0, 1fr); gap:3rem; max-width:76rem; margin:0 auto; padding:2.6rem 1.25rem 4rem; }
.toc { position:sticky; top:1.4rem; align-self:start; max-height:calc(100vh - 2.8rem); overflow:auto; font-size:.95rem;
  padding-inline-end:1.4rem; border-inline-end:1px solid var(--line);
  scrollbar-width:thin; scrollbar-color:transparent transparent; scrollbar-gutter:stable; }
.toc:hover, .toc:focus-within { scrollbar-color:var(--line) transparent; }
.toc::-webkit-scrollbar { width:6px; }
.toc::-webkit-scrollbar-thumb { background:transparent; border-radius:3px; }
.toc:hover::-webkit-scrollbar-thumb { background:var(--line); }
.toc .back { display:inline-block; font-weight:700; text-decoration:none; margin-bottom:1.4rem; }
.toc .back:hover { text-decoration:underline; }
.toc h2 { font-size:.78rem; letter-spacing:.06em; color:var(--muted); font-weight:700; margin:1.1rem 0 .35rem; }
.toc ol { list-style:none; margin:0; padding:0; }
.toc details.folder { margin:1.1rem 0 0; border-bottom:1px solid var(--line); padding-bottom:.35rem; }
.toc details.folder summary { list-style:none; cursor:pointer; display:flex; align-items:center; gap:.45rem; }
.toc details.folder summary::-webkit-details-marker { display:none; }
.toc details.folder summary::before { content:""; width:.42rem; height:.42rem; border:solid var(--muted);
  border-width:0 0 1.5px 1.5px; transform:rotate(45deg); transition:transform .15s; margin-top:-.1rem; }
.toc details.folder[open] summary::before { transform:rotate(-45deg); margin-top:-.3rem; }
.toc details.folder summary h2 { margin:0; color:var(--ink); }
.toc details.folder summary:hover h2, .toc details.folder summary:hover::before { color:var(--accent); border-color:var(--accent); }
.toc details.folder ol { margin-top:.3rem; }
.toc details.folder h3 { font-size:.78rem; letter-spacing:.06em; color:var(--muted); font-weight:700; margin:.9rem 0 .2rem; }
.toc li a { display:block; color:var(--ink); text-decoration:none; padding:.16rem 0; }
.toc li a:hover { color:var(--accent); }
.toc li a[aria-current="page"] { color:var(--accent); font-weight:800; }
.toc ol.here { margin:.1rem 0 .4rem; padding-inline-start:.8rem; border-inline-start:1.5px solid var(--line); }
.toc ol.here a { color:var(--muted); font-size:.9rem; padding:.1rem 0; }
.toc ol.here a:hover { color:var(--accent); }
main { min-width:0; max-width:56rem; }
/* "In this page": the page's sections on the left, only where the screen has room for a third column */
.onpage { display:none; }
@media (min-width:84rem) {
  .layout.has-onpage { grid-template-columns:15rem minmax(0, 1fr) 11rem; gap:2.5rem; max-width:92rem; }
  .onpage { display:block; position:sticky; top:1.4rem; align-self:start; max-height:calc(100vh - 2.8rem); overflow:auto;
    font-size:.9rem; padding-inline-start:1.2rem; border-inline-start:1px solid var(--line); scrollbar-width:thin; }
  .onpage h2 { font-size:.78rem; letter-spacing:.06em; color:var(--muted); font-weight:700; margin:0 0 .45rem; }
  .onpage ol { list-style:none; margin:0; padding:0; }
  .onpage a { display:block; color:var(--muted); text-decoration:none; padding:.18rem 0; line-height:1.35; }
  .onpage a:hover { color:var(--accent); }
  .onpage a.on { color:var(--accent); font-weight:700; }
  .layout.has-onpage .toc ol.here { display:none; }   /* the same list stays in the right menu on smaller screens */
}
header { border-bottom:4px solid var(--rule); padding-bottom:1rem; margin-bottom:.6rem; }
header::after { content:""; display:block; clear:both; }
.gmap { margin:.4rem 0 0; }
.gmap img { display:block; width:100%; height:auto; border:1px solid var(--line); }
.gmap figcaption { color:var(--muted); font-size:.85rem; margin-top:.4rem; line-height:1.5; }
.kw-wrap { position:relative; }
.kw-wrap svg { position:absolute; inset:0; width:100%; height:100%; }
.kw-wrap path { fill:transparent; transition:fill .15s; }
.kw-wrap a:hover path, .kw-wrap a:focus path { fill:rgba(123,42,28,.28); }
.kw-wrap a:focus { outline:none; }
.kw-wrap a:focus-visible path { stroke:var(--accent); stroke-width:.6; }
.cover { float:left; width:8.5rem; margin:0 1.4rem .4rem 0; }
.cover img { display:block; width:100%; height:auto; border:1px solid var(--line); }
@media (max-width:600px) { .cover { width:5.5rem; margin-inline-start:.9rem; } }
/* public-domain spot art (data/art.py): ink blends into the paper; line art is inverted in dark mode */
.art { float:left; width:var(--w); margin:0 1.6rem .6rem 0; }
.art img { display:block; width:100%; height:auto; mix-blend-mode:multiply; }
.art figcaption { color:var(--muted); font-size:.78rem; line-height:1.4; margin-top:.35rem; }
.art figcaption a { color:inherit; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .art img { mix-blend-mode:normal; }
  :root:not([data-theme="light"]) .art.line img { filter:invert(.93); mix-blend-mode:screen; } }
:root[data-theme="dark"] .art img { mix-blend-mode:normal; }
:root[data-theme="dark"] .art.line img { filter:invert(.93); mix-blend-mode:screen; }
@media (max-width:600px) { .art { width:calc(var(--w) * .56); margin:0 .9rem .4rem 0; } .art figcaption { display:none; } }
@media print { .art img { mix-blend-mode:normal; filter:none !important; } }
.eyebrow { color:var(--accent); font-weight:700; font-size:.9rem; margin:0 0 .3rem; }
h1 { font-weight:800; font-size:clamp(2.1rem, 6vw, 3.1rem); line-height:1.05; margin:0 0 .7rem; }
h1 .en { white-space:nowrap; font-weight:400; font-size:1rem; color:var(--muted); margin-inline-start:.6rem; direction:ltr; unicode-bidi:isolate; }
.lead { color:var(--muted); font-size:1.08rem; max-width:42rem; margin:0; }
section { margin-top:2.4rem; }
section > h2 { font-weight:800; font-size:1.35rem; margin:0 0 .6rem; padding-bottom:.3rem; border-bottom:1.5px solid var(--rule); }
h3 { font-size:1.1rem; font-weight:800; margin:1.3rem 0 .2rem; }
h3 .sub { font-weight:400; color:var(--muted); font-size:.92rem; margin-inline-start:.4rem; }
.facts { display:grid; grid-template-columns:minmax(8rem, 11rem) 1fr; margin:0; }
.facts dt, .facts dd { margin:0; padding:.42rem 0; border-bottom:1px solid var(--line); }
.facts dt { font-weight:700; padding-inline-end:1rem; }
.facts dt .lv { display:block; font-weight:400; color:var(--muted); font-size:.85rem; }
.bullets { margin:0; padding-inline-start:1.1rem; display:grid; gap:.4rem; }
.bullets li::marker { color:var(--accent); }
.note { color:var(--muted); font-size:.92rem; margin:.6rem 0 0; max-width:48rem; }
dl.rules dd p.more { margin:.5rem 0 0; }
.note b { color:var(--ink); }
.cap { color:var(--muted); font-size:.88rem; margin:0 0 .2rem; }
.tbl { overflow-x:auto; margin:.3rem 0 0; }
table { border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums; font-size:.95rem; }
th { text-align:start; font-weight:700; vertical-align:bottom; padding:.35rem .45rem; border-bottom:1.5px solid var(--rule); line-height:1.2; }
td { padding:.24rem .45rem; border-bottom:1px solid var(--line); vertical-align:top; }
th.n, td.n { text-align:center; white-space:nowrap; }
tbody tr:hover td { background:var(--hover); }
tr.group th { font-weight:800; font-size:1rem; color:var(--accent); padding-top:1rem; border-bottom:1px solid var(--line); }
tr.rank td { color:var(--muted); }
tr.rank td:nth-child(2) { color:var(--ink); font-weight:700; }
.sp { display:inline-block; min-width:1.2em; }
table.levels td.n:first-child { font-weight:700; }
table.narrow { width:auto; min-width:22rem; }
table.wide { min-width:44rem; }
table.turn td, table.turn th { padding-inline:.3rem; }
table.compare td:first-child a { font-weight:800; font-size:1.05rem; text-decoration:none; }
table.compare td:first-child a:hover { text-decoration:underline; }
table.weapons td:last-child { white-space:nowrap; }
.sub { font-weight:400; color:var(--muted); font-size:.85em; }
.nw { white-space:nowrap; }
.legend { display:grid; grid-template-columns:2.2rem 1fr; gap:.15rem .4rem; margin:.8rem 0 0; font-size:.92rem; color:var(--muted); max-width:48rem; }
.legend dt { font-weight:800; color:var(--ink); margin:0; }
.legend dd { margin:0; }
.spell-index { display:grid; grid-template-columns:repeat(auto-fill, minmax(11.5rem, 1fr)); gap:.2rem 1.6rem; margin-top:.4rem; }
.spell-index h3 { font-size:.95rem; margin:.9rem 0 .25rem; padding-bottom:.15rem; border-bottom:1px solid var(--line); }
.spell-index h3 a { color:var(--accent); text-decoration:none; }
.spell-index ol { list-style:none; margin:0; padding:0; font-size:.95rem; }
.spell-index li a { color:var(--ink); text-decoration:none; }
.spell-index li a:hover { color:var(--accent); text-decoration:underline; }
.spell { padding:.75rem 0 .8rem; border-bottom:1px solid var(--line); max-width:48rem; }
.spell h3 { margin:0; font-size:1.12rem; }
.spell h3 .sub { margin-inline-start:.35rem; }
.spell .rev { font-size:.8rem; font-weight:700; color:var(--accent); margin-inline-start:.5rem; }
.spell .meta { display:flex; flex-wrap:wrap; gap:.1rem 1.4rem; color:var(--muted); font-size:.9rem; margin:.1rem 0 .3rem; }
.spell p { margin:0 0 .35rem; }
.spell p:last-child { margin-bottom:0; }
.spell .reverse b { color:var(--accent); margin-inline-end:.3rem; }
.spell .tbl { margin:.2rem 0 .5rem; }
.spell-tbl { width:auto; min-width:16rem; }
.spell:target h3 { color:var(--accent); }
.monster { padding:.9rem 0 1rem; border-bottom:1px solid var(--line); max-width:52rem; }
.monster h3 { margin:0 0 .35rem; font-size:1.15rem; display:flex; flex-wrap:wrap; align-items:baseline; gap:0 .4rem; }
.monster h3 .pg { margin-inline-start:auto; font-weight:400; font-size:.82rem; color:var(--muted); }
.monster:target h3 { color:var(--accent); }
.monster p { margin:.45rem 0 0; }
.stats { display:grid; grid-template-columns:repeat(auto-fill, minmax(15rem, 1fr)); gap:0 1.4rem; margin:0; font-size:.93rem; }
.stats div { display:flex; gap:.6rem; border-bottom:1px solid var(--line); padding:.14rem 0; }
.stats dt { color:var(--muted); min-width:6.6rem; flex:none; }
.stats dd { margin:0; }
table.mstats { font-size:.9rem; }
table.mstats th:not(:first-child) { color:var(--accent); }
table.mstats td:first-child { white-space:nowrap; width:7rem; }
table.mstats td:first-child b { font-weight:400; color:var(--muted); }
table.mstats + .tbl, .tbl + .tbl { margin-top:.6rem; }
@media (max-width:38rem) { table.mstats td:not(:first-child) { min-width:7.5rem; } }
.rules { display:grid; grid-template-columns:max-content 1fr; gap:.3rem 1rem; margin:.4rem 0 1rem; max-width:52rem; font-size:.95rem; }
.rules dt { font-weight:700; margin:0; }
.rules dd { margin:0; }
.rolls { list-style:none; margin:.3rem 0 1rem; padding:0; columns:13rem; column-gap:1.6rem; font-size:.93rem; }
.cols { list-style:none; margin:.3rem 0 1rem; padding:0; columns:10rem; column-gap:1.6rem; font-size:.93rem; }
.cols li { break-inside:avoid; padding:.08rem 0; }
.rolls li { break-inside:avoid; display:flex; gap:.6rem; padding:.08rem 0; }
.rolls .roll { color:var(--muted); min-width:3.2rem; flex:none; font-variant-numeric:tabular-nums; }
.rolls a { color:var(--ink); text-decoration:none; }
.rolls a:hover { color:var(--accent); text-decoration:underline; }
.rolls .code { color:var(--muted); }
.gen { display:grid; grid-template-columns:repeat(auto-fit, minmax(16rem, 1fr)); gap:0 1.6rem; align-items:start; }
table.rolltbl, table.desc { font-size:.92rem; }
table.byhd { font-size:.88rem; }
table.byhd td:nth-child(2), table.byhd td:nth-child(3), table.byhd td:nth-child(7) { white-space:nowrap; }
table.byhd td:first-child { min-width:9rem; }
table.byhd td:nth-child(4), table.byhd td:nth-child(5) { min-width:7rem; }
.hd-index { line-height:1.9; }
table.rolltbl td .num-ltr { white-space:nowrap; }
.roll-ctl { margin:.5rem 0 .3rem; display:flex; flex-wrap:wrap; align-items:baseline; gap:.3rem .8rem; }
.roll-ctl button { font:inherit; font-size:.95rem; font-weight:700; color:var(--paper); background:var(--accent);
  border:1px solid var(--accent); padding:.25rem .9rem; cursor:pointer; }
.roll-ctl button:hover, .roll-ctl button:focus-visible { background:var(--ink); border-color:var(--ink); }
.roll-out b { color:var(--accent); }
table tr.rolled td { background:var(--band); }
table tr.rolled td:first-child { box-shadow:inset -3px 0 0 var(--accent); color:var(--accent); font-weight:700; }
.rolls li.rolled { background:var(--band); box-shadow:inset -3px 0 0 var(--accent); }
.rolls li.rolled .roll { color:var(--accent); font-weight:700; }
@media print { .roll-ctl { display:none; } table tr.rolled td, .rolls li.rolled { background:none; box-shadow:none; } }
table.ttypes td { white-space:nowrap; }
table.ttypes td:last-child { white-space:normal; min-width:9rem; }
table.ttypes .nil { color:var(--muted); }
table.desc td.r { white-space:nowrap; color:var(--muted); width:3.6rem; }
table.desc td.pg { color:var(--muted); width:2.4rem; }
table.desc .sub { display:block; font-size:.8rem; color:var(--muted); font-weight:400; }
table.desc tr:target td { background:var(--band); }
table.desc tr:target b { color:var(--accent); }
.formula { margin:.4rem 0 .2rem; padding:.55rem .9rem; border-inline-start:3px solid var(--accent); background:var(--band); font-weight:700; max-width:48rem; }
.example { margin:.7rem 0 1rem; max-width:52rem; font-size:.95rem; }
.example b { color:var(--accent); }
table.tactics td.c { white-space:nowrap; }
.tac { display:inline-flex; gap:.3em; }
.tac i { font-style:normal; color:var(--muted, #888); }
.pair { display:flex; flex-wrap:wrap; gap:0 2rem; align-items:flex-start; }
.steps { margin:.4rem 0 1rem; padding-inline-start:1.4rem; display:grid; gap:.35rem; max-width:52rem; font-size:.95rem; }
.steps li::marker { color:var(--accent); font-weight:700; }
table.wild { font-size:.88rem; }
table.wild th:not(:first-child), table.wild td:not(:first-child) { min-width:4.6rem; }
table.wild td:first-child, table.atk td:first-child { color:var(--muted); white-space:nowrap; }
table.wild a, #dungeon table a { color:var(--ink); text-decoration:none; }
table.wild a:hover, #dungeon table a:hover { color:var(--accent); text-decoration:underline; }
table.atk { font-size:.84rem; }
table.atk th, table.atk td { padding:.2rem .3rem; text-align:center; white-space:nowrap; }
table.atk th:first-child, table.atk td:first-child { text-align:start; position:sticky; inset-inline-start:0; background:var(--paper); }
table.atk + .tbl, .tbl + .tbl { margin-top:.6rem; }
table.mastery { font-size:.9rem; }
table.mastery tr.group th { text-align:start; font-weight:400; padding-top:.9rem; }
table.mastery tr.group th b { font-size:1.02rem; }
table.mastery td:first-child { color:var(--muted); width:2.6rem; }
table.mastery .ps { display:block; white-space:nowrap; }
table.mastery .def { white-space:nowrap; }
.star { color:var(--accent); font-size:.8em; }
ul.skills { list-style:none; margin:.2rem 0 0; padding:0; columns:2; column-gap:1rem; }
ul.skills li { padding:.1rem 0; break-inside:avoid; }
.rules dt .lv { display:block; font-weight:400; color:var(--muted); font-size:.82rem; }
.rules dt .en-name { direction:ltr; unicode-bidi:isolate; }
h3[id^="sub"] { scroll-margin-top:1rem; }
@media (max-width:38rem) { .rules { grid-template-columns:1fr; gap:0 0; } .rules dd { margin-bottom:.4rem; }
  table.desc td:nth-child(3) { min-width:13rem; } }
.toc .brand { display:block; color:var(--ink); text-decoration:none; font-weight:800; font-size:1.15rem; line-height:1.15; }
.toc .brand span { display:block; color:var(--muted); font-weight:400; font-size:.8rem; }
.toc .brand:hover { color:var(--accent); }
.search { margin:1rem 0 .4rem; }
.search input { width:100%; font:inherit; font-size:.95rem; color:var(--ink); background:var(--paper); border:0;
  border-bottom:1.5px solid var(--rule); padding:.35rem .1rem; border-radius:0; }
.search input:focus { outline:none; border-bottom-color:var(--accent); }
.search input::placeholder { color:var(--muted); }
.results { list-style:none; margin:.4rem 0 0; padding:0; }
.results li a { display:block; padding:.4rem .3rem; border-bottom:1px solid var(--line); color:var(--ink); text-decoration:none; }
.results li a:hover, .results li a.on { background:var(--hover); }
.results .t { font-weight:700; }
.results .k { display:block; color:var(--muted); font-size:.78rem; }
.results .x { display:block; color:var(--muted); font-size:.84rem; line-height:1.35; margin-top:.1rem; }
.results mark { background:none; color:var(--accent); font-weight:700; }
.results .none { color:var(--muted); font-size:.9rem; padding:.4rem 0; }
.searching .menu { display:none; }
section:target > h2, h3:target { color:var(--accent); }
.list { list-style:none; margin:0; padding:0; }
.item { display:grid; grid-template-columns:10rem 1fr auto; gap:.25rem 1.4rem; align-items:baseline;
  padding:.9rem .2rem; border-bottom:1px solid var(--line); color:inherit; text-decoration:none; }
.item:hover, .item:focus-visible { background:var(--hover); outline:none; }
.item:focus-visible { box-shadow:inset 0 0 0 2px var(--accent); }
/* a character sheet row holds two links (book THAC0 and ascending AC), so the row itself is not a link */
.item.sheet:hover { background:none; }
.item.sheet a.name { color:inherit; text-decoration:none; }
.item.sheet .go { display:flex; flex-wrap:wrap; gap:.3rem 1.3rem; justify-content:flex-end; }
.item.sheet .go a { color:var(--accent); text-decoration:none; border-bottom:1px solid transparent; }
.item.sheet a:hover, .item.sheet a:focus-visible { border-bottom-color:var(--accent); outline:none; }
.item .name { font-weight:800; font-size:1.3rem; line-height:1.15; }
.item .name .en { display:block; font-weight:400; font-size:.78rem; color:var(--muted); direction:ltr; unicode-bidi:isolate; text-align:right; }
.item .desc { margin:0; }
.item .meta { grid-column:2; margin:0; color:var(--muted); font-size:.88rem; }
.item .meta b { color:var(--ink); font-weight:600; }
.item .go { grid-row:1 / span 2; grid-column:3; align-self:center; color:var(--accent); font-weight:700; white-space:nowrap; font-size:.92rem; }
.howto { margin-top:1.2rem; }
.howto h3 { margin-top:0; }
.howto ol { margin:0; padding-inline-start:1.2rem; color:var(--muted); display:grid; gap:.2rem; }
.howto b { color:var(--ink); }
footer { color:var(--muted); font-size:.85rem; margin-top:3rem; border-top:1px solid var(--line); padding-top:.8rem; }
footer a { color:var(--accent); }
footer .disclaimer { margin:.5rem 0 0; font-size:.8rem; }
footer .offline { margin:.5rem 0 0; }
.icon-btn { display:none; }
.bar { display:flex; align-items:flex-start; gap:.2rem; }
.bar .brand { flex:1; }
.theme-btn { display:inline-grid; place-items:center; width:2.2rem; height:2.2rem; padding:0; border:0; background:none;
  color:var(--muted); cursor:pointer; flex:none; }
.theme-btn:hover, .theme-btn:focus-visible { color:var(--accent); outline:none; }
.theme-btn:focus-visible { box-shadow:inset 0 0 0 1.5px var(--accent); }
.theme-btn .i-sun, :root[data-theme="dark"] .theme-btn .i-moon { display:none; }
:root[data-theme="dark"] .theme-btn .i-sun { display:block; }
/* text size (FONT_JS): the root size scales every rem on the page */
:root[data-font="1"] { font-size:115%; }
:root[data-font="2"] { font-size:130%; }
.font-btn span { font-weight:800; font-size:1.15rem; line-height:1; }
.font-btn small { font-size:.7em; margin-inline-end:.05em; }
:root[data-font] .font-btn { color:var(--accent); }/* laptops (often 800-1000 CSS px wide with display scaling): keep the sidebar, a little narrower */
@media (max-width:64rem) { .layout { grid-template-columns:12.5rem minmax(0, 1fr); gap:1.75rem; } }
@media (max-width:46rem) {
  .layout { grid-template-columns:minmax(0, 1fr); gap:1.4rem; padding-top:0; }
  .toc { position:sticky; top:0; z-index:10; max-height:none; overflow:visible; background:var(--paper);
    margin:0 -1.25rem; padding:.55rem 1.25rem; border-inline-end:0; border-bottom:1px solid var(--line); }
  .bar { align-items:center; }
  .theme-btn { width:2.6rem; height:2.6rem; color:var(--ink); }
  .bar .brand { flex:1; font-size:1.05rem; }
  .bar .brand span { font-size:.74rem; }
  .bar .brand { white-space:nowrap; min-width:0; overflow:hidden; text-overflow:ellipsis; }
  :root[data-font] .bar .brand span { display:none; }  /* larger text: no room for the subtitle beside four buttons */
  :root[data-font="1"] .bar .brand { font-size:calc(1.05rem / 1.15); }  /* the site name keeps its normal size */
  :root[data-font="2"] .bar .brand { font-size:calc(1.05rem / 1.3); }
  :root[data-font="2"] .bar .theme-btn, :root[data-font="2"] .bar .icon-btn { width:2.15rem; }
  .icon-btn { display:inline-grid; place-items:center; width:2.6rem; height:2.6rem; padding:0; border:0;
    background:none; color:var(--ink); cursor:pointer; }
  .icon-btn:hover, .icon-btn:focus-visible { color:var(--accent); outline:none; }
  .icon-btn:focus-visible { box-shadow:inset 0 0 0 1.5px var(--accent); }
  .menu-btn .i-close, .toc.open .menu-btn .i-menu { display:none; }
  .toc.open .menu-btn .i-close { display:block; }
  .toc.open .search-btn { visibility:hidden; }
  .drawer { display:none; }
  /* align-self:start (from the grid) would size a fixed grid child to its content, so set the height outright */
  .toc.open { position:fixed; inset:0; align-self:stretch; height:100vh; height:100dvh; margin:0; overflow-y:auto;
    -webkit-overflow-scrolling:touch; border:0; overscroll-behavior:contain; }
  .toc.open .bar { border-bottom:1.5px solid var(--rule); padding-bottom:.55rem; }
  .toc.open .drawer { display:block; padding-bottom:3rem; }
  .toc li a { padding:.42rem 0; font-size:1.05rem; }
  .toc ol.here a { font-size:.95rem; padding:.3rem 0; }
  .toc h2 { margin-top:1.3rem; }
  body.locked { overflow:hidden; }
  header { padding-top:.4rem; }
}
@media (max-width:38rem) {
  .item { grid-template-columns:1fr auto; gap:.2rem 1rem; }
  .item .name { grid-column:1; }
  .item .go { grid-row:1; grid-column:2; align-self:baseline; }
  .item .desc, .item .meta { grid-column:1 / -1; }
  .item.sheet .go { grid-row:auto; grid-column:1 / -1; justify-content:flex-start; }
}
@media (max-width:34rem) {
  .facts { grid-template-columns:1fr; }
  .facts dt { border-bottom:0; padding-bottom:0; }
  table.narrow { min-width:0; width:100%; }
}
/* thief skill points (thiefpoints.js) */
table.tp-alloc { border-collapse:collapse; font-size:.9rem; }
table.tp-alloc th, table.tp-alloc td { border-bottom:1px solid var(--line); padding:.2rem .25rem; text-align:center; }
table.tp-alloc thead th { font-size:.78rem; line-height:1.2; vertical-align:bottom; }
table.tp-alloc input { width:3.2em; font:inherit; color:var(--ink); background:var(--paper); border:1px solid var(--line);
  border-radius:0; padding:.1rem .2rem; text-align:center; }
table.tp-alloc input:focus { outline:none; border-color:var(--accent); }
#tp .bad { color:var(--accent); border-color:var(--accent); font-weight:800; }
#tp .muted { color:var(--muted); }
/* Encumbrance calculator (encumbrance.js) */
.enc-wide { flex:1 1 16rem; }
.enc-wide select, .enc-wide input { width:100%; }
.npc-ctl input { font:inherit; font-size:.95rem; color:var(--ink); background:var(--paper); border:1px solid var(--rule);
  border-radius:0; padding:.3rem .5rem; }
.npc-ctl input[type=number] { width:5.5em; }
.npc-ctl input:focus, .npc-ctl select:focus { outline:none; border-color:var(--accent); }
table.enc-items input, table.enc-coins input { font:inherit; color:var(--ink); background:var(--paper);
  border:1px solid var(--line); border-radius:0; padding:.1rem .3rem; width:5em; }
table.enc-items input.enc-n { width:100%; min-width:10rem; }
table.enc-items input:focus, table.enc-coins input:focus { outline:none; border-color:var(--accent); }
table.enc-items .enc-note { display:block; color:var(--muted); font-size:.82rem; }
table.enc-items td.enc-cn, table.enc-coins td:last-child { font-weight:700; }
table.enc-items tr.worn td.enc-cn { color:var(--muted); font-weight:400; text-decoration:line-through; }
button.enc-x { font:inherit; color:var(--muted); background:none; border:0; cursor:pointer; padding:.1rem .4rem; }
button.enc-x:hover, button.enc-x:focus-visible { color:var(--accent); }
.enc-big { font-size:1.5rem; color:var(--accent); }
.enc-sum .muted, #enc-t-next .muted { color:var(--muted); }
#enc-bands tr.on td { background:var(--hover); font-weight:800; box-shadow:inset 0 -1.5px 0 var(--accent); }
#enc-msg:empty { display:none; }
@media (max-width:560px) {
  table.enc-items th, table.enc-items td { padding-inline:.15rem; }
  table.enc-items input { width:3.4em; padding-inline:.15rem; }
  table.enc-items input.enc-n { min-width:6.5rem; }
  table.enc-items th { font-size:.78rem; }
}
@media print { .enc-lists, .enc-lists + .note, #add, button.enc-x { display:none; } }
/* Character creation wizard (wizard.js) */
.wz-dice { letter-spacing:.15em; }
.wz-dice s { color:var(--muted); }
td.wz-move { white-space:nowrap; }
td.wz-move button, table.wz-cls button, table.wz-adj button { font:inherit; font-size:.9rem; color:var(--ink);
  background:var(--paper); border:1px solid var(--rule); border-radius:0; padding:.15rem .55rem; cursor:pointer; }
td.wz-move button:disabled, table.wz-adj button:disabled { color:var(--muted); border-color:var(--line); cursor:default; }
table.wz-cls button[aria-pressed="true"] { background:var(--accent); border-color:var(--accent); color:var(--paper); }
table.wz-cls tr.on td { background:var(--hover); box-shadow:inset 0 -1.5px 0 var(--accent); }
table.wz-cls tr.off td, .muted { color:var(--muted); }
table.wz-adj tr.prime td:first-child { font-weight:700; }
.wz-warn, tr.bad td { color:var(--accent); font-weight:700; }
.wz-big { font-size:1.6rem; font-weight:800; margin:.1rem 0; }
.wz-big .muted { font-size:1rem; font-weight:400; }
label.wz-check { display:flex; gap:.4rem; align-items:center; margin:.3rem 0; }
#wz-shop-msg:empty, #wz-done:empty { display:none; }
.wz-card { border:1.5px solid var(--rule); padding:.8rem 1rem; }
.wz-card header h3 { margin:0; font-size:1.4rem; }
.wz-card header p { margin:.1rem 0 .5rem; color:var(--muted); }
.wz-cols { display:grid; grid-template-columns:auto 1fr; gap:1.2rem; align-items:start; }
.wz-cols table { margin-bottom:.5rem; }
.wz-card h4 { margin:.6rem 0 .2rem; }
.wz-gear { columns:2; margin:0; padding-inline-start:1.2rem; }
.wz-card p { margin:.3rem 0; }
.wz-log { margin:0; padding-inline-start:1.4rem; font-size:.9rem; }
.wz-log li { padding:.15rem 0; border-bottom:1px solid var(--line); }
@media (max-width:640px) { .wz-cols { grid-template-columns:1fr; } .wz-gear { columns:1; } }
@media print {
  html.wz-printing body > :not(.layout), html.wz-printing .layout > :not(main), html.wz-printing main > :not(#card),
  html.wz-printing #card > h2 { display:none !important; }
  html.wz-printing .wz-card { border:0; padding:0; }
}
/* Retainer generator (retainers.js) */
button.rt-re { font:inherit; font-size:.9rem; color:var(--muted); background:none; border:0; padding:0 .2rem;
  cursor:pointer; vertical-align:baseline; }
button.rt-re:hover, button.rt-re:focus-visible { color:var(--accent); }
.wz-card header h3 button.rt-re { font-size:1rem; }
ul.rt-notes { margin:.3rem 0; padding-inline-start:1.2rem; font-size:.92rem; }
#rt-msg:empty { display:none; }
#rt-offer p { margin:.3rem 0; }
@media print {
  html.rt-printing body > :not(.layout), html.rt-printing .layout > :not(main), html.rt-printing main > :not(#card),
  html.rt-printing #card > h2, button.rt-re { display:none !important; }
  html.rt-printing .wz-card { border:0; padding:0; }
}
/* House rules (houserules.js) */
.hr-list { list-style:none; margin:.3rem 0 .6rem; padding:0; columns:2 16rem; }
.hr-list li { display:flex; gap:.5rem; align-items:center; padding:.15rem 0; break-inside:avoid; }
.hr-pick { display:inline-flex; gap:.4rem; align-items:center; font-size:.9rem; color:var(--muted); font-weight:700;
  cursor:pointer; }
section > .hr-pick { margin:0 0 .5rem; }
.hr-pick input, #hr-only { accent-color:var(--accent); width:1.05rem; height:1.05rem; margin:0; }
section.hr-off > :not(h2):not(.hr-pick) { opacity:.4; }
section.hr-off > h2 { color:var(--muted); text-decoration:line-through; text-decoration-thickness:1px; }
body.hr-only section.hr-off, body.hr-only .onpage li.hr-off, body.hr-only .menu li.hr-off { display:none; }
@media print { #choose, section > .hr-pick, section.hr-off, .onpage li.hr-off { display:none; } }
/* Treasure roller (treasureroll.js) */
.tr-letters { margin:.4rem 0 .8rem; display:grid; gap:.35rem; }
.tr-row { display:flex; flex-wrap:wrap; gap:.3rem; align-items:center; }
.tr-letters .tr-lab { font-size:.85rem; color:var(--muted); font-weight:700; width:3.6rem; }
.tr-letters button { font:inherit; font-weight:700; min-width:2.3rem; padding:.3rem .5rem; color:var(--ink);
  background:var(--paper); border:1px solid var(--rule); border-radius:0; cursor:pointer; }
.tr-letters button:hover { background:var(--hover); }
.tr-letters button[aria-pressed="true"] { background:var(--accent); border-color:var(--accent); color:var(--paper); }
.npc-ctl label.tr-check { display:flex; gap:.4rem; align-items:center; font-weight:400; color:var(--ink); }
.tr-res { margin-top:1rem; }
.tr-head { font-size:1.4rem; margin:0; }
.tr-sub { color:var(--muted); font-weight:400; font-size:.9rem; }
.tr-total { margin:.2rem 0 .6rem; }
.tr-res h4 { margin:1.1rem 0 .3rem; font-size:1rem; }
.tr-nil { color:var(--muted); }
.tr-magic { margin:0; padding-inline-start:1.4rem; }
.tr-magic li { padding:.3rem 0; border-bottom:1px solid var(--line); }
.tr-magic li.cursed { box-shadow:inset 2px 0 0 var(--accent); }
.tr-kind { color:var(--muted); }
.tr-notes { display:block; color:var(--muted); font-size:.9rem; }
@media print { .tr-letters, .tr-letters + .npc-ctl, .tr-letters + .npc-ctl + .note, #history { display:none; } }
/* Encounter roller (encounterroll.js) */
.er-where { display:flex; gap:0; margin:.4rem 0 .6rem; }
.er-where button { font:inherit; font-weight:700; padding:.3rem 1rem; color:var(--ink); background:var(--paper);
  border:1px solid var(--rule); border-radius:0; cursor:pointer; }
.er-where button + button { border-inline-start:0; }
.er-where button:hover { background:var(--hover); }
.er-where button[aria-pressed="true"] { background:var(--accent); border-color:var(--accent); color:var(--paper); }
.npc-ctl label[hidden] { display:none; }
.er-res .tr-total { color:var(--muted); font-size:.9rem; }
.er-res .facts { margin-bottom:.8rem; }
.er-react { margin:0; padding-inline-start:1.2rem; }
.er-end { margin:.2rem 0 0; font-weight:700; }
.er-again { margin-top:.4rem; }
.er-sum { margin-top:.5rem; }
.er-sum summary { cursor:pointer; color:var(--accent); }
.er-sum p { margin:.3rem 0 0; }
@media print { .er-where, .er-where + .npc-ctl, .er-where + .npc-ctl + .note, .er-again, #history { display:none; } }
/* Known World calendar (calendar.js) */
.cal-date { font-size:1.6rem; font-weight:800; margin:.2rem 0 0; }
.cal-sub { color:var(--muted); margin:.1rem 0 .4rem; }
.cal-w:empty, .cal-eff:empty, .cal-warn:empty, .cal-notices:empty { display:none; }
.cal-notices { margin:.4rem 0; padding:.4rem 1.2rem; border-inline-start:2px solid var(--accent); background:var(--band); }
.cal-notices li { margin:.15rem 0; }
.cal-mhead { display:flex; justify-content:space-between; align-items:center; gap:.6rem; margin-top:.4rem; }
.cal-mhead h3 { margin:0; text-align:center; }
.cal-mhead > div { text-align:center; }
.cal-mhead button { font:inherit; font-size:.9rem; color:var(--ink); background:var(--paper); border:1px solid var(--rule);
  border-radius:0; padding:.3rem .6rem; cursor:pointer; }
.cal-mhead button:hover { background:var(--hover); }
.cal-en { color:var(--muted); font-weight:400; font-size:.85rem; }
table.cal-grid { width:100%; table-layout:fixed; border-collapse:collapse; }
table.cal-grid th { font-size:.78rem; color:var(--muted); font-weight:700; padding:.2rem .1rem; text-align:center;
  overflow:hidden; text-overflow:ellipsis; }
table.cal-grid td { padding:0; border:1px solid var(--line); }
table.cal-grid button { display:grid; align-content:start; gap:.05rem; width:100%; min-height:4.2rem; font:inherit;
  text-align:start; color:var(--ink); background:var(--paper); border:0; padding:.25rem .3rem; cursor:pointer; }
table.cal-grid button:hover { background:var(--hover); }
table.cal-grid button.today { box-shadow:inset 0 0 0 2px var(--accent); }
table.cal-grid button[aria-pressed="true"] { background:var(--hover); box-shadow:inset 0 -3px 0 var(--accent); }
table.cal-grid button.today[aria-pressed="true"] { box-shadow:inset 0 0 0 2px var(--accent), inset 0 -3px 0 var(--accent); }
.cal-n { font-weight:800; }
button.hol .cal-n { color:var(--accent); }
.cal-wx { font-size:.78rem; }
.cal-mk { font-size:.7rem; color:var(--accent); }
.cal-day { margin-top:.6rem; padding-top:.4rem; border-top:1.5px solid var(--rule); }
.cal-day h3 { margin:.2rem 0; }
.cal-how { display:block; color:var(--muted); font-size:.85rem; }
.cal-note-l { display:grid; gap:.15rem; font-size:.85rem; color:var(--muted); font-weight:700; margin-top:.5rem; }
.cal-note-l textarea { font:inherit; font-size:1rem; font-weight:400; color:var(--ink); background:var(--paper);
  border:1px solid var(--rule); border-radius:0; padding:.35rem .5rem; resize:vertical; }
label.cal-hol { margin-top:.4rem; }
.cal-when { border-inline-start:2px solid transparent; padding-inline-start:.7rem; }
.cal-when.now { border-color:var(--accent); background:var(--band); }
.cal-events, .cal-log { list-style:none; margin:0; padding:0; }
.cal-events li, .cal-log li { padding:.35rem 0; border-bottom:1px solid var(--line); }
.cal-events li.now { box-shadow:inset 2px 0 0 var(--accent); padding-inline-start:.5rem; font-weight:700; }
.cal-events li.past { color:var(--muted); }
.cal-events .cal-none { color:var(--muted); }
.cal-em { display:inline-block; min-width:6.5rem; font-weight:700; }
.cal-events .cal-how { display:inline; margin-inline-start:.4rem; }
.cal-moon:empty, .cal-hday:empty { display:none; }
.cal-hday { margin:.2rem 0 .5rem; padding-inline-start:.6rem; border-inline-start:2px solid var(--accent); }
.cal-hday p { margin:.15rem 0; }
button.kh .cal-n { color:var(--accent); }
.cal-nat { margin:.2rem 0 .6rem; }
.cal-nat summary { cursor:pointer; color:var(--accent); font-weight:700; font-size:.9rem; }
#cal-nat-sum { color:var(--muted); font-weight:400; }
.cal-nats { display:flex; flex-wrap:wrap; gap:.3rem 1.1rem; margin-top:.4rem; }
.cal-hn { font-size:.7rem; font-weight:700; color:var(--accent); line-height:1.15; }
.cal-moon { margin:.2rem 0 .5rem; }
.cal-moon ul { margin:.2rem 0 0; padding-inline-start:1.2rem; }
svg.cal-ph { width:.85em; height:.85em; vertical-align:-.08em; margin-inline-end:.3em; }
svg.cal-ph circle { fill:none; stroke:currentColor; stroke-width:1.2; }
svg.cal-ph path { fill:currentColor; }
.cal-dis { color:var(--accent); font-weight:700; font-size:.85rem; }
.cal-kind { color:var(--muted); font-size:.85rem; }
.cal-warn { color:var(--accent); font-weight:700; }
.cal-text { display:block; white-space:pre-wrap; }
.cal-two { display:grid; grid-template-columns:1fr 1fr; gap:1rem; align-items:start; }
@media (max-width:560px) {
  .cal-two { grid-template-columns:1fr; }
  table.cal-grid th { font-size:.62rem; }
  table.cal-grid button { min-height:3.6rem; padding:.2rem .15rem; }
  .cal-wx { font-size:.66rem; }
  .cal-mk { font-size:.6rem; }
}
@media print { .cal-steps, .cal-steps ~ .npc-ctl, .cal-mhead button, #month .npc-tools, .cal-day .npc-ctl,
  #dominion .npc-ctl, #log .npc-ctl, .enc-x { display:none; } }
/* NPC generator (npcgen.js) */
.npc-ctl { display:flex; flex-wrap:wrap; gap:.6rem 1rem; align-items:end; margin:.4rem 0 .2rem; }
.npc-ctl label { display:grid; gap:.15rem; font-size:.85rem; color:var(--muted); font-weight:700; max-width:100%; min-width:0; }
.npc-ctl select { max-width:100%; min-width:0; }  /* a long option must not widen a phone page (larger text sizes) */
.npc-ctl select, .npc-ctl button { font:inherit; font-size:.95rem; color:var(--ink); background:var(--paper);
  border:1px solid var(--rule); border-radius:0; padding:.3rem .7rem; }
.npc-ctl button { cursor:pointer; }
.npc-ctl button:hover { background:var(--hover); }
.npc-ctl button.primary { background:var(--accent); border-color:var(--accent); color:var(--paper); font-weight:700; }
.npc { margin-top:1.4rem; }
.npc-name { font-size:1.6rem; margin:0; }
.npc-line { color:var(--muted); margin:.1rem 0 .6rem; }
.npc .facts { border-top:1.5px solid var(--rule); }
.npc-abil { display:inline-flex; flex-wrap:wrap; gap:.1rem 1rem; }
.rr { font:inherit; font-size:.9rem; line-height:1; color:var(--muted); background:none; border:0; padding:.1rem .35rem;
  margin-inline-start:.3rem; cursor:pointer; vertical-align:baseline; }
.rr:hover, .rr:focus-visible { color:var(--accent); }
.npc-secret summary { cursor:pointer; color:var(--accent); }
.npc-secret[open] summary { color:var(--muted); font-size:.85rem; }
.npc-secret p { margin:.2rem 0 0; }
.npc-list { list-style:none; margin:0; padding:0; }
.npc-list > li { border-bottom:1px solid var(--line); padding:.5rem 0; }
.npc-list summary { cursor:pointer; }
.npc-list summary .npc-line { display:inline; margin-inline-start:.5rem; font-size:.92rem; }
.npc-list .npc { margin-top:.4rem; }
.npc-list .npc > .npc-name, .npc-list .npc > .npc-line { display:none; }
.npc-tools { margin:.5rem 0 0; font-size:.9rem; }
button.link { font:inherit; color:var(--accent); background:none; border:0; padding:0; cursor:pointer; text-decoration:underline; }
.ag-wander { margin:0; padding-inline-start:1.4rem; }
.sh-items td:nth-child(2), .sh-items td:nth-child(3) { white-space:nowrap; }
/* Dungeon stocker (dungeon.js) */
.dg-rooms { list-style:none; margin:0; padding:0; }
.dg-room { border-bottom:1px solid var(--line); padding:.45rem 0; break-inside:avoid; }
.dg-room p { margin:.1rem 0; }
.dg-head { font-size:1.05rem; }
.dg-text { display:block; color:var(--muted); font-size:.9rem; }
.dg-dress { font-size:.9rem; font-style:italic; }
.dg-stats { display:inline; margin-inline-start:.4rem; }
.dg-stats summary { display:inline; cursor:pointer; color:var(--accent); font-size:.85rem; }
.dg-stats[open] { display:block; margin:.3rem 0; }
.dg-wh { margin:1.2rem 0 .3rem; }
@media print { #dg-out .rr, .dg-stats summary { display:none; } .dg-stats { display:block; margin:.3rem 0; } }
/* Tavern games (minigames.js) */
.mg { border-top:1.5px solid var(--rule); border-bottom:1px solid var(--line); padding:.6rem 0 .8rem; margin:1.2rem 0; }
.mg input { font:inherit; font-size:.95rem; color:var(--ink); background:var(--paper); border:1px solid var(--rule);
  border-radius:0; padding:.3rem .5rem; width:6rem; }
.mg button:disabled { opacity:.4; cursor:default; }
.mg-state { margin:.7rem 0; font-size:1.05rem; }
.mg-riddle { font-size:1.15rem; margin:.4rem 0; }
.mg-log { list-style:none; margin:.6rem 0 0; padding:0; font-size:.92rem; color:var(--muted); }
.mg-log li { margin:.15rem 0; }
@media print { .mg { display:none; } }
/* Settlement generator (settlement.js) */
.set-ul { margin:0; padding-inline-start:1.1rem; }
.set-ul li { margin:.1rem 0; }
.npc-secret.set-inline { display:inline; }
.npc-secret.set-inline summary { display:inline; font-size:.85rem; }
.npc-secret.set-inline[open] p { display:inline; margin-inline-start:.4rem; }
@media print {
  .npc-ctl, .npc-ctl + .note, .rr, .npc-tools { display:none; }
  .npc-secret summary { display:none; }
}
@media print {
  :root, :root[data-theme="dark"] { --ink:#000; --muted:#444; --paper:#fff; --line:#bbb; --rule:#000; --accent:#7b2a1c; --hover:transparent; }
  @page { size:A4; margin:14mm 12mm; }
  body { font-size:10pt; }
  .toc, .onpage, footer { display:none; }
  .layout { display:block; padding:0; max-width:none; }
  main { max-width:none; }
  .tbl { overflow:visible; }
  table { font-size:8.5pt; }
  td { padding:.1rem .3rem; }
  tr, .facts dd, .facts dt { break-inside:avoid; }
  section > h2, h3 { break-after:avoid; }
  a { color:inherit; text-decoration:none; }
}
"""


# ---------------------------------------------------------------- site: menu in book order, search, home page
# All paths below are from the site root; rel() turns them into links from a page in ref/ or in the root.

CLASS_LINKS = [("ref/classes.html", "במבט אחד")] + [("ref/" + c["file"], c["name"]) for c in CLASSES[:7]] + [
    ("ref/cleric.html#druid", "דרואיד"), ("ref/mystic.html", "מיסטיקן")]   # book order, druid p. 28 before mystic

# Character sheets (built by make_sheets.py), book order of the classes.
CHARACTER_SHEETS = [("sheets/cleric.html", "כוהן"), ("sheets/fighter.html", "לוחם"), ("sheets/magic-user.html", "קוסם"),
                    ("sheets/thief.html", "גנב"), ("sheets/dwarf.html", "גמד"), ("sheets/elf.html", "אלף"),
                    ("sheets/halfling.html", "זוטון"), ("sheets/druid.html", "דרואיד"), ("sheets/mystic.html", "מיסטיקן"),
                    # Classes from the Gazetteers (additions, built by make_sheets.GAZ_CLASSES).
                    ("sheets/dwarf-cleric.html", "גמד־כוהן · GAZ6"), ("sheets/halfling-master.html", "זוטון מאסטר · GAZ8"),
                    ("sheets/ethengar-shaman.html", "שאמאן אתנגרי · GAZ12"),
                    ("sheets/shadow-elf.html", "אלף צללים · GAZ13"),
                    ("sheets/shadow-elf-shaman.html", "שאמאן אלפי הצללים · GAZ13")]

# The tools at the table: calculators, generators and printable aids (all additions, not from the book). They are
# listed only here (not under their chapters: the owner's choice), shown as a folder at the top of the menu.
TOOLS = [(CAL_PAGE, CAL_TITLE), (EROLL_PAGE, EROLL_TITLE), (TROLL_PAGE, TROLL_TITLE), (NPCGEN_PAGE, NPCGEN_TITLE),
         (SETTLE_PAGE, SETTLE_TITLE), (AG_PAGE, AG_TITLE), (DG_PAGE, DG_TITLE),
         (SH_PAGE, SH_TITLE), (RT_PAGE, RT_TITLE), (MG_PAGE, MG_TITLE),
         ("sheets/monster-cards.html", "קלפי מפלצות"),
         ("sheets/referee-screen.html", "מסך שליט המבוך"), ("sheets/turn-tracker.html", "מעקב זמן במבוך"),
         ("sheets/army.html", "דף הצבא"), ("sheets/dominion.html", "דומיניון")]

# The players' tools (also additions, also only here), a folder of their own under the referee's.
PLAYER_TOOLS = [(WZ_PAGE, WZ_TITLE), (ENCCALC_PAGE, ENCCALC_TITLE), ("sheets/spell-cards.html", "קלפי לחשים")]
TOOLS_HEAD, PLAYER_TOOLS_HEAD, SHEETS_HEAD = "כלים למנחה", "כלים לשחקן", "דפי דמות"
# The Gazetteer summaries (additions), a folder at the bottom of the menu, after the extras (the owner's choice).
# (page, title, GAZ number); the number leads the menu label and the page eyebrow.
GAZ_LIST = [(GK_PAGE, GK_TITLE, 1), (GY_PAGE, GY_TITLE, 2), (GL_PAGE, GL_TITLE, 3), (GI_PAGE, GI_TITLE, 4),
            (GA_PAGE, GA_TITLE, 5), (GR_PAGE, GR_TITLE, 6), (GN_PAGE, GN_TITLE, 7), (GS_PAGE, GS_TITLE, 8),
            (GM_PAGE, GM_TITLE, 9), (GT_PAGE, GT_TITLE, 10),
            (GD_PAGE, GD_TITLE, 11), (GE_PAGE, GE_TITLE, 12), (GH_PAGE, GH_TITLE, 13)]
GAZ_HEAD = "רשומונים"


def gaz_code(n):
    return f'<span class="num-ltr" lang="en">GAZ{n}</span>'


GAZETTEERS = [(p, f"{gaz_code(n)} · {t}") for p, t, n in GAZ_LIST]
GAZ_EYEBROW = {p: f"{GAZ_HEAD} · {gaz_code(n)}" for p, _, n in GAZ_LIST}
# (id, heading, [(path, label)]); chapter names from the Hebrew edition's contents, pp. 2-3.
# The book's chapters, one folder in the menu with the chapters as subheadings (no folders inside folders).
BOOK_HEAD = "פרקי הספר"
BOOK = [
    ("ch1", "פרק 1 · צעדים ביצירת דמות", [(CREATE_PAGE, CREATE_TITLE)]),
    ("ch2", "פרק 2 · סוגי דמויות", CLASS_LINKS),
    ("ch3", "פרק 3 · לחשים", [("ref/" + p[0], p[1]) for p in SPELL_PAGES]),
    ("ch4", "פרק 4 · ציוד", [("ref/equipment.html", "ציוד ומחירים"), (WA_PAGE, WA_TITLE)]),
    ("ch5", CH5, [(MASTERY_PAGE, MASTERY_TITLE), (SKILLS_PAGE, SKILLS_TITLE)]),
    ("ch6", CH6, [(MOVE_PAGE, MOVE_TITLE)]),
    ("ch7", "פרק 7 · היתקלות והתחמקות", [(ENC_PAGE, ENC_TITLE)]),
    ("ch8", "פרק 8 · קרב", [(COMBAT_PAGE, COMBAT_TITLE)]),
    ("ch9", "פרק 9 · קרב המוני", [(WAR_PAGE, WAR_TITLE), (SIEGE_PAGE, SIEGE_TITLE)]),
    ("ch10", CH10, [(XP_PAGE, XP_TITLE)]),
    ("ch11", CH11, [(NPC_PAGE, NPC_TITLE)]),
    ("ch12", CH12, [(STRONG_PAGE, STRONG_TITLE)]),
    ("ch13", CH13, [(PROC_PAGE, PROC_TITLE)]),
    ("ch14", "פרק 14 · מפלצות", [(MRULES_PAGE, MRULES_TITLE), ("ref/monsters.html", "מפלצות"),
                                 (BYHD_PAGE, BYHD_TITLE), (VAR_PAGE, VAR_TITLE)]),
    ("ch16", "פרק 16 · אוצר", [(TREASURE_PAGE, TREASURE_TITLE), (ITEMS_PAGE, MI_TITLE),
                              (WEAPONS_PAGE, MW_TITLE), (MAKING_PAGE, MAKING_TITLE)]),
    ("ch17", CH17, [(CAMP_PAGE, CAMP_TITLE)]),
    ("ch18", CH18, [(PLANES_PAGE, PLANES_TITLE)]),
    ("ch19", "פרק 19 · חוקים משתנים", [(VR_PAGE, VR_TITLE)]),
    ("app1", APP1, [(WORLD_PAGE, WORLD_TITLE)]),
    ("app2", APP2, [(AD_PAGE, AD_TITLE)]),
]
# Every page sits in a folder (the owner's choice): closed unless the page shown is in it. A folder's items are
# (path, label) links or, in the book, (id, chapter heading, links) subgroups.
MENU = [
    ("tools", TOOLS_HEAD, TOOLS),
    ("player-tools", PLAYER_TOOLS_HEAD, PLAYER_TOOLS),
    # Two subheadings, as the chapters in the book folder: the book version and the ascending AC copies.
    ("sheets", SHEETS_HEAD, [("sheets-thac0", "THAC0 · כמו בספר", CHARACTER_SHEETS),
                             ("sheets-aac", "דרג״ש עולה",
                              [(p.replace(".html", "-aac.html"), n) for p, n in CHARACTER_SHEETS])]),
    ("book", BOOK_HEAD, BOOK),
    ("extras", EXTRAS, [(HR_PAGE, HR_TITLE), (AAC_PAGE, AAC_TITLE), (TO_PAGE, TO_TITLE), (ADV_PAGE, ADV_TITLE), (TI_PAGE, TI_TITLE)]),
    ("gazetteers", GAZ_HEAD, GAZETTEERS),
]


def rel(path, here):
    """A link to `path` (from the site root) from the page at `here` (also from the root)."""
    return path[len("ref/"):] if here.startswith("ref/") and path.startswith("ref/") else (
        "../" + path if here.startswith("ref/") else path)


def nav(here, sections):
    def item(path, label):
        cur = ' aria-current="page"' if path == here else ""
        sub = ""
        if path == here and sections:
            sub = '<ol class="here">' + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in sections) + "</ol>"
        return f'<li><a href="{rel(path, here)}"{cur}>{label}</a>{sub}</li>'
    def group(gid, head, items):
        if items and len(items[0]) == 3:
            body = "".join(f'<h3>{h}</h3><ol>{"".join(item(p, l) for p, l in links)}</ol>' for _, h, links in items)
            paths = [p for _, _, links in items for p, _ in links]
        else:
            body = f'<ol>{"".join(item(p, l) for p, l in items)}</ol>'
            paths = [p for p, _ in items]
        is_open = " open" if here in paths else ""
        return f'<details class="folder"{is_open}><summary><h2>{head}</h2></summary>{body}</details>'
    groups = "".join(group(*g) for g in MENU)
    root = "../" if here.startswith("ref/") else ""
    return f"""<nav class="toc" id="toc" aria-label="תוכן">
    <div class="bar">
      <a class="brand" href="{rel("index.html", here)}">אוגדן הכללים<span>ספר עזר ודפי רישום בעברית</span></a>
      <button class="theme-btn font-btn" type="button" aria-label="גודל הטקסט"><span aria-hidden="true"><small>א</small>א</span></button>
      <button class="theme-btn" type="button" aria-label="מעבר בין רקע בהיר לכהה">{ICON_SUN}{ICON_MOON}</button>
      <button class="icon-btn search-btn" type="button" aria-label="חיפוש">{ICON_SEARCH}</button>
      <button class="icon-btn menu-btn" type="button" aria-label="תפריט" aria-expanded="false" aria-controls="drawer">{ICON_MENU}{ICON_CLOSE}</button>
    </div>
    <div class="drawer" id="drawer">
      <div class="search" role="search">
        <input id="q" type="search" data-root="{root}" placeholder="חיפוש: לחש, מפלצת, נשק…" aria-label="חיפוש באתר" autocomplete="off" spellcheck="false">
        <ol id="results" class="results" hidden></ol>
      </div>
      <div class="menu">{groups}</div>
    </div>
  </nav>"""


_SVG = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" class="{}">{}</svg>'
ICON_MENU = _SVG.format("i-menu", '<path d="M4 7h16M4 12h16M4 17h16"/>')
ICON_CLOSE = _SVG.format("i-close", '<path d="M6 6l12 12M18 6L6 18"/>')
ICON_SUN = _SVG.format("i-sun", '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/>')
ICON_MOON = _SVG.format("i-moon", '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/>')
ICON_SEARCH = _SVG.format("i-search", '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>')


SEARCH_JS = (HERE / "search.js").read_text(encoding="utf-8")

# Light or dark: the reader's saved choice, else the system setting. Runs in <head> so the page never flashes.
# Also used by the sheets (make_sheets.document), where only the desk around the paper changes.
THEME_HEAD = ('<script>(function () { var t = null; try { t = localStorage.getItem("rc-sheets:theme"); } catch (e) {} '
              'if (t !== "light" && t !== "dark") t = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"; '
              'document.documentElement.setAttribute("data-theme", t); })();</script>')
# Text size (reference pages only; the A4 sheets scale with the screen): 0 normal, 1 larger, 2 largest, saved on the
# device. Everything on these pages is in rem, so the root size scales the whole page. Runs in <head>: no jump.
FONT_SIZES = ["רגיל", "גדול", "גדול מאוד"]
FONT_HEAD = ('<script>(function () { var f = null; try { f = localStorage.getItem("rc-sheets:font"); } catch (e) {} '
             'if (f === "1" || f === "2") document.documentElement.setAttribute("data-font", f); })();</script>')
FONT_JS = """<script>(function () {
  var btn = document.querySelector(".font-btn"), root = document.documentElement, names = %s;
  if (!btn) return;
  function cur() { return +(root.getAttribute("data-font") || 0); }
  function label() {
    btn.setAttribute("aria-label", "גודל הטקסט: " + names[cur()] + ". לחיצה מחליפה");
    btn.title = "גודל הטקסט: " + names[cur()];
  }
  btn.addEventListener("click", function () {
    var f = (cur() + 1) %% names.length;
    if (f) root.setAttribute("data-font", f); else root.removeAttribute("data-font");
    try { if (f) localStorage.setItem("rc-sheets:font", String(f)); else localStorage.removeItem("rc-sheets:font"); } catch (e) {}
    label();
  });
  label();
})();</script>""" % json.dumps(FONT_SIZES, ensure_ascii=False)
THEME_JS = """<script>(function () {
  var btn = document.querySelector(".theme-btn:not(.font-btn)"), root = document.documentElement;
  if (!btn) return;
  function label() {
    var dark = root.getAttribute("data-theme") === "dark";
    btn.setAttribute("aria-label", dark ? "מעבר לרקע בהיר" : "מעבר לרקע כהה");
    btn.title = btn.getAttribute("aria-label");
  }
  btn.addEventListener("click", function () {
    var t = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", t);
    try { localStorage.setItem("rc-sheets:theme", t); } catch (e) {}
    label();
  });
  label();
})();</script>"""

# Marks the section being read in the "in this page" list: the last one whose heading is above a third of the screen.
ONPAGE_JS = """<script>(function () {
  var links = [].slice.call(document.querySelectorAll(".onpage a"));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
  var tick = false;
  function mark() {
    tick = false;
    var cur = 0, line = innerHeight / 3;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= line) cur = i; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) cur = secs.length - 1;
    links.forEach(function (a, i) { a.classList.toggle("on", i === cur); });
  }
  addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(mark); } }, { passive: true });
  addEventListener("resize", mark);
  mark();
})();</script>"""


# Keeps the sidebar where it was: a clicked menu link remembers its height in the sidebar, and the next page scrolls
# its own sidebar so the current page's link sits at the same height (or a third down when arriving another way).
NAV_JS = """<script>(function () {
  var toc = document.getElementById("toc"), KEY = "rc-sheets:toc-offset";
  if (!toc) return;
  function scrolls() { return toc.scrollHeight > toc.clientHeight + 1 && getComputedStyle(toc).overflowY !== "visible"; }
  toc.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".menu a");
    if (!a || a.getAttribute("href").charAt(0) === "#") return;
    try { sessionStorage.setItem(KEY, String(a.getBoundingClientRect().top - toc.getBoundingClientRect().top)); } catch (err) {}
  });
  var cur = toc.querySelector('.menu a[aria-current="page"]');
  if (!cur || !scrolls()) return;
  var saved = null;
  try { saved = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (err) {}
  var top = cur.getBoundingClientRect().top - toc.getBoundingClientRect().top;
  if (saved !== null && !isNaN(+saved)) toc.scrollTop += top - +saved;
  else if (top < 0 || top > toc.clientHeight - 40) toc.scrollTop += top - toc.clientHeight / 3;
})();</script>"""


# The roll buttons of roll_button(): rolls the dice, writes the sum and marks the row whose first cell (a number or a
# range like 6–8) holds it. Added only to pages that have one.
ROLL_JS = """<script>(function () {
  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("button[data-roll]");
    if (!btn) return;
    var p = btn.getAttribute("data-roll").split(","), n = +p[0], sides = +p[1], dice = [], sum = 0;
    for (var i = 0; i < n; i++) { var d = 1 + Math.floor(Math.random() * sides); dice.push(d); sum += d; }
    var ctl = btn.closest(".roll-ctl"), out = ctl.querySelector(".roll-out"), box = ctl.nextElementSibling;
    var hit = null;
    function num(s) { var v = +s; return sides === 100 && v === 0 ? 100 : v; }   // 00 on 1ק100 is 100
    if (box) [].forEach.call(box.querySelectorAll("tbody tr, li"), function (row) {
      var c = row.cells ? row.cells[0] : row.querySelector(".roll");
      var m = c && c.tagName !== "TH" && (c.textContent || "").trim().match(/^(\\d+)(?:\\s*[\\u2013-]\\s*(\\d+))?$/);
      var on = !!m && sum >= num(m[1]) && sum <= num(m[2] || m[1]);
      row.classList.toggle("rolled", on);
      if (on) hit = row;
    });
    var name = "";
    if (hit && !hit.cells) name = hit.querySelector("a").outerHTML;   // a magic item list: link to the item
    else if (hit && hit.cells.length <= 4 && hit.cells[1] && /[\\u05d0-\\u05ea]/.test(hit.cells[1].textContent))
      name = hit.cells[1].textContent.trim().replace(/&/g, "&amp;").replace(/</g, "&lt;");
    out.innerHTML = 'יצא <b class="num-ltr">' + sum + "</b>"
      + (n > 1 ? ' (<span class="num-ltr">' + dice.join(" + ") + "</span>)" : "") + (name ? ": " + name : "");
    if (hit) {
      var r = hit.getBoundingClientRect();
      if (r.top < 0 || r.bottom > innerHeight) hit.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  });
})();</script>"""


# Shown by offline.register() once the service worker has kept the whole site on this device.
OFFLINE_LINE = ('<p class="offline" data-offline hidden>האתר שמור בדפדפן הזה: כל הדפים נפתחים גם בלי חיבור לרשת, '
                'גם מהטלפון ליד השולחן.</p>')


# The Hebrew edition's cover, small, to name the book (rendered from the PDF's first page; see README).
COVER = ('<figure class="cover"><img src="images/cover-he.jpg" width="360" height="482" '
         'alt="עטיפת אוגדן הכללים, המהדורה העברית של מבוכים ודרקונים"></figure>')


def gaz_cover(here):
    """The Gazetteer's own cover on its summary page, small, like COVER (images/covers, tools/make_covers.py)."""
    from PIL import Image
    for page, title, n in GAZ_LIST:
        if page == here:
            path = f"images/covers/gaz{n}.jpg"
            with Image.open(HERE / path) as im:
                w, h = im.size
            return (f'<figure class="cover"><img src="../{path}" width="{w}" height="{h}" '
                    f'alt="עטיפת הרשומון GAZ{n}, {html.escape(title)}"></figure>')
    return ""


def page_art(here):
    """A public-domain illustration in the page header (data/art.py, images/art by tools/art.py), with its credit."""
    from PIL import Image
    for page, key, title, crop, kind, alt, caption in ART.ART:
        if page == here:
            path = f"images/art/{key}.webp"
            with Image.open(HERE / path) as im:
                w, h = im.size
            commons = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(title.replace(" ", "_"))
            return (f'<figure class="art {kind}" style="--w:{ART.display_rem(w, h)}rem">'
                    f'<img src="../{path}" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy">'
                    f'<figcaption>{html.escape(caption)}. <a href="{commons}">נחלת הכלל</a>.</figcaption></figure>')
    return ""


def document(here, title, en, eyebrow, lead, sections, menu_sections=True):
    body = "".join(f'<section id="{i}"><h2>{t}</h2>{h}</section>' for i, t, h in sections)
    onpage = ""
    if menu_sections and len(sections) > 1:
        onpage = ('<aside class="onpage" aria-label="בדף זה"><h2>בדף זה</h2><ol>'
                  + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t, _ in sections) + "</ol></aside>")
    en_html = f' <span class="en" lang="en">{html.escape(en)}</span>' if en else ""
    root = "../" if here.startswith("ref/") else ""
    full_title = (f"{title} · Rules Cyclopedia בעברית: מבוכים ודרקונים" if here == "index.html"
                  else f"{title} · אוגדן הכללים")
    return f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{html.escape(seo.plain(lead))}">
{seo.head(here, full_title, lead)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;700;800&display=swap">
<style>{CSS}</style>
{THEME_HEAD}
{FONT_HEAD}
{offline.head(root)}
</head>
<body>
<div class="layout{" has-onpage" if onpage else ""}">
  {nav(here, sections if menu_sections else None)}
  <main>
    <header>
      {COVER if here == "index.html" else gaz_cover(here) or page_art(here)}
      <p class="eyebrow">{eyebrow}</p>
      <h1>{title}{en_html}</h1>
      <p class="lead">{fix(lead)}</p>
    </header>
    {body}
    <footer>{"תוספת לאוגדן הכללים (Rules Cyclopedia), לא מתוך הספר עצמו; עמודים לפי המהדורה העברית ·"
             if eyebrow == EXTRAS or eyebrow.startswith(GAZ_HEAD) else
             "מתוך אוגדן הכללים (Rules Cyclopedia), בעברית. המספרים מהספר; עמודים לפי המהדורה העברית ·"}
      <a href="https://github.com/itaiag/rc-sheets">קוד המקור</a>
      {OFFLINE_LINE if here == "index.html" else ""}
      <p class="disclaimer">{RU.DISCLAIMER}</p></footer>
  </main>
  {onpage}
</div>
<script src="{root}search-index.js"></script>
<script>{SEARCH_JS}</script>
{NAV_JS}
{THEME_JS}
{FONT_JS}
{ROLL_JS if "data-roll=" in body else ""}
{ONPAGE_JS if onpage else ""}
{offline.register(root)}
</body>
</html>
"""


# ---------------------------------------------------------------- search index

def plain(s):
    s = re.sub(r"<script>.*?</script>", " ", s, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


def search_index(pages, extra):
    """Rows [title, English, kind, path, text]: every page, every section, every spell and equipment item."""
    rows = []
    for here, title, en, eyebrow, lead, sections in pages:
        kind = eyebrow.split(" · ")[-1] if " · " in eyebrow else eyebrow
        rows.append([title, en, "דף · " + kind, here, plain(lead)])
        for sid, head, body in sections:
            rows.append([head, "", title, f"{here}#{sid}", plain(body)[:300]])
    for file, title, _en, _lead, spells, notes, _intro in SPELL_PAGES:
        for lv, ss in spells.items():
            for s in ss:
                rows.append([s["he"], s["en"], f"{title} · עוצמה {lv}", f"ref/{file}#{slug(s['en'])}", spell_text(notes[s["en"]][1])])
    for group, items in E.WEAPONS:
        for it in items:
            rows.append([it[0], "", f"כלי נשק · {group}", "ref/equipment.html#weapons",
                         f"נזק {it[1]}, מחיר {it[3]} פ״ז, עומס {it[4]} מט׳"])
    for ac, name, cost, enc, notes in E.ARMOR:
        rows.append([name, "", "שריון", "ref/equipment.html#armor", f"דרג״ש {ac}, מחיר {cost} פ״ז, עומס {enc} מט׳. {notes}"])
    for name, desc, cost, enc in E.GEAR:
        rows.append([name, "", "ציוד הרפתקנות", "ref/equipment.html#gear", f"{desc} מחיר {cost}".strip()])
    rows += monster_rows()
    rows += monster_rule_rows()
    rows += variant_rows()
    rows += variant_rule_rows()
    rows += planes_rows()
    rows += world_rows()
    rows += gk_rows()
    rows += gy_rows()
    rows += gl_rows()
    rows += gi_rows()
    rows += ga_rows()
    rows += gr_rows()
    rows += gn_rows()
    rows += gs_rows()
    rows += gm_rows()
    rows += gt_rows()
    rows += gd_rows()
    rows += ge_rows()
    rows += gh_rows()
    rows += race_class_rows()
    rows += thief_option_rows()
    rows += adventure_rows()
    rows += title_rows()
    rows += campaign_rows()
    rows += weapons_armor_rows()
    rows += siege_rows()
    rows += war_rows()
    rows += magic_rows()
    for n, title, *_ in ENC.SUBTABLES:
        rows.append([f"תת־טבלה {n}. {title}", "", "היתקלויות במרחבים", f"{ENC_PAGE}#sub{n}",
                     f"טבלת היתקלויות אקראיות במרחבים: {title}"])
    for tid, title, text in [("ships", "התחמקות ספינות", "סיכויי התחמקות ומרדף בים"),
                             ("striking", "הכאה", "הימום ונוק־אאוט בקרב בלתי חמוש, איגרוף")]:
        rows.append([title, "", "דף · " + (ENC_TITLE if tid == "ships" else COMBAT_TITLE),
                     f"{ENC_PAGE if tid == 'ships' else COMBAT_PAGE}#{tid}", text])
    for _k, group, ws in MA.GROUPS:
        for en, he, *_ in ws:
            rows.append([he, en, f"מומחיות בנשק · {group}", f"{MASTERY_PAGE}#w-{mslug(en)[2:]}",
                         "נזק, טווח, הגנה והשפעות מיוחדות לפי רמת המומחיות"])
    for en, he, ab, text in MA.SKILLS:
        rows.append([he, en, "מיומנות כללית · " + " / ".join(MA.ABILITY_NAMES[a] for a in ab.split(", ")),
                     f"{SKILLS_PAGE}#{skill_id(en)}", plain(rich(text))[:200]])
    for t in list(TR.LAIR) + list(TR.CARRIED):
        kind = "אוצר במאורות" if t in TR.LAIR else "אוצר נישא"
        rows.append([f"סוג אוצר {t}", "Treasure Type " + t, kind, f"{TREASURE_PAGE}#tt-{t}",
                     f"טבלת סוגי האוצר: {kind}, סוג {t}"])
    rows.append(["טבלת נקודות ניסיון למפלצות", "Experience Points for Monsters", "ניסיון", f"{XP_PAGE}#xp-table",
                 "ערך נק״נ בסיסי ובונוס לכוכבית לפי קוביות הפגיעה"])
    for cid, name, items in PR.CONDITIONS:
        rows.append([name, "", "מצב מיוחד", f"{PROC_PAGE}#c-{cid}", plain(rich(" ".join(items)))[:200]])
    for hid, title, en in [("c-starvation", "רעב והתייבשות", "Starvation and Dehydration"),
                           ("haste", "מהירות כפולה (האצה)", "Haste"), ("charm", "משך ההקסמה", "Duration of Charm"),
                           ("anti-magic", "אנטי־קסם", "Anti-Magic"), ("item-damage", "נזק לפריטי קסם",
                                                                       "Damage to Magical Items"),
                           ("doors", "דלתות ודלתות סתרים", "Doors"), ("listening", "האזנה", "Listening"),
                           ("climbing", "טיפוס", "Climbing"), ("ability-check", "בדיקת תכונה", "Ability Checks"),
                           ("aging", "הזדקנות וגיל מרבי", "Aging")]:
        rows.append([title, en, "נהלים", f"{PROC_PAGE}#{hid}", ""])
    for name, *_ in SH.FORTIFICATIONS + [r for r in SH.FINISHING if r[1] is not None]:
        if not name.startswith("("):
            rows.append([name, "", "ביצור", f"{STRONG_PAGE}#fortifications", "טבלת הביצורים: מחיר, דרג״ש, נק״פ, ד״ק+"])
    for a, en, c, d, e in SH.ADVISORS:
        rows.append([a, en.capitalize(), "סגל המבצר", f"{STRONG_PAGE}#advisors", f"{c} פ״ז לחודש. " + plain(rich(d))])
    rows.append(["טבלת תגובות השליט", "Ruler Reactions Table", "מבצרים", f"{STRONG_PAGE}#reactions", ""])
    rows.append(["תארי אצולה", "Noble Titles", "מבצרים", f"{STRONG_PAGE}#nobles", "ברון, ויקונט, רוזן, מרקיז, דוכס"])
    rows.append(["מסכת בקראוס", "Mask of Bachraeus", "עתק לדוגמה", f"{MAKING_PAGE}#mask", EN.MASK[0][1]])
    rows += extra
    return rows


# ---------------------------------------------------------------- home page

def index_item(path, name, en, desc, meta, label, here="index.html"):
    return (f'<li><a class="item" href="{rel(path, here)}"><span class="name">{name}<span class="en">{en}</span></span>'
            f'<p class="desc">{desc}</p><p class="meta">{meta}</p><span class="go">{label} ←</span></a></li>')


HOWTO = """<div class="howto"><h3>איך מדפיסים דף רישום</h3><ol>
<li>פותחים את הדף וממלאים מה שרוצים. מה שמוקלד נשמר בדפדפן הזה.</li>
<li>לוחצים <b class="num-ltr">Ctrl+P</b> (במק: <b class="num-ltr">⌘P</b>).</li>
<li>נייר A4, שוליים <b>ללא</b>, והדפסה דו-צדדית עם היפוך לאורך הצד הארוך.</li></ol></div>"""


def sheet_list(character_rows, aac_rows, here="index.html"):
    """Character sheets on the home page: one row per class with two links side by side, the book version (THAC0)
    and the ascending AC copy. Not one big link like index_item(), since a row holds two."""
    aac = {name: path for path, name in aac_rows}
    out = ""
    for path, name, en, desc, meta, label in character_rows:
        links = f'<a href="{rel(path, here)}">THAC0 · כמו בספר ←</a>'
        if name in aac:
            links += f'<a href="{rel(aac[name], here)}">דרג״ש עולה ←</a>'
        out += (f'<li><div class="item sheet"><a class="name" href="{rel(path, here)}">{name}<span class="en">{en}</span></a>'
                f'<p class="desc">{desc}</p><p class="meta">{meta} · {label}</p><span class="go">{links}</span></div></li>')
    return f'<ul class="list">{out}</ul>'


def home_sections(character_rows, ruler_rows, aac_rows=()):
    rulers = {r[0]: r for r in ruler_rows}
    def lst(items):
        return '<ul class="list">' + "".join(index_item(*it) for it in items) + "</ul>"
    classes = ("ref/classes.html", "מקצועות", "Character Classes",
               "כל שמונת המקצועות והדרואיד: דרישות, טבלת דרגות עם THAC0 ולחשים ליום, גלגולי הצלה ויכולות.",
               " · ".join(c["name"] for c in CLASSES) + " · דרואיד", "דף לכל מקצוע")
    spells = [("ref/" + f, t, en, lead, "טווח · משך · השפעה · הפיך · תיאור", "דף אחד")
              for f, t, en, lead, *_ in SPELL_PAGES]
    equipment = ("ref/equipment.html", "ציוד", "Equipment",
                 "כסף, כלי נשק ותחמושת, שריון, ציוד הרפתקנות, בעלי חיים, כלי רכב וכלי שיט.",
                 "מחירים · נזק וטווח · דירוג שריון · עומס", "דף אחד")
    weapons_armor = (WA_PAGE, WA_TITLE, "Weapon and Armor Descriptions", WA_LEAD,
                     "השפעות מיוחדות · רשתות · כלי מוט · כלי מגן · חליפת שריון · שריון אוכף", "דף אחד")
    siege = (SIEGE_PAGE, SIEGE_TITLE, "Siege Equipment and the Siege Machine", SIEGE_LEAD,
             "כלי מצור · נזק למבנים · שריפות · עזיבה, הפצצה, הטרדה, תקיפה · תחמושת ומזון", "דף אחד")
    war = (WAR_PAGE, WAR_TITLE, "The War Machine", re.sub("<[^>]+>", "", WAR_LEAD),
           "דכ״ב · רמת היחידה · ד״ק · התאמות · טבלת התוצאות · טקטיקות · צעידה מאולצת", "דף אחד")
    movement = (MOVE_PAGE, MOVE_TITLE, "Movement", MOVE_LEAD,
                "עומס ומהירות · השפעות הסביבה · ק״מ ליום · טביעה · מזג אוויר בים", "דף אחד")
    wizard = (WZ_PAGE, WZ_TITLE, "Character Creation Wizard", WZ_LEAD,
              "תכונות · מקצוע · התאמה · נקודות פגיעה וכסף · קניות · דף הדמות · כרטיס להדפסה", "אשף")
    enccalc = (ENCCALC_PAGE, ENCCALC_TITLE, "Encumbrance Calculator", ENCCALC_LEAD,
               "פריטים מטבלאות הציוד · פריט משלכם · מטבעות · מהירות וק״מ ליום · ייצוא וייבוא", "מחשבון")
    npcs = (NPC_PAGE, NPC_TITLE, "Nonplayer Characters", NPC_LEAD,
            "תגובת המלווה · שכירי חרב לפי גזע · מומחים ושכרם", "דף אחד")
    strongholds = (STRONG_PAGE, STRONG_TITLE, "Strongholds", STRONG_LEAD,
                   "רשות לפי סוג · תגובות השליט · תארים · טבלת הביצורים · סגל ושכר", "דף אחד")
    procedures = (PROC_PAGE, PROC_TITLE, "Dungeon Master Procedures", PROC_LEAD,
                  "בדיקות · מצבים מיוחדים · רעב · האצה · אנטי־קסם · הזדקנות", "דף אחד")
    mrules = (MRULES_PAGE, MRULES_TITLE, "How to Read Monster Descriptions", MRULES_LEAD,
              "נתונים · התקפות מיוחדות · הגנות · סוגי מפלצות · סביבה · דב״שים אנושיים", "דף אחד")
    variants = (VAR_PAGE, VAR_TITLE, "Changing Monsters, Spellcasters, Undead Lieges", VAR_LEAD,
                "תבונה · גודל · גיל · שאמאנים וווקאנים ולחשיהם · שליטת אל־מתים", "דף אחד")
    monsters = ("ref/monsters.html", "מפלצות", "Monsters",
                MONSTER_LEAD, f"{len(MO.M)} ערכים · נתוני קרב · סיכום קצר", "דף אחד")
    byhd = (BYHD_PAGE, BYHD_TITLE, "Monsters by Hit Dice", BYHD_LEAD,
            "כל סוגי המפלצות · מהחלשה לחזקה · נתוני קרב", "דף אחד")
    n_items = sum(len(g["items"]) for g in MI.GROUPS)
    magic = (ITEMS_PAGE, MI_TITLE, "Magical Items", MI_LEAD,
             f"{n_items} חפצים · טבלאות גלגול · סיכום קצר", "דף אחד")
    weapons = (WEAPONS_PAGE, MW_TITLE, "Magical Weapons and Armor", MW_LEAD,
               "טבלאות יצירה · כוחות מיוחדים · כשרונות · חרבות תבוניות", "דף אחד")
    encounters = (ENC_PAGE, ENC_TITLE, "Encounters and Evasion", ENC_LEAD,
                  "הפתעה · תגובה · מפלצות משוטטות במבוך, במרחבים, בטירה ובעיר · מרדף", "דף אחד")
    combat = (COMBAT_PAGE, COMBAT_TITLE, "Combat", COMBAT_LEAD,
              "יוזמה · מוראל · תמרונים · גלגולי התקפה · מחסה · הכאה והיאבקות", "דף אחד")
    making = (MAKING_PAGE, MAKING_TITLE, "Artifacts and Making Magical Items", MAKING_LEAD,
              "עתקים · עלויות וזמן · סיכויי הצלחה · קונסטרוקטים · מחקר לחשים", "דף אחד")
    creation = (CREATE_PAGE, CREATE_TITLE, "Character Creation", CREATE_LEAD,
                "דרישות · בונוסים לתכונות · שפות · כריזמה · נטייה · גובה ומשקל · בונוס ניסיון", "דף אחד")
    mastery = (MASTERY_PAGE, MASTERY_TITLE, "Weapon Mastery", MASTERY_LEAD,
               f"{sum(len(g[2]) for g in MA.GROUPS) + 1} כלי נשק · 5 רמות · אימון · השפעות מיוחדות", "דף אחד")
    skills = (SKILLS_PAGE, SKILLS_TITLE, "General Skills", SKILLS_LEAD,
              f"{len(MA.SKILLS)} מיומנויות · חריצים · התאמות", "דף אחד")
    treasure = (TREASURE_PAGE, TREASURE_TITLE, "Treasure", TREASURE_LEAD,
                "סוגים A–V · אבני חן · תכשיטים · אוצר מיוחד · פדייה", "דף אחד")
    troll = (TROLL_PAGE, TROLL_TITLE, "Treasure Roller", TROLL_LEAD,
             "סוגים A–V · מטבעות · אבני חן · תכשיטים · אוצר מיוחד · חפצי קסם עם קישורים", "מחולל")
    cal = (CAL_PAGE, CAL_TITLE, "Known World Calendar", CAL_LEAD,
           "חודשים וימים · התאריך של המערכה · מופעי הירח · מזג אוויר יומי · סוף החודש בדומיניון · אירועי השנה · יומן", "מעקב")
    eroll = (EROLL_PAGE, EROLL_TITLE, "Encounter Roller", EROLL_LEAD,
             "רמת מבוך או סוג שטח · מפלצת · מספר · מרחק · הפתעה · תגובה · נתונים וקישור", "מחולל")
    npcgen = (NPCGEN_PAGE, NPCGEN_TITLE, "NPC Generator", NPCGEN_LEAD,
              "שם · מראה · סימן היכר · הרגל · סוד · שמועה · רשימה שמורה", "מחולל")
    settle = (SETTLE_PAGE, SETTLE_TITLE, "Settlement Generator", SETTLE_LEAD,
              "גודל · מים וחומות · שלטון ושליט · מקומות · עסקים · דב״שים · שמועות · רשימה שמורה", "מחולל")
    rtgen = (RT_PAGE, RT_TITLE, "Retainer Generator", RT_LEAD,
             "מקצוע ודרגה · תכונות ונק״פ · הצלות ויכולות · לחשים · שריון ונשק · מוראל · תגובה ושכר · כרטיס", "מחולל")
    advgen = (AG_PAGE, AG_TITLE, "Adventure Seed Generator", AG_LEAD,
              "עלילה · אתר · מפלצות מיוחדות · מפה · טבלת משוטטים · פטרון · שכר · טוויסט", "מחולל")
    dgen = (DG_PAGE, DG_TITLE, "Dungeon Stocker", DG_LEAD,
            "חדרים · מפלצות ונתונים · מלכודות · מיוחדים · אוצר לא שמור · משוטטים · הדפסה", "מחולל")
    shopgen = (SH_PAGE, SH_TITLE, "Shops and Taverns", SH_LEAD,
               "חנות ומלאי במחירי הספר · מסבאה ותפריט · מי בחדר · מחפשי עבודה · שמועות", "מחולל")
    minigames = (MG_PAGE, MG_TITLE, "Tavern Games and Contests", MG_LEAD,
                 "הורדות ידיים · קוביות · שתייה · סכינים · עלבונות · חידות · לוח · מרוץ", "משחקים")
    experience = (XP_PAGE, XP_TITLE, "Experience", XP_LEAD,
                  "נק״נ למפלצות · כוכביות · אוצר · נקודות פגיעה מרביות · דמויות מדרגה גבוהה", "דף אחד")
    chapters = [
        ("ch1", "פרק 1 · צעדים ביצירת דמות", lst([creation])),
        ("ch2", "פרק 2 · סוגי דמויות", lst([classes])),
        ("ch3", "פרק 3 · לחשים והטלת לחשים", lst(spells)),
        ("ch4", "פרק 4 · ציוד", lst([equipment, weapons_armor])),
        ("ch5", CH5, lst([mastery, skills])),
        ("ch6", CH6, lst([movement])),
        ("ch7", "פרק 7 · היתקלות והתחמקות", lst([encounters])),
        ("ch8", "פרק 8 · קרב", lst([combat])),
        ("ch9", "פרק 9 · קרב המוני", lst([war, siege])),
        ("ch10", CH10, lst([experience])),
        ("ch11", CH11, lst([npcs])),
        ("ch12", CH12, lst([strongholds])),
        ("ch13", CH13, lst([procedures])),
        ("ch14", "פרק 14 · מפלצות", lst([mrules, monsters, byhd, variants])),
        ("ch16", "פרק 16 · אוצר", lst([treasure, magic, weapons, making])),
        ("ch17", CH17, lst([(CAMP_PAGE, CAMP_TITLE, "Campaigning", CAMP_LEAD,
                             "מטרות · מפה ועיר המוצא · שלטון · עלילות · מילוי מבוך · מלכודות · היה הוגן", "דף אחד")])),
        ("ch18", CH18, lst([(PLANES_PAGE, PLANES_TITLE, "The Planes of Existence", PLANES_LEAD,
                             "האתר · מערבולות ומחילות תולעים · מישורי היסוד · עליונות וניגוד · האסטרלי · החיצוניים", "דף אחד")])),
        ("ch19", "פרק 19 · חוקים משתנים", lst([(VR_PAGE, VR_TITLE, "Variant Rules", VR_LEAD,
                                                 "גלגולי הצלה · מוות · דרגה 36 לדמויי אדם · קרב לא־קטלני", "דף אחד")])),
        ("app1", APP1, lst([(WORLD_PAGE, WORLD_TITLE, "The D&D Game World: Mystara", WORLD_LEAD,
                             "העולם המוכר · תשע ארצות ועוד אחת־עשרה · העולם החלול · מקורות", "דף אחד")])),
        ("app2", APP2, lst([(AD_PAGE, AD_TITLE, "AD&D Game Conversions: Race and Class", AD_LEAD,
                             "חד־סוגיים · רב־סוגיים · דו־סוגיים · ננסים · טבלת המרה · קריאה מוצעת", "דף אחד")])),
    ]
    # The book is one section, its chapters subheadings, as in the menu's "פרקי הספר" folder.
    return [
        ("book", BOOK_HEAD,
         note("הכללים של אוגדן הכללים בעברית, לפי סדר הפרקים בספר.")
         + "".join(f'<h3 class="chapter" id="{i}">{t}</h3>{h}' for i, t, h in chapters)),
        ("tools", TOOLS_HEAD,
         note("מחשבונים, מחוללים ודפים להדפסה לשימוש ליד השולחן. אינם חלק מאוגדן הכללים, אבל מגלגלים לפי טבלאות "
              "הספר.")
         + lst([cal, eroll, troll, npcgen, rtgen, settle, shopgen, minigames, advgen, dgen, rulers["sheets/monster-cards.html"],
                rulers["sheets/referee-screen.html"], rulers["sheets/turn-tracker.html"]])
         + note("דפים מחושבים: הצבא והדומיניון מתעדכנים תוך כדי הקלדה.")
         + lst([rulers["sheets/army.html"], rulers["sheets/dominion.html"]])),
        ("player-tools", PLAYER_TOOLS_HEAD,
         note("מחשבונים ודפים להדפסה לשחקנים ליד השולחן. אינם חלק מאוגדן הכללים, אבל בנויים לפי הספר.")
         + lst([wizard, enccalc, rulers["sheets/spell-cards.html"]])),
        ("sheets", SHEETS_HEAD,
         note("דפי דמות להדפסה על A4, עם טבלת הדרגות של המקצוע עד דרגה 36. אפשר למלא שם, נטייה ותכונות במחשב, "
                "והשאר בעיפרון ליד השולחן. לכל מקצוע שני נוסחים: עם THAC0, כמו בספר, או עם דרג״ש עולה "
                f'ותוסף התקפה (<a href="{AAC_PAGE}">{AAC_TITLE}</a>). מה שמוקלד משותף לשניהם.')
         + sheet_list(character_rows, aac_rows) + HOWTO),
        ("extras", EXTRAS,
         note("דברים שאינם חלק מאוגדן הכללים: דרכי משחק שהוספנו לשולחן שלנו, ורשימות על ספרים אחרים.")
         + lst([(HR_PAGE, HR_TITLE, "House Rules", HR.LEAD,
                 " · ".join(t for _, t, _ in HR.RULES), "דף אחד"),
                (AAC_PAGE, AAC_TITLE, "Ascending Armor Class", AAC.LEAD,
                 "דרג״ש עולה · תוסף התקפה לכל מקצוע ומפלצת · ההבדלים מטבלאות הספר", "דף אחד"),
                (TO_PAGE, TO_TITLE, "Making the Thief Stronger", TO.LEAD,
                 "הטענה · בונוס זריזות · טבלה אחרת · קוביות 1ק6 · דקירה מאחור · חבילה מוצעת · מקורות", "דף אחד"),
                (ADV_PAGE, ADV_TITLE, "Classic Adventure Modules", ADV.LEAD,
                 "B · X · CM · M · IM · סולו · התרגומים לעברית של מיצוב", "דף אחד"),
                (TI_PAGE, TI_TITLE, "Level Titles", TI.LEAD,
                 "כהן · לוחם · קוסם · גנב · גמד · אלף · זוטון · מהספרים של מערכות המתחיל והמתקדם", "דף אחד")])),
        ("gazetteers", GAZ_HEAD,
         note("סיכומים שלנו בעברית של הרשומונים (Gazetteers) של TSR, ספר לכל ארץ בעולם הידוע. אינם חלק מאוגדן "
              "הכללים: החוקים והטבלאות במלואם, השאר בקיצור.")
         + known_world_map("")
         + lst([(GK_PAGE, GK_TITLE, "GAZ1 The Grand Duchy of Karameikos", GK.LEAD,
                 "היסטוריה · דמות מקרמאיקוס · תארים · חוק ועונשים · כנסיות · צבא · ערים · דמויות · הרפתקאות",
                 "דף אחד"),
                (GY_PAGE, GY_TITLE, "GAZ2 The Emirates of Ylaruam", GY.LEAD,
                 "אל־כאלים · לחשי כוהנים · דרווישים · כבוד ומנהגים · חוק · רכיבה, חום וסיפורים · קירקוק · הרפתקאות",
                 "דף אחד"),
                (GL_PAGE, GL_TITLE, "GAZ3 The Principalities of Glantri", GL.LEAD,
                 "בתי הנסיכים · גילדות · העיר · חוקים ורישיונות · חגים · בית הספר לקסם · מחקר וכישוף · שבע המלאכות "
                 "הסודיות · סוד הקרינה · הרפתקאות", "דף אחד"),
                (GI_PAGE, GI_TITLE, "GAZ4 The Kingdom of Ierendi", GI.LEAD,
                 "האיים · השלטון והחוק · כלכלה · חגים ומנהגים · דת · הצבא והצי · קרבות ים · העיר אירנדי · "
                 "ספארי והזירות · הונור · הרפתקאות · עלון התיירות", "דף אחד"),
                (GA_PAGE, GA_TITLE, "GAZ5 The Elves of Alfheim", GA.LEAD,
                 "ההיסטוריה · דרך האלפים · היער ונקודות הקסם · העיר אלפהיים · כלכלה ונשק · שבעת השבטים והצבא · "
                 "אישים · מיומנויות · קסם האלפים · עץ החיים · יצורים · הרפתקאות", "דף אחד"),
                (GR_PAGE, GR_TITLE, "GAZ6 The Dwarves of Rockhome", GR.LEAD,
                 "הגמד והגמד־הכוהן · יצירת גמד · מיומנויות · החברה · שלטון ופוליטיקה · כלכלה, צבא וחוק · "
                 "לוח השנה · השפה · מלאכה, בנייה וקסם · ערי הגמדים · ההיסטוריה · דנגר · אישים · מפלצות · "
                 "מערכה · הרפתקאות", "דף אחד"),
                (GN_PAGE, GN_TITLE, "GAZ7 The Northern Reaches", GN.LEAD,
                 "מה כולם יודעים · החברה והחוק · יצירת דמות צפונית · כוהני הצפון · קסם הרונות · היסטוריה · "
                 "גאוגרפיה · אוסטלנד · וסטלנד · סודרפיורד · אנשי־המפלצות · חצר קנוט · מערכה · הרפתקאות",
                 "דף אחד"),
                (GS_PAGE, GS_TITLE, "GAZ8 The Five Shires", GS.LEAD,
                 "מה כולם יודעים · ההין · החמולות · השריפים והחוק · שפה ותרבות · המאסטרים · ההיסטוריה · הארץ · "
                 "הצבא והצי · השכנים · לוח השנה והחגים · הלהבה השחורה · אנשים · שודדי הים · מדריך למבקר · "
                 "מי שאינו הין · מפלצות · הרפתקאות", "דף אחד"),
                (GM_PAGE, GM_TITLE, "GAZ9 The Minrothad Guilds", GM.LEAD,
                 "מדריך להרפתקן · לוח השנה · הגזעים · הגילדות · האמת · השודדים המורשים · נסיכי־הסוחר · "
                 "סחר הגילדות · מסחר ספקולטיבי · שיט · סודות האלפים · ערים · אישים · הרפתקאות", "דף אחד"),
                (GT_PAGE, GT_TITLE, "GAZ10 The Orcs of Thar", GT.LEAD,
                 "האגדה · עשרת השבטים · דמויות של דמויי אנוש · מראה · פיקוד · מיומנויות · החיים בשבט · ציוד · "
                 "המדריך להתנהגות טובה · האמת · היסטוריה · שאמאנים · אונקמר · מלחמות האורקים · דמויות · מערכה · "
                 "הרפתקאות", "דף אחד"),
                (GD_PAGE, GD_TITLE, "GAZ11 The Republic of Darokin", GD.LEAD,
                 "מה כולם יודעים · היסטוריה · השלטון · הצבא · החוק · הכלכלה · החברה · ערים ומבצרים · מקומות · "
                 "דמויות מדרוקין · סוחרי דרוקין · סחר בשיירות · על הדרך · הרפתקאות · דמויות לדוגמה", "דף אחד"),
                (GE_PAGE, GE_TITLE, "GAZ12 The Golden Khan of Ethengar", GE.LEAD,
                 "מה כולם יודעים · דרך החיים · יצירת דמות · השאמאן · השבטים · חמולה ומעמד · מיומנויות · היסטוריה · "
                 "גאוגרפיה · פוליטיקה · החצר · לוח השנה · דמויות · ההורדות · דמויי האנוש · עולם הרוחות · חיות · "
                 "מערכה · הרפתקאות", "דף אחד"),
                (GH_PAGE, GH_TITLE, "GAZ13 The Shadow Elves", GH.LEAD,
                 "העם והארץ · החיים ודרך השאמאנים · דמות של אלף צללים · קסם · השאמאן · לוח השנה · ההיסטוריה "
                 "האמיתית · סודות גבישי הנשמה · ארצות אלפי הצללים · עיר הכוכבים · מסע ומשמר · מה כולם יודעים · "
                 "חי וצומח · דמויות · ארצות אחרות · הרפתקאות", "דף אחד")])),
    ]


def write_pages(character_rows, ruler_rows, aac_rows=()):
    """Write ref/*.html, index.html and search-index.js. Rows: (path from root, name, English, description,
    contents line, link label) for the character sheets and the ruler sheets."""
    OUT.mkdir(exist_ok=True)
    pages = [("ref/classes.html", "המקצועות", "Character Classes", "פרק 2 · סוגי דמויות",
              "שמונה מקצועות של אוגדן הכללים: הדרישות, טבלת הדרגות, גלגולי ההצלה והיכולות של כל אחד.",
              overview_sections())]
    pages.insert(0, (CREATE_PAGE, CREATE_TITLE, "Character Creation", "פרק 1 · צעדים ביצירת דמות", CREATE_LEAD,
                     creation_sections()))
    for c in CLASSES:
        title = c["name"] + (f" {c['also']}" if c.get("also") else "")
        eyebrow = "פרק 2 · סוגי דמויות" + (" · אופציונלי" if c.get("optional") else "")
        pages.append(("ref/" + c["file"], title, c["en"], eyebrow, c["lead"], class_sections(c)))
    for file, title, en, lead, spells, notes, intro in SPELL_PAGES:
        group = {"spells-cleric.html": "c", "spells-druid.html": "d"}.get(file, "m")
        pages.append(("ref/" + file, title, en, "פרק 3 · לחשים", lead, spell_sections(spells, notes, intro, group)))
    pages.append(("ref/equipment.html", "ציוד ומחירים", "Equipment", "פרק 4 · ציוד",
                  "כסף, כלי נשק ותחמושת, שריון, ציוד הרפתקנות, תחבורה ועומס.", equipment_sections()))
    pages.append((WA_PAGE, WA_TITLE, "Weapon and Armor Descriptions", "פרק 4 · ציוד", WA_LEAD,
                  weapons_armor_sections()))
    pages.append((MASTERY_PAGE, MASTERY_TITLE, "Weapon Mastery", CH5, MASTERY_LEAD, mastery_sections()))
    pages.append((SKILLS_PAGE, SKILLS_TITLE, "General Skills", CH5, SKILLS_LEAD, skills_sections()))
    pages.append((MOVE_PAGE, MOVE_TITLE, "Movement", CH6, MOVE_LEAD, movement_sections()))
    pages.append((ENC_PAGE, ENC_TITLE, "Encounters and Evasion", "פרק 7 · היתקלות והתחמקות", ENC_LEAD,
                  encounter_sections()))
    pages.append((COMBAT_PAGE, COMBAT_TITLE, "Combat", "פרק 8 · קרב", COMBAT_LEAD, combat_sections()))
    pages.append((WAR_PAGE, WAR_TITLE, "The War Machine", "פרק 9 · קרב המוני", WAR_LEAD, war_sections()))
    pages.append((SIEGE_PAGE, SIEGE_TITLE, "Siege Equipment and the Siege Machine", "פרק 9 · קרב המוני",
                  SIEGE_LEAD, siege_sections()))
    pages.append((XP_PAGE, XP_TITLE, "Experience", CH10, XP_LEAD, experience_sections()))
    pages.append((NPC_PAGE, NPC_TITLE, "Nonplayer Characters", CH11, NPC_LEAD, npc_sections()))
    pages.append((STRONG_PAGE, STRONG_TITLE, "Strongholds", CH12, STRONG_LEAD, stronghold_sections()))
    pages.append((PROC_PAGE, PROC_TITLE, "Dungeon Master Procedures", CH13, PROC_LEAD, procedure_sections()))
    pages.append((MRULES_PAGE, MRULES_TITLE, "How to Read Monster Descriptions", "פרק 14 · מפלצות", MRULES_LEAD,
                  monster_rule_sections()))
    pages.append(("ref/monsters.html", "מפלצות", "Monsters", "פרק 14 · מפלצות", MONSTER_LEAD, monster_sections()))
    pages.append((VAR_PAGE, VAR_TITLE, "Changing Monsters, Spellcasters, Undead Lieges", "פרק 14 · מפלצות", VAR_LEAD,
                  variant_sections()))
    pages.append((TREASURE_PAGE, TREASURE_TITLE, "Treasure", "פרק 16 · אוצר", TREASURE_LEAD, treasure_sections()))
    pages.append((ITEMS_PAGE, MI_TITLE, "Magical Items", "פרק 16 · אוצר", MI_LEAD, magic_item_sections()))
    pages.append((WEAPONS_PAGE, MW_TITLE, "Magical Weapons and Armor", "פרק 16 · אוצר", MW_LEAD,
                  magic_weapon_sections()))
    pages.append((MAKING_PAGE, MAKING_TITLE, "Artifacts and Making Magical Items", "פרק 16 · אוצר", MAKING_LEAD,
                  making_sections()))
    pages.append((CAMP_PAGE, CAMP_TITLE, "Campaigning", CH17, CAMP_LEAD, campaign_sections()))
    pages.append((PLANES_PAGE, PLANES_TITLE, "The Planes of Existence", CH18, PLANES_LEAD, planes_sections()))
    pages.append((VR_PAGE, VR_TITLE, "Variant Rules", "פרק 19 · חוקים משתנים", VR_LEAD, variant_rule_sections()))
    pages.append((WORLD_PAGE, WORLD_TITLE, "The D&D Game World", APP1, WORLD_LEAD, world_sections()))
    pages.append((AD_PAGE, AD_TITLE, "AD&D Game Conversions: Race and Class", APP2, AD_LEAD, race_class_sections()))
    pages.append((AAC_PAGE, AAC_TITLE, "Ascending Armor Class", EXTRAS, AAC.LEAD, aac_sections(aac_rows)))
    pages.append((BYHD_PAGE, BYHD_TITLE, "Monsters by Hit Dice", "פרק 14 · מפלצות", BYHD_LEAD, byhd_sections()))
    pages.append((TO_PAGE, TO_TITLE, "Making the Thief Stronger", EXTRAS, TO.LEAD, thief_option_sections()))
    pages.append((HR_PAGE, HR_TITLE, "House Rules", EXTRAS, HR.LEAD, house_rule_sections()))
    pages.append((NPCGEN_PAGE, NPCGEN_TITLE, "NPC Generator", EXTRAS, NPCGEN_LEAD, npcgen_sections()))
    pages.append((SETTLE_PAGE, SETTLE_TITLE, "Settlement Generator", EXTRAS, SETTLE_LEAD, settle_sections()))
    pages.append((AG_PAGE, AG_TITLE, "Adventure Seed Generator", EXTRAS, AG_LEAD, advgen_sections()))
    pages.append((DG_PAGE, DG_TITLE, "Dungeon Stocker", EXTRAS, DG_LEAD, dg_sections()))
    pages.append((MG_PAGE, MG_TITLE, "Tavern Games and Contests", EXTRAS, MG_LEAD, mg_sections()))
    pages.append((SH_PAGE, SH_TITLE, "Shops and Taverns", EXTRAS, SH_LEAD, shop_sections()))
    pages.append((RT_PAGE, RT_TITLE, "Retainer Generator", EXTRAS, RT_LEAD, rt_sections()))
    pages.append((ENCCALC_PAGE, ENCCALC_TITLE, "Encumbrance Calculator", EXTRAS, ENCCALC_LEAD, enccalc_sections()))
    pages.append((WZ_PAGE, WZ_TITLE, "Character Creation Wizard", EXTRAS, WZ_LEAD, wz_sections()))
    pages.append((TROLL_PAGE, TROLL_TITLE, "Treasure Roller", EXTRAS, TROLL_LEAD, troll_sections()))
    pages.append((EROLL_PAGE, EROLL_TITLE, "Encounter Roller", EXTRAS, EROLL_LEAD, eroll_sections()))
    pages.append((CAL_PAGE, CAL_TITLE, "Known World Calendar", EXTRAS, CAL_LEAD, cal_sections()))
    pages.append((ADV_PAGE, ADV_TITLE, "Classic Adventure Modules", EXTRAS, ADV.LEAD, adventure_sections()))
    pages.append((TI_PAGE, TI_TITLE, "Level Titles", EXTRAS, TI.LEAD, title_sections()))
    pages.append((GK_PAGE, GK_TITLE, "GAZ1 The Grand Duchy of Karameikos", GAZ_HEAD, GK.LEAD, gk_sections()))
    pages.append((GY_PAGE, GY_TITLE, "GAZ2 The Emirates of Ylaruam", GAZ_HEAD, GY.LEAD, gy_sections()))
    pages.append((GL_PAGE, GL_TITLE, "GAZ3 The Principalities of Glantri", GAZ_HEAD, GL.LEAD, gl_sections()))
    pages.append((GI_PAGE, GI_TITLE, "GAZ4 The Kingdom of Ierendi", GAZ_HEAD, GI.LEAD, gi_sections()))
    pages.append((GA_PAGE, GA_TITLE, "GAZ5 The Elves of Alfheim", GAZ_HEAD, GA.LEAD, ga_sections()))
    pages.append((GR_PAGE, GR_TITLE, "GAZ6 The Dwarves of Rockhome", GAZ_HEAD, GR.LEAD, gr_sections()))
    pages.append((GN_PAGE, GN_TITLE, "GAZ7 The Northern Reaches", GAZ_HEAD, GN.LEAD, gn_sections()))
    pages.append((GS_PAGE, GS_TITLE, "GAZ8 The Five Shires", GAZ_HEAD, GS.LEAD, gs_sections()))
    pages.append((GM_PAGE, GM_TITLE, "GAZ9 The Minrothad Guilds", GAZ_HEAD, GM.LEAD, gm_sections()))
    pages.append((GT_PAGE, GT_TITLE, "GAZ10 The Orcs of Thar", GAZ_HEAD, GT.LEAD, gt_sections()))
    pages.append((GD_PAGE, GD_TITLE, "GAZ11 The Republic of Darokin", GAZ_HEAD, GD.LEAD, gd_sections()))
    pages.append((GE_PAGE, GE_TITLE, "GAZ12 The Golden Khan of Ethengar", GAZ_HEAD, GE.LEAD, ge_sections()))
    pages.append((GH_PAGE, GH_TITLE, "GAZ13 The Shadow Elves", GAZ_HEAD, GH.LEAD, gh_sections()))
    for p in pages:
        if p[0] in GAZ_EYEBROW:  # "רשומונים · GAZ1"
            p = p[:3] + (GAZ_EYEBROW[p[0]],) + p[4:]
        (HERE / p[0]).write_text(document(*p), encoding="utf-8", newline="\n")
    home =("index.html", "אוגדן הכללים", "Rules Cyclopedia", "חוקי המבוכים והדרקונים · ספר עזר בעברית",
            "הטבלאות החשובות של אוגדן הכללים בעברית, לפי סדר הפרקים בספר, ודפי רישום להדפסה. "
            "החיפוש מוצא כל לחש, מפלצת, חפץ קסם, מקצוע ופריט ציוד; המקש / קופץ אליו.", home_sections(character_rows, ruler_rows, aac_rows))
    (HERE / "index.html").write_text(document(*home, menu_sections=False), encoding="utf-8", newline="\n")
    extra = [[n, en, "דף רישום", p, d] for p, n, en, d, *_ in character_rows + ruler_rows]
    extra += [[f"{n} · דרג״ש עולה", "Ascending AC", "דף רישום", p, f"דף דמות {n} עם דרג״ש עולה ותוסף התקפה"]
              for p, n in aac_rows]
    rows = search_index(pages, extra)
    js = "window.RC_INDEX=" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (HERE / "search-index.js").write_text(js, encoding="utf-8", newline="\n")
    print("wrote ref/:", ", ".join(p[0][4:] for p in pages))
    print(f"wrote index.html, search-index.js ({len(rows)} entries, {len(js) // 1024} KB)")
