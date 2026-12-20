"""Generate printable Hebrew character sheets (A4, RTL) for the D&D Rules Cyclopedia.

Writes into sheets/:
    cleric.html, fighter.html, magic-user.html, thief.html, dwarf.html, elf.html, halfling.html,
    druid.html, mystic.html
then reference.write_pages() builds index.html and the reference pages.

Class tables live in data/tables.py and spells in data/spells.py, both transcribed from the
Rules Cyclopedia. Hebrew terms follow the Basic Fantasy Hebrew glossary (bfrpg/translator).
Layout and styles (sheet.css) come from the Basic Fantasy Hebrew sheets in bfrpg/printable-sheets.

Usage:
    python make_sheets.py
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "data"))
import spells as SP  # noqa: E402
import tables as T  # noqa: E402
import titles as TI  # noqa: E402
import gaz_rockhome as G6  # noqa: E402
import gaz_shadow_elves as G13  # noqa: E402
import gaz_ethengar as G12  # noqa: E402
import gaz_shires as G8  # noqa: E402
import combat as CB  # noqa: E402
import rulers as R  # noqa: E402
import reference as REF  # noqa: E402
import spellcards as SC  # noqa: E402
import monstercards as MC  # noqa: E402
import screen as SCR  # noqa: E402
import turntracker as TT  # noqa: E402
import offline  # noqa: E402
import seo  # noqa: E402
from bidi import dice, dice_in, fix, ltr  # noqa: E402,F401

OUT = HERE / "sheets"
CSS = (HERE / "sheet.css").read_text(encoding="utf-8") + (HERE / "rulers.css").read_text(encoding="utf-8")
FOOT = "חוקי המבוכים והדרקונים (Rules Cyclopedia), דף דמות בעברית"


# ---------------------------------------------------------------- small helpers

def xp(n):
    return f"{n:,}"


def cells(n, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "".join(f"<td{c}></td>" for _ in range(n))


def hit_dice(level, die, extra):
    """'Nק<die>' up to level 9, then '9ק<die>+X' with `extra` hit points per level after 9th."""
    return f"{level}ק{die}" if level <= 9 else f"9ק{die}+{extra * (level - 9)}"


# ---------------------------------------------------------------- class data

def raw_thac0(col, level=0, rank=None):
    """The row of the Attack Rolls Table: All Characters (p. 106) for a level or an attack rank, as numbered in
    data/combat.py: equal to THAC0 down to 3, then it goes on improving (to −3) where THAC0 stops at 2 or 1.
    col: 0 fighter (and demihumans, mystics), 1 cleric/thief/druid, 2 magic-user."""
    for raw, *cols in CB.CHAR_ROWS:
        if rank is not None:
            if cols[3] == T.RANK_HE[rank]:
                return raw
        elif cols[col] and cols[col][0].isdigit():  # skip the normal man row
            a, _, b = cols[col].partition("–")
            if int(a) <= level <= int(b or a):
                return raw
    raise ValueError((col, level, rank))


def attack_bonus(r):
    """Ascending AC attack bonus = 19 − the attack row (ref/ascending-ac.html, same numbers as its table)."""
    raw = raw_thac0(r["col"], int(r["level"]) if r["level"].isdigit() else 0, r.get("rank_en"))
    assert raw == r["thac0"] or r["thac0"] <= 2, r  # the printed THAC0 and the row agree from 3 up
    return ltr(f"+{19 - raw}")


THAC0_COL = {id(T.THAC0_FIGHTER): 0, id(T.THAC0_CTD): 1, id(T.THAC0_MU): 2}


def human_levels(xp_table, die, extra, thac0, saves, spells=None):
    rows = []
    for lv in range(1, min(36, len(xp_table)) + 1):
        rows.append(dict(level=str(lv), xp=xp(xp_table[lv - 1]), hd=hit_dice(lv, die, extra),
                         thac0=T.by_range(thac0, lv), saves=T.by_range(saves, lv),
                         spells=(spells or {}).get(lv), col=THAC0_COL[id(thac0)]))
    return rows


def demi_levels(xp_table, die, extra, saves, ranks, spells=None):
    """Dwarf, elf, halfling: levels up to the maximum, then attack ranks. The first rank comes with the
    maximum level (same row), as in the book's tables; hit dice, saves and spells stay as at the maximum."""
    last = len(xp_table)
    spells = spells or {}
    rows = []
    for lv in range(1, last):
        rows.append(dict(level=str(lv), rank="", xp=xp(xp_table[lv - 1]), hd=hit_dice(lv, die, extra),
                         thac0=T.by_range(T.THAC0_FIGHTER, lv), saves=T.by_range(saves, lv), spells=spells.get(lv),
                         col=0))
    for i, (rank, need) in enumerate(ranks):
        rows.append(dict(level=str(last) if i == 0 else "", rank=T.RANK_HE[rank], xp=xp(need),
                         hd=hit_dice(last, die, extra), thac0=T.THAC0_RANK[rank], saves=T.by_range(saves, last),
                         spells=spells.get(last), is_rank=i > 0, col=0, rank_en=rank))
    return rows


def dwarf_levels():
    return demi_levels(T.DWARF_XP, 8, 3, T.DWARF_SAVES, T.DWARF_RANKS)


def mystic_levels():
    rows = human_levels(T.MYSTIC_XP, 6, 2, T.THAC0_FIGHTER, T.MYSTIC_SAVES)
    for r in rows:
        r["mystic"] = T.MYSTIC_TABLE[int(r["level"])]
    return rows


# A druid starts as a 9th-level cleric and keeps the cleric's tables (p. 29).
DRUID_BANNED = {"Detect Evil", "Protection from Evil", "Protection from Evil 10' Radius", "Dispel Evil"}


def druid_spells():
    """Cleric spells except those that affect good or evil, plus the druidic spells (p. 28), tagged."""
    out = {}
    for lv in range(1, 8):
        out[lv] = ([s for s in SP.CLERIC.get(lv, []) if s["en"] not in DRUID_BANNED]
                   + [dict(s, druid=True) for s in SP.DRUID.get(lv, [])])
    return out


def mystic_cols(r):
    ac, mv, at, dmg, ability = r["mystic"]
    ac = ltr(f"−{-ac}") if ac < 0 else str(ac)
    return [ac, str(mv), str(at), dice(dmg), ability]


MYSTIC_HEAD = ["דרג״ש", "תנועה<br>(מ׳)", "התקפות", "נזק<br>בידיים", "יכולת חדשה"]
MYSTIC_HEAD_AAC = ["דרג״ש<br>עולה"] + MYSTIC_HEAD[1:]


def mystic_cols_aac(r):
    return [str(19 - r["mystic"][0])] + mystic_cols(r)[1:]

# The five thief abilities a mystic uses as a thief of the same level (p. 30), by index in THIEF_SKILL_NAMES.
MYSTIC_THIEF = [1, 2, 3, 4, 5]


BOOK_HINT = ("<b>בספר:</b> סמנו בעט כל לחש שכתוב בספר הלחשים שלכם. "
             "<b>שיננתי:</b> בכל בוקר סמנו בעיפרון את הלחשים שבחרתם להיום, רק מתוך הלחשים שבספר, "
             "ולפי מספר הלחשים ליום בטבלה. לחש שהוטל נשכח, אז מוחקים את הסימון.")

