"""Tables for the shop and tavern generators (ref/shops.html) — an addition, not from the book.

From the book: every price of the shops (chapter 4, data/equipment.py: weapons, ammunition, armor, gear, riding
animals and land transport, pp. 62-70), the businesses' names (p. 258, campaign.BUSINESSES), the general store
(p. 258), what an armorer makes in a month (p. 133: one suit of armor, 3 shields or 5 weapons — our special order
time), retainers sought at the local inn, never above half the party's level, mostly normal people (p. 132), the
people in the tavern from the City Encounters subtable (p. 98), the price of a week's standard rations (5 gp,
21 meals) and of a litre of wine (1 gp) that our tavern prices are scaled from (p. 69).

Ours: which shop sells what, the stock chances and counts, price levels, shop and tavern names, the tavern's
qualities, menu and prices, its features, events and the house dishes. Gendered Hebrew is "{masculine|feminine}".
"""

# ---------------------------------------------------------------- shops
# (key, Hebrew name of the shop, smallest settlement size index, what it sells). Sells are rules the page's builder
# understands: "weapons" (all but bows), "bows", "ammo", "armor", "gear:<names split by |>" or "gear:*" (all),
# "animals", "land".
SHOPS = [
    ("smith", "נפח ונשקייה", 0, ["weapons"]),
    ("bowyer", "בונה קשתות", 1, ["bows", "ammo", "gear:אשפת חיצים"]),
    ("armorer", "בונה שריונות", 1, ["armor"]),
    ("general", "חנות כל־בו", 0, ["gear:*"]),
    ("tailor", "חייט", 1, ["gear:בגדים, רגילים|בגדים, מעמד בינוני|בגדים, איכותיים|בגדים, מהודרים|גלימה קצרה|"
                           "גלימה ארוכה|חגורה|מגבעת או כובע|מגפיים רגילים|מגפי רכיבה או זמש|נעליים|פאוץ׳ חגורה|"
                           "שק קטן|שק גדול|תיק גב"]),
    ("stable", "אורוות", 0, ["animals", "land"]),
    ("temple", "חנות המקדש", 0, ["gear:מים קדושים|סמל קודש|שום|אקוניטין"]),
]
# Kept out of the general store (ours): tailor's and temple's goods only in a village, where they have no shop;
# thieves' tools are never on an open shelf.
GENERAL_SKIP = {"כלי פריצה לגנב", "מים קדושים", "סמל קודש"}
SECRET_ITEM = ("כלי פריצה לגנב", "מתחת לדלפק, רק למי שהגילדה שלחה")
SECRET_CHANCE = [0, 10, 25, 40]           # ours, percent per settlement size, in a general store or a smith's

# Chance an item is in stock, per settlement size (ours); items of 50 gp or more have half the chance.
STOCK = [45, 65, 85, 97]
DEAR = 5000                               # cp: 50 gp
# Price levels (ours): (Hebrew, percent of the book's price, weight).
PRICE_LEVELS = [("זול", 90, 2), ("רגיל", 100, 5), ("יקר", 120, 2), ("יקר מאוד", 150, 1)]
# Special order (p. 133): an armorer makes 1 suit of armor, 3 shields or 5 weapons a month.
ORDER = {"armor": "חליפה בחודש", "shield": "3 מגינים בחודש", "weapon": "5 כלי נשק בחודש"}
HAGGLE = ("מיקוח (שלנו): 2ק6 ועוד התאמת הכריזמה. 2–5: הבעלים נעלב, המחיר עולה ב־10% או שהוא מסרב למכור; "
          "6–8: המחיר לא זז; 9–11: הנחה של 10%; 12: הנחה של 20%.")

# Shop names (ours): an emblem per kind of shop (SHOPS order; "/f" marks a feminine noun), then an adjective
# ({masculine|feminine}, by the emblem) or the owner's name.
SHOP_NAME_A = [["הפטיש", "הסדן", "הגרזן", "הלהב"], ["החץ", "הקשת/f", "הנוצה/f", "המטרה/f"],
               ["המגן", "הקסדה/f", "השריון", "החוליה/f"], ["השק", "הנר", "החבל", "המפתח", "הכד"],
               ["הגלימה/f", "המחט/f", "הכפתור", "החוט"], ["הפרסה/f", "האוכף", "הסוס", "הרסן"],
               ["הפעמון", "הקטורת/f", "השמש/f", "הגביע"]]
SHOP_NAME_B = ["{הזהוב|הזהובה}", "{הישן|הישנה}", "{הישר|הישרה}", "{השבור|השבורה}", "{הכסוף|הכסופה}",
               "{הנאמן|הנאמנה}", "{העקום|העקומה}", "{הכבד|הכבדה}", "{החד|החדה}", "{הנודד|הנודדת}"]
