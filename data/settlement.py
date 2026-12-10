"""Tables for the settlement generator (ref/settlement-generator.html) — an addition, not from the book.

What the book has is used as printed (Hebrew wording from data/campaign.py, numbers from the English book):
community sizes and populations (p. 257, campaign.TOWN_SIZES), water, building and walls advice (p. 258),
the town places (market square, trade market, guilds, caravans of 1-100 wagons, the treasury's 10% tax, p. 258),
the people and businesses list (p. 258, campaign.BUSINESSES), languages (p. 258, campaign.COMMON_LANGUAGES),
history (p. 257: settlement, wars, recent history), the NPCs worth preparing (p. 258), forms of government
(p. 259, campaign.GOVERNMENTS), noble titles (p. 135), Thieves' Guild hideouts (p. 134: none in villages and
small towns, one branch per 1,000 residents in larger ones), specialists (p. 133, npcs.SPECIALISTS) and the
City Encounters subtable (p. 98, encounters.CITY).

Everything else is ours: the chances and counts below, names, history events, ruler titles per size, the
temple counts and the tavern names. Gendered Hebrew is "{masculine|feminine}", as in data/npc_generator.py.
"""

SIZE_KEYS = ["village", "small", "large", "city"]          # order of campaign.TOWN_SIZES
SIZE_WEIGHT = [50, 25, 15, 10]                             # ours, when the size is random
# Population ranges, p. 257; the city's upper bound is ours (Specularum, the Known World's big city, has ~50,000).
POPULATION = [(50, 999), (1000, 4999), (5000, 14999), (15000, 50000)]

# ---------------------------------------------------------------- name (ours)
NAME_HEAD = ["באר", "גשר", "מעבר", "תל", "עין", "גבעת", "נמל", "שער", "מבצר", "טחנת", "כפר", "אלון", "צומת",
             "מצודת", "שדה", "עמק", "נחל", "סלע", "חוות", "מגדל"]
NAME_TAIL = ["העורבים", "האלון", "הזאב", "האבן", "הערבות", "הרוח", "השועל", "הצפצפה", "האיילים", "הברזל",
             "הדבורים", "הכתר", "הגחלים", "הנשרים", "הערפל", "החיטה", "הכסף", "המלך", "הקשת", "הצבאים",
             "הדייגים", "הירח", "התאנה", "החורש", "השחר"]
NAME_FOREIGN = ["ולנסטון", "קרלוביץ", "מירוס", "אוסטברוק", "טלסיה", "דורנהלם", "ריבנפורד", "קסטליון", "ברגוביה",
                "אלנמור", "פלקנבורג", "סולוניה", "גרינהיל", "וידרן", "מרבל", "הולטון", "זבריה", "אשקרופט",
                "טרנוגרד", "לומברה", "סטונגייט", "קורבנה", "וילמרסה", "אדסטון"]

# ---------------------------------------------------------------- site and water, p. 258 (weights ours)
# (Hebrew, weight, is open water (docks, boats, sailors))
WATER = [
    ("במקום שבו נהר מתפצל – המקום הראשון שמיושב בשטח פראי", 3, True),
    ("על גדת נהר", 5, True),
    ("ליד נחל של מים מתוקים", 4, False),
    ("על חוף אגם", 2, True),
    ("סביב מעיין שפרץ אל פני השטח ומשך את המתיישבים הראשונים", 2, False),
    ("על בארות שנחפרו באדמה", 2, False),
    ("על חוף הים, עם מפרץ מוגן", 3, True),
]
FARMS = "האדמה מסביב מתאימה לחקלאות, ורוב החוות קרובות ליישוב."      # p. 258

# ---------------------------------------------------------------- age and buildings, p. 258 (old towns ours)
# (Hebrew, years ago (low, high))
AGE = [
    ("יישוב חדש", (20, 99)),
    ("יישוב ותיק", (100, 399)),
    ("יישוב עתיק", (400, 1200)),
]
BUILDINGS_NEW = "רוב הבניינים מעץ, וכמה מהגדולים יותר – עם אבן."                       # p. 258
BUILDINGS_OLD = "בלב היישוב בניינים ישנים מאבן; בשכונות שנוספו אחר כך – בעיקר עץ."     # ours
STREETS = ["דרכי עפר ושבילים חוצים את הכפר.",                                         # p. 258
           "דרכי עפר ושבילים חוצים את העיירה.",
           "דרכי עפר ושבילים, וכמה רחובות ראשיים מרוצפים באבן.",
           "כמה רחובות ראשיים מרוצפים באבן; השאר דרכי עפר."]