CLASSES = {
    "dwarf": dict(
        name="גמד", file="dwarf.html", max_level="12, ואחריה דרגות התקפה",
        hd="ק8; מדרגה 10: <span class=\"num-ltr\">+3</span> נק״פ",
        prime="כוח (וכושר 9 לפחות)", armor="כל שריון ומגן",
        weapons="נשק קטן או בינוני; קשת קצרה ורובה קשת, לא קשת ארוכה",
        levels=dwarf_levels(),
        about=[
            "<b>זיוונות:</b> רואה חום בחושך עד 20 מ׳. לא עובדת ליד אור רגיל או קסום, ולא מספיקה כדי לקרוא.",
            "<b>גילוי:</b> מחפש מלכודות בבנייה, קירות זזים, מעברים משופעים ובנייה חדשה. המנחה מגלגלת ק6, הצלחה ב-1–2.",
            "<b>שפות:</b> מדוברת, שפת הנטייה, ועוד גמדים, נומים, גובלינים וקובולדים.",
            "<b>תמרוני לוחם:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות. ב-660,000 נק״נ: אפשרויות הקרב של הלוחם (שתי התקפות בסיבוב), ב-2,200,000 נק״נ: שלוש.",
            "<b>אחרי דרגה 12:</b> הגמד לא עולה בדרגה, אבל צובר <b>דרגות התקפה</b> (ג עד מ) שמשפרות את ה-THAC0.",
            "<b>ב-1,400,000 נק״נ:</b> חצי נזק מלחשים ומיכולות דמויות לחש (רבע נזק בגלגול הצלה מוצלח). לא כולל נשיפת דרקון.",
            "<b>דרישה ראשית:</b> כוח 13–15 נותן <span class=\"num-ltr\">+5%</span> נק״נ, כוח 16–18 נותן <span class=\"num-ltr\">+10%</span>.",
        ],
    ),
    "cleric": dict(
        name="כוהן", file="cleric.html", max_level="36",
        hd="ק6; מדרגה 10: <span class=\"num-ltr\">+1</span> נק״פ",
        prime="חוכמה", armor="כל שריון ומגן",
        weapons="נשק קהה בלבד: בלי להב ובלי חוד (גם לא חצים)",
        levels=human_levels(T.CLERIC_XP, 6, 1, T.THAC0_CTD, T.CLERIC_SAVES, T.CLERIC_SPELLS),
        spell_levels=7, spells=SP.CLERIC,
        spell_mode="prepared", spell_title="הלחשים שלי",
        custom=("מתנות מהאל", "לחש מיוחד שהאל העניק רק לך"),
        spell_hint=("לכוהן אין ספר לחשים: אחרי שינה טובה הוא מתפלל שעה ומקבל את לחשיו, החל מדרגה 2. "
                    "<b>הכנתי היום:</b> סמנו בעיפרון את הלחשים שבחרתם להיום, לפי מספר הלחשים ליום בטבלה. "
                    "לחש שהוטל נעלם, אז מוחקים את הסימון. לחש הפיך אפשר להטיל הפוך."),
        about=[
            "<b>לחשים:</b> מדרגה 2. כמה לחשים מכל עוצמה ביום, לפי הטבלה. הכוהן יכול לבחור כל לחש כוהנים שהוא מספיק מנוסה להטיל.",
            "<b>לחש הפיך</b> (מסומן ברשימה): מטילים אותו הפוך. כוהני סדר עושים זאת רק בסכנת חיים.",
            "<b>גירוש אל-מתים:</b> במקום לתקוף. מצליבים את הדרגה עם סוג האל-מת בטבלה בעמוד 3.",
            "<b>דרגה 9:</b> הכוהן נקרא פטריארך או מטריארך, ויכול לבנות מבצר. כוהן ניטרלי יכול להפוך לדרואיד.",
            "<b>דרישה ראשית:</b> חוכמה 13–15 נותנת <span class=\"num-ltr\">+5%</span> נק״נ, חוכמה 16–18 נותנת <span class=\"num-ltr\">+10%</span>.",
        ],
    ),
    "mu": dict(
        name="קוסם", file="magic-user.html", max_level="36",
        hd="ק4; מדרגה 10: <span class=\"num-ltr\">+1</span> נק״פ",
        prime="תבונה", armor="אסור שריון ואסור מגן", weapons="פגיון בלבד",
        levels=human_levels(T.MU_XP, 4, 1, T.THAC0_MU, T.MU_SAVES, T.MU_SPELLS),
        spell_levels=9, spells=SP.MU,
        spell_mode="book", spell_title="ספר הלחשים",
        custom=("לחשים מיוחדים", "לחש שהקוסם חקר בעצמו, או מצא במגילה או בספר עתיק"),
        spell_hint=BOOK_HINT,
        about=[
            "<b>ספר הלחשים:</b> המורה נותן ספר עם 2 לחשים מעוצמה 1. בדרגה 2 הוא מוסיף לחש מעוצמה 1, בדרגה 3 לחש מעוצמה 2, ובדרגה 4 עוד לחש מעוצמה 2. מכאן מחפשים לחשים לבד.",
            "<b>לחשים ביום:</b> לפי הטבלה. כל לחש שמוטל נשכח, עד שלומדים אותו שוב מהספר אחרי שינה טובה.",
            "<b>נשקים:</b> פגיון בלבד. באישור המנחה גם מטה, צינור נשיפה, שמן בוער, מים קדושים, רשת, אבן, קלע ושוט.",
            "<b>בלי שריון ובלי מגן.</b> הקוסם הכי חלש בקרב, ויש לו הכי מעט נקודות פגיעה.",
            "<b>דרישה ראשית:</b> תבונה 13–15 נותנת <span class=\"num-ltr\">+5%</span> נק״נ, תבונה 16–18 נותנת <span class=\"num-ltr\">+10%</span>.",
        ],
    ),
    "thief": dict(
        name="גנב", file="thief.html", max_level="36",
        hd="ק4; מדרגה 10: <span class=\"num-ltr\">+2</span> נק״פ",
        prime="זריזות", armor="שריון עור בלבד, בלי מגן", weapons="כל כלי ירייה, וכל נשק ביד אחת",
        levels=human_levels(T.THIEF_XP, 4, 2, T.THAC0_CTD, T.THIEF_SAVES),
        about=[
            "<b>מיומנויות גנב:</b> מגלגלים ק100 (שתי קוביות ק10). הצלחה אם התוצאה שווה לאחוז או נמוכה ממנו. אחוזים בעמוד 3.",
            "<b>מעל 100%:</b> במשימה קשה המנחה מורידה מחסר מהאחוז. אם נשאר 100% או יותר, מצליחים.",
            "<b>דקירה מאחור:</b> מתגנבים אל יריב שלא שם לב, עם נשק ביד אחת לקרב פנים אל פנים: <span class=\"num-ltr\">+4</span> להתקפה ונזק כפול.",
            "<b>דרגה 4:</b> קריאת כל כתב או שפה רגילים (לא כתב קסום) בסיכוי 80%. נכשלתם? מנסים שוב רק בדרגה הבאה.",
            "<b>דרגה 10:</b> הטלת לחשי קוסם ממגילה. בסיכוי 10% הלחש משתבש.",
            "<b>דרישה ראשית:</b> זריזות 13–15 נותנת <span class=\"num-ltr\">+5%</span> נק״נ, זריזות 16–18 נותנת <span class=\"num-ltr\">+10%</span>.",
        ],
    ),
    # Fighter, pp. 16-18.
    "fighter": dict(
        name="לוחם", file="fighter.html", max_level="36",
        hd="ק8; מדרגה 10: +2 נק״פ", prime="כוח", armor="כל שריון ומגן", weapons="כל נשק",
        levels=human_levels(T.FIGHTER_XP, 8, 2, T.THAC0_FIGHTER, T.FIGHTER_SAVES),
        about=[
            "<b>תמרוני קרב:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות.",
            "<b>דרגה 9 – אפשרויות הקרב של הלוחם:</b> מכה, הדיפה ופירוק מנשק (עמ׳ 104–105).",
            "<b>התקפות מרובות:</b> אם מספיק לו לגלגל 2 (עם כל הבונוסים) כדי לפגוע ביריב, הלוחם תוקף אותו פעמיים "
            "בסיבוב מדרגה 12, שלוש פעמים מדרגה 24 וארבע פעמים מדרגה 36.",
            "<b>דרגה 9:</b> הלוחם נקרא אדון או גבירה ובוחר דרך: <b>לוחם בעל אדמות</b> מקבל אדמה ובונה עליה טירה, "
            "ו<b>לוחם נודד</b> יכול להפוך לפאלאדין (סדר), לאביר (נייטרלי) או לנוקם (תוהו), עמ׳ 17–18.",
            "<b>דרישה ראשית:</b> כוח 13–15 נותן +5% נק״נ, כוח 16–18 נותן +10%.",
        ],
    ),
    # Elf, pp. 24-26.
    "elf": dict(
        name="אלף", file="elf.html", max_level="10, ואחריה דרגות התקפה",
        hd="ק6; בדרגה 10: +2 נק״פ", prime="כוח ותבונה (ותבונה 9 לפחות)", armor="כל שריון ומגן", weapons="כל נשק",
        levels=demi_levels(T.ELF_XP, 6, 2, T.ELF_SAVES, T.ELF_RANKS, T.ELF_SPELLS), ranks=True,
        table_hint="דרגות 1–10 ודרגות התקפה",
        spell_levels=5, spells={lv: SP.MU[lv] for lv in range(1, 6)},
        spell_mode="book", spell_title="ספר הלחשים",
        custom=("לחשים מיוחדים", "לחש שמצאתם במגילה או בספר עתיק"),
        spell_hint=BOOK_HINT,
        about=[
            "<b>לחשים:</b> לחשי קוסם מעוצמה 1–5, עם ספר לחשים כמו של הקוסם, לפי הטבלה. "
            "אחרי דרגה 10 מספר הלחשים לא עולה.",
            "<b>זיוונות:</b> רואה חום בחושך עד 20 מ׳. <b>גילוי:</b> מוצא דלתות סודיות ונחבאות ב-1–2 בק6, "
            "רק כשאומרים למנחה שמחפשים.",
            "<b>שפות:</b> מדוברת, שפת הנטייה, ועוד אלפית, נולית, הובגובלינית ואורקית. "
            "<b>חסין לשיתוק של גועל</b> (שיתוק אחר פועל כרגיל).",
            "<b>תמרוני לוחם:</b> תקיפה ברומח, וכיוון חנית כנגד הסתערות. ב-850,000 נק״נ: אפשרויות הקרב של הלוחם "
            "(מכה, הדיפה, פירוק מנשק) ושתי התקפות בסיבוב; ב-2,600,000 נק״נ: שלוש. אף פעם לא ארבע.",
            "<b>ב-1,600,000 נק״נ:</b> חצי נזק מכל נשיפה, רבע בגלגול הצלה מוצלח (לפחות נקודה אחת).",
            "<b>אחרי דרגה 10:</b> האלף לא עולה בדרגה, אבל צובר <b>דרגות התקפה</b> שמשפרות את ה-THAC0. "
            "קוביות הפגיעה, הלחשים וגלגולי ההצלה נשארים כמו בדרגה 10.",
            "<b>דרישה ראשית:</b> כוח 13 ומעלה ותבונה 13–15 נותנים +5% נק״נ; כוח 13 ומעלה ותבונה 16–18 נותנים +10%.",
        ],
    ),
    # Halfling, pp. 26-27.
    "halfling": dict(
        name="זוטון", file="halfling.html", max_level="8, ואחריה דרגות התקפה",
        hd="ק6", prime="כוח וזריזות (זריזות וכושר 9 לפחות)", armor="כל שריון ומגן, בגודל של זוטון",
        weapons="נשק קטן; קשת קצרה ורובה-קשת קל",
        levels=demi_levels(T.HALFLING_XP, 6, 0, T.HALFLING_SAVES, T.HALFLING_RANKS), ranks=True,
        table_hint="דרגות 1–8 ודרגות התקפה",
        about=[
            "<b>בונוסים בקרב:</b> −2 לדירוג השריון מול יצורים גדולים מאדם (דרג״ש 6 נעשה 4); +1 להתקפה עם כלי "
            "קליעים; +1 ליוזמה אישית. גדול מאדם: ענק או עצום בתיאור, חיה גדולה מאדם, או יצור לא דמוי-אדם "
            "עם 4 קוביות פגיעה ומעלה.",
            "<b>הסתתרות:</b> בלי לזוז. ביער ובסבך 90%; בתוך מבנה, בצל או מאחורי מחסה 33%. המנחה מגלגלת ק100. "
            "אור חזק, או אור שהזוטון עצמו נושא, מבטלים את הסיכוי.",
            "<b>תמרון לוחם:</b> כיוון חנית כנגד הסתערות. קטן מדי לתקיפה ברומח.",
            "<b>ב-300,000 נק״נ:</b> חצי נזק מלחשים ומיכולות דמויות לחש (רבע בגלגול הצלה מוצלח).",
            "<b>ב-900,000 נק״נ:</b> אפשרויות הקרב של הלוחם ושתי התקפות בסיבוב (פירוק מנשק לא עובד מול יריב ענק); "
            "ב-3,000,000 נק״נ: שלוש. <b>ב-2,100,000 נק״נ:</b> חצי נזק מכל נשיפה (רבע בגלגול הצלה מוצלח).",
            "<b>אחרי דרגה 8:</b> הזוטון לא עולה בדרגה, אבל צובר <b>דרגות התקפה</b> שמשפרות את ה-THAC0. "
            "קוביות הפגיעה וגלגולי ההצלה נשארים כמו בדרגה 8. <b>מבצר:</b> בכל דרגה, כשיש כסף; בדרגה 8 נקרא שריף.",
            "<b>דרישה ראשית:</b> כוח או זריזות 13 ומעלה נותנים +5% נק״נ; שניהם 13 ומעלה נותנים +10%.",
        ],
    ),
    # Druid, pp. 28-29: a Neutral cleric of 9th level or more; the cleric's tables from 9th level on.
    "druid": dict(
        name="דרואיד", file="druid.html", max_level="36 (מדרגה 30 מנצחים דרואיד)",
        hd="ק6; מדרגה 10: +1 נק״פ", prime="חוכמה (ונטייה נייטרלית)",
        armor="שריון עור; מגן מעץ ועור בלבד", weapons="נשק קהה בלי חלקי מתכת",
        levels=human_levels(T.CLERIC_XP, 6, 1, T.THAC0_CTD, T.CLERIC_SAVES, T.CLERIC_SPELLS)[8:],
        table_hint="דרגות 9–36, כמו טבלת הכוהן",
        spell_levels=7, spells=druid_spells(),
        spell_mode="prepared", spell_title="הלחשים שלי",
        custom=("לחשים נוספים", "לחש מיוחד שהמנחה העניקה לך"),
        spell_hint=("הדרואיד מתפלל אחרי שינה טובה ומקבל את לחשיו, כמו כוהן. הוא בוחר מלחשי הכוהנים (חוץ מלחשים "
                    "של טוב ורע) ומלחשי הדרואידים, המסומנים <span class=\"tag light\">דרואיד</span>. "
                    "<b>הכנתי היום:</b> סמנו בעיפרון את הלחשים שבחרתם להיום, לפי מספר הלחשים ליום בטבלה. "
                    "לחש שהוטל נעלם, אז מוחקים את הסימון."),
        about=[
            "<b>איך נעשים דרואיד:</b> כוהן נייטרלי בדרגות 9–29 גר ביער ומתבודד 1ק4 חודשים, ודרואיד בדרגה גבוהה "
            "בוחן ומלמד אותו. הדרגה ונקודות הניסיון נשארים, והטבלה ממשיכה כמו של הכוהן.",
            "<b>לחשים:</b> לחשי כוהנים, חוץ מלחשים שקשורים בטוב ורע (גילוי רוע, הגנה מרוע, הגנה מרוע בטווח 3 מ׳, "
            "ביטול רוע), ובנוסף לחשי דרואידים. לא יותר לחשים ביום מכוהן.",
            "<b>בלי מתכת:</b> שריון עור, מגן מעץ ומעור, ונשק קהה בלי חלקי מתכת. נשק מעץ בלבד עולה 50% יותר.",
            "<b>אין גירוש אל-מתים.</b> הדרואיד גר בסביבה טבעית ולא בעיר, שומר על היער שלו ומעניש מי שהורס "
            "אותו בכוונה. במלחמות הסדר והתוהו הוא לא צד.",
            "<b>שינוי נטייה:</b> שומר על יכולות הכוהן ועל לחשי הכוהנים המותרים לדרואיד, ומאבד את לחשי הדרואידים "
            "עד שהוא חוזר לנטייה נייטרלית. הגירוש לא חוזר.",
            "<b>דרגות 30–36:</b> יש רק 9 דרואידים בדרגה 30, 7 בדרגה 31, 5 ב-32, 4 ב-33, 3 ב-34, 2 ב-35 ודרואיד גדול "
            "אחד ב-36. כדי לעלות מנצחים דרואיד מהדרגה החדשה בקסם ובקרב בלי נשק; המפסיד יורד לנקודה אחת לפני הדרגה.",
            "<b>דרישה ראשית:</b> חוכמה 13–15 נותנת +5% נק״נ, חוכמה 16–18 נותנת +10%.",
        ],
    ),
    # Mystic, pp. 29-31.
    "mystic": dict(
        name="מיסטיקן", file="mystic.html", max_level="16",
        hd="ק6; מדרגה 10: +2 נק״פ", prime="כוח וזריזות (חוכמה וזריזות 13 לפחות)",
        armor="אסור שריון, מגן וחפצי קסם מגוננים", weapons="כל נשק; לרוב ידיים חשופות",
        levels=mystic_levels(), extra=(MYSTIC_HEAD, mystic_cols), table_hint="דרגות 1–16",
        about=[
            "<b>בטבלה:</b> דירוג השריון, התנועה (מ׳ לתור), ההתקפות בסיבוב (בידיים, בנשק לקרב פנים אל פנים או "
            "בנשק מוטל, לא בכלי קליעים) והנזק בידיים חשופות. מוסיפים בונוס כוח לנזק.",
            "<b>יכולות גנב:</b> כמו גנב באותה דרגה: מציאת מלכודות, פירוק מלכודות, טיפוס על קירות, תנועה חרישית "
            "והתחבאות בצללים (עמוד 3). <b>יכולות מיסטיקן</b> חדשות בדרגות 2–16, גם הן בעמוד 3.",
            "<b>תמרוני לוחם:</b> כיוון חנית כנגד הסתערות (לא תקיפה ברומח). בדרגה 9: מכה, הדיפה ופירוק מנשק, "
            "בלי התקפות מרובות.",
            "<b>אקרובטיקה</b> (לא לכל מיסטיקן): קפיצות, גלגולים, תפיסות, תנופות ושיווי משקל. הסיכוי באחוזים: "
            "פי 3 מהזריזות ועוד פי 2 מהדרגה. בהצלחה חוצה שטח קשה בלי להאט, או חוצה שורת אויבים. מחיר: −20% לנק״נ.",
            "<b>אורח חיים:</b> מקבל נק״נ על אוצר רק אם תרם אותו לנזקקים, ונותן 10% למנזר. כל רכושו שייך למנזר.",
            "<b>דרגות גבוהות:</b> בדרגה 9 נקרא מורה. רק 7 מיסטיקנים בכל דרגה 10–12, 5 בכל דרגה 13–15 ו-3 בדרגה 16: "
            "כדי לעלות מנצחים אחד מהם בקרב בלי נשק.",
            "<b>דרישה ראשית:</b> כוח 13–15 נותן +5% נק״נ, כוח 16–18 נותן +10%.",
        ],
    ),
}

# ---------------------------------------------------------------- classes from the Gazetteers (additions)
# Not in the Rules Cyclopedia. The tables are the ones already transcribed for the Gazetteer pages (read from the
# page images): the dwarf-cleric from GAZ6 pp. 7-8 (data/gaz_rockhome.py), the shadow elf and the shaman from
# GAZ13 Players' Guide pp. 14-15, 26-27 (data/gaz_shadow_elves.py).
EN_RANK = {he: en for en, he in T.RANK_HE.items()}
GAZ_FOOT = {8: "הרשומון <bdi>GAZ8 The Five Shires</bdi>, לא מאוגדן הכללים · דף דמות בעברית",
            12: "הרשומון <bdi>GAZ12 The Golden Khan of Ethengar</bdi>, לא מאוגדן הכללים · דף דמות בעברית",
            6: "הרשומון <bdi>GAZ6 The Dwarves of Rockhome</bdi>, לא מאוגדן הכללים · דף דמות בעברית",
            13: "הרשומון <bdi>GAZ13 The Shadow Elves</bdi>, לא מאוגדן הכללים · דף דמות בעברית"}


