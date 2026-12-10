"""Tables for the adventure seed generator (ref/adventure-generator.html) — an addition, not from the book.

From the book (Designing Adventures, pp. 259-261, in data/campaign.py): the ten scenarios (SCENARIOS) and their
own examples, the fourteen settings (SITES), special monsters chosen to fit the scenario (pp. 259-260), the map on
hex paper outside or squared paper underground (p. 260), a wandering monster table of 4-10 creatures for the
adventure with the special monsters in it (p. 260), dungeon types (p. 261, DUNGEON_TYPES) and the planning
questions (p. 260, PLANNING). Monster suggestions come from the Wandering Monster Tables (pp. 93-97,
data/encounters.py): a dungeon level by the party's level, or the wilderness table of the site's terrain.

Ours: which table each site uses, the HD window, the details per scenario (the book's examples among them),
patrons, rewards, twists, urgency and the site details. Gendered Hebrew is "{masculine|feminine}".
"""

# Per scenario (in campaign.SCENARIOS order): specific situations. Those marked "book" restate the book's own
# examples (pp. 259-260); the rest are ours.
SCENARIO_DETAILS = [
    [  # exploring the unknown
        "מגדל מוזר הופיע בן לילה באזור מוכר, והשליט המקומי רוצה שיחקרו אותו",          # book
        "עמק שהיה מוכר פעם נבלע בערפל לפני דור; עכשיו הערפל מתפזר",
        "השליט רוצה מפה של האזור שמעבר לרכס, לפני שהשכנים יתבעו אותו",
        "סופה חשפה פתח של מערה בצלע ההר",
    ],
    [  # scouting an enemy outpost
        "פושטים תוקפים את החוות שבגבול; צריך למצוא מאיפה הם באים",
        "מבצר נטוש בגבול הודלק שוב באורות בלילה",
        "שבט שקט שנים רבות התאחד תחת מנהיג חדש",
        "סיור של המשמר לא חזר מהיער",
    ],
    [  # cleaning out ruins
        "מתיישבים רוצים לחזור לכפר הישן; צריך לנקות אותו קודם",                         # book
        "החורבות נמצאות מתחת לעיר עצמה, ופועלי ביוב פרצו לתוכן",                           # book
        "השליט נתן את האדמה לחבורה – אם תצליח לפנות אותה",
        "המנזר החרב על הגבעה אמור להפוך שוב לתחנת דרכים",
    ],
    [  # destroying an ancient evil
        "חפירות במכרה העירו משהו שהיה קבור עמוק",                                          # book
        "ידען מצא כתובת שמזהירה מפני ״הישן שמתחת להר״",
        "בקבר שנפתח בטעות נשבר חותם",
        "חלומות רעים פוקדים את כל הכפר, תמיד על אותו מקום",
    ],
    [  # visiting a lost shrine
        "רק במקדש האבוד אפשר להסיר את הקללה שרובצת על אחת הדמויות",                       # book
        "חפץ מיוחד שמור במקדש, והאורקל יודע רק בערך היכן הוא",                              # book
        "כוהן גוסס מבקש להחזיר שריד אל המזבח שממנו נלקח",
        "מפה ישנה, קרועה לשניים, מובילה למקדש",
    ],
    [  # fulfilling a quest
        "המלך מטיל על החבורה למצוא חפץ יקר ערך שנעלם מאוצר הממלכה",                         # book
        "שליט רב עוצמה דורש הוכחה לגבורה לפני שיעניק לחבורה אדמה",
        "בן אלמוות שולח לכוהן חזון ומשימה",
        "שבועה עתיקה של משפחת אחת הדמויות מחייבת אותה לצאת",
    ],
    [  # escaping from enemies
        "החבורה נלכדה ומתעוררת בתאים בעומק המבוך; הציוד במחסן של השומרים",                 # book
        "החבורה נמכרה לעבדות ומובלת למכרות",
        "מלכודת במבוך הפילה את החבורה לקומה עמוקה בהרבה",
        "השליט המקומי השליך את החבורה לצינוק באשמת שווא",
    ],
    [  # rescuing prisoners
        "שודדים חטפו את בת השליט ודורשים כופר",                                            # book: brigands
        "אורקים לקחו שבויים מכפר; יש פרס על החזרתם",                                        # book: orcs
        "קוסם ועוזריו מחזיקים ידען במגדל",                                                  # book: a magic-user
        "החבורה נשכרת כשומרי ראש של מי שמנהל משא ומתן על הכופר",                            # book
    ],
    [  # using a magic gate
        "שער קסום נפתח, ויצורים זרים עוברים דרכו – צריך להשמיד אותו",                       # book
        "קוסם שוכר את החבורה לפתוח מחדש שער סגור",                                          # book
        "שער שפועל רק לכיוון אחד שולח את החבורה לחלק סודי של המבוך",                         # book
        "ידען מחפש שער אבוד שמוביל למימד אחר",                                              # book
    ],
    [  # finding a lost race
        "מתחת לאדמה חי עם שהיה אנושי פעם, ושינה צבע והרגלים",                               # book
        "כורים מספרים על אנשים חיוורים עם עיניים זוהרות במנהרות העמוקות",
        "ילד שנעלם חזר אחרי שנה, ומדבר שפה שאיש לא מכיר",
        "סוחר קונה מתכת מוזרה מ״אנשי המעמקים״ ומסרב לגלות מהם",
    ],
]