SHOP_NAME_OWNER = "של {name}"
CURIOS = [
    "כד חרס חתום בשעווה; המוכר לא יודע מה בפנים", "מפה ישנה של המבוך הקרוב, חצי ממנה מזויפת",
    "חרב חלודה עם כתובת בשפה עתיקה", "תיבת נגינה שמנגנת רק בחושך", "גולגולת קטנה של דרקון (כנראה של לטאה)",
    "מגפיים שנמכרו בזול כי ״הם הולכים לבד בלילה״", "שק אבנים צבעוניות; אחת היא אבן חן אמיתית",
    "קסדה עם שקע של חץ", "פעמון כסף שאינו מצלצל", "ספר חשבונות של סוחר שנעלם",
    "מראה שבה ההשתקפות קצת מאחרת", "עכברוש מאולף בכלוב",
]

# ---------------------------------------------------------------- taverns
KINDS = [("מסבאה", "שתייה ואוכל, בלי חדרים"), ("פונדק", "שתייה, אוכל, חדרים ואורווה")]
# (Hebrew, price percent, weight per settlement size)
QUALITY = [("עלובה", 50, [4, 3, 2, 2]), ("רגילה", 100, [5, 5, 5, 4]), ("טובה", 200, [1, 2, 3, 3]),
           ("מפוארת", 500, [0, 0, 1, 2])]
# Menu (ours): (Hebrew, price in cp at an ordinary tavern, lodging only). Scaled from the book's prices (p. 69):
# a week's standard rations 5 gp = 21 meals, about 2 sp each; a litre of wine 1 gp.
MENU = [
    ("ספל בירה", 2, False), ("כוס יין", 25, False), ("כד יין (ליטר)", 100, False),
    ("ארוחה פשוטה (לחם, מרק, גבינה)", 20, False), ("ארוחה טובה (בשר, ירקות, יין)", 80, False),
    ("מנות לדרך ליום אחד", 70, False),
    ("מקום לישון ליד האח", 5, True), ("מיטה בחדר משותף", 20, True), ("חדר פרטי ללילה", 100, True),
    ("לילה באורווה לסוס, עם מספוא", 30, True),
]
DISHES = ["תבשיל ארנבות", "נקניקיות חזיר בדבש", "דג נהר צלוי", "פשטידת בשר ובצל", "מרק עדשים סמיך",
          "גבינת עיזים מעושנת", "לחם שחור עם שומן", "צלע כבש", "דייסת שעורה בחמאה", "פטריות ממולאות",
          "עוף בבירה", "פאי תפוחים חם"]
FEATURES = [
    "אח ענקית שאיש לא זוכר מתי כבתה", "ראש של {monster} ממולא מעל הבר", "הבעלים מגדל עורב שמדבר",
    "כל השולחנות עשויים מספינה שטבעה", "מרתף שאסור לרדת אליו", "זמר נודד שמנגן כל ערב", "חדר אחורי למשחקי קוביות",
    "לוח מודעות ליד הדלת, מלא בקשות עזרה", "חתול שמן שיושב תמיד על אותו כיסא", "חרבות של הרפתקנים מתים על הקיר",
    "ריח עשן כבד ותקרה נמוכה", "חלונות ויטראז׳ ממקדש ישן",
]
FEATURE_MONSTERS = ["דוב", "חזיר בר", "עוג", "גובלין", "אייל", "זאב"]
EVENTS = [
    "קטטה פורצת בין שני מלחים", "תחרות שתייה: מבשל השיכר מזמין את החבורה", "שליח השליט מכריז על פרס",
    "שכיר חרב מגייס אנשים למשימה בגבול", "מהמר מציע משחק קוביות (והקוביות שלו מזויפות)",
    "זר רטוב מגשם נכנס, מבקש חדר ומשלם בזהב עתיק", "משמר העיר מחפש מישהו – ואולי זה אחת הדמויות",
    "נגנים נודדים, וכל המסבאה רוקדת", "חתונה כפרית שכולם מוזמנים אליה", "ערב שקט; רק גשם בחוץ",
    "כייס עובד בקהל", "ידען מחפש הרפתקנים לליווי",
]
TAVERN_STAFF = [(1, 2), (2, 3), (3, 5), (4, 8)]     # ours: staff per settlement size (low, high)
PATRONS = [(2, 6), (4, 10), (6, 16), (10, 30)]      # ours: people in the room in the evening
PATRONS_SHOWN = 5                                   # rolled on the City Encounters subtable (p. 98)
APPLICANTS = [(0, 2), (1, 3), (1, 4), (2, 6)]       # ours: people looking for work as retainers tonight
APPLICANT_LEVEL_CHANCE = 30                         # ours: percent who have a class (p. 132: one in every few)