def _num(s):
    return int(s.replace(",", "").split()[0].rstrip("*"))


def dwarf_cleric_levels():
    """GAZ6 p. 7: levels 1-12 (XP, cleric spells 1-6), then attack ranks C-M (p. 8); the dwarf's saves, 1d6 a level
    to 9th, then +2 hp a level; attacks in the fighters' column (12th level with a war hammer: 10 to hit AC 3)."""
    xp_table = [_num(r[1]) for r in G6.CLERIC_XP]
    spells = {int(r[0].rstrip("*")): [int(v) for v in r[2:] if v != "–"] for r in G6.CLERIC_XP}
    ranks = [(EN_RANK[r[1]], _num(r[0])) for r in G6.CLERIC_RANKS]
    return demi_levels(xp_table, 6, 2, T.DWARF_SAVES, ranks, spells)


def shadow_elf_levels():
    """GAZ13 PG p. 15, Table 1: levels 1-20, the attack rank from 10th level and the spells, in one row. After 10th
    a fighter gains the ranks and ignores the spells, a magic-user the reverse (fighting as a 10th-level elf); the
    THAC0 shown is the fighter's. The saves are the elf's (PG p. 14: "follow the rules from the Basic Set"), as at
    10th level from there on. Hit points: 1d6 a level to 9th, then 2 a level (p. 14), on both paths."""
    rows = []
    for r in G13.XP:
        lv, rank_he = int(r[0]), r[2]
        rank = EN_RANK.get(rank_he)
        xp_s = r[1].split(" (")[0] + ("*" if lv == 17 else "")  # 2,250,000 in GAZ13; 2,350,000 in the RC and GAZ5
        rows.append(dict(level=str(lv), rank=rank_he, xp=xp_s, hd=hit_dice(lv, 6, 2),
                         thac0=T.THAC0_RANK[rank] if rank else T.by_range(T.THAC0_FIGHTER, lv),
                         saves=T.by_range(T.ELF_SAVES, min(lv, 10)), spells=[int(v) for v in r[3:] if v],
                         col=0, rank_en=rank))
    return rows


_ONLY = {"הקוסם בלבד", "הכוהן בלבד", "הדרואיד בלבד"}
_NEW_SPELLS = {t[0]: t for t in G13.MU_SPELLS + G13.SHAMAN_SPELLS + G13.RADIANCE_SPELLS}
assert len(_NEW_SPELLS) == len(G13.MU_SPELLS + G13.SHAMAN_SPELLS + G13.RADIANCE_SPELLS)
_RC_SPELLS = {"smu": SP.MU, "scl": SP.CLERIC, "sdr": SP.DRUID}


def gaz13_spells(lists, new=None):
    """Gazetteer spell lists {level: [(English, Hebrew, link key, reversible)]} as sheet spells. A spell described in
    the Gazetteer (a key without "smu:"/"scl:"/"sdr:", "sp-" stripped) takes its range and duration from `new`
    (GAZ13's by default) and is tagged; the others are the RC spell of the key, with its range and duration (the
    caster-only ranges as "המטיל בלבד")."""
    new = _NEW_SPELLS if new is None else new
    out = {}
    for lv, spells in lists.items():
        out[lv] = []
        for en, he, key, rev in spells:
            if ":" not in key:
                t = new[key.removeprefix("sp-")]
                rng, dur, tag = t[4], t[5], "רשומון"
            else:
                kind, name = key.split(":", 1)
                found = [s for book in [_RC_SPELLS[kind]] + list(_RC_SPELLS.values()) for spl in book.values()
                         for s in spl if s["en"].lower() == name.lower()]
                assert found, key
                rng, dur, tag = found[0]["range"], found[0]["duration"], None
                rng = "המטיל בלבד" if rng in _ONLY else rng
            out[lv].append(dict(en=en, he=he, range=rng, duration=dur, reversible=bool(rev), tag=tag))
    return out


def shaman_table():
    """GAZ13 PG p. 27, Table 3: shaman level, the extra XP, shaman spells by spell level 1-7."""
    head = ("<tr><th rowspan=2>דרגת<br>שאמאן</th><th rowspan=2>נק״נ נוספות</th>"
            '<th class="grp sep" colspan=7>לחשי שאמאן ביום, לפי עוצמה</th></tr><tr>'
            + "".join(f'<th{" class=sep" if i == 0 else ""}>{i + 1}</th>' for i in range(7)) + "</tr>")
    body = "".join(f'<tr><td class="lv">{r[0]}</td><td>{r[1]}</td>'
                   + "".join(f'<td{" class=sep" if i == 0 else ""}>{v or "–"}</td>' for i, v in enumerate(r[2:]))
                   + "</tr>" for r in G13.SHAMAN_XP)
    return f"<table><thead>{head}</thead><tbody>{body}</tbody></table>"


SHAMAN_ABOUT = [  # GAZ13 PG p. 26
    "<b>מי:</b> רפאל בוחר את השאמאנים ומסמן אותם ב\"אות רפאל\", כתם סגלגל על המצח והעיניים. בלי הסימן אי אפשר "
    "להיעשות שאמאן. השאמאן הוא אלף צללים, עם הלחימה והלחשים של אלף, ובנוסף מקבל לחשי שאמאן כמו שכוהן מקבל לחשים.",
    "<b>גביש נשמה:</b> בלי גביש אין לחשי שאמאן. גביש \"של הדרגה הראשונה\" נותן לחשים מעוצמה 1 בלבד; גביש ללחשים "
    "גבוהים יותר משיגים במסע נוסף. את הגביש הראשון משיגים בהרפתקה שהשופט נותן.",
    "<b>עלייה בדרגה:</b> השחקן מחלק את הנק״נ כרצונו בין הטבלה של אלף הצללים (עמוד 2) לבין הנק״נ הנוספות של השאמאן "
    "(כאן), אבל דרגת השאמאן לעולם לא גבוהה מהדרגה הרגילה. דרגת שאמאן 1 דורשת 2,000 נק״נ, אחרי הרפתקאות כאלף צללים "
    "בדרגה 1. אחרי דרגה 22: 125,000 נק״נ לכל דרגה, בלי לחשים נוספים.",
    "<b>לחימה:</b> השאמאן לא משתפר בלחימה אחרי דרגה 10: אין לו דרגות התקפה, אפשרויות הקרב של הלוחם או התקפות "
    "מרובות.",
    "<b>לחשים:</b> השאמאן מתפלל, ורפאל נותן את הלחשים שלדעתו הרוויח (רשימה בסוף הדף). יכולות נוספות באות עם הדרגות; "
    "השופט מגלה אותן בזמנן.",
    "<b>חמולה ומקדש:</b> שאמאן הוא \"חסר חמולה\" ומשרת את כל אלפי הצללים. בדרגה 9 הוא יכול לבנות מקדש רפאל במערה ליד "
    "ארצות אלפי הצללים.",
]

SHADOW_ELF = dict(
    name="אלף צללים", the="אלף הצללים", file="shadow-elf.html", gaz=13,
    max_level="20 בטבלה; אחרי דרגה 10 לוחם (דרגות התקפה) או קוסם",
    hd="ק6; מדרגה 10: +2 נק״פ", prime="כוח ותבונה (ותבונה 9 לפחות)", armor="כל שריון ומגן", weapons="כל נשק",
    levels=shadow_elf_levels(), ranks=True, table_hint="דרגות 1–20; מדרגה 10 דרגות התקפה ללוחם, לחשים לקוסם",
    spell_levels=9, spells=gaz13_spells(G13.MU_LISTS),
    spell_mode="book", spell_title="ספר הלחשים",
    custom=("לחשים מיוחדים", "לחש שמצאתם במגילה או בספר עתיק"),
    spell_hint=BOOK_HINT + (" לחש המסומן <span class=\"tag light\">רשומון</span> חדש או שונה אצל אלפי הצללים: "
                            "התיאור בדף אלפי הצללים באתר. השאר כמו לחשי הקוסם באותו שם."),
    about=[
        "<b>לוחם וקוסם:</b> לובש כל שריון, נלחם בכל נשק ומטיל לחשים מרשימות אלפי הצללים (עוצמה 1–9), עם ספר לחשים "
        "כמו של הקוסם. אלה רמות הקסם של אלפי אלפהיים (GAZ5): שואלים את השופט אם הוא מתיר אותן.",
        "<b>אחרי דרגה 10 בוחרים דרך:</b> <b>לוחם</b> צובר דרגות התקפה ומתעלם מהלחשים החדשים בטבלה; <b>קוסם</b> "
        "מקבל את הלחשים ונלחם לתמיד כאלף בדרגה 10 (THAC0 13). הנק״נ זהות לשניהם, וגלגולי ההצלה נשארים כמו בדרגה 10.",
        "<b>לוחם בצבא:</b> ב-850,000 נק״נ אפשרויות הקרב של הלוחם (מכה, הדיפה, פירוק מנשק) ושתי התקפות בסיבוב; "
        "ב-1,600,000: חצי נזק מכל נשיפה; ב-2,600,000: שלוש התקפות. אף פעם לא ארבע.",
        "<b>זיוונות</b> עד 30 מ׳. <b>עין חדה:</b> כשמחפשים משהו (לא רק דלת סודית) במקום הנכון, המנחה מגלגלת ק6 "
        "ומוצאים ב-1–2. <b>חסין</b> לשיתוק של גועל ושל אל-מתים אחרים (שיתוק אחר פועל כרגיל).",
        "<b>שפות:</b> אלפי הצללים (ניב של האלפית), שפת הנטייה, גנולית, אורקית והובגובלינית. <b>חמולה:</b> כל אלף "
        "צללים שייך לחמולה, ובדרך כלל היא קובעת את עירו. <b>מבצר:</b> בדרגה 9, במערה ליד ארצות אלפי הצללים.",
        "<b>* דרגה 17:</b> 2,250,000 נק״נ כך ברשומון; באוגדן הכללים ובאלפהיים 2,350,000.",
        "<b>דרישה ראשית:</b> כוח ותבונה 13 ומעלה: +5% נק״נ; תבונה 16 ומעלה וכוח 13 ומעלה: +10%.",
    ],
)

