"""Tables for the dungeon stocker (ref/dungeon-stocker.html) — an addition, not from the book.

From the book (Designing Dungeons, p. 260, in data/campaign.py): the Room Contents Table (two 1d6 rolls,
ROOM_CONTENTS), the Unguarded Treasure Table (UNGUARDED), the traps (TRAPS) and where traps go (TRAP_PLACES), the
specials (SPECIALS), "deadly traps are not recommended before the second level", treasure kept in a locked chest or
hidden in a hollow table leg; monsters from the Wandering Monster Tables by dungeon level (pp. 93-94, the
encounter roller's data), with their treasure types (chapter 16).

Ours: the room details, the other hiding places, which traps count as deadly, and the trap place weights.
"""

# Where a trap can be set, p. 260: doors, walls, ceilings, furniture (a table, a chest) or the treasure itself.
TRAP_PLACES = ["על הדלת", "בקיר", "בתקרה", "ברצפה", "ברהיט (שולחן, תיבה)", "על האוצר עצמו"]
# Traps whose place follows from what they are (ours): index into TRAP_PLACES.
TRAP_FIXED = {"בור": 3, "חפצים נופלים": 2}
TRAP_ON_TREASURE = 50          # ours: percent of trapped rooms with treasure where the trap is on the treasure
# Traps that can kill (p. 260: poison gas with a save or die, the poison needle). Ours: which ones.
DEADLY = {"גז רעיל", "מחט מורעלת"}
DEADLY_NOTE = "בקומה הראשונה – לא קטלנית: מלכודות קטלניות לא מומלצות לפני הקומה השנייה (עמ׳ 260)."

# Where unguarded treasure is kept (p. 260: "never just lying on the floor"); the first two are the book's.
HIDING = [
    "בתיבה נעולה", "ברגל שולחן חלולה", "מתחת לאבן רופפת ברצפה", "בגומחה מאחורי שטיח קיר", "בתוך כד שבור",
    "בשק שנתפר לתוך מזרן", "בכיס של שלד", "בתוך ספר חלול", "בקופסה בתוך הארובה", "קבור בפינה",
    "בתא סודי בקיר", "בתוך פסל חלול",
]

# Room details (ours), one per room: what the party sees, hears or smells when it comes in (p. 260 advises adding
# such details after the rooms are stocked).
DRESSING = [
    "עצמות מפוזרות על הרצפה", "ריח טחב כבד", "מים מטפטפים מהתקרה", "שאריות מדורה ישנה", "קורי עכביש בכל הפינות",
    "שולחן הפוך וכיסאות שבורים", "כתובת חרוטה בקיר בשפה עתיקה", "רצפה רטובה וחלקלקה", "קולות מרחוק, בלי מקור",
    "קיר שקרס חלקית", "ארגזים ריקים, מסומנים בסמל של סוחר", "ציור קיר דהוי של קרב", "שרשראות על הקיר",
    "פטריות זוהרות בירוק", "רוח קרה בלי מקור", "עקבות בוציות שמובילות החוצה", "שלולית שחורה ועמוקה",
    "גרם מדרגות שמוביל אל קיר", "רהיטים מכוסים בבד", "ריח של בשר צלוי", "קרסים בתקרה", "באר יבשה במרכז החדר",
    "שקט מוחלט; הצעדים לא מהדהדים", "תריסר דלתות קטנות מדי לאדם",
]

WANDER_COUNT = 6               # a 1d6 table per level (pp. 260-261: one table per dungeon or per level)