# Each site (campaign.SITES, same order): "dungeon" (dungeon tables by party level) or a terrain index into
# encounters.TERRAINS for the wilderness tables; and the map (p. 260): "hex" outside, "grid" underground.
SITE_TABLE = [
    (3, "hex"),           # swamps
    ("dungeon", "grid"),  # abandoned mine
    (4, "hex"),           # mountains or hills
    (1, "hex"),           # deep forest
    (6, "hex"),           # farmlands
    ("dungeon", "grid"),  # caves or caverns
    ("dungeon", "grid"),  # castle or fortress
    ("dungeon", "grid"),  # ancient temple
    (8, "hex"),           # sea or ocean
    (7, "hex"),           # town or city
    (6, "hex"),           # village
    ("dungeon", "grid"),  # tomb or burial hall
    (5, "hex"),           # desert
    (8, "hex"),           # underwater
]
# Dungeon level table (encounters.DUNGEON index) by party level: 1, 2, 3, 4-5, 6-7, 8+ (ours: level = level).
DUNGEON_BY_LEVEL = [(1, 1, 0), (2, 2, 1), (3, 3, 2), (4, 5, 3), (6, 7, 4), (8, 36, 5)]
# Dungeon types (p. 261) weights per site with a grid map (ours): down, up, horizontal, several entrances.
DUNGEON_TYPE_WEIGHTS = {1: [3, 0, 2, 2], 5: [1, 0, 4, 2], 6: [2, 2, 1, 1], 7: [3, 1, 1, 1], 11: [4, 0, 1, 1]}

SPECIAL_COUNT = 3        # suggestions to choose from (the book says to choose, not roll)
WANDER_COUNT = 6         # a 1d6 table; the book: 4-10 creatures

