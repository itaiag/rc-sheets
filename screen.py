"""The referee screen (an addition): sheets/referee-screen.html (A4 portrait panels) and
sheets/referee-screen-landscape.html (A4 landscape panels).

Four panels, one per printed page, for a screen with clear pockets or for taping side by side: combat, saving
throws and morale, encounters, and procedures and travel. The tables come from the data modules (page numbers
there); the short rule lines here are condensed from the same texts, with the book page on every block.
Both orientations hold the same blocks; LAYOUT says how each panel arranges them.
"""
import pathlib

import reference as REF
import rulers
import combat as CB
import creation as CR
import encounters as EN
import equipment as EQ
import experience as XP
import movement as MV
import procedures as PR
import tables as T
from bidi import dice, fix, ltr

HERE = pathlib.Path(__file__).resolve().parent
FILES = {"portrait": "referee-screen.html", "landscape": "referee-screen-landscape.html"}
TITLE = "מסך שליט המבוך"
LEAD = ("ארבעה לוחות להדפסה על A4, לאורך או לרוחב: גלגולי התקפה, הצלה, מוראל וגירוש אל־מתים, היתקלויות, "
        "תגובות ומפלצות משוטטות, דלתות, תנועה, מסע ונק״נ למפלצות – הטבלאות שצריך באמצע המשחק.")

rich = REF.rich
ACS = range(9, -6, -1)   # the AC columns on the screen; the full range is on ref/combat.html


