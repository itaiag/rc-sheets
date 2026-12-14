"""Retainer generator (ref/retainer-generator.html) — an addition, not from the book.

The book's parts, with pages: hiring and the Retainer Reaction Table (pp. 132, data/npcs.py), the retainer's level
(never more than half the employer's, p. 132), morale and the number of retainers by the employer's Charisma
(p. 10, creation.CHARISMA), the minimum equipment "armor and one or two weapons" (p. 132), abilities 3d6 in order
(p. 6), hit dice (p. 7), alignment 1d6 (p. 155), the class tables (data/tables.py), the spell book (p. 43) and the
class abilities by level below. Names and looks come from data/npc_generator.py.
Ours: the kits, the wage and the share of treasure the retainer asks for.

Gendered Hebrew is written "{masculine|feminine}", as in data/npc_generator.py.
"""

# The classes the generator offers, in the order of the character wizard (creation.WIZARD_CLASSES), gendered.
CLASS_HE = {
    "cleric": "{כוהן|כוהנת}", "fighter": "{לוחם|לוחמת}", "mu": "{קוסם|קוסמת}", "thief": "{גנב|גנבת}",
    "dwarf": "{גמד|גמדה}", "elf": "{אלף|אלפית}", "halfling": "{זוטון|זוטונית}", "mystic": "{מיסטיקן|מיסטיקנית}",
}
# Hit points added per level after 9th, instead of a hit die (pp. 14-30; the same numbers as make_sheets.py).
HP_AFTER_9 = {"cleric": 1, "fighter": 2, "mu": 1, "thief": 2, "dwarf": 3, "elf": 2, "halfling": 0, "mystic": 2}
# Race of each class, as a key of npc_generator.NAMES and RACES.
RACE = {"dwarf": "dwarf", "elf": "elf", "halfling": "halfling"}

# Armor (ours): by the retainer's level, (first level, last level, [(armor, weight)]). Classes that may wear any armor;
# a thief always wears leather, a magic-user and a mystic none (pp. 14-30).
ARMOR = [
    (1, 2, [("שריון עור", 3), ("שריון קשקשים", 2), ("שריון שרשראות", 5)]),
    (3, 5, [("שריון שרשראות", 4), ("שריון רצועות", 3), ("שריון לוחות", 3)]),
    (6, 36, [("שריון רצועות", 2), ("שריון לוחות", 8)]),
]
# Chance of a shield (ours), when the main weapon is held in one hand and the class may carry one.
SHIELD = 2 / 3
# Weapons (ours): (main weapons, second weapons), each [(name in the shop, weight)]. The second weapon is carried
# with chance SECOND. Every name must be allowed to the class (reference.rt_data() asserts it).
WEAPONS = {
    "cleric": ([("אלת-ברזל", 5), ("פטיש קרב", 4), ("אלת-עץ (נבוט)", 1), ("מטה", 1)],
               [("קלע", 2), ("פטיש הטלה", 1)]),
    "fighter": ([("חרב רגילה", 6), ("גרזן מלחמה", 1), ("חרב ממזרית", 1), ("חרב דו-ידנית", 1), ("פטיש קרב", 1),
                 ("חנית", 1)],
                [("קשת קצרה", 2), ("קשת ארוכה", 2), ("רובה-קשת קל", 1), ("פגיון רגיל", 2), ("גרזן יד", 1)]),
    "mu": ([("פגיון רגיל", 1)], [("פגיון רגיל", 1)]),
    "thief": ([("חרב רגילה", 3), ("חרב קצרה", 3), ("פגיון רגיל", 1)],
              [("פגיון רגיל", 3), ("קשת קצרה", 2), ("רובה-קשת קל", 1)]),
    "dwarf": ([("פטיש קרב", 3), ("גרזן מלחמה", 3), ("חרב רגילה", 2), ("אלת-ברזל", 1)],
              [("רובה-קשת קל", 2), ("גרזן יד", 2), ("רובה-קשת כבד", 1), ("קשת קצרה", 1)]),
    "elf": ([("חרב רגילה", 5), ("חנית", 1), ("חרב ממזרית", 1)],
            [("קשת ארוכה", 4), ("קשת קצרה", 2), ("פגיון רגיל", 1)]),
    "halfling": ([("חרב קצרה", 4), ("גרזן יד", 1), ("פגיון רגיל", 1)],
                 [("קשת קצרה", 3), ("רובה-קשת קל", 1)]),
    "mystic": ([], [("מטה", 1)]),
}
SECOND = {"cleric": 0.5, "fighter": 0.8, "mu": 0.3, "thief": 0.7, "dwarf": 0.7, "elf": 0.8, "halfling": 0.8,
          "mystic": 0.3}