QUARTERS = "רוב בתי המגורים באזור אחד ורוב בתי העסק באזור אחר."                        # p. 258

# ---------------------------------------------------------------- walls, p. 258 (chances ours)
# Chance (percent) of a wall, per size: (near dangerous wilderness, in a settled area).
WALL_CHANCE = [(50, 10), (100, 25), (100, 50), (100, 75)]
# Kinds of wall, p. 258: (Hebrew, smallest size index, largest size index).
WALLS = [
    ("מחסום פשוט של קורות עץ", 0, 2),
    ("סוללת עפר", 0, 2),
    ("חומת אבן עם שבילי הליכה בראשה", 2, 3),
]
SIEGE = "בראש החומה ציוד מצור: בליסטראות ודודי שמן."     # p. 258
EXTRA_GATES = [0, 0, 2, 4]                                # ours: gates beyond the book's two, 1dN per size
MOAT_CHANCE = 35                                          # ours, percent, for earth or stone walls

# ---------------------------------------------------------------- government, p. 259 (weights and titles ours)
FEUDAL = ("פיאודלי", "היישוב בדומיניון של אציל, שנשבע אמונים לשליט גדול ממנו – כמו ברוב המערכות (עמ׳ 259).")
FEUDAL_WEIGHT = 60
# Weights of the other forms of government, in the order of campaign.GOVERNMENTS.
GOV_WEIGHTS = [5, 5, 4, 4, 8, 4, 3, 3, 4]
# Who rules the place, per form of government (index into campaign.GOVERNMENTS, or "feudal") and size.
# {m|f} by the ruler's sex; {place} is הכפר / העיירה / העיר, {n} a count, {lv} a level.
# Levels: name level 9 (pp. 134-135), more in a city (ours).
RULERS = {
    "feudal": [["{נציב|נציבה} מטעם הברון", "{אביר|אבירה}, {משרת|משרתת} הברון"],
               ["{ברון|ברונית}", "{נציב|נציבה} מטעם הרוזן"],
               ["{ברון|ברונית}", "{ויקונט|ויקונטית}"],
               ["{רוזן|רוזנת}", "{מרקיז|מרקיזה}", "{דוכס|דוכסית}"]],
    0: ["מועצה של {n} אצילים, שווים בכוחם"],                      # oligarchy
    1: ["{שליט|שליטה} {יחיד|יחידה}, בלי אצולה ובלי בית מלוכה"],           # dictatorship
    2: ["ראש {place} ומועצת האזרחים", "אספת האזרחים – כולם מצביעים"],   # democracy
    3: ["{קוסם|קוסמת} בדרגה {lv}"],                                       # magocracy
    4: ["{ברון|ברונית} {שירש|שירשה} את התואר", "{רוזן|רוזנת} {שירש|שירשה} את התואר"],   # monarchy
    5: ["{מפקד|מפקדת} חיל המצב, {לוחם|לוחמת} בדרגה {lv}"],                 # militocracy
    6: ["מועצה של היישובים העצמאיים בקונפדרציה; כאן – ראש {place}"],  # confederation
    7: ["ראש {place}, {נבחר|נבחרת} לכמה שנים"],              # republic
    8: ["{כוהן|כוהנת} {גדול|גדולה} בדרגה {lv}"],                           # theocracy
}

# ---------------------------------------------------------------- places, p. 258
# Craft guilds per size (dice count, sides, plus): ours. Temples per size: ours.
GUILDS = [None, (1, 2, 0), (1, 4, 1), (2, 4, 2)]
TEMPLES = [(0, 0, 1), (1, 2, 0), (1, 3, 1), (1, 4, 2)]
MAGE_GUILD = [0, 0, 25, 60]                               # ours, percent
CARAVAN_WEEKS = (1, 4)                                    # ours: a caravan every 1d4 weeks

# ---------------------------------------------------------------- people and businesses, p. 258 (counts ours)
BUSINESS_COUNT = [(3, 5), (8, 12), (14, 20), (24, 32)]
WATER_ONLY = {"מזח / רציף", "מספנה להשכרת סירות", "מלחים"}
NOT_IN_VILLAGE = {"אדריכל", "אלכימאי", "אסטרולוג", "יהלומן", "מלווה כספים", "עורך דין", "פוליטיקאי", "קצין גילדה",
                  "תכשיטן", "בית יציקה", "מרחצאות ציבוריים", "ידען", "בונה שריונות / נפחיית שריונות", "מחסן"}