def tbl(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def dl(rows):
    return '<dl class="s-rules">' + "".join(f"<dt>{k}</dt><dd>{rich(v)}</dd>" for k, v in rows) + "</dl>"


def ol(items):
    return '<ol class="s-steps">' + "".join(f"<li>{rich(i)}</li>" for i in items) + "</ol>"


def small(text):
    return f'<p class="s-note">{rich(text)}</p>'


def ac(a):
    return ltr(f"−{-a}") if a < 0 else str(a)


# ---------------------------------------------------------------- blocks: (title, book pages, html)

def attack_monsters():
    rows = [[fix(hd)] + [REF.need(raw - a, "*") for a in ACS] for raw, hd in CB.MONSTER_ROWS]
    return ("גלגולי התקפה: מפלצות", "107",
            tbl(["קב״פ \\ דרג״ש"] + [ac(a) for a in ACS], rows, "t-atk")
            + small("* פוגע בכל גלגול חוץ מ־1 טבעי, ונזק נוסף כמספר (אפשרי). 20 טבעי תמיד פוגע, 1 תמיד מחטיא. "
                    "דרג״ש אחר: ref/combat.html."))


def attack_characters():
    rows = []
    for raw, f, c, m, r in CB.CHAR_ROWS:
        rows.append([fix(f), fix(c), fix(m), fix(r)] + [REF.need(raw - a, "†") for a in ACS])
    return ("גלגולי התקפה: דמויות", "106",
            tbl(["לוחם", "כוהן גנב דרואיד", "קוסם", "דרגת<br>התקפה"] + [ac(a) for a in ACS], rows, "t-atk t-chars")
            + small("לוחם: גם גמד, אלף וזוטון עד רמת השם ומיסטיקן עד דרגה 16. † נזק נוסף כמספר (אפשרי)."))


def sequence():
    return ("סדר סיבוב הקרב", "102", ol([
        "יוזמה: כל צד ⟦1ק6⟧, הגבוה פועל ראשון. צד מופתע מפסיד. שוויון – הכול בו־זמנית.",
        "הצד הראשון: מוראל → תנועה → כלי קליעים → לחשים → קפא״פ.",
        "הצד השני: אותם חמישה שלבים.",
        "תוצאות מיוחדות: נסיגה, כניעה, כישורים.",
    ]) + small("סיבוב = 10 שניות, פעולה אחת. מהירות היתקלות = ⅓ מהרגילה; ריצה = פי 3, בלי התקפה."))


def modifiers():
    mods = [[k, ltr(v.rstrip("*")) + ("*" if v.endswith("*") else "")] for k, v in CB.MODIFIERS]
    mods += [["טווח קצר / בינוני / ארוך", ltr("−1 / 0 / +1")]]
    cover = [[k, ltr(s) if s.startswith(("−", "+")) else s, ltr(h) if h.startswith(("−", "+")) else h]
             for k, s, h in CB.COVER]
    return ("התאמות להתקפה", "108-109",
            tbl(["מצב", "התאמה"], mods, "t-two")
            + small("* מתעלמים ממגן המטרה. עייפות – אחרי ריצה או מאמץ.")
            + tbl(["מחסה", "רך", "נוקשה"], cover, "t-three")
            + small("כוח – לפגיעה ולנזק בקפא״פ; זריזות – לפגיעה בקליעים ובנשק מוטל (טבלת התכונות, לוח 4)."))


def conditions():
    return ("מצבים מיוחדים", "150-151",
            tbl(["מצב", "התקפה", "דרג״ש", "הצלה", "תנועה"],
                [[k] + [rich(x) for x in xs] for k, *xs in PR.CONDITIONS_SUMMARY], "t-cond"))


def saves():
    rows = [["אדם רגיל"] + [str(v) for v in T.NORMAL_MAN_SAVES]]
    rows += [[ltr(f"{a}–{b}")] + [str(v) for v in vs] for a, b, vs in T.FIGHTER_SAVES]
    head = ["לוחם / קב״פ"] + ["מוות<br>רעל", "בדידי<br>קסם", "שיתוק<br>התאבנות", "נשיפת<br>דרקון", "קנה מטה<br>לחש"]
    return ("גלגולי הצלה: לוחם ומפלצות", "105, 109",
            tbl(head, rows, "t-saves")
            + small("⟦1ק20⟧, שווה למספר או יותר – הצלה. מפלצת: לפי \"ניצל כמו\"; אם אין – נבונה ניצלת כלוחם בדרגה "
                    "כקב״פ שלה, ובתבונת חיה – כלוחם בחצי מהקב״פ (מעגלים למעלה). השפעה שלא ברשימה – לפי הדומה לה."))


def morale():
    scores = tbl(["אופי", "מוראל"], [[k, ltr(v)] for k, v in CB.MORALE_SCORES], "t-two")
    return ("מוראל", "102-103",
            small("⟦2ק6⟧: שווה לערך או פחות – ממשיכים; יותר – בורחים או נכנעים. 2 – לא נלחם, 12 – עד המוות.")
            + '<p class="s-sub">בודקים</p>'
            + ol(["בפגיעה הראשונה (נקודה או יותר)", "כשיורד לרבע מנקודות הפגיעה", "במוות הראשון בכל צד",
                  "כשמחצית מהצד לא יכולה לפעול", "בתחילת התחמקות, ובמרדף כל 5 סיבובים"])
            + small("התאמה לערך (עד ⟦±2⟧): הרגו דמות ולא איבדו איש ⟦+2⟧; הרגו ואיבדו ⟦+1⟧; הדמויות בקסם רב "
                    "שאין למפלצות ⟦−1⟧.")
            + scores)


def turn():
    return ("תור במבוך", "87, 91", ol([
        "מפלצות משוטטות שהגיעו: ⟦2ק6 × 3⟧ מ׳ מהחבורה.",
        "פעולות: השחקנים אומרים מה החבורה עושה.",
        "תוצאות: מה נמצא, אזור חדש, או היתקלות.",
        "כל תור שני: ⟦1ק6⟧ למשוטטות.",
    ]) + small("סיבוב 10 שניות · תור 10 דקות · יום 144 תורים."))


def chance():
    rows = [[rich(w), rich(h), ltr(c)] for w, h, c in EN.CHANCE]
    return ("סיכויי היתקלות", "92",
            tbl(["איפה", "גלגול", "היתקלות"], rows, "t-chance")
            + small("רעש, קרב או אזור מיוחד: אפשר לבדוק כל תור, ב־⟦1–2⟧ עד ⟦1–4⟧."))


def surprise():
    return ("הפתעה ומרחק", "92", dl([
        ("הפתעה", "כל צד ⟦1ק6⟧; 1–2 – מופתע. צד אחד מופתע: השני מתחמק אוטומטית או מקבל סיבוב חינם. שניהם – "
                  "מאבדים סיבוב."),
        ("מרחק בהפתעה", "שניהם מופתעים ⟦1ק4 × 3⟧ מ׳ (בחוץ ⟦1ק4 × 10⟧ מ׳); צד אחד – המופתע מבחין רק במחצית."),
    ]) + tbl(["איפה", "אור", "מרחק"],
             [[rich(w), rich(l), rich(d)] for w, l, who, d in EN.DISTANCES if who != "ספינה"], "t-dist")
         + small("מבוך – או כל מקום סגור. אור עמום – גם חושך עם ראיית אינפרה. אין אור – גם ערפל או סופה. "
                 "ספינה מול ספינה ביום 300 מ׳, באור עמום 120 מ׳, בחושך 40 מ׳."))


def reactions():
    return ("תגובת המפלצות", "92-93",
            tbl([REF.num("2ק6"), "תגובה"], [[ltr(r), rich(t)] for r, t in EN.REACTIONS], "t-react")
            + small("עד שלוש פעמים; בלי 10 ומעלה עד השלישית – תוקפת או הולכת. מהגלגול השני מוסיפים את כריזמת "
                    f"הדובר (טבלת התכונות, לוח 4). התנהגות: ידידות עד ⟦+2⟧, איומים עד ⟦−2⟧."))


def evasion():
    rows = []
    for party, cells in EN.EVASION:
        rows.append([ltr(party)] + [f'{ltr(p)} <span class="s-dim">({ltr(n)})</span>' for n, p in cells])
    mods = " · ".join(f"{k} {v}" for k, v in EN.EVASION_MODS)
    return ("התחמקות", "98-99",
            tbl(["חבורה", "מעט מפלצות", "בינוני", "רבות"], rows, "t-evade")
            + small(f"סיכוי ההתחמקות בק%, ובסוגריים מספר המפלצות. {mods}. לפחות ⟦5%⟧. מפלצות רודפות רק אם הצליחו במוראל; "
                    "המרדף בסיבובים במהירות ריצה."))


def doors():
    return ("דלתות, הקשבה וחיפוש", "143-147", dl([
        ("דלת תקועה", "⟦1ק6⟧ ועוד התאמת כוח: 5–6 נפתחת (6 תמיד). כישלון – מאחוריה כבר שמעו."),
        ("דלת סתרים", "תור לכל ⟦3 × 3⟧ מ׳; שה״מ מגלגל ⟦1ק6⟧: 1 (אלף 1–2)."),
        ("הקשבה", "שה״מ מגלגל ⟦1ק6⟧: 1 (גמד, אלף, זוטון וגנב בדרגה 1–2: 1–2). צריך שקט."),
        ("יכולת גנב", "שה״מ מגלגל ק%; תנועה חרישית והתחבאות תמיד נראות לגנב מוצלחות."),
        ("בדיקת תכונה", "⟦1ק20⟧, שווה לתכונה או פחות – הצלחה; שה״מ מוסיף בונוס או עונש לפי הקושי."),
        ("נפילה", "⟦1ק6⟧ לכל 3 מ׳."),
        ("תשישות", "אחרי 30 סיבובי ריצה – 3 תורים מנוחה; בלי מנוחה ⟦+2⟧ לתוקפיה, ⟦−2⟧ לנזק שלה."),
    ]))


def encumbrance():
    rows = [[ltr(e), str(a), str(b), str(c)] for e, a, b, c in EQ.MOVEMENT]
    return ("עומס ותנועה", "88",
            tbl(["עומס (מט׳)", "רגילה<br>מ׳ לתור", "היתקלות<br>מ׳ לסיבוב", "ריצה<br>מ׳ לסיבוב"], rows, "t-enc")
            + small("בחוץ – הכול פי 3. החבורה נעה בקצב האיטי שבה."))


def travel():
    rows = [[k] + [str(REF.km(m)) for m in ms] for k, ms in MV.TRAVEL]
    return ("מסע ביבשה (ק״מ ליום)", "88-89",
            tbl(["", "שביל", "פתוח", "גבעות", "הרים", "מדבר"], rows, "t-travel")
            + small("רגלי: לא עמוס עד 400 מט׳, קלות עד 800, מאוד עד 1,200. יום מנוחה לכל 6 ימי מסע, אחרת ⟦−1⟧ "
                    "להתקפה ולנזק. תועים (⟦1ק6⟧ בבוקר): שטח פתוח 1; ביצה, ג׳ונגל, מדבר 1–3; אחר 1–2; לא על דרך, "
                    "שביל או נהר."))


def monster_xp():
    half = (len(XP.XP_TABLE) + 1) // 2
    def rows(part):
        return [[fix(hd), f"{b:,}", f"{s:,}"] for hd, b, s in part]
    head = ["קב״פ", "בסיס", "לכוכבית"]
    return ("נק״נ למפלצות", "128",
            '<div class="s-pair">' + tbl(head, rows(XP.XP_TABLE[:half]), "t-xp")
            + tbl(head, rows(XP.XP_TABLE[half:]), "t-xp") + "</div>"
            + small("כוכבית לכל יכולת מיוחדת. קב״פ עם פלוס – הקטגוריה הבאה. מעל 21 קב״פ: ⟦+250⟧ לבסיס ולבונוס "
                    "לכל קובייה. אוצר: נק״נ אחת לכל פ״ז."))


def turn_undead():
    he = {"T": "ג", "D": "ה", "D+": "ה+", "D#": "ה#"}
    rows = [[u] + [he.get(v, v) for v in T.TURN[u]] for u in T.TURN_UNDEAD]
    return ("גירוש אל־מתים", "15",
            tbl(["אל־מת \\ דרגה"] + [ltr(lv) for lv in T.TURN_LEVELS], rows, "t-turn")
            + small("מספר: ⟦2ק6⟧, שווה או יותר. ג – גירוש, ה – השמדה, בלי לגלגל. – אי אפשר. בהצלחה ⟦2ק6⟧ קב״פ "
                    "בורחים (לפחות אחד); ה+ – משמידים ⟦3ק6⟧ קב״פ, ה# – ⟦4ק6⟧. כישלון מול אל־מת – לא שוב באותו קרב."))


def maneuvers():
    rows = [[k, ph, who] for k, ph, who in CB.MANEUVERS]
    return ("תמרונים", "103-105",
            tbl(["תמרון", "שלב", "מי"], rows, "t-man")
            + small("* אפשרויות הקרב של הלוחם: לוחם ומיסטיקן מדרגה 9 (ריבוי התקפות – לוחם 12), דמויי־אדם לפי "
                    "הנק״נ. ריסוק: ⟦−5⟧ לפגיעה, מפסיד ביוזמה, ערך הכוח לנזק. חסימה: ⟦−4⟧ לתוקפיו. נסיגה: "
                    "⟦+2⟧ לתוקפיו, בלי מגן."))


def dungeon():
    levels = "".join(
        "<div>" + tbl([lv, "", ""], [[ltr(r), EN.NAMES[k][1] + (f" ({n})" if n == "*" else ""), REF.num("1" if c == "חבורה אחת" else c)]
                                     for r, k, n, c in rows], "t-dng") + "</div>"
        for lv, rows in EN.DUNGEON)
    return (f"מפלצות משוטטות במבוך ({dice('1ק20')})", "93-94",
            f'<div class="s-six">{levels}</div>'
            + small("המספר השלישי – כמה מופיעים. * ברמות 8–10 בוחרים סוג אחד. כלב גיהינום ברמות 4–5: ⟦1ק3+2⟧ קב״פ, "
                    "ברמות 6–7: 5–7; הידרה: 5, 6–8, 7–12 ראשים; ברמות 6–7 זאב־אדם הוא נמר־אדם או דוב־אדם."))


def wilderness():
    rows = [[t] + [col[i] for i in range(8)] for t, col in zip(EN.TERRAINS, EN.WILDERNESS)]
    return (f"היתקלויות במרחבים ({dice('1ק8')})", "95-97",
            tbl(["שטח"] + [str(i) for i in range(1, 9)], rows, "t-wild")
            + small("ואז ⟦1ק12⟧ בתת־הטבלה של הסוג, בעמודת השטח (ref/encounters.html). * איזור מיושב: כל איזור "
                    "כפרי מאוכלס. ** היתקלות טירה. † היתקלות עירונית. מספר המופיעים – בתיאור המפלצת."))


def abilities():
    def sign(v):
        return ltr(v) if v[0] in "+−" else "–"
    rows = [[ltr(sc), sign(b), sign(r), n, m] for (sc, b), (_s, r, n, m) in zip(CR.BONUS, CR.CHARISMA)]
    return ("תכונות וכריזמה", "9-10",
            tbl(["ערך", "התאמה", "תגובה", "מלווים<br>לכל היותר", "מוראל<br>מלווים"], rows, "t-abil")
            + small("התאמה: כוח (התקפה ונזק בקפא״פ, דלתות), חוכמה (הצלה מלחשים), זריזות (קליעים, דרג״ש – בונוס מוריד), כושר (נק״פ לכל קובייה). תגובה – מהגלגול השני, לדובר בשם החבורה."))


BLOCKS = {
    "atk-m": attack_monsters, "atk-c": attack_characters, "seq": sequence, "mods": modifiers, "cond": conditions,
    "saves": saves, "morale": morale, "turn": turn, "chance": chance, "surprise": surprise, "react": reactions,
    "evade": evasion, "doors": doors, "enc": encumbrance, "travel": travel, "xp": monster_xp,
    "undead": turn_undead, "abil": abilities, "man": maneuvers, "dungeon": dungeon, "wild": wilderness,
}

# Panels: (title, {orientation: rows}); a row is a list of columns, a column a list of block ids.
PANELS = [
    ("קרב", {
        "portrait": [[["atk-m"]], [["atk-c"]], [["seq"], ["mods"]]],
        "landscape": [[["atk-m"], ["atk-c"]], [["seq"], ["mods"]]],
    }),
    ("הצלה, מוראל ותמרונים", {
        "portrait": [[["saves", "cond"], ["morale", "man"]], [["undead"]]],
        "landscape": [[["saves"], ["morale"], ["cond", "man"]], [["undead"]]],
    }),
    ("היתקלויות", {
        "portrait": [[["turn", "chance", "react"], ["surprise", "evade"]], [["dungeon"]]],
        "landscape": [[["turn", "chance"], ["surprise"], ["react", "evade"]], [["dungeon"]]],
    }),
    ("נהלים, מסע וניסיון", {
        "portrait": [[["doors", "enc", "abil"], ["travel", "xp"]], [["wild"]]],
        "landscape": [[["doors", "enc"], ["travel", "wild"], ["xp", "abil"]]],
    }),
]


def block(bid):
    title, pages, body = BLOCKS[bid]()
    return (f'<section class="s-block" id="b-{bid}"><h3>{title} <span class="s-pg">עמ׳ {ltr(pages)}</span></h3>'
            f"{body}</section>")


def panel(n, title, rows, orient):
    grid = "".join(
        f'<div class="s-row" style="--cols:{len(row)}">'
        + "".join('<div class="s-col">' + "".join(block(b) for b in col) + "</div>" for col in row)
        + "</div>" for row in rows)
    land = " land" if orient == "landscape" else ""
    return (f'<section class="sheet{land}"><div class="s-page">'
            f'<header class="s-head"><span class="s-brand">{TITLE}</span><h2>{title}</h2>'
            f'<span class="s-n">לוח {n} מתוך {len(PANELS)}</span></header>'
            f'<div class="s-body">{grid}</div>'
            f'<footer class="s-foot">אוגדן הכללים · itaiag.github.io/rc-sheets</footer></div></section>')


NOTE = ('<a href="../index.html">← חזרה לאוגדן הכללים</a> · {twin}<br>'
        "ארבעה לוחות, לוח בכל דף, מלוח 1 מימין. להדפסה: Ctrl+P ← גודל נייר A4, {orient}, שוליים: ללא, הדפסה "
        "חד-צדדית. מכניסים לכיסים של מסך שקוף או מדביקים זה לצד זה על קרטון."
        "<br><small>{disclaimer}</small>")
TWINS = {"portrait": '<a href="referee-screen-landscape.html">אותו מסך לרוחב הדף</a>',
         "landscape": '<a href="referee-screen.html">אותו מסך לאורך הדף</a>'}
ORIENT = {"portrait": "לאורך (Portrait)", "landscape": "לרוחב (Landscape)"}
CSS = (HERE / "screen.css").read_text(encoding="utf-8")
LANDSCAPE_PRINT = "@media print { @page { size: A4 landscape; margin: 0; } }"


def write_pages(out_dir, document):
    for orient, file in FILES.items():
        style = CSS + (LANDSCAPE_PRINT if orient == "landscape" else "")
        body = f"<style>{style}</style>" + "".join(
            panel(i + 1, title, layouts[orient], orient) for i, (title, layouts) in enumerate(PANELS))
        note = NOTE.format(twin=TWINS[orient], orient=ORIENT[orient], disclaimer=rulers.DISCLAIMER)
        name = TITLE + (" · לרוחב" if orient == "landscape" else "")
        (out_dir / file).write_text(document(name, body, note, ""), encoding="utf-8", newline="\n")
        print(f"wrote {file} ({len(PANELS)} panels)")
    # (file, name, English name, description, contents line, link label), like rulers.write_pages()
    return [(FILES["portrait"], TITLE, "Referee Screen", LEAD,
             "התקפה · הצלה · מוראל · היתקלות · תגובה · התחמקות · דלתות · עומס · מסע · נק״נ",
             "4 לוחות להדפסה")]