# Two-handed weapons (no shield): the "2H" notes of the Weapons Table (p. 62).
TWO_HANDED = {"גרזן מלחמה", "חרב דו-ידנית", "מטה", "קשת קצרה", "קשת ארוכה", "רובה-קשת קל", "רובה-קשת כבד"}

# Age (ours): by the retainer's level, (first level, last level, [weight of each npc_generator.AGES band: young,
# adult, middle-aged, old]). Adventurers start young; the old ones are the few who lived to a high level.
AGE_WEIGHTS = [
    (1, 2, [70, 30, 0, 0]),
    (3, 5, [45, 50, 5, 0]),
    (6, 9, [20, 65, 15, 0]),
    (10, 14, [8, 62, 27, 3]),
    (15, 36, [3, 50, 37, 10]),
]

# The wage asked (ours), 1d6: (low, high, gp a month per level).
WAGE = [(1, 2, 15), (3, 5, 20), (6, 6, 30)]
# The share of treasure asked (ours; p. 132: retainers normally get a set salary and will ask), 1d6.
SHARE = [(1, 3, "רק שכר, בלי חלק באוצר"), (4, 5, "חצי חלק באוצר, מלבד השכר"), (6, 6, "חלק מלא באוצר, מלבד השכר")]

# Class abilities by level: (class, first level, last level, text). Pages in the text.
LEVEL_NOTES = [
    ("fighter", 1, 36, "תמרוני לוחם: התקפת רומח ונעיצת חנית מול הסתערות (עמ׳ 16)."),
    ("fighter", 9, 36, "אפשרויות הלוחם: ניפוץ, הדיפה ופירוק נשק (עמ׳ 104)."),
    ("fighter", 12, 23, "התקפות מרובות: 2 בסיבוב, אם פוגע במטרה בגלגול 2 (עמ׳ 104)."),
    ("fighter", 24, 35, "התקפות מרובות: 3 בסיבוב, אם פוגע במטרה בגלגול 2 (עמ׳ 104)."),
    ("fighter", 36, 36, "התקפות מרובות: 4 בסיבוב, אם פוגע במטרה בגלגול 2 (עמ׳ 104)."),
    ("thief", 1, 36, "דקירה בגב: ⟦+4⟧ להתקפה ונזק כפול, מאחור ובלי שהמטרה מבחינה (עמ׳ 22)."),
    ("thief", 4, 36, "קריאת שפות: 80% לקרוא כל כתב רגיל, קוד פשוט או מפה – לא כתב קסום (עמ׳ 22)."),
    ("thief", 10, 36, "הטלת לחשי קוסם ממגילות, עם 10% שהלחש ישתבש (עמ׳ 22)."),
    ("dwarf", 1, 12, "תמרוני לוחם: התקפת רומח ונעיצת חנית מול הסתערות (עמ׳ 22)."),
    ("dwarf", 12, 12, "אפשרויות הלוחם (660,000 נק״נ): ניפוץ, הדיפה ופירוק נשק; 2 התקפות בסיבוב (עמ׳ 22)."),
    ("elf", 1, 10, "תמרוני לוחם: התקפת רומח ונעיצת חנית מול הסתערות (עמ׳ 24)."),
    ("halfling", 1, 8, "נעיצת חנית מול הסתערות. מסתתר בלי לזוז: 90% ביער, 33% בבניין באור עמום (עמ׳ 25)."),
    ("mystic", 1, 16, "נעיצת חנית מול הסתערות (עמ׳ 29)."),
    ("mystic", 9, 16, "אפשרויות הלוחם: ניפוץ, הדיפה ופירוק נשק, גם בידיים ריקות – בלי התקפות מרובות (עמ׳ 29)."),
]

