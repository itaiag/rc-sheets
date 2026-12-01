"""Dungeon turn tracker (an addition): sheets/turn-tracker.html, one A4 page.

Modelled on the idea of a turn tracker sheet: 24 hours of six 10-minute turns (144 turns, one game day, p. 87).
The marks follow the Rules Cyclopedia: a wandering monster check every second turn (p. 90), a torch burns six
turns and a lantern a flask of oil in 24 turns (pp. 68-69). The RC has no rule that the party rests one turn an
hour (normal movement already includes resting, p. 87), so there is no rest mark; exhaustion after running is
listed instead (p. 88). Below the grid: the game turn checklist, time, common durations, wandering monsters,
actions in a turn, a strip of 60 rounds and a list of running effects.
On screen the boxes can be ticked and the fields typed in; saved in localStorage under rc-sheets:turn-tracker.html.
"""
import pathlib

import reference as REF
import rulers
from bidi import ltr

HERE = pathlib.Path(__file__).resolve().parent
FILE = "turn-tracker.html"
TITLE = "מעקב זמן במבוך"
LEAD = ("דף אחד להדפסה: 144 משבצות של תור, יום שלם במבוך, עם סימון לבדיקת מפלצות משוטטות, ללפיד שנגמר ולשמן "
        "במנורה; לידן סדר התור, משכים נפוצים, רצועת סיבובים ורשימת לחשים פעילים.")

rich = REF.rich
HOURS, TURNS = 24, 6
TORCH, LANTERN = 1, 4   # hours: a torch burns 6 turns (p. 69), a flask of oil 24 turns (p. 68)
CHECKS = (2, 4, 6)      # wandering monster check every second turn (p. 90)
ROUNDS = 60             # rounds in a turn (pp. 87, 148)
EFFECT_ROWS = 11

LEGEND = [("מ", "בדיקת מפלצות משוטטות"), ("ל", "הלפיד כבה"), ("ש", "השמן במנורה נגמר")]

STEPS = [  # p. 90, Game Turn Checklist (wording from data/encounters.py TURN_STEPS)
    ("מפלצות משוטטות", "אם הבדיקה בסוף התור הקודם הצליחה – הן מגיעות עכשיו, ⟦2ק6 × 3⟧ מ׳ מהחבורה. "
     "עוברים לנוהל ההיתקלות."),
    ("פעולות", "השחקנים (או הדובר) אומרים מה החבורה עושה: תנועה, הקשבה, חיפוש."),
    ("תוצאות", "שה״מ מתאר מה נמצא, אזור חדש למשרטט, או עובר לנוהל ההיתקלות."),
    ("סוף התור", "מסמנים משבצת. ליד ״מ״ – ⟦1ק6⟧ למשוטטות; 1 – הן מגיעות בתחילת התור הבא."),
]
TIME = [  # pp. 87, 148
    ("סיבוב", "10 שניות"), ("דקה", "6 סיבובים"), ("תור", "10 דקות, 60 סיבובים"),
    ("שעה", "6 תורים"), ("יום", "144 תורים"),
]
DURATIONS = [
    ("לפיד", "6 תורים (שעה), אור ברדיוס 10 מ׳ (עמ׳ 69)"),
    ("מנורה", "פך שמן ל־24 תורים (4 שעות), ברדיוס 10 מ׳ (עמ׳ 68)"),
    ("אור (כוהן)", "12 תורים"),
    ("אור (קוסם)", "6 תורים ועוד תור לכל דרגה"),
    ("שיקוי", "⟦1ק6+6⟧ תורים, אם לא נאמר אחרת (עמ׳ 231)"),
    ("שמן בוער", "פך שנזרק בוער 2 סיבובים, ⟦1ק8⟧ לסיבוב (עמ׳ 64)"),
]
WANDERING = [  # pp. 90, 92
    ("מתי", "כל תור שני, ⟦1ק6⟧: 1 – היתקלות. רעש, קרב, חפץ מקולל או אזור מיוחד: אפשר כל תור, ובסיכוי ⟦1–2⟧ עד ⟦1–4⟧."),
    ("מתוכנן", "אם שה״מ כבר קבע היתקלות לשני התורים האלה, או שלא תהיה – לא מגלגלים."),
]
ACTIONS = [  # pp. 87, 90, 146-147
    ("תנועה", "המהירות הרגילה לתור (40 מ׳ בלי עומס), כולל מיפוי, הצצה מעבר לפינות ומנוחה."),
    ("חיפוש", "דלתות סתרים: תור לכל שטח של ⟦3 × 3⟧ מ׳."),
    ("היתקלות", "היתקלות או קרב נמשכים תור שלם לפחות."),
    ("אחר", "הקשבה, פתיחת מנעול, חיפוש מלכודות: הספר לא קובע זמן – שה״מ מחליט."),
    ("תשישות", "ריצה – עד 30 סיבובים; אחריה 3 תורים מנוחה (עמ׳ 88)."),
]


def dl(rows):
    return '<dl class="tt-rules">' + "".join(f"<dt>{k}</dt><dd>{rich(v)}</dd>" for k, v in rows) + "</dl>"


def box(h, t):
    n = h * TURNS + t + 1
    return (f'<button type="button" class="tt-box" data-t="{n}" aria-label="תור {n}">'
            f'<span class="tt-n">{n}</span></button>')