# Details of the site (ours), per site in campaign.SITES order: what is there to see, hear and smell.
SITE_DETAILS = [
    ["עצים מתים עומדים במים", "ערפל שעולה עם רדת החשכה", "ריח ריקבון ובוץ", "גשר עץ רקוב בין איים"],
    ["פסי עגלות מכרייה חלודים", "קורות תמיכה שנסדקו", "מים מטפטפים בחושך", "סימני כורים על הקירות"],
    ["מעבר צר בין צוקים", "רוח קרה ושורקת", "שרידי מגדל תצפית", "מפולת סלעים טרייה"],
    ["עצים עתיקים שגזעיהם רחבים כבית", "שקט מוחלט, בלי ציפורים", "שביל שנעלם ומופיע", "קרחת עם מעגל אבנים"],
    ["אסם שרוף", "שדות שלא נקצרו", "חוות נטושות, השולחן עוד ערוך", "כלבים שנובחים על דבר שלא רואים"],
    ["נטיפים כמו שיניים", "נהר תת־קרקעי", "ציורים עתיקים על הקירות", "אוויר חם שעולה מהעמק"],
    ["חפיר מלא מים עומדים", "דגלים קרועים על החומה", "גשר נפתח תקוע באמצע", "חצר עם באר"],
    ["פסלים בלי ראש", "מזבח עם כתמים ישנים", "קטורת שעוד נודפת", "פסיפס של בן אלמוות שנשכח"],
    ["ערפל ים סמיך", "שברי ספינה על שונית", "אי שלא מופיע על המפות", "שירה מעל המים בלילה"],
    ["סמטאות צרות ופתלתלות", "שוק הומה", "ביוב עתיק מתחת לרחובות", "מגדל של קוסם שאיש לא נכנס אליו"],
    ["בית מרזח אחד, כולם מכירים את כולם", "פעמון שמצלצל מעצמו", "באר הכפר", "בית שאיש לא גר בו"],
    ["גומחות עם עצמות", "כתובות אזהרה בשפה עתיקה", "אבק שאיש לא דרך בו", "דלת אבן כבדה עם חותם"],
    ["דיונות שזזות", "נווה מדבר יבש", "עמודים קבורים בחול", "חום כבד ביום, קור בלילה"],
    ["שוניות אלמוגים", "ספינה טבועה", "מערות תת־ימיות עם כיסי אוויר", "אור ירקרק מהמעמקים"],
]

PATRONS = [
    "השליט המקומי", "{כוהן|כוהנת} המקדש", "{סוחר|סוחרת} עשיר", "{קוסם|קוסמת} מהמגדל", "{ידען|ידענית}",
    "המשפחה של {נעדר|נעדרת}", "קצין הגילדה", "{מפקד|מפקדת} המשמר", "{אציל|אצילה} בגלות", "{זר|זרה} {מסתורי|מסתורית}",
    "אף אחד – שמועה בפונדק", "{הרפתקן|הרפתקנית} {גוסס|גוססת}",
]
# Rewards (ours). {gp} is gold per character: 100 × the party's level × 1d4.
REWARDS = [
    "{gp} פ״ז לכל דמות", "{gp} פ״ז לכל דמות, חצי מראש", "חלק מהאוצר שיימצא", "חלקת אדמה ותואר",
    "חפץ קסם מאוצר הפטרון", "טובה מאדם חשוב", "מחילה על פשע ישן של אחת הדמויות", "רק התהילה – ומה שימצאו",
]
TWISTS = [
    "הפטרון משקר לגבי המטרה האמיתית",
    "חבורה יריבה רוצה את אותו הדבר",
    "המפלצת המיוחדת היא בעצם קורבן של מישהו אחר",
    "מישהו בעיר מדווח לאויב על כל צעד",
    "מה שמחפשים כבר לא שם – נלקח ממש לפני כן",
    "השבויים לא רוצים להינצל",
    "יש בפנים ברית בין שני סוגי מפלצות",
    "המקום מוגן בקללה שפוגעת במי שלוקח משהו",
    "הנבל הוא בן משפחה של הפטרון",
    "הדרך היחידה פנימה היא דרך מאורה אחרת",
    "אין טוויסט – הכול בדיוק כמו שנראה",
    "האויב מציע לחבורה עסקה טובה יותר",
]
URGENCY = [
    "אין לחץ זמן", "עד הירח המלא", "תוך שבוע", "לפני שהחורף סוגר את המעברים", "לפני שהשיירה יוצאת",
    "לפני הטקס בעוד שלושה ימים", "מהר – כל יום מת מישהו",
]