ALWAYS = ["איכר", "מסבאה"]                                 # ours: rumours are gathered in taverns (p. 258)
TAVERN_A = ["העורב", "הדרקון", "הסוס", "החזיר", "הגמד", "החתול", "הצייד", "הנבל", "האיל", "הדוב", "הברווז", "הזאב"]
TAVERN_B = ["השיכור", "הזהוב", "העליז", "הישן", "האדום", "המרקד", "העייף", "הצולע", "הירוק", "השחור", "המזמר",
            "הרעב"]
TAVERN_C = ["חבית הדבש", "הקערה הסדוקה", "שלוש הקשתות", "הפרסה והגביע", "הנר האחרון", "הנסיכה והחמור",
            "המגף הנודד", "הכד המלא", "בית מנוחה לעוברי דרך", "הכבשה השמנה"]

# ---------------------------------------------------------------- languages, p. 258 (chances ours)
LANGUAGE_COUNT = [(0, 1), (0, 2), (1, 2), (2, 3)]
LANGUAGE_WEIGHTS = {"שפות אנושיות אחרות": 6, "אלפית": 4, "גמדית": 4, "זוטונית": 4, "גובלינית": 1, "אורקית": 1,
                    "הובגובלינית": 1, "קובולדית": 1, "לטאישית": 1, "ננסית": 1, "פיקסית": 1}
LANGUAGE_NAMES = {"שפות אנושיות אחרות": "שפה אנושית של ארץ שכנה"}

# ---------------------------------------------------------------- history, p. 257 (the events ours)
WARS = [
    "מלחמה עם הארץ השכנה על הגבול, לפני {n} שנה",
    "סכסוך דמים בין שתי משפחות המייסדים, שעוד לא נשכח",
    "מצור של שבט אורקים לפני {n} שנה, שנהדף במחיר כבד",
    "מרד איכרים לפני {n} שנה; המנהיג נתלה בכיכר",
    "מלחמה עם היישוב השכן על זכויות המים",
    "היישוב נשרף כולו לפני {n} שנה ונבנה מחדש",
    "שכירי חרב שלא קיבלו את שכרם בזזו את היישוב לפני {n} שנה",
    "מלחמת ירושה בין שני בני השליט הקודם",
    "גובלינים מההרים פשטו על היישוב בכל חורף במשך דור",
    "מלחמה עם האלפים מהיער על כריתת עצים",
]
RECENT = [
    "שודדים פושטים על הדרכים ושודדים שיירות",
    "השליט הקודם היה עריץ, ומת בנסיבות מוזרות",
    "מכשף בנה מגדל בגבעות, ומאז נעלמים רועים",
    "מגפה לפני {n} שנה, ומשפחות רבות עזבו",
    "המתים בבית הקברות הישן לא נחים",
    "בצורת שנייה ברציפות; מחיר הלחם עלה פי שלושה",
    "חבורת הרפתקנים יצאה לפני חודש אל ההריסות, ולא חזרה",
    "גובה מסים חדש מטעם השליט, קשוח ושונא זרים",
    "דרקון נראה מעל ההרים, והצאן נעלם",
    "המכרה נסגר אחרי שהכורים חפרו לתוך משהו",
    "כת סודית מגייסת צעירים בלילות",
    "שבט דמויי אדם התיישב ביער הקרוב",
]

# ---------------------------------------------------------------- NPCs worth preparing, p. 258 (counts ours)
NOTABLE_COUNT = [3, 4, 5, 6]
ROLES = ["{ידען|ידענית}", "{איש|אשת} משמר", "{בעל|בעלת} חנות", "דמות לעניין רומנטי",
         "{הרפתקן|הרפתקנית} {שפרש|שפרשה}", "מקור מידע", "{שונא|שונאת} את הדמויות"]

# ---------------------------------------------------------------- specialists, p. 133 (availability ours)
# (name as in npcs.SPECIALISTS, percent chance per size, needs open water)
SPECIALIST_CHANCE = [
    ("שריונאי", [0, 40, 90, 100], False),
    ("מאלף חיות", [10, 30, 60, 90], False),
    ("מהנדס", [0, 10, 30, 70], False),
    ("אלכימאי", [0, 5, 30, 70], False),
    ("חכם", [0, 0, 10, 25], False),
    ("קוסם", [0, 0, 10, 30], False),
    ("ימאי: חותר", [100, 100, 100, 100], True),
    ("ימאי: מלח", [60, 100, 100, 100], True),
    ("ימאי: רב חובל", [0, 30, 70, 100], True),
    ("ימאי: נווט", [0, 10, 40, 80], True),
]

RUMOUR_COUNT = [1, 2, 2, 3]
STREET_COUNT = 3