RULES = [
    ("מקצוע ודרגה", "בוחרים. לפי הספר מלווה לעולם אינו בדרגה גבוהה מחצי דרגת המעסיק, אלא כשהמעסיק בדרגה 1 "
                    "(עמ׳ 132). אם נותנים את דרגת המעסיק – המחולל מזהיר. גמד עד דרגה 12, אלף עד 10, זוטון עד 8, "
                    "מיסטיקן עד 16; את דרגות ההתקפה שאחרי הדרגה האחרונה המחולל לא נותן."),
    ("תכונות", "⟦3ק6⟧ לפי הסדר (עמ׳ 6). תכונה שמתחת לדרישת המקצוע (גמד כושר 9, אלף תבונה 9, זוטון זריזות "
               "וכושר 9, מיסטיקן חוכמה וזריזות 13) מגולגלת שוב – קריאה שלנו."),
    ("נקודות פגיעה", "קוביית הפגיעה של המקצוע בכל דרגה עד 9, ועוד התאמת הכושר, לפחות נקודה לקוביה; אחרי דרגה 9 "
                     "תוספת קבועה, בלי הכושר (עמ׳ 7)."),
    ("נטייה", "⟦1ק6⟧: סדר 1–3, נייטרלי 4–5, תוהו 6 (עמ׳ 155)."),
    ("נק״נ", "הסף של הדרגה, כאילו עלה לה עכשיו. מלווה מקבל חלק אחד מהנק״נ של החבורה, כמו כל ד״ש (עמ׳ 132)."),
    ("ציוד", "המינימום שבספר: שריון ונשק אחד או שניים, והם \"בונוס השכירה\" – נשארים של המלווה (עמ׳ 132). מה "
             "בדיוק – שלנו, לפי מה שהמקצוע מתיר; את שאר הציוד המעסיק קונה. התנועה בכרטיס לפי השריון והנשק "
             "בלבד."),
    ("לחשים", "כוהן: מספר הלחשים ליום לפי הדרגה; הוא בוחר אותם כל יום. קוסם ואלף: בספר הלחשים לפחות מה "
              "שהמורה נותן (שניים מעוצמה 1, שלישי בדרגה 2, לחש מעוצמה 2 בדרגות 3 ו־4; עמ׳ 43), ולכל "
              "עוצמה לפחות כמה שאפשר לשנן ביום. הלחשים עצמם מוגרלים – שה״מ יכול להחליף."),
    ("מוראל ותגובה", "המוראל וכמות המלווים לפי כריזמת המעסיק (עמ׳ 10). ההצעה: ⟦2ק6⟧ ועוד התאמת הכריזמה "
                     "בטבלת תגובת המלווה; 6–8 – מגלגלים שוב (עמ׳ 132). \"מורשם\" מוסיף ⟦+1⟧ למוראל."),
    ("שכר וחלק באוצר", "לספר אין טבלת שכר למלווים. השכר המבוקש שלנו: ⟦1ק6⟧ – 1–2: 15 פ״ז לחודש לכל דרגה, "
                       "3–5: 20, 6: 30. החלק באוצר שלנו: 1–3 רק שכר, 4–5 חצי חלק, 6 חלק מלא."),
    ("גיל", "שלנו, לפי הדרגה: בדרגות 1–2 רובם צעירים (אדם 16–24) והשאר בוגרים; ככל שהדרגה עולה יש יותר "
            "בוגרים ובגיל העמידה, וזקנים רק מדרגה 10 ומעלה, ומעטים. הגיל אינו עובר את הגיל המרבי של הגזע "
            "(עמ׳ 143)."),
    ("השאר", "שם, מראה ואופי – מטבלאות מחולל הדב״שים; גובה ומשקל מטבלת הגזע (עמ׳ 12)."),
]