def hour(h):
    marks = "".join(f'<span>{"מ" if t + 1 in CHECKS else ""}</span>' for t in range(TURNS))
    ends = ["ל"] if (h + 1) % TORCH == 0 else []
    ends += ["ש"] if (h + 1) % LANTERN == 0 else []
    return (f'<div class="tt-hour">'
            f'<div class="tt-head">{marks}</div>'
            f'<div class="tt-row">{"".join(box(h, t) for t in range(TURNS))}'
            f'<span class="tt-end">{"<br>".join(ends)}</span></div>'
            f'<span class="tt-h">שעה {h + 1}</span></div>')


def rounds():
    groups = "".join(
        '<span class="tt-min">' + "".join(
            f'<button type="button" class="tt-rd" data-r="{m * 6 + r + 1}" aria-label="סיבוב {m * 6 + r + 1}"></button>'
            for r in range(6)) + "</span>" for m in range(ROUNDS // 6))
    return f'<div class="tt-rounds">{groups}</div>'


def effects():
    rows = "".join(
        f'<tr><td><input class="fill" data-key="e{i}.what" aria-label="מה פועל"></td>'
        f'<td><input class="fill" data-key="e{i}.who" aria-label="על מי"></td>'
        f'<td><input class="fill tt-num" data-key="e{i}.end" aria-label="נגמר בתור"></td></tr>'
        for i in range(EFFECT_ROWS))
    return ('<table class="tt-fx"><thead><tr><th>לחש, שיקוי או אור</th><th>על מי</th><th>נגמר בתור</th></tr>'
            f"</thead><tbody>{rows}</tbody></table>")


def block(title, pages, body):
    pg = f' <span class="tt-pg">עמ׳ {ltr(pages)}</span>' if pages else ""
    return f'<section class="tt-block"><h3>{title}{pg}</h3>{body}</section>'


def sheet():
    legend = "".join(f'<span><b>{k}</b> {v}</span>' for k, v in LEGEND)
    grid = "".join(hour(h) for h in range(HOURS))
    time = '<dl class="tt-rules tt-time">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in TIME) + "</dl>"
    steps = '<ol class="tt-steps">' + "".join(f"<li><b>{k}:</b> {rich(v)}</li>" for k, v in STEPS) + "</ol>"
    return f"""<section class="sheet"><div class="tt-page">
<header class="tt-top">
  <span class="tt-brand">אוגדן הכללים</span><h2>{TITLE}</h2>
  <label class="tt-field">מבוך <input class="fill" data-key="place"></label>
  <label class="tt-field">תאריך במערכה <input class="fill" data-key="date"></label>
</header>
<p class="tt-how">כל משבצת – תור של 10 דקות; שורה של שש – שעה; כל הדף – יום (144 תורים). מסמנים משבצת בסוף כל תור.
המספר במשבצת הוא מספר התור: לחש שנגמר בעוד 12 תורים – רושמים למטה את התור שבו ייגמר. <span class="tt-legend">{legend}</span></p>
<div class="tt-grid">{grid}</div>
<div class="tt-bottom">
  <div class="tt-col">
    {block("סדר התור", "90", steps)}
    {block("זמן", "87", time)}
    {block("סיבובים בתור הזה", "87", rounds() + '<p class="tt-note">קבוצה = דקה; 60 סיבובים = תור. בקרב או בריצה.</p>')}
  </div>
  <div class="tt-col">
    {block("משכים נפוצים", "", dl(DURATIONS))}
    {block("מפלצות משוטטות", "90-92", dl(WANDERING))}
    {block("פעולות בתור", "87-90, 146", dl(ACTIONS))}
  </div>
  <div class="tt-col">
    {block("לחשים ומשכים פעילים", "", effects())}
    {block("הערות", "", '<textarea class="fill tt-notes" data-key="notes" aria-label="הערות"></textarea>')}
  </div>
</div>
<footer class="tt-foot">אוגדן הכללים · itaiag.github.io/rc-sheets</footer>
</div></section>"""


NOTE = ('<a href="../index.html">← חזרה לאוגדן הכללים</a><br>'
        "על המסך אפשר ללחוץ על משבצת כדי לסמן תור או סיבוב, ולהקליד מבוך, תאריך, לחשים פעילים והערות; "
        "הכול נשמר בדפדפן הזה בלבד. "
        '<button type="button" class="clear-all" data-clear-all>ניקוי הדף</button><br>'
        "דף אחד בגודל A4. להדפסה: Ctrl+P ← גודל נייר A4, שוליים: ללא. מסמנים בעיפרון."
        f"<br><small>{rulers.DISCLAIMER}</small>")
CSS = (HERE / "turntracker.css").read_text(encoding="utf-8")
SCRIPT = (HERE / "turntracker.js").read_text(encoding="utf-8")


def write_page(out_dir, document):
    body = f"<style>{CSS}</style>" + sheet()
    (out_dir / FILE).write_text(document(TITLE, body, NOTE, SCRIPT), encoding="utf-8", newline="\n")
    print(f"wrote {FILE}")
    # (file, name, English name, description, contents line, link label), like rulers.write_pages()
    return [(FILE, TITLE, "Dungeon Turn Tracker", LEAD,
             "144 תורים · מפלצות משוטטות · לפיד ומנורה · סדר התור · סיבובים · לחשים פעילים", "דף אחד")]