def ethengar_levels():
    """GAZ12 PG p. 16, the Shaman Experience Table: levels 1-36, spells by spell level 1-7. Saves and attacks as a
    cleric (p. 14). Hit dice "1d4+1 per level, 9d4+1 maximum, +1 per level thereafter": read as 1d4+1 a level (as
    the hakomon's, p. 12) to 9th, then +1 a level."""
    rows = []
    for r in G12.SHAMAN_XP:
        lv = int(r[0].rstrip("*"))
        rows.append(dict(level=str(lv), xp=r[1], hd=f"{lv}ק4+{lv}" if lv <= 9 else f"9ק4+{lv}",
                         thac0=T.by_range(T.THAC0_CTD, lv), saves=T.by_range(T.CLERIC_SAVES, lv),
                         spells=[int(v) for v in r[2:] if v.isdigit()], col=1, animal=-(-lv // 4)))
    return rows


def _plain(text):
    """«label|key» links of the Gazetteer data as their label."""
    return re.sub(r"«([^|»]*)\|[^»]*»", r"\1", text)


ETHENGAR_NEW = {t[0]: t for t in G12.SHAMAN_SPELLS}


# ---- the halfling Master, GAZ8 Player's Booklet pp. 19-24 (data/gaz_shires.py)
# Master rows of the table (p. 20): attack rank and what the note gives, by Master level (the notes column).
MASTER_RANKS = {8: "B", 11: "C", 14: "D", 17: "E", 20: "F", 23: "G", 26: "H", 29: "I", 32: "J", 35: "K"}
MASTER_NOTE_SHORT = {8: "חצי נזק מלחשים", 14: "אפשרויות הקרב, 2 התקפות", 26: "חצי נזק מנשיפה",
                     30: "מאסטר עליון", 32: "נתיב הגיבור האפי", 35: "3 התקפות"}


def master_levels():
    """The halfling's levels 1-8 (rank A at 8th), then Master levels 1-35 (GAZ8 PB p. 20). Ranks follow the
    table's notes (B at Master 8, 300,000 XP, as the RC halfling's B; ... K at Master 35); before Master 8 the rank
    stays A. Hit points: the halfling's 8d6, +1 a Master level (p. 19). Saves stay the halfling's at 8th; turning
    undead as a cleric of the Master level; infravision 3 m a Master level from the 2nd."""
    rows = demi_levels(T.HALFLING_XP, 6, 0, T.HALFLING_SAVES, T.HALFLING_RANKS[:1])
    for r in rows:
        r.update(note="", infra="")
    rank = "A"
    for lv, xp_s, _note, spells in G8.MASTER_TABLE:
        rank = MASTER_RANKS.get(lv, rank)
        rows.append(dict(level=f"מ{lv}", rank=T.RANK_HE[rank], xp=xp_s, hd=f"8ק6+{lv}", thac0=T.THAC0_RANK[rank],
                         saves=T.by_range(T.HALFLING_SAVES, 8), spells=[int(v) for v in spells.split()], col=0,
                         rank_en=rank, note=MASTER_NOTE_SHORT.get(lv, ""), infra=ltr(f"{3 * (lv - 1)} מ׳") if lv > 1 else "–"))
    return rows


# The new or changed Master spells (PB pp. 21-24): range, duration, reversible; None = as the RC spell.
MASTER_NEW = {
    "ידיעת כוונה": ("0 (המאסטר בלבד)", "סיבוב לכל דרגה", True), "זוהר": ("47 מ׳", "6 תורים", False),
    "חנית קוצים": ("מגע", "2 סיבובים", False),
    "הליכה על המים": ("0 (המאסטר או יצור שנגע בו)", "סיבוב לכל דרגה", False),
    "שקט": ("40 מ׳", "מיוחד", False), "הדיפת ברק": ("40 מ׳", "מיידי", False),
    "הדיפת חומר דומם": ("40 מ׳", "סיבוב לכל דרגה", False), "צעקה": ("40 מ׳", "מיידי", False),
    "לבישת צורת חיה": ("0", "עד שהמאסטר מפסיק", False), "אחיזת האדמה": ("מגע", "תמידי", False),
    "אגרוף הצמחים": ("47 מ׳", "סיבוב לכל דרגה", False),
}


def master_spells():
    """GAZ8 PB p. 21, the Master's lists: RC spells at the Master's spell levels (their RC range and duration) and,
    starred, the new or changed ones (tagged). Produce Fire comes with its new reverse, Quench Fire."""
    rc = {s["en"].lower(): s for book in _RC_SPELLS.values() for spl in book.values() for s in spl}
    out = {}
    for lv, text in G8.MASTER_SPELLS:
        text = text.replace(" (והפוך: כיבוי אש*)", "*").rstrip(".")
        out[int(lv)] = []
        for m in re.finditer(r"«([^|»]+)\|[a-z]+:([^»]+)»(\*?)|([^,«»]+?)\*", text):
            he, en, star, new = m.groups()
            if new:
                he = new.strip()
                rng, dur, rev = MASTER_NEW[he]
                spell = dict(en=he, he=he, range=rng, duration=dur, reversible=rev, tag="רשומון")
            else:
                base = rc[en.lower()]
                rng = "המטיל בלבד" if base["range"] in _ONLY else base["range"]
                spell = dict(en=en, he=he, range=rng, duration=base["duration"],
                             reversible=base["reversible"] or bool(star and en == "Produce Fire"),
                             tag="רשומון" if star else None)
            out[int(lv)].append(spell)
    assert sum(map(len, out.values())) == 63, sum(map(len, out.values()))  # nine a level (p. 21)
    return out

GAZ_CLASSES = {
    "dwarf-cleric": dict(
        name="גמד־כוהן", the="הגמד־הכוהן", file="dwarf-cleric.html", gaz=6,
        max_level="12, ואחריה דרגות התקפה",
        hd="ק6; מדרגה 10: +2 נק״פ", prime="כוח וחוכמה (כושר וחוכמה 9 לפחות)", armor="כל שריון ומגן",
        weapons="גרזן קרב, גרזן יד ופטיש מלחמה",
        levels=dwarf_cleric_levels(), ranks=True, table_hint="דרגות 1–12 ודרגות התקפה",
        spell_levels=6, spells={lv: SP.CLERIC[lv] for lv in range(1, 7)},
        spell_mode="prepared", spell_title="הלחשים שלי",
        custom=("מתנות מקגיאר", "לחש מיוחד שקגיאר העניק רק לך"),
        spell_hint=("כמו כוהן: אחרי שינה טובה הגמד־הכוהן מתפלל שעה ומקבל את לחשיו, החל מדרגה 2, מכל לחשי הכוהנים "
                    "(באישור השופט). <b>הכנתי היום:</b> סמנו בעיפרון את הלחשים שבחרתם להיום, לפי מספר הלחשים ליום "
                    "בטבלה. לחש שהוטל נעלם, אז מוחקים את הסימון. קגיאר לא אוהב לחשים הרסניים, ובמיוחד לחשים הפוכים."),
        about=[
            "<b>סוד:</b> בני אדם לא יודעים שיש כוהנים בין הגמדים. הגמד־הכוהן כמעט אף פעם לא מגלה למי שאינו גמד "
            "שהוא כוהן, ומרפא מי שאינו גמד רק אם הוא חבר קרוב או כשהחבורה כולה בסכנה. הרשומון מציע שני דפים: "
            "אחד גלוי (לחימה, נק״פ, דרגה וציוד) ואחד סודי (לחשים ונק״נ אמיתיות).",
            "<b>לחשים:</b> מדרגה 2, לחשי כוהנים מעוצמה 1–6, כמו כוהן. קגיאר בורא ולא אוהב לחשים הרסניים, ובמיוחד "
            "לחשים הפוכים: מי שמגזים מקבל נזיפה, ובסוף הופך לגמד רגיל ולא מטיל עוד לחשים. החייאת מתים רק על גמדים.",
            "<b>אין גירוש אל-מתים.</b> <b>נטייה:</b> דמות שחקן משרתת את קגיאר והיא מסדר.",
            "<b>נשקים:</b> גרזן קרב, גרזן יד ופטיש מלחמה. עם שליטה בנשק גם פטיש הטלה, הלברד, גרזן מוט, ברדיש וגרזן "
            "לוכאבר (נשק מוט: −3 להתקפה, הגמד נמוך מדי). בצרה כל נשק של גמד, אבל רק ביכולת של איש רגיל.",
            "<b>כמו גמד:</b> זיוונות עד 20 מ׳, גילוי מלכודות ובנייה (1–2 בק6, המנחה מגלגלת), השפות הנוספות "
            "(גמדים, נומים, גובלינים, קובולדים) וגלגולי ההצלה של הגמד. מתקיף בטור הלוחמים.",
            "<b>אחרי דרגה 12:</b> לא עולה בדרגה, אבל צובר <b>דרגות התקפה</b> שמשפרות את ה-THAC0. ב-1,000,000 נק״נ: "
            "חצי נזק מכל לחש או יכולת דמוית לחש. ב-2,000,000: אפשרויות הקרב של הלוחם ושתי התקפות בסיבוב; "
            "ב-2,600,000: שלוש. אף פעם לא ארבע, ופירוק מנשק לא עובד מול יצור ענק.",
            "<b>דרישה ראשית:</b> כוח וחוכמה 13 ומעלה: +5% נק״נ; חוכמה 16 ומעלה וכוח 13 ומעלה: +10%.",
        ],
    ),
    # Ethengar shaman, GAZ12 PG pp. 14-16.
    "ethengar-shaman": dict(
        name="שאמאן אתנגרי", the="השאמאן האתנגרי", file="ethengar-shaman.html", gaz=12, max_level="36",
        hd="1ק4+1 לדרגה; מדרגה 10: +1 נק״פ", prime="חוכמה (כמו כוהן)",
        armor="בלי שריון מתכת ובלי מגן: שריון עור", weapons="נשק של כוהן, וגם חרב",
        levels=ethengar_levels(), extra=(["פעמים<br>ביום"], lambda r: [str(r["animal"])]),
        extra_title="שפת החיות", table_hint="דרגות 1–36",
        spell_levels=7, spells=gaz13_spells(G12.SHAMAN_LISTS, ETHENGAR_NEW),
        spell_mode="prepared", spell_title="לחשי השאמאן",
        custom=("מתנות מהרוח־המדריך", "לחש מיוחד שהרוח־המדריך נתנה רק לך"),
        spell_hint=("הרוח־המדריך נותנת כל לחש ברשימה כשמגיעים לדרגה המתאימה. <b>הכנתי היום:</b> סמנו בעיפרון את "
                    "הלחשים להיום, לפי הטבלה; לחש שהוטל נמחק. <span class=\"tag light\">רשומון</span> = לחש חדש, "
                    "בדף אתנגר באתר; השאר כמו באוגדן הכללים."),
        about=[
            "<b>כמו כוהן:</b> גלגולי ההצלה וטבלת ההתקפה של הכוהן. דמות שחקן היא נייטרלית. <b>אין כוח על אל-מתים.</b> "
            "בלי שריון מתכת ובלי מגן; מותר להילחם בחרב.",
            "<b>רוח־מדריך:</b> רוח של חיה, שרק השאמאן רואה. היא נותנת ידע על עולם הרוחות, את הלחשים, ויכולת לראות "
            "רוחות לא מוחשיות (בבדיקת ידע רוחות). מגלגלים ק20 בטבלה בעמוד 3: תוספת לתכונה, ומיומנות או יתרון.",
            "<b>המחלה:</b> כשהרוח מופיעה השאמאן חולה, ונשאר עם מום קל לכל חייו: ק6 בעמוד 3, −1 לתכונה אחת. "
            "הרוח יכולה להחזיר את הנקודה בנוכחותה, אבל המום נשאר.",
            "<b>שפת החיות:</b> משוחח עם חיות מהמין של הרוח־המדריך, כמו שיחת חיות, שעה בכל פעם. פעם ביום לכל ארבע "
            "דרגות (בטבלה). <b>מדרגה 12: שינוי צורה</b> לחיית הרוח־המדריך, בעמוד 3.",
            "<b>לחשים:</b> מדרגה 2, לפי הטבלה, מרשימות השאמאן (עוצמה 1–7). מטילים בתוף ובשירה רמה.",
            "<b>המצפון:</b> שאמאן שלא נוהג לפי אמונתו (לא הורגים חיות בלי צורך, לא מתאכזרים אליהן, מפייסים את "
            "הרוחות) מאבד יתרונות או לחשים, עד שהוא מבצע משימה מסוכנת או מפייס את הרוח־המדריך.",
            "<b>דרישה ראשית:</b> חוכמה 13–15 נותנת +5% נק״נ, חוכמה 16–18 נותנת +10% (כמו כוהן; הרשומון לא אומר).",
        ],
    ),
    "shadow-elf": SHADOW_ELF,
    # Halfling Master, GAZ8 PB pp. 19-24; shares the halfling sheet's saved character.
    "halfling-master": dict(
        CLASSES["halfling"], name="זוטון מאסטר", the="הזוטון המאסטר", file="halfling-master.html", gaz=8,
        store="halfling.html", max_level="8, ואחריה דרגות מאסטר 1–35",
        hd="ק6; מדרגת מאסטר 1: +1 נק״פ לדרגה", levels=master_levels(), ranks=True,
        table_hint="דרגות 1–8 של זוטון, ואחריהן דרגות מאסטר מ1–מ35",
        extra=(["ראיית<br>אינפרא", "מה מקבלים"], lambda r: [r["infra"], r["note"]]), extra_title="מאסטר",
        spell_levels=7, spells=master_spells(), spell_mode="prepared", spell_title="לחשי המאסטר",
        custom=("מתנות מהגיבורים העליונים", "לחש מיוחד שנוב נאר, קובר־הם או ברינדורהין העניקו רק לך"),
        spell_hint=("כמו כוהן: המאסטר מתפלל ומקבל לחשים מהגיבורים העליונים, לפי הטבלה, ורק בתוך חמשת המחוזות (עד "
                    "מאסטר עליון, מ30). <b>הכנתי היום:</b> סמנו בעיפרון את הלחשים להיום; לחש שהוטל נמחק. "
                    "<span class=\"tag light\">רשומון</span> = לחש חדש או שונה, בדף חמשת המחוזות באתר."),
        about=[
            "<b>איך נעשים:</b> זוטון בדרגה 8 מלווה מאסטר 4 עד 6 חודשים, לומד את היער ועושה \"הרפתקה גדולה\" "
            "בשבילו. הוא שומר את נקודות הפגיעה ואת יכולות הזוטון, ומדרגת מאסטר 1 (200,000 נק״נ) מתקדם בטבלת "
            "המאסטר. לשם מוסיפים את המחוז: \"ג׳וליאר הית׳רפוט המחוז הגבוה\".",
            "<b>לחשים</b> כמו כוהן, לפי הטבלה, מרשימת המאסטר (עוצמה 1–7), גם בצורה ההפוכה. מחוץ לחמשת המחוזות "
            "אין לחשים חדשים, עד מאסטר עליון (מ30). <b>גירוש אל-מתים</b> ככוהן בדרגת המאסטר (עמוד 3).",
            "<b>היער:</b> מכיר את החיות, העקבות והשבילים במחוזות, ותמיד מוצא שם מים. <b>ראיית אינפרא</b> מהגיבורים "
            "העליונים: 3 מ׳ בדרגת מאסטר 2, ועוד 3 מ׳ לכל דרגה. <b>הסירוב</b> לפי תבונה וחוכמה כפולות.",
            "<b>חובה:</b> מגן על ההין ועל המחוזות; לא צד לשם ספורט. יציאה מהמחוזות להרפתקה בלי שהמורה, שריף או "
            "אות מהגיבורים קראו לו היא עזיבת הייעוד, עד דרגת התקפה ט (מ29). מאסטר שעוזב מאבד את הלחשים והיכולות.",
            "<b>חפצים:</b> כל חפץ קסם של דרואידים, כוהנים, קוסמים ושל כל המקצועות, וכל נשק, שריון וחפץ של זוטונים.",
            "<b>דרגות התקפה</b> לפי הטבלה (ב במ8, ג במ11 ... כ במ35), שמשפרות את ה-THAC0; גלגולי ההצלה נשארים כמו "
            "בדרגה 8 של זוטון. <b>יכולות הזוטון</b> (הסתתרות, בונוסים בקרב) נשארות: ראו את דף הזוטון.",
        ],
    ),
    "shadow-elf-shaman": dict(
        SHADOW_ELF, name="שאמאן אלפי הצללים", the="שאמאן אלפי הצללים", file="shadow-elf-shaman.html",
        prime="חוכמה ותבונה (שתיהן 9 לפחות)", shaman=True,
        shaman_spells=gaz13_spells(G13.SHAMAN_LISTS),
        about=SHADOW_ELF["about"][:1] + [
            "<b>אחרי דרגה 10:</b> השאמאן ממשיך כקוסם: מקבל את הלחשים שבטבלה ונלחם לתמיד כאלף בדרגה 10 (THAC0 13), "
            "בלי דרגות התקפה. גלגולי ההצלה נשארים כמו בדרגה 10. <b>לחשי שאמאן</b> וטבלה משלהם בעמוד 3."]
        + SHADOW_ELF["about"][3:-1]
        + ["<b>דרישה ראשית:</b> חוכמה ותבונה 13 ומעלה: +5% נק״נ; חוכמה 16 ומעלה ותבונה 13 ומעלה: +10%."],
    ),
}
CLASSES.update(GAZ_CLASSES)

# Text written for the new sheets uses plain signs and ranges; fix() wraps them for RTL.
for _k in ("fighter", "elf", "halfling", "druid", "mystic", *GAZ_CLASSES):
    CLASSES[_k]["about"] = [fix(a) for a in CLASSES[_k]["about"]]
    CLASSES[_k]["hd"] = fix(CLASSES[_k]["hd"])
SHAMAN_ABOUT = [fix(a) for a in SHAMAN_ABOUT]


# ---------------------------------------------------------------- ascending AC copies (an addition)
# sheets/<class>-aac.html: the same sheet with ascending armor class and an attack bonus instead of THAC0.
# The maths is the one on ref/ascending-ac.html (data/ascending_ac.py): ascending AC = 19 − AC,
# attack bonus = 19 − THAC0; hit when d20 + bonus + adjustments >= the target's ascending AC.
AAC_SWAPS = [
    ("שמשפרות את ה-THAC0", "שמגדילות את תוסף ההתקפה"),
    ("−2</span> לדירוג השריון מול יצורים גדולים מאדם (דרג״ש 6 נעשה 4)",
     "+2</span> לדירוג השריון העולה מול יצורים גדולים מאדם (13 נעשה 15)"),
    ("−2</span> לדרג״ש.", "+2</span> לדרג״ש העולה."),
    ("<b>בטבלה:</b> דירוג השריון,", "<b>בטבלה:</b> דירוג השריון העולה,"),
    ("<b>דרג״ש, תנועה, התקפות ונזק בידיים</b>", "<b>דרג״ש עולה, תנועה, התקפות ונזק בידיים</b>"),
    ("(THAC0 13)", '(תוסף התקפה <span class="num-ltr">+6</span>)'),
]


def aac_text(html):
    for old, new in AAC_SWAPS:
        html = html.replace(old, new)
    return html


def bonus_panel():
    """Hand-filled attack bonus (ascending AC): bonus + Strength for melee, bonus + Dexterity for missiles."""
    # One grid for the titles and both rows, so every title sits over its own column of boxes.
    def row(label, ability, after=""):
        return (f'<span class="what">{label} <span class="hint">{ability}</span></span>'
                f'<div class="cell"></div><span class="op">+</span>'
                f'<div class="cell"></div><span class="op">=</span><div class="cell total"></div>'
                f'<span class="hint">{after}</span>')
    head = "".join(f'<span class="label head">{t}</span>' for t in
                   ["", "תוסף התקפה", "", "בונוס תכונה", "", "מוסיפים לק20", ""])
    return f"""<div class="panel aac-bonus">
            <h2 class="box-title">גלגולי התקפה <span class="hint">דרג״ש עולה. ממלאים בעיפרון ומעדכנים כשעולים דרגה</span></h2>
            <div class="aac-grid">{head}{row("קרב פנים אל פנים", "כוח", "את בונוס הכוח מוסיפים גם לנזק")}{row("ירי וזריקה", "זריזות")}</div>
          </div>"""


HOWTO_AAC = fix("""<p class="howto"><b>איך תוקפים?</b> ק20 ועוד הסכום. פגעתם אם יצא <b>הדרג״ש העולה</b> של היריב או יותר
(19 פחות הדרג״ש שבספר; בלי שריון 10). 1 טבעי מחטיא, 20 טבעי פוגע אם אפשר.
פער של 20 ומעלה או 2 ומטה? המנחה מחליטה אם בודקים בטבלת הספר.</p>""")


# ---------------------------------------------------------------- page parts

def field(label, value=None):
    inner = f'<div class="filled">{value}</div>' if value else '<div class="write"></div>'
    return f'<div class="field"><span class="label">{label}</span>{inner}</div>'


def field_input(label, key):
    """A line the player can type on before printing (saved in the browser)."""
    return (f'<label class="field"><span class="label">{label}</span>'
            f'<input class="write fill" type="text" data-key="{key}" autocomplete="off"></label>')


def field_select(label, key, options):
    opts = '<option value=""></option>' + "".join(f"<option>{o}</option>" for o in options)
    return (f'<label class="field"><span class="label">{label}</span>'
            f'<select class="write fill" data-key="{key}">{opts}</select></label>')



# The character name on later pages: filled by sheet.js from the name typed on page 1.
NAME_COPY = ('<div class="field"><span class="label">שם הדמות</span>'
             '<div class="write copy" data-copy="name"></div></div>')

ALIGNMENTS = ["סדר", "נייטרלי", "תוהו"]


def page(n, total, inner, label):
    return f"""
  <section class="sheet" aria-label="עמוד {n}: {label}">
    <div class="page">
{inner}
      <div class="foot"><span>{FOOT}</span><span>עמוד {n} מתוך {total}</span></div>
    </div>
  </section>"""


def abilities_panel():
    rows = [
        ("כוח", "פגיעה ונזק בקרב פנים אל פנים"),
        ("תבונה", "שפות; התכונה של הקוסם"),
        ("חוכמה", "הצלה נגד לחשים; התכונה של הכוהן"),
        ("זריזות", "ירי, דירוג שריון ויוזמה"),
        ("כושר", "נקודות פגיעה"),
        ("כריזמה", "איך אחרים מגיבים אליך"),
    ]
    abs_ = "".join(
        f'<div class="ab"><div class="ab-name">{n}<span class="hint">{h}</span></div>'
        f'<div class="cell score"><input class="fill" type="text" inputmode="numeric" maxlength="2" data-key="ab{i}" data-ab="{i}" aria-label="{n}"></div>'
        f'<div class="mod"><output data-mod="{i}" aria-label="בונוס {n}"></output></div></div>'
        for i, (n, h) in enumerate(rows))
    return f"""<div class="panel">
            <h2 class="box-title">תכונות</h2>
            <div class="ab-head label"><span></span><span>ערך</span><span>בונוס</span></div>
            <div class="abilities">{abs_}</div>
          </div>"""


def saves_panel():
    rows = "".join(f'<div class="row"><span>{n}</span><div class="cell"></div></div>' for n in T.SAVE_NAMES)
    return f"""<div class="panel saves">
            <h2 class="box-title">גלגולי הצלה <span class="hint">ק20, שווה או יותר. הערכים בעמוד 2</span></h2>
            {rows}
            <div class="note"><span class="label">בונוס חוכמה נגד לחשים קסומים</span><div class="write"></div></div>
          </div>"""


def party_panel(n=3):
    """The other characters in the group, written in pencil; fills what is left under the saves."""
    row = '<div class="row"><div class="write"></div><div class="write"></div><div class="write"></div></div>'
    return f"""<div class="panel party">
            <h2 class="box-title">החבורה</h2>
            <div class="row head"><span>שם הדמות</span><span>מקצוע</span><span>שחקן</span></div>
            {row * n}
          </div>"""


def combat_strip(aac=False):
    label = "דירוג שריון עולה" if aac else "דירוג שריון"
    return f"""<div class="combat">
            <div class="stat">
              <span class="label">{label}</span>
              <div class="shield" aria-hidden="true">
                <svg viewBox="0 0 46 50"><path d="M23 2 L43 8 V24 C43 36 34 44 23 48 C12 44 3 36 3 24 V8 Z" fill="#fff" stroke="#221c18" stroke-width="2.2" stroke-linejoin="round"/></svg>
              </div>
            </div>
            <div class="stat">
              <span class="label">נקודות פגיעה</span>
              <div class="hp">
                <div class="field"><div class="cell"></div><span class="hint">מרבי</span></div>
                <div class="field"><div class="cell"></div><span class="hint hp-mode"><span class="hp-ask">הקיפו:</span> <button type="button" data-choice="hpmode" value="left">נותרו</button> · <button type="button" data-choice="hpmode" value="damage">נזק שספג</button></span></div>
              </div>
            </div>
            <div class="stat"><span class="label">תנועה</span><div class="cell big"></div></div>
          </div>"""


def thac0_panel():
    """Hand-filled attack roll row (Attack Rolls Table, p. 106): AC −5 to 9, the THAC0 under AC 0."""
    acs = range(-5, 10)
    head = "".join(f'<th{" class=zero" if a == 0 else ""}>{a if a >= 0 else f"−{-a}"}</th>' for a in acs)
    row = "".join(f'<td{" class=zero" if a == 0 else ""}></td>' for a in acs)
    foot = "".join('<td class="zero">THAC0</td>' if a == 0 else "<td></td>" for a in acs)
    return f"""<div class="panel thac0">
            <h2 class="box-title">גלגולי התקפה <span class="hint">ממלאים בעיפרון ומעדכנים כשעולים דרגה</span></h2>
            <table dir="ltr">
              <thead><tr>{head}<th class="lbl" dir="rtl">דירוג השריון של היריב</th></tr></thead>
              <tbody><tr>{row}<th class="lbl" dir="rtl">{dice_in("גלגול נדרש בק20")}</th></tr></tbody>
              <tfoot><tr>{foot}<td></td></tr></tfoot>
            </table>
          </div>"""


HOWTO = """<p class="howto"><b>איך תוקפים?</b> כותבים את THAC0 (מעמוד 2) מתחת לשריון 0, ומשם כל משבצת ימינה קטנה ב-1 ושמאלה גדלה ב-1
(בספר 20 חוזר חמש פעמים לפני 21). מגלגלים ק20 ומוסיפים בונוס <b>כוח</b> בקרב פנים אל פנים או <b>זריזות</b> בירי.
פגעתם אם יצא המספר שמתחת לשריון של היריב או יותר. בקרב פנים אל פנים מוסיפים את בונוס הכוח גם לנזק.</p>"""


def weapons_panel(rows=4):
    body = "".join(f"<tr>{cells(8)}</tr>" for _ in range(rows))
    return f"""<div class="panel">
            <h2 class="box-title">נשקים</h2>
            <table class="weapons">
              <thead>
                <tr>
                  <th rowspan="2">נשק</th>
                  <th class="c" rowspan="2" style="width:4.4em">רמת<br>שליטה</th>
                  <th class="c" rowspan="2" style="width:4em">פגיעה</th>
                  <th class="c" rowspan="2" style="width:4.4em">נזק</th>
                  <th class="c" colspan="3">טווח (מ׳)</th>
                  <th rowspan="2" style="width:6em">הערות</th>
                </tr>
                <tr class="sub">
                  <th class="c" style="width:2.8em">קצר</th>
                  <th class="c" style="width:2.8em">בינוני</th>
                  <th class="c" style="width:2.8em">ארוך</th>
                </tr>
              </thead>
              <tbody>{body}</tbody>
            </table>
          </div>"""


def lined_panel(title, extra="", grow=False):
    style = "display:flex; flex-direction:column" + ("; flex:1; min-height:0" if grow else "")
    return f"""<div class="panel" style="{style}">
              <h2 class="box-title">{title}</h2>
              <div class="lined-box"><div class="lines"></div></div>
              {extra}
            </div>"""


def spells_day_panel(levels, extra="", hint="לפי עוצמת לחש"):
    lv = "".join(f'<span class="lvl">{i}</span>' for i in range(1, levels + 1))
    boxes = '<div class="cell"></div>' * levels
    return f"""<div class="panel">
                <h2 class="box-title">לחשים ליום <span class="hint">{hint}</span></h2>
                <div class="spells-day" style="grid-template-columns: repeat({levels}, 1fr)">{lv}{boxes}</div>
                {extra}
              </div>"""


def class_box(key, cfg):
    """Right-hand column at the bottom of page 1."""
    if key == "dwarf":
        return """<div class="panel">
                <h2 class="box-title">דרגת התקפה <span class="hint">אחרי דרגה 12, לפי עמוד 2</span></h2>
                <div class="write" style="height:1.6em"></div>
              </div>
              <div class="note-box"><b>זיוונות</b> עד 20 מ׳. <b>גילוי</b> מלכודות ובנייה: 1–2 בק6 (המנחה מגלגלת).</div>
              <div class="note-box"><b>שפות:</b> גמדים, נומים, גובלינים, קובולדים.</div>"""
    if key == "thief":
        rows = "".join(f'<div class="row"><span>{s}</span><div class="cell"></div></div>' for s in T.THIEF_SKILL_NAMES)
        return f"""<div class="panel skills">
                <h2 class="box-title">מיומנויות גנב <span class="hint">האחוזים בעמוד 3</span></h2>
                {rows}
              </div>
              <div class="note-box"><b>דקירה מאחור:</b> מאחורי יריב שלא שם לב,
                <span class="num-ltr">+4</span> להתקפה ונזק כפול.</div>"""
    if key == "cleric":
        return spells_day_panel(
            7, '<div class="turn"><span class="label">האל או האמונה שלי</span><div class="write"></div></div>',
            "מדרגה 2, לפי עמוד 2") + f"""<div class="note-box"><b>גירוש אל-מתים:</b> מגלגלים 2ק6
                ובודקים בטבלה בעמוד 3.</div>
              <div class="note-box"><b>רשימת הלחשים</b> נמצאת {cfg['spell_where']}.</div>"""
    if key == "mu":
        return spells_day_panel(
            9, '<div class="turn"><span class="label">המורה שלי</span><div class="write"></div></div>',
            "לפי עמוד 2") + f"""<div class="note-box"><b>ספר הלחשים</b> נמצא {cfg['spell_where']}.
                בלי שריון ובלי מגן!</div>"""
    if key == "fighter":
        return fix("""<div class="panel">
                <h2 class="box-title">הדרך שלי <span class="hint">מדרגה 9: בעל אדמות, פאלאדין, אביר או נוקם</span></h2>
                <div class="write" style="height:1.6em"></div>
              </div>
              <div class="note-box"><b>מדרגה 9:</b> מכה, הדיפה ופירוק מנשק (עמ׳ 104–105).</div>
              <div class="note-box"><b>התקפות מרובות</b> כשמספיק 2 בק20 כדי לפגוע: 2 מדרגה 12, 3 מדרגה 24,
                4 מדרגה 36.</div>""")
    if key == "elf":
        return spells_day_panel(
            5, '<div class="turn"><span class="label">המורה שלי</span><div class="write"></div></div>',
            "לפי עמוד 2") + fix(f"""<div class="note-box"><b>ספר הלחשים</b> נמצא {cfg['spell_where']}.</div>
              <div class="note-box"><b>זיוונות</b> עד 20 מ׳. <b>דלתות סודיות:</b> 1–2 בק6 כשמחפשים.
                <b>חסין</b> לשיתוק של גועל.</div>""")
    if key == "halfling":
        return fix("""<div class="panel">
                <h2 class="box-title">דרגת התקפה <span class="hint">אחרי דרגה 8, לפי עמוד 2</span></h2>
                <div class="write" style="height:1.6em"></div>
              </div>
              <div class="note-box"><b>מול יצור גדול מאדם:</b> −2 לדרג״ש. <b>ירי:</b> +1 להתקפה.
                <b>יוזמה:</b> +1.</div>
              <div class="note-box"><b>הסתתרות</b> בלי לזוז: ביער ובסבך 90%, בתוך מבנה ובצל 33%
                (המנחה מגלגלת).</div>""")
    if key == "druid":
        return spells_day_panel(
            7, '<div class="turn"><span class="label">היער שלי</span><div class="write"></div></div>',
            "לפי עמוד 2") + f"""<div class="note-box"><b>בלי גירוש אל-מתים</b> ובלי מתכת: שריון עור,
                מגן מעץ ועור, נשק קהה מעץ.</div>
              <div class="note-box"><b>רשימת הלחשים</b> נמצאת {fix(cfg['spell_where'])}.</div>"""
    if key == "mystic":
        rows = "".join(f'<div class="row"><span>{T.THIEF_SKILL_NAMES[i]}</span><div class="cell"></div></div>'
                       for i in MYSTIC_THIEF)
        return f"""<div class="panel skills">
                <h2 class="box-title">יכולות גנב <span class="hint">האחוזים בעמוד 3</span></h2>
                {rows}
                <div class="row"><span>אקרובטיקה <span class="hint">אם יש</span></span><div class="cell"></div></div>
              </div>
              <div class="note-box"><b>דרג״ש, תנועה, התקפות ונזק בידיים</b> לפי הדרגה, בעמוד 2.
                מוסיפים בונוס כוח לנזק.</div>"""
    if key == "dwarf-cleric":
        return spells_day_panel(
            6, '<div class="turn"><span class="label">דרגת התקפה <span class="hint">אחרי דרגה 12</span></span>'
               '<div class="write"></div></div>', "מדרגה 2, לפי עמוד 2") + fix(f"""<div class="note-box"><b>אין
                גירוש אל-מתים.</b> <b>זיוונות</b> עד 20 מ׳. <b>גילוי</b> מלכודות ובנייה: 1–2 בק6.</div>
              <div class="note-box"><b>רשימת הלחשים</b> נמצאת {cfg['spell_where']}.</div>""")
    if key == "halfling-master":
        return spells_day_panel(
            7, '<div class="turn"><span class="label">דרגת מאסטר והמחוז <span class="hint">ודרגת התקפה</span></span>'
               '<div class="write"></div></div>', "לפי עמוד 2") + fix(f"""<div class="note-box"><b>גירוש אל-מתים</b>
                בעמוד 3. <b>מול גדול מאדם:</b> −2 לדרג״ש. <b>ירי:</b> +1. <b>יוזמה:</b> +1.</div>
              <div class="note-box"><b>רשימת הלחשים</b> נמצאת {cfg['spell_where']}.</div>""")
    if key == "ethengar-shaman":
        return spells_day_panel(
            7, '<div class="turn"><span class="label">רוח־המדריך <span class="hint">עמוד 3</span></span>'
               '<div class="write"></div></div>', "מדרגה 2, לפי עמוד 2") + fix(f"""<div class="note-box"><b>אין
                כוח על אל-מתים.</b> מטילים רק עם תוף ושירה. <b>שפת החיות</b> לפי עמוד 2.</div>
              <div class="note-box"><b>רשימת הלחשים</b> נמצאת {cfg['spell_where']}.</div>""")
    if key == "shadow-elf":
        return spells_day_panel(
            9, '<div class="turn"><span class="label">מדרגה 10 <span class="hint">לוחם או קוסם</span></span>'
               '<div class="write"></div></div>', "לפי עמוד 2") + fix(f"""<div class="note-box"><b>ספר הלחשים</b>
                נמצא {cfg['spell_where']}.</div>
              <div class="note-box"><b>זיוונות</b> עד 30 מ׳. <b>עין חדה:</b> 1–2 בק6 כשמחפשים.
                <b>חסין</b> לשיתוק של אל-מתים.</div>""")
    if key == "shadow-elf-shaman":
        return spells_day_panel(9, hint="לחשי אלף, לפי עמוד 2") + spells_day_panel(
            7, '<div class="turn"><span class="label">גביש הנשמה <span class="hint">עד עוצמה</span></span>'
               '<div class="write"></div></div>', "לחשי שאמאן, לפי עמוד 3").replace(
                "לחשים ליום <span", "לחשי שאמאן <span") + fix(f"""<div class="note-box"><b>ספר הלחשים</b>
                {cfg['spell_where']}, <b>לחשי השאמאן</b> {cfg['shaman_where']}.</div>""")
    raise KeyError(key)


def page_one(cfg, total):
    key, name, aac = cfg["key"], cfg["name"], cfg.get("aac")
    tag = '<span class="aac-tag">דרג״ש עולה</span>' if aac else ""
    id_row = field_input("שם השחקן", "player") + field_select("נטייה", "alignment", ALIGNMENTS) + field("מקצוע", name) + field("דרגה")
    looks = "".join(field_input(label, k) for label, k in
                    [("גיל", "age"), ("שיער", "hair"), ("עיניים", "eyes"), ("גובה", "height"), ("משקל", "weight")])
    inner = f"""      <header class="hd">
        <div class="hd-main">
          <div class="brand"><h1>דף דמות</h1><span class="tags">{tag}<span class="class-tag">{name}</span></span></div>
          <label class="field name"><span class="label">שם הדמות</span><input class="write fill" type="text" data-key="name" autocomplete="off"></label>
          <div class="id-grid">{id_row}</div>
          <div class="id-grid xp">{field("נקודות ניסיון")}{field("נקודות ניסיון לדרגה הבאה")}{field_input("התאמת נק״נ", "xpadj")}</div>
          <div class="id-grid five">{looks}</div>
        </div>
        <div class="portrait">
          <label class="portrait-pick" title="העלאת תמונה">
            <input type="file" accept="image/*" data-portrait hidden>
            <img alt="תמונת הדמות" data-portrait-img hidden>
            <span class="hint">ציירו כאן את הדמות<span class="screen-only"><br>או לחצו להעלאת תמונה</span></span>
          </label>
          <button type="button" class="portrait-clear screen-only" data-portrait-clear hidden>הסרת התמונה</button>
        </div>
      </header>
      <div class="strip">
        <div><span class="label">קוביית פגיעה</span><b>{dice_in(cfg['hd'])}</b></div>
        <div><span class="label">דרישה ראשית</span><b>{cfg['prime']}</b></div>
        <div><span class="label">שריון</span><b>{cfg['armor']}</b></div>
        <div><span class="label">נשקים</span><b>{cfg['weapons']}</b></div>
      </div>
      <div class="body">
        <div class="col">
          {abilities_panel()}
          {saves_panel()}
          {party_panel()}
        </div>
        <div class="col">
          {combat_strip(aac)}
          {bonus_panel() if aac else thac0_panel()}
          {HOWTO_AAC if aac else HOWTO}
          {weapons_panel()}
          <div class="two-up" style="flex:1; min-height:0">
            {lined_panel("יכולות ומיומנויות כלליות", '<div class="field" style="margin-top:.4em"><span class="label">שפות</span><div class="write"></div></div>')}
            <div class="col" style="gap:.9em">
              {class_box(key, cfg)}
            </div>
          </div>
        </div>
      </div>"""
    return page(1, total, inner, "דף דמות")


# ---------------------------------------------------------------- reference pages

# BECMI level titles (data/titles.py, an addition: the RC has none), by sheet key. Druid and mystic have none.
TITLES = {cid: {lv: t for lv, t, _ in rows} | {"top": top}
          for cid, _, _, top, _, rows, _ in TI.CLASSES}


def level_title(cfg, r):
    """The title for a row of the level table: the book's title up to 9th level (8th for the halfling), then
    a ditto mark up to the Expert booklet's top level ("לורד בדרגה 12"); nothing on attack rank rows."""
    t = TITLES.get({"mu": "magic-user"}.get(cfg["key"], cfg["key"]))
    if not t or r.get("is_rank") or not r["level"]:
        return ""
    lv = int(r["level"])
    return t.get(lv) or ("״" if lv < 37 else "")


def progression_table(cfg):
    levels = cfg["levels"]
    titled = {"mu": "magic-user"}.get(cfg["key"], cfg["key"]) in TITLES
    n_sp = cfg.get("spell_levels", 0)
    rank = cfg["key"] == "dwarf" or cfg.get("ranks")
    ex_head, ex_cols = cfg.get("extra", ((), None))
    aac = cfg.get("aac")
    attack = "תוסף<br>התקפה" if aac else "THAC0"
    head1 = ("<tr><th rowspan=2>דרגה</th>" + ("<th rowspan=2>תואר</th>" if titled else "")
             + ("<th rowspan=2>דרגת<br>התקפה</th>" if rank else "")
             + f"<th rowspan=2>נקודות ניסיון</th><th rowspan=2>קוביות<br>פגיעה</th><th rowspan=2>{attack}</th>"
             + '<th class="grp sep" colspan=5>גלגולי הצלה</th>'
             + (f'<th class="grp sep" colspan={n_sp}>לחשים ביום, לפי עוצמה</th>' if n_sp else "")
             + (f'<th class="grp sep" colspan={len(ex_head)}>{cfg.get("extra_title", "יכולות מיסטיקן")}</th>' if ex_head else "") + "</tr>")
    head2 = ("<tr>" + "".join(f'<th{" class=sep" if i == 0 else ""}>{n}</th>' for i, n in enumerate(T.SAVE_SHORT))
             + "".join(f'<th{" class=sep" if i == 0 else ""}>{i + 1}</th>' for i in range(n_sp))
             + "".join(f'<th{" class=sep" if i == 0 else ""}>{h}</th>' for i, h in enumerate(ex_head)) + "</tr>")
    body = ""
    for r in levels:
        sp = r.get("spells") or []
        sp_cells = "".join(f'<td{" class=sep" if i == 0 else ""}>{sp[i] if i < len(sp) else "–"}</td>' for i in range(n_sp))
        cls = ' class="rank"' if r.get("is_rank") else ""
        body += (f'<tr{cls}><td class="lv">{r["level"]}</td>'
                 + (f'<td class="title">{level_title(cfg, r)}</td>' if titled else "")
                 + (f'<td class="lv">{r["rank"]}</td>' if rank else "")
                 + f'<td>{r["xp"]}</td><td>{dice(r["hd"])}</td>'
                 + (f'<td>{attack_bonus(r)}</td>' if aac else f'<td>{r["thac0"]}</td>')
                 + "".join(f'<td{" class=sep" if i == 0 else ""}>{s}</td>' for i, s in enumerate(r["saves"]))
                 + sp_cells
                 + ("".join(f'<td{" class=sep" if i == 0 else ""}>{v}</td>' for i, v in enumerate(ex_cols(r)))
                    if ex_cols else "")
                 + "</tr>")
    return f"<table><thead>{head1}{head2}</thead><tbody>{body}</tbody></table>"


def thief_skills_table():
    head = "<tr><th>דרגה</th>" + "".join(f"<th>{s}</th>" for s in T.THIEF_SKILL_NAMES) + "</tr>"
    body = "".join(f'<tr><td class="lv">{lv}</td>' + "".join(f"<td>{v}%</td>" for v in T.THIEF_SKILLS[lv]) + "</tr>"
                   for lv in range(1, 37))
    return f"<table><thead>{head}</thead><tbody>{body}</tbody></table>"


TURN_HE = {"T": "ג", "D": "ה", "D+": "ה+", "D#": "ה#"}


def turn_table():
    head = ("<tr><th>אל-מת</th>" + "".join(f"<th>{lv}</th>" for lv in T.TURN_LEVELS) + "</tr>")
    body = ""
    for u in T.TURN_UNDEAD:
        body += f'<tr><td class="txt"><b>{u}</b></td>' + "".join(
            f"<td>{TURN_HE.get(v, v)}</td>" for v in T.TURN[u]) + "</tr>"
    return f'<table class="turn-table"><thead>{head}</thead><tbody>{body}</tbody></table>'


TURN_LEGEND = ("<b>מספר</b> = מגלגלים 2ק6, ומצליחים בתוצאה שווה או גבוהה יותר. "
               "<b>ג</b> = גירוש בלי לגלגל. <b>ה</b> = השמדה בלי לגלגל. <b>–</b> = אי אפשר לגרש. "
               "<br>בהצלחה המנחה מגלגלת 2ק6: כמה קוביות פגיעה של אל-מתים בורחים (תמיד לפחות אחד). "
               "<b>ה</b> = הם מושמדים במקום לברוח. <b>ה+</b> = השמדה של 3ק6 קוביות פגיעה. <b>ה#</b> = השמדה של 4ק6. "
               "נכשלתם מול אל-מת מסוים? אי אפשר לנסות שוב לגרש אותו באותו קרב.")


def page_ref(cfg, total):
    about = "".join(f"<li>{a}</li>" for a in cfg["about"])
    hint = cfg.get("table_hint") or ("דרגות 1–12 ודרגות התקפה" if cfg["key"] == "dwarf" else "דרגות 1–36")
    hint = fix(hint)
    the = cfg.get("the") or "ה" + cfg["name"]
    inner = f"""      <header class="hd2">
        <h1>טבלת {the}</h1>
        <p class="find-row" style="margin:0">מוצאים את השורה של <b>הדרגה שלכם</b> ומעתיקים את המספרים לעמוד 1. כשעולים דרגה, חוזרים לכאן.</p>
      </header>
      <div class="panel"><h2 class="box-title">מה {the} יודע לעשות <span class="hint">דרגה מרבית: {cfg['max_level']}</span></h2><ul class="bullets">{about}</ul></div>
      <div class="panel ref dense"><h2 class="box-title">עלייה בדרגה <span class="hint">{hint}</span></h2>{progression_table(cfg)}</div>"""
    return page(2, total, inner, f"טבלת {the}")


# Mystic abilities (p. 31) and unarmed attack equivalents (p. 30), shortened from reference.MYSTIC_ABILITIES.
MYSTIC_ABILITIES = [
    ("מודעות", 2, "מופתע רק ב-1 בק6."),
    ("ריפוי עצמי", 4, "פעם ביום: מתרכז סיבוב אחד ומרפא לעצמו נקודת פגיעה אחת לכל דרגה."),
    ("דיבור עם חיות", 6, "מדבר עם כל חיה רגילה או ענקית, כמה שרוצה. החיה לא חייבת לענות."),
    ("עמידות", 8, "חצי נזק מכל לחש ונשיפה שגורמים נזק, רבע בגלגול הצלה מוצלח (מעגלים למטה, לפחות 1)."),
    ("דיבור עם כל אחד", 10, "מדבר עם כל יצור חי שיש לו שפה, כמה שרוצה."),
    ("מחסום מוח", 12, "חסין לתע״ח, עצירה והאטה, להקסמה, למשימה ולפיקוד."),
    ("היעלמות", 14, "פעם ביום: מתרכז סיבוב, ואף יצור חי או אל-מת לא רואה אותו, סיבוב לכל דרגה או עד שהוא תוקף."),
    ("מגע עדין", 16, "פעם ביום, בגלגול פגיעה: הקסמה, ריפוי כל, מוות, משימה או שיתוק. בלי גלגול הצלה; 24 שעות "
                     "(המוות לתמיד). לא עובד על יצור עם יותר קוביות פגיעה מדרגת המיסטיקן."),
]


def page_mystic(n, total):
    head = "<tr><th>דרגה</th>" + "".join(f"<th>{T.THIEF_SKILL_NAMES[i]}</th>" for i in MYSTIC_THIEF) + "</tr>"
    body = "".join(f'<tr><td class="lv">{lv}</td>' + "".join(f"<td>{T.THIEF_SKILLS[lv][i]}%</td>" for i in MYSTIC_THIEF)
                   + "</tr>" for lv in range(1, 17))
    abil = "".join(f"<li><b>{name}</b> (דרגה {lv}): {fix(text)}</li>" for name, lv, text in MYSTIC_ABILITIES)
    unarmed = " · ".join(f"מדרגה {lv}: {fix(w)}" for lv, w in T.MYSTIC_UNARMED)
    inner = f"""      <header class="hd2">
        <h1>יכולות מיסטיקן</h1>
        {NAME_COPY}
      </header>
      <div class="panel ref dense"><h2 class="box-title">יכולות גנב <span class="hint">כמו גנב באותה דרגה</span></h2>
        <table><thead>{head}</thead><tbody>{body}</tbody></table>
        <p class="legend">{dice_in("מגלגלים ק100. הצלחה אם התוצאה שווה לאחוז או נמוכה ממנו. "
                                   "את מציאת מלכודות, תנועה חרישית והתחבאות בצללים המנחה מגלגלת בסוד.")}</p></div>
      <div class="panel"><h2 class="box-title">יכולות מיסטיקן <span class="hint">לפי דרגה</span></h2>
        <ul class="bullets">{abil}</ul></div>
      <div class="panel"><h2 class="box-title">ידיים חשופות <span class="hint">פוגעות כמו נשק מיוחד, בלי הבונוסים שלו</span></h2>
        <p class="legend" style="margin:0">{unarmed}.</p></div>
      {lined_panel("הערות", grow=True)}"""
    return page(n, total, inner, "יכולות מיסטיקן")


def page_shaman(cfg, n, total):
    """GAZ13 PG pp. 26-27: the shaman's rules and Table 3."""
    about = "".join(f"<li>{a}</li>" for a in SHAMAN_ABOUT)
    inner = f"""      <header class="hd2">
        <h1>השאמאן</h1>
        {NAME_COPY}
      </header>
      <div class="panel"><h2 class="box-title">דרך השאמאן <span class="hint">מדריך השחקנים של GAZ13, עמ׳ {ltr("26–27")}</span></h2>
        <ul class="bullets">{about}</ul></div>
      <div class="panel ref dense"><h2 class="box-title">דרגות שאמאן <span class="hint">נק״נ נוספות, על הנק״נ של אלף הצללים</span></h2>
        {shaman_table()}</div>
      <div class="panel"><h2 class="box-title">דרגת השאמאן שלי</h2>
        <div class="id-grid xp">{field("דרגת שאמאן")}{field("נק״נ נוספות")}{field("לדרגה הבאה")}</div></div>
      {lined_panel("הערות: גבישי נשמה, יכולות ומשימות", grow=True)}"""
    return page(n, total, inner, "השאמאן")


def page_spirit(cfg, n, total):
    """GAZ12 PG pp. 14-15: the spirit guide (1d20), the shaman's illness (1d6), the advantages."""
    guides = "".join(f'<tr><td class="lv">{r[0]}</td><td class="txt">{r[1]}</td><td>{fix(r[2])}</td>'
                     f'<td class="txt">{_plain(r[3])}</td></tr>' for r in G12.GUIDES)
    ill = "".join(f'<tr><td class="lv">{r[0]}</td><td class="txt">{r[1]}</td><td class="txt">{r[2]}</td></tr>'
                  for r in G12.ILLNESS)
    adv = "".join(f"<li><b>{he}:</b> {fix(_plain(text))}</li>" for _, he, text in G12.ADVANTAGES)
    inner = f"""      <header class="hd2">
        <h1>הרוח־המדריך</h1>
        {NAME_COPY}
      </header>
      <div class="panel"><div class="id-grid xp">{field("רוח החיה")}{field("תוספת לתכונה")}{field("מיומנות או יתרון")}</div>
        <div class="id-grid xp">{field("המום מהמחלה")}{field("התכונה שירדה")}{field("בשינוי צורה (דרגה 12): דרג״ש ותנועה")}</div></div>
      <div class="two-up">
        <div class="panel ref dense"><h2 class="box-title">רוח־מדריך <span class="hint">{dice_in("גלגלו 1ק20, או בחרו באישור השופט")}</span></h2>
          <table><thead><tr><th>{dice_in("1ק20")}</th><th>רוח החיה</th><th>תכונה</th><th>מיומנות או יתרון</th></tr></thead><tbody>{guides}</tbody></table>
          <p class="legend">{fix(_plain(G12.GUIDE_NOTE)).split(" שמות המיומנויות")[0].replace("(למטה)", "(ביתרונות השאמאן)")}</p></div>
        <div class="panel"><h2 class="box-title">יתרונות השאמאן</h2><ul class="bullets">{adv}</ul></div>
      </div>
      <div class="panel ref dense"><h2 class="box-title">המחלה <span class="hint">{dice_in("1ק6, ו−1 לתכונה")}</span></h2>
        <table><thead><tr><th>{dice_in("1ק6")}</th><th>תכונה</th><th>מום</th></tr></thead><tbody>{ill}</tbody></table></div>
      {lined_panel("הערות: עולם הרוחות, רוחות שפגשתי", grow=True)}"""
    return page(n, total, inner, "הרוח־המדריך")


def page_second(cfg, n, total):
    if cfg["key"] == "ethengar-shaman":
        return page_spirit(cfg, n, total)
    if cfg.get("shaman"):
        return page_shaman(cfg, n, total)
    if cfg["key"] == "mystic":
        return page_mystic(n, total)
    if cfg["key"] == "thief":
        title, box, table, legend = "מיומנויות גנב", "אחוזי הצלחה לפי דרגה", thief_skills_table(), (
            "מגלגלים ק100. הצלחה אם התוצאה שווה לאחוז או נמוכה ממנו. "
            "את מציאת מלכודות, תנועה חרישית, התחבאות בצללים ושמיעת רחשים המנחה מגלגלת בסוד.")
    else:
        who = "המאסטר" if cfg["key"] == "halfling-master" else "הכוהן"
        title, box, table, legend = "גירוש אל-מתים", f"לפי דרגת {who}; מגלגלים 2ק6", turn_table(), TURN_LEGEND
    inner = f"""      <header class="hd2">
        <h1>{title}</h1>
        {NAME_COPY}
      </header>
      <div class="panel ref dense"><h2 class="box-title">{title} <span class="hint">{dice_in(box)}</span></h2>{table}
        <p class="legend">{dice_in(legend)}</p></div>
      {lined_panel("הערות", grow=True)}"""
    return page(n, total, inner, title)


# ---------------------------------------------------------------- inventory + spells

def mastery_panel(n=3):
    """Weapon mastery (pp. 75-86): per weapon its level and the special effects it gives (deflect, disarm, ...),
    plus lines for other special abilities. On the inventory page, taken from the notes box."""
    entry = ('<div class="m-entry"><div class="m-top"><div class="write"></div><div class="write"></div></div>'
             '<div class="m-fx"><span class="label">יתרונות</span><div class="write"></div></div>'
             '<div class="write"></div></div>')
    return f"""<div class="panel mastery">
            <h2 class="box-title">מומחיות בנשק <span class="hint">עמ׳ {ltr("75–86")}</span></h2>
            <div class="m-top head"><span>נשק</span><span>רמה</span></div>
            {entry * n}
            <div class="m-other"><span class="label">יכולות מיוחדות נוספות</span><div class="write"></div><div class="write"></div></div>
          </div>"""


def page_inventory(n, total):
    def rows(k):
        return "".join('<tr><td></td><td></td><td class="wt"></td><td></td></tr>' for _ in range(k))
    # Armour and shield first, so their weight is in the total; the rating sits in the quantity column.
    # Coins (from the coin box) are the last row above the total: every coin is 1 cn (p. 226).
    armor = "".join(f'<tr class="armor"><td><span class="label">{k}</span></td>'
                    f'<td class="c"><span class="label">דירוג</span></td><td class="wt"></td><td></td></tr>'
                    for k in ("שריון", "מגן"))
    inner = f"""      <header class="hd2">
        <h1>ציוד ומטען</h1>
        {NAME_COPY}
      </header>
      <div class="inv-wrap">
        <div class="panel" style="display:flex; flex-direction:column">
          <table class="inv">
            <thead><tr><th>פריט</th><th class="c num">כמות</th><th class="c wt">עומס (מט׳)</th><th class="notes">הערות</th></tr></thead>
            <tbody>
              {armor}{rows(25)}
              <tr class="armor"><td><span class="label">מטבעות</span> <span class="hint">כל הסוגים</span></td><td></td><td class="wt"></td><td><span class="hint">מטבע = 1 מט׳</span></td></tr>
              <tr class="total"><td colspan="2">סה״כ עומס שהדמות נושאת</td><td class="wt"></td><td></td></tr>
              <tr class="group"><td colspan="4">על החיה או בעגלה</td></tr>{rows(6)}
              <tr class="group"><td colspan="4">בבית</td></tr>{rows(4)}
            </tbody>
          </table>
        </div>
        <div class="col">
          <div class="panel">
            <h2 class="box-title">מטבעות</h2>
            <div class="coins">
              <div class="coin"><div class="disc">פ״פ</div><div class="cell"></div><span class="hint">פלטינה</span></div>
              <div class="coin"><div class="disc">פ״ז</div><div class="cell"></div><span class="hint">זהב</span></div>
              <div class="coin"><div class="disc">פ״א</div><div class="cell"></div><span class="hint">אלקטרום</span></div>
              <div class="coin"><div class="disc">פ״כ</div><div class="cell"></div><span class="hint">כסף</span></div>
              <div class="coin"><div class="disc">פ״נ</div><div class="cell"></div><span class="hint">נחושת</span></div>
            </div>
          </div>
          <div class="panel">
            <h2 class="box-title">עומס <span class="hint">ביחידות מט׳ (מטבעות)</span></h2>
            <div class="field"><span class="label">תנועה עם העומס</span><div class="write"></div></div>
          </div>
          {mastery_panel()}
          <div class="panel" style="display:flex; flex-direction:column; flex:1; min-height:0">
            <h2 class="box-title">הערות <span class="hint">חפצים קסומים: מטענים, מילות הפעלה, מה החפץ עושה</span></h2>
            <div class="lined-box"><div class="lines"></div></div>
          </div>
        </div>
      </div>"""
    return page(n, total, inner, "ציוד")


def spellbook_chunks(spells, capacity=44, reserve=0):
    """Split spell levels into pages; a level never breaks across pages. Each level costs its rows + a header row."""
    pages, cur, used = [], [], 0
    for lv in sorted(spells):
        cost = len(spells[lv]) + 1
        if cur and used + cost > capacity:
            pages.append(cur)
            cur, used = [], 0
        cur.append(lv)
        used += cost
    if cur:
        pages.append(cur)
    # The last page also holds the custom-spells panel; move its last level to a new page if they don't fit.
    if len(pages[-1]) > 1 and used + reserve > capacity:
        pages.append([pages[-1].pop()])
    return pages


def spell_heads(book):
    if book:
        return '<th class="c" style="width:3.2em">בספר</th><th class="c" style="width:3.6em">שיננתי</th>'
    return '<th class="c" style="width:4.6em">הכנתי היום</th>'


def page_spell_list(n, total, cfg, levels, first, last, custom_rows):
    book = cfg["spell_mode"] == "book"
    ncols = 5 if book else 4
    rows = ""
    for lv in levels:
        rows += f'<tr class="group"><td colspan="{ncols}">לחשים מעוצמה {lv}</td></tr>'
        for s in sorted(cfg["spells"][lv], key=lambda s: s["he"]):
            tags = (' <span class="tag light">הפיך</span>' if s["reversible"] else "") + (
                ' <span class="tag light">דרואיד</span>' if s.get("druid") else "") + (
                f' <span class="tag light">{s["tag"]}</span>' if s.get("tag") else "")
            boxes = '<td class="chk"><i></i></td>' * (2 if book else 1)
            rows += (f'<tr>{boxes}<td class="sname">{s["he"]}{tags}</td>'
                     f'<td>{dice_in(s["range"])}</td><td>{dice_in(s["duration"])}</td></tr>')
    hint = f'<p class="howto">{cfg["spell_hint"]}</p>' if first else ""
    custom = custom_spells_panel(cfg, custom_rows) if last else ""
    inner = f"""      <header class="hd2">
        <h1>{cfg['spell_title']}</h1>
        {NAME_COPY}
      </header>
      {hint}
      <div class="panel">
        <table class="spell-list">
          <thead><tr>
            {spell_heads(book)}
            <th>שם הלחש</th>
            <th style="width:10em">טווח</th>
            <th style="width:12em">משך</th>
          </tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>{custom}"""
    return page(n, total, inner, cfg["spell_title"])


def custom_spells_panel(cfg, n_rows):
    book = cfg["spell_mode"] == "book"
    title, hint = cfg["custom"]
    boxes = '<td class="chk"><i></i></td>' * (2 if book else 1)
    body = "".join(f"<tr>{boxes}<td></td><td></td><td></td><td></td></tr>" for _ in range(n_rows))
    return f"""
      <div class="panel custom-spells">
        <h2 class="box-title">{title} <span class="hint">{hint}</span></h2>
        <table class="spell-list">
          <thead><tr>
            {spell_heads(book)}
            <th class="c" style="width:3.6em">עוצמה</th>
            <th>שם הלחש ומה הוא עושה</th>
            <th style="width:8em">טווח</th>
            <th style="width:8em">משך</th>
          </tr></thead>
          <tbody>{body}</tbody>
        </table>
      </div>"""


# ---------------------------------------------------------------- assemble

def aac_file(name):
    return name.replace(".html", "-aac.html")


def sheet_pages(key, aac=False):
    cfg = dict(CLASSES[key], key=key)
    if aac:
        cfg.update(aac=True, about=[aac_text(a) for a in cfg["about"]])
        if key == "mystic":
            cfg["extra"] = (MYSTIC_HEAD_AAC, mystic_cols_aac)
    second = key in ("thief", "cleric", "mystic", "ethengar-shaman", "halfling-master") or cfg.get("shaman")
    n_inv = 4 if second else 3
    custom_rows = 6 if cfg.get("spell_mode") == "book" else 10
    chunks = spellbook_chunks(cfg["spells"], reserve=custom_rows + 4) if cfg.get("spells") else []
    # The shaman's spells (GAZ13) are a second list after the spellbook, prayed for like a cleric's.
    scfg = dict(cfg, spells=cfg["shaman_spells"], spell_mode="prepared", spell_title="לחשי שאמאן",
                custom=("מתנות מרפאל", "לחש מיוחד שרפאל העניק רק לך"),
                spell_hint=fix("השאמאן מתפלל, ורפאל נותן לו את הלחשים שלדעתו הרוויח, לפי דרגת השאמאן (עמוד 3) ועד "
                               "העוצמה של גביש הנשמה. <b>הכנתי היום:</b> סמנו בעיפרון את הלחשים שקיבלתם היום. "
                               "לחש המסומן <span class=\"tag light\">רשומון</span> מתואר בדף אלפי הצללים באתר; השאר "
                               "כמו בלחשי הכוהן, הדרואיד או הקוסם באותו שם.")) if cfg.get("shaman") else None
    schunks = spellbook_chunks(scfg["spells"], reserve=14) if scfg else []
    total = n_inv + len(chunks) + len(schunks)

    def where(first, n):
        return f"בעמודים {first}–{first + n - 1}" if n > 1 else f"בעמוד {first}"
    if chunks:
        cfg["spell_where"] = where(n_inv + 1, len(chunks))
    if schunks:
        cfg["shaman_where"] = where(n_inv + len(chunks) + 1, len(schunks))
    pages = [page_one(cfg, total), page_ref(cfg, total)]
    if aac:
        pages = [aac_text(pg) for pg in pages]
    if second:
        pages.append(page_second(cfg, 3, total))
    pages.append(page_inventory(n_inv, total))
    pages += [page_spell_list(n_inv + 1 + i, total, cfg, lv, i == 0, i == len(chunks) - 1, custom_rows)
              for i, lv in enumerate(chunks)]
    pages += [page_spell_list(n_inv + len(chunks) + 1 + i, total, scfg, lv, i == 0, i == len(schunks) - 1, 10)
              for i, lv in enumerate(schunks)]
    if cfg.get("gaz"):
        pages = [pg.replace(FOOT, GAZ_FOOT[cfg["gaz"]]) for pg in pages]
    return pages


def document(title, body, note, script=None, store=None):
    """store: another sheet's file name whose saved character this sheet shares (sheet.js reads <meta name=rc-store>)."""
    script = SCRIPT if script is None else script
    return f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · אוגדן הכללים</title>{f'{chr(10)}<meta name="rc-store" content="{store}">' if store else ""}
{seo.MARK}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700;800&display=swap">
<style>
{CSS}
</style>
{REF.THEME_HEAD}
{offline.head("../")}
</head>
<body>
<div class="desk" dir="rtl" lang="he">
  <p class="screen-note">{note}</p>
{body}
</div>
<script>{script}</script>
{offline.register("../")}
</body>
</html>
"""


def print_note(pages, twin=""):
    return (f'<a href="../index.html">← חזרה לאוגדן הכללים</a>{twin}<br>'
            "אפשר להקליד שם דמות, שם שחקן, נטייה, גיל, שיער, עיניים, גובה, משקל ותכונות (הבונוס מחושב לבד) ולהעלות תמונה לפני ההדפסה; שם הדמות מועתק לראש כל עמוד. "
            "הנתונים נשמרים בדפדפן הזה בלבד. "
            '<button type="button" class="clear-all" data-clear-all>ניקוי הדף</button><br>'
            f"{pages} עמודים בגודל A4. להדפסה: Ctrl+P ← גודל נייר A4, שוליים: ללא. "
            "להדפסה דו-צדדית: הפכו לאורך הצד הארוך."
            f"<br><small>{R.DISCLAIMER}</small>")


# Fill-in fields, portrait upload and ability bonuses; see sheet.js.
SCRIPT = (HERE / "sheet.js").read_text(encoding="utf-8")


INDEX_INFO = {
    "dwarf": ("Dwarf", "לוחם עיקש מתחת להרים. רואה בחושך, מגלה מלכודות, וממשיך להשתפר בדרגות התקפה אחרי דרגה 12.",
              ["דף דמות", "טבלת דרגות", "ציוד"]),
    "cleric": ("Cleric", "משרת האל: לוחם בנשק קהה, מרפא, ומגרש אל-מתים בכוח האמונה.",
               ["דף דמות", "טבלת דרגות", "גירוש אל-מתים", "ציוד", "לחשים"]),
    "mu": ("Magic-User", "חלש בקרב, אבל ספר הלחשים שלו הופך אותו לדמות החזקה ביותר בדרגות הגבוהות.",
           ["דף דמות", "טבלת דרגות", "ציוד", "ספר לחשים"]),
    "thief": ("Thief", "פותח מנעולים, מפרק מלכודות, מטפס על קירות ודוקר מאחור.",
              ["דף דמות", "טבלת דרגות", "מיומנויות גנב", "ציוד"]),
    "fighter": ("Fighter", "הכי טוב בקרב, עם הכי הרבה נקודות פגיעה, ויכול להשתמש בכל נשק ובכל שריון.",
                ["דף דמות", "טבלת דרגות", "ציוד"]),
    "elf": ("Elf", "לוחם וקוסם בגוף אחד: לובש שריון, נלחם בכל נשק ומטיל לחשי קוסם.",
            ["דף דמות", "טבלת דרגות", "ציוד", "ספר לחשים"]),
    "halfling": ("Halfling", "קטן וקשה לראות אותו ביער. נלחם כמו לוחם ושורד כמו גמד.",
                 ["דף דמות", "טבלת דרגות", "ציוד"]),
    "druid": ("Druid", "כוהן נייטרלי מדרגה 9 שעבר ליער: לחשי כוהנים ודרואידים, בלי מתכת ובלי גירוש.",
              ["דף דמות", "טבלת דרגות מדרגה 9", "ציוד", "לחשים"]),
    "mystic": ("Mystic", "נזיר שנלחם בידיים חשופות ובלי שריון, ומהיר וקשה לפגיעה יותר בכל דרגה.",
               ["דף דמות", "טבלת דרגות", "יכולות מיסטיקן", "ציוד"]),
    # Classes from the Gazetteers (additions, not from the RC).
    "halfling-master": ("Halfling Master · GAZ8", "זוטון מדרגה 8 שנעשה שומר היער של חמשת המחוזות: לחשים ככוהן "
                        "ודרואיד, גירוש אל-מתים ודרגות התקפה. משתף את הנתונים עם דף הזוטון. מהרשומון GAZ8, לא מאוגדן "
                        "הכללים.", ["דף דמות", "טבלת דרגות", "גירוש אל-מתים", "ציוד", "לחשים"]),
    "ethengar-shaman": ("Ethengar Shaman · GAZ12", "מתווך בין שבטי הערבה לעולם הרוחות: נולד עם רוח־מדריך של חיה, "
                        "מטיל לחשים בתוף ובשירה ומשתנה לצורת החיה. מהרשומון GAZ12, לא מאוגדן הכללים.",
                        ["דף דמות", "טבלת דרגות", "הרוח־המדריך", "ציוד", "לחשים"]),
    "dwarf-cleric": ("Dwarf-Cleric · GAZ6", "כוהן סודי של קגיאר מבית־סלע: נלחם בגרזן ובפטיש, מרפא ומטיל לחשי "
                     "כוהנים, בלי גירוש אל-מתים. מהרשומון GAZ6, לא מאוגדן הכללים.",
                     ["דף דמות", "טבלת דרגות", "ציוד", "לחשים"]),
    "shadow-elf": ("Shadow Elf · GAZ13", "אלף לבן מעיר הכוכבים שמתחת לאדמה: לוחם וקוסם עם לחשי סלע ומערות, "
                   "ואחרי דרגה 10 לוחם או קוסם. מהרשומון GAZ13, לא מאוגדן הכללים.",
                   ["דף דמות", "טבלת דרגות", "ציוד", "ספר לחשים"]),
    "shadow-elf-shaman": ("Shadow Elf Shaman · GAZ13", "אלף צללים שרפאל סימן: לחשי אלף, ובנוסף לחשי שאמאן "
                          "מגביש הנשמה. מהרשומון GAZ13, לא מאוגדן הכללים.",
                          ["דף דמות", "טבלת דרגות", "השאמאן", "ציוד", "ספר לחשים", "לחשי שאמאן"]),
}


def index_card(key, n_pages):
    cfg = CLASSES[key]
    en, tagline, contents = INDEX_INFO[key]
    meta = (f"קוביית פגיעה <b>{cfg['hd'].split(';')[0]}</b> · דרישה ראשית <b>{cfg['prime']}</b> · "
            + " · ".join(contents))
    return ("sheets/" + cfg["file"], cfg["name"], en, tagline, meta, f"{n_pages} עמודים")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    links, aac_links = [], []
    for key in ["cleric", "fighter", "mu", "thief", "dwarf", "elf", "halfling", "druid", "mystic",  # book order
                *GAZ_CLASSES]:
        cfg = CLASSES[key]
        shared = (f' · <a href="{cfg["store"]}">דף ה{CLASSES["halfling"]["name"]}</a>: אותה דמות, אותם נתונים'
                  if cfg.get("store") else "")
        pages = sheet_pages(key)
        twin = (f' · <a href="{aac_file(cfg["file"])}">אותו דף בדרג״ש עולה ובתוסף התקפה</a> '
                "(הנתונים שהוקלדו משותפים לשני הדפים)" + shared)
        (OUT / cfg["file"]).write_text(
            document(f"דף דמות {cfg['name']}", "".join(pages), print_note(len(pages), twin), store=cfg.get("store")),
            encoding="utf-8", newline="\n")
        links.append(index_card(key, len(pages)))
        print("wrote", cfg["file"], len(pages), "pages")
        # The ascending AC copy (an addition, see ref/ascending-ac.html).
        pages = sheet_pages(key, aac=True)
        twin = (' · <a href="../ref/ascending-ac.html">איך עובד דרג״ש עולה</a>'
                f' · <a href="{cfg["file"]}">אותו דף עם THAC0, כמו בספר</a> (הנתונים שהוקלדו משותפים לשני הדפים)' + shared)
        (OUT / aac_file(cfg["file"])).write_text(
            document(f"דף דמות {cfg['name']} · דרג״ש עולה", "".join(pages), print_note(len(pages), twin),
                     store=cfg.get("store")),
            encoding="utf-8", newline="\n")
        aac_links.append(("sheets/" + aac_file(cfg["file"]), cfg["name"]))
        print("wrote", aac_file(cfg["file"]), len(pages), "pages")
    # The home page, the reference pages and the search index are built by reference.py.
    rulers = [("sheets/" + r[0],) + tuple(r[1:]) for r in R.write_pages(OUT, document)]
    rulers += [("sheets/" + r[0],) + tuple(r[1:]) for r in SC.write_page(OUT, document)]
    rulers += [("sheets/" + r[0],) + tuple(r[1:]) for r in MC.write_page(OUT, document)]
    rulers += [("sheets/" + r[0],) + tuple(r[1:]) for r in SCR.write_pages(OUT, document)]
    rulers += [("sheets/" + r[0],) + tuple(r[1:]) for r in TT.write_page(OUT, document)]
    REF.write_pages(links, rulers, aac_links)
    seo.finish(links + rulers + aac_links)  # the sheets' tags (noindex, link previews)
    offline.write_worker()  # last: it hashes every page written above


if __name__ == "__main__":
    main()
