"""The Known World calendar and campaign date tracker (an addition: ref/calendar.html, calendar.js).

The Rules Cyclopedia's Appendix 1 (pp. 268-290) describes the Known World but gives no calendar. The months, the
days of the week and the seasons are the Thyatian calendar of the Known World Gazetteers (GAZ1, The Grand Duchy of
Karameikos, 1987), used in most of the Known World: 12 months of 28 days, 4 weeks of 7 days, 336 days a year, every
month starting on Lunadain. Years are counted AC, After Crowning (of the first emperor of Thyatis); the Gazetteers
are set in AC 1000. Hebrew names are our transliterations (no Hebrew source has them).

The dominion steps are from the Rules Cyclopedia, chapter 12 (pp. 139-142); the weather effects are the book's
Weather Control conditions (pp. 42, 53) and the sea weather is the Water Movement Modification Table (p. 90,
data/movement.py WATER). The land weather table itself is ours: the book has none.
"""

# (English, Hebrew, season index). The year starts on Nuwmont 1. GAZ1: Kaldmont is the first month of winter and
# Thaumont the first of spring (the Glantri Gazetteer places them two months earlier: spring from Nuwmont; we follow Karameikos).
MONTHS = [
    ("Nuwmont", "נוומונט", 3),
    ("Vatermont", "ואטרמונט", 3),
    ("Thaumont", "תאומונט", 0),
    ("Flaurmont", "פלאורמונט", 0),
    ("Yarthmont", "יארתמונט", 0),
    ("Klarmont", "קלארמונט", 1),
    ("Felmont", "פלמונט", 1),
    ("Fyrmont", "פירמונט", 1),
    ("Ambyrmont", "אמבירמונט", 2),
    ("Sviftmont", "סוויפטמונט", 2),
    ("Eirmont", "איירמונט", 2),
    ("Kaldmont", "קאלדמונט", 3),
]

# Days of the week, Lunadain first. Soladain closes the week.
DAYS = [
    ("Lunadain", "לונדיין"),
    ("Gromdain", "גרומדיין"),
    ("Tserdain", "צרדיין"),
    ("Moldain", "מולדיין"),
    ("Nytdain", "ניטדיין"),
    ("Loshdain", "לושדיין"),
    ("Soladain", "סולדיין"),
]

SEASONS = ["אביב", "קיץ", "סתיו", "חורף"]

MONTH_DAYS, WEEK_DAYS, YEAR_MONTHS = 28, 7, 12
START_YEAR = 1000      # the Gazetteers' present year
YEAR_WORD = "לכתרה"    # "AC": years counted from the crowning of the first emperor of Thyatis

ABOUT = [
    "אוגדן הכללים מתאר את העולם המוכר, אבל אין בו לוח שנה. הלוח כאן הוא הלוח התיאטי של ספרי הGazetteer של העולם "
    "המוכר (GAZ1, הדוכסות הגדולה קרמאיקוס, 1987), שנהוג ברוב ארצות העולם המוכר.",
    "בשנה 12 חודשים של 28 יום, 336 יום בסך הכול. בכל חודש ארבעה שבועות של שבעה ימים, ולכן כל חודש מתחיל ביום "
    "לונדיין ומסתיים ביום סולדיין, וכל תאריך נופל תמיד על אותו יום בשבוע.",
    "השנים נספרות מהכתרת הקיסר הראשון של תיאטיס (AC, After Crowning). ספרי העולם המוכר מתרחשים בשנת 1000.",
    "השמות העבריים של החודשים והימים הם תעתיק שלנו.",
]

# ---------------------------------------------------------------- the moon
# Matera, the visible moon, goes round once a month: new on the 1st, first quarter on the 8th, full on the 15th, last
# quarter on the 22nd (the Known World calendar tables of the fan site Vaults of Pandius; the RC gives no cycle).
# (first day, last day, Hebrew phase, key day or None). Key days are drawn on the month grid.
MOON_NAME = "מאטרה"
PHASES = [
    (1, 1, "ירח חדש", "new"),
    (2, 7, "סהר גדל", None),
    (8, 8, "רבע ראשון", "first"),
    (9, 14, "ירח גדל", None),
    (15, 15, "ירח מלא", "full"),
    (16, 21, "ירח קטן", None),
    (22, 22, "רבע אחרון", "last"),
    (23, 28, "סהר קטן", None),
]
FULL_MOON = [   # what the Rules Cyclopedia ties to the full moon: (text with «label|key» links, page)
    ("«כרישי־אדם|m:Lycanthrope» חייבים להפוך לכרישים ומשתוללים בים; בשינוי הכפוי הם מאבדים את תבונתם.", 190),
    ("עם זריחת הירח כל כלי־השרת של «אדוני המתים|control» משתחררים, ואי אפשר לשלוט בהם שוב עד הזריחה.", 217),
    ("שומר החמולה וראש החמולה של האלפים אוספים «שמן אור ירח|relics» בלילה שלם של ירח מלא.", 146),
]
MOON_ABOUT = [
    "לעולם המוכר שני ירחים. מאטרה הוא הירח הנראה, ומחזור המופעים שלו הוא חודש: ירח חדש ב־1 בכל חודש, רבע ראשון "
    "ב־8, ירח מלא ב־15 ורבע אחרון ב־22. הירח השני, פאטרה, אינו נראה מן העולם.",
    "אוגדן הכללים לא נותן את מחזור הירח; הוא מטבלאות הלוח של אתר המעריצים Vaults of Pandius. שאר חיות־האדם "
    "בספר אינן קשורות לירח המלא – רק כרישי־האדם.",
]

# ---------------------------------------------------------------- holidays of the Known World
# Sources (none of them the RC):
#   Karameikos: the Karameikan calendar of Karameikos: Kingdom of Adventure (1994), as on the fan wiki "In Search of
#   Adventure" (mystarakaramekioscampaign.fandom.com, The Karameikan Calendar). That set is about AC 1012: Stefan is king
#   and Specularum is called Mirros; we write duke and Specularum.
#   Other nations: the festival list of the Poor Wizard's Almanac & Book of Facts, AC 1012 (pp. 117-139) and GAZ12 The
#   Golden Khan of Ethengar (pp. 21-23), as listed on the blog Gamers in Mystara ("The Improved Mystara Calendar",
#   2010); the descriptions of Nuwmont to mid-Thaumont from the almanac's calendar as quoted on Mystaran Adventures
#   (mystaran-adventures.wikidot.com/calendars). Later festivals have a name and a date only: no description is made up.
# Dates are Thyatian. Where the two pages differ we keep the one with the almanac text and say so in the notes.

# Nations a holiday can belong to, in the order of the settings. "world" = everywhere (solstices, Day of Dread).
NATIONS = [
    ("karameikos", "קרמאיקוס"), ("thyatis", "תיאטיס"), ("darokin", "דרוקין"), ("glantri", "גלאנטרי"),
    ("rockhome", "בית־סלע"), ("north", "המרחבים הצפוניים"), ("shires", "חמשת המחוזות"), ("ierendi", "אירנדי"),
    ("minrothad", "מינרותאד"), ("ethengar", "אתנגר"), ("sind", "סינד"), ("alphatia", "אלפאתיה"),
    ("heldann", "הלדאן"), ("pearl", "איי הפנינה"), ("shadow", "אלפי הצללים"), ("world", "כל העולם"),
]
DEFAULT_NATIONS = ["karameikos", "world"]

# (month index, first day, last day, Hebrew name, nations, who keeps it ("" = the nations), text, kind).
# Kinds: feast, season (equinoxes and solstices), tax, trade, dread (the Day of Dread, its own switch, off by default).
K = ("karameikos",)
HOLIDAYS = [
    # ---- Nuwmont
    (0, 1, 1, "ראש השנה", K, "כל הדוכסות",
     "תחילת השנה החדשה. רוב העסקים סגורים, יש תהלוכות ברחובות ופעילויות של חג החורף, בעיקר בספקולארום.", "feast"),
    (0, 1, 1, "ראש השנה", ("thyatis", "darokin", "glantri", "north"), "",
     "תחילת השנה החדשה, עם תהלוכות וחגיגות חורף.", "feast"),
    (0, 1, 1, "מתנות החורף", ("shires",), "", "הזוטונים מחליפים מתנות זה עם זה ומשתדלים להכיר חברים חדשים.", "feast"),
    (0, 1, 1, "יום הפיה הטובה", ("glantri",), "האלפים של ארוואן", "ריקודים, משתאות ומתיחות.", "feast"),
    (0, 1, 1, "יום הצום", ("shadow",), "", "אלפי הצללים צמים. לידה ביום הזה נחשבת למזל.", "feast"),
    # ---- Vatermont
    (1, 1, 1, "גביית המסים", K, "גובי המסים",
     "גובי המסים של הדוכס ושל השליטים המקומיים גובים את ההכנסות של סוויפטמונט עד קאלדמונט בשנה שעברה.", "tax"),
    (1, 1, 7, "חג החורף", ("ethengar",), "",
     "תחרויות, משחקים ומשתאות במשך שבוע שלם. הוא נגמר ביום החאנות המוזהבת, כשהשליחים מביאים מתנות לחאן בבארגה.",
     "feast"),
    (1, 10, 10, "משתה הטיהור בכסף", ("minrothad",), "",
     "לזכר טיהור איי מינרותאד מחיות־אדם ומערפדים בשנת 445. החוגגים נשארים בבית, מספרים סיפורי אימה ומודים לבני "
     "האלמוות על מזלם.", "feast"),
    (1, 18, 18, "יריד המפלצות", ("glantri",), "",
     "תהלוכת מפלצות בעיר גלאנטרי, ואחריה קרקסים, מופעי מפלצות מאולפות ומכירות פומביות של מפלצות וחיות מוזרות.",
     "feast"),
    (1, 21, 21, "הטביעה", ("pearl",), "",
     "חג רציני: אנשי איי הפנינה בונים סירות קנו קטנות עם נרות דולקים, משיטים אותן ומכים במים עד שהן טובעות – "
     "תחליף למה שהים היה לוקח.", "feast"),
    (1, 23, 23, "יום הקנצלר", ("darokin",), "",
     "חג הפועלים, ביום ההולדת של צ'ארלס מאונטיאה, הקנצלר הראשון של דרוקין. עסקים רבים נשארים פתוחים בכל זאת.",
     "feast"),
    (1, 25, 25, "תחילת עונת השיט", ("thyatis",), "",
     "רשויות הנמל של העיר תיאטיס, יחד עם מקדש פרוטיוס, מכריזות על תחילת עונת השיט: השקות סירות, נאומים ארוכים, "
     "ירידי רחוב ותחרויות שיט.", "trade"),
    (1, 28, 28, "חג האורות (רושניקסרט)", ("sind",), "",
     "לזכר אובדנו ושובו של לאל, בנו הצעיר של גיבור סינדי אגדי. הרחובות מלאים פנסים מכוסים בדים צבעוניים, והמבוגרים "
     "משחקים בקוביות רוב היום. בשקיעה כולם מעמידים פנים שהם מחפשים את הילד; כעבור שלוש שעות „מוצאים” ילד שנבחר "
     "לגלם את לאל, והולכים הביתה למשתה.", "feast"),
    # ---- Thaumont
    (2, 1, 1, "תחילת האביב ועונת השיט", K, "כל הדוכסות",
     "היום הרשמי הראשון של האביב, בלי קשר למזג האוויר, ותחילת עונת השיט. שיירת הננסים יוצאת מהייפורג' "
     "לספקולארום.", "trade"),
    (2, 1, 1, "השוויון האביבי", ("world",), "",
     "היום והלילה שווים. ברוב הארצות זה היום הרשמי הראשון של האביב: יום של משתה, הודיה ותכנון הזריעה.", "season"),
    (2, 1, 1, "ראש השנה", ("alphatia", "rockhome"), "", "אלפאתיה ובית־סלע מתחילות בו שנה חדשה.", "feast"),
    (2, 1, 1, "התגלית", ("shadow",), "", "אלפי הצללים חוגגים את גילוי מקלט האבן במשתה ובשירה.", "feast"),
    (2, 1, 7, "הלידה מחדש", ("ierendi",), "",
     "האיכרים של אירנדי חוגגים את תחילת האביב במסיבות זריעה: חברים ומשפחות עובדים יחד בשדות, ובסוף כל יום "
     "חוגגים ושותים עד הלילה וקמים עם השמש לזרוע עוד. החג נמשך עד שכל השדות זרועים.", "feast"),
    (2, 7, 7, "יום הנחיתה", ("alphatia",), "",
     "יום השנה להגעת האלפאתים למיסטארה מעולמם הקודם. יום חגיגי ורציני, שמסיים שבוע של חגיגות ראש השנה.", "feast"),
    (2, 8, 14, "חופשת האביב", ("glantri",), "",
     "התלמידים של גלאנטרי משוחררים מלימודים לשבוע, ומצפים מהם לפוצץ בקסם את הקרח שמכסה את התעלות של העיר "
     "גלאנטרי. חגיגות פרועות מסביב לשעון.", "feast"),
    (2, 11, 11, "שיירת הננסים מגיעה", K, "ספקולארום", "שיירת הננסים מהייפורג' מגיעה בדרך כלל לספקולארום.", "trade"),
    (2, 14, 14, "יום השיירה", ("rockhome",), "", "", "trade"),
    (2, 15, 15, "שיירת הננסים יוצאת", K, "ספקולארום", "בתום המסחר, שיירת הננסים עוזבת בדרך כלל את ספקולארום.",
     "trade"),
    (2, 15, 15, "יום הפתיחה", ("alphatia",), "", "", "feast"),
    (2, 15, 15, "טקס הסוס הלבן", ("ethengar",), "", "", "feast"),
    (2, 25, 28, "ארקניום", ("glantri",), "", "", "feast"),
    # ---- Flaurmont
    (3, 1, 1, "יום הבגרות", ("world",), "ארצות שונות", "", "feast"),
    (3, 1, 1, "היום הראשון של האביב", ("ethengar",), "", "", "season"),
    (3, 3, 3, "יום הפרלמנט", ("glantri",), "", "", "feast"),
    (3, 7, 7, "יום השידוכים", ("rockhome",), "", "", "feast"),
    (3, 15, 15, "יום הברכות", ("ethengar",), "", "", "feast"),
    (3, 16, 16, "יום הפרידות", ("ethengar",), "", "", "feast"),
    (3, 20, 20, "יום התהלוכה", ("glantri",), "", "", "feast"),
    (3, 21, 21, "נשף המסכות של דרוקין", ("darokin",), "", "", "feast"),
    # ---- Yarthmont
    (4, 1, 1, "גביית המסים", K, "גובי המסים", "גובי המסים גובים את ההכנסות של נוומונט עד תאומונט השנה.", "tax"),
    (4, 1, 1, "יום הקסם", ("alphatia",), "", "", "feast"),
    (4, 14, 14, "משחקי הגונדולות", ("glantri",), "", "", "feast"),
    (4, 15, 15, "יום היללות", ("alphatia",), "", "", "feast"),
    (4, 15, 15, "יום ברכת הלידות", ("ethengar",), "", "", "feast"),
    (4, 21, 27, "כינוס הכוהנים", ("rockhome",), "", "", "feast"),
    # ---- Klarmont
    (5, 1, 1, "היפוך הקיץ", ("world",), "", "", "season"),
    (5, 7, 7, "יום החתונות", ("rockhome",), "", "", "feast"),
    (5, 28, 28, "ליל האש", ("glantri",), "", "", "feast"),
    # ---- Felmont
    (6, 1, 1, "יום החיה", K, "הטראלאדארים, בכל קרמאיקוס",
     "יום הקרב האחרון של המלך הלאב באנשי־החיה, לפי המסורת. חג טראלאדארי גדול ומפואר בכל קרמאיקוס: מתחפשים "
     "לאנשי־חיה וצועדים בתהלוכות ברחובות, עורכים קרבות מדומים בין אנשי־חיה לבני אדם, ריקודים ואירועים אחרים "
     "לזכר הקרב. כוהני כנסיית טראלאדארה עורכים טקסים.", "feast"),
    (6, 6, 6, "הריקוד של ואניה", ("heldann", "thyatis"), "הלדאן, ומחוז האטיאס בתיאטיס", "", "feast"),
    (6, 15, 15, "האסיפה", ("ethengar",), "", "", "feast"),
    (6, 25, 25, "תקוות הקבצנים", ("glantri",), "", "", "feast"),
    # ---- Fyrmont
    (7, 1, 1, "גביית המסים", K, "גובי המסים", "גובי המסים גובים את ההכנסות של פלאורמונט עד קלארמונט השנה.", "tax"),
    (7, 13, 13, "יום דרוקין", ("darokin",), "", "", "feast"),
    (7, 15, 15, "הקרנבל של ויון", ("glantri",), "אוורואן החדשה בגלאנטרי", "", "feast"),
    (7, 22, 28, "יריד הסוסים הגדול", ("world",), "המקור לא אומר איפה", "", "trade"),
    # ---- Ambyrmont
    (8, 1, 1, "השוויון הסתווי", ("world",), "", "היום והלילה שווים.", "season"),
    (8, 1, 1, "היום הראשון לרכיבה", ("ethengar",), "", "", "feast"),
    (8, 3, 3, "יום התצוגה", ("rockhome",), "", "", "feast"),
    # ---- Sviftmont
    (9, 1, 1, "תחילת הסתיו", ("ethengar",), "", "", "season"),
    (9, 6, 6, "ראש השנה", ("ethengar",), "", "", "feast"),
    (9, 8, 8, "יום ואניה", ("heldann", "thyatis"), "", "", "feast"),
    (9, 8, 15, "חגי היין", ("alphatia",), "", "", "feast"),
    (9, 23, 23, "יום הספירה", ("ethengar",), "", "", "feast"),
    (9, 24, 24, "יום מתן השמות וקבלת הפנים", ("ethengar",), "", "", "feast"),
    (9, 28, 28, "יום ההולדת של השליט", K, "ספקולארום",
     "יום ההולדת של סטפאן קרמאיקוס: חג בעיר הבירה, עם אירועים כמו בראש השנה.", "feast"),
    # ---- Eirmont
    (10, 1, 1, "גביית המסים", K, "גובי המסים", "גובי המסים גובים את ההכנסות של פלמונט עד אמבירמונט השנה.", "tax"),
    (10, 1, 1, "יום קרטיה", ("ethengar",), "", "", "feast"),
    (10, 6, 6, "יום הקציר", ("darokin",), "", "", "feast"),
    (10, 15, 15, "ליל הרוחות", ("ethengar",), "", "", "feast"),
    (10, 15, 15, "יום השיירה", ("rockhome",), "", "", "trade"),
    # ---- Kaldmont
    (11, 1, 1, "היפוך החורף", ("world",), "", "", "season"),
    (11, 14, 15, "משחקי הקרח", ("glantri",), "", "", "feast"),
    (11, 15, 15, "יום הסגירה", ("alphatia",), "", "", "feast"),
    (11, 15, 15, "ברכת החאן המוזהב", ("ethengar",), "", "", "feast"),
    (11, 27, 27, "יום החוק", ("ethengar",), "", "", "feast"),
    (11, 28, 28, "יום האימה", ("world",), "",
     "יום של אותות רעים, וקסם נכשל בכל מיסטארה: אי אפשר להטיל שום לחש, של כוהן או של קוסם. חפצי קסם, "
     "כישופים קבועים ומעשי בני האלמוות לא מושפעים.", "dread"),
]
HOLIDAY_KINDS = {"feast": "חג", "season": "עונה", "tax": "מסים", "trade": "מסחר", "dread": "אימה"}
HOLIDAY_ABOUT = [
    "אוגדן הכללים לא נותן חגים. החגים של קרמאיקוס הם מלוח השנה של Karameikos: Kingdom of Adventure (1994), כפי "
    "שהוא מובא בוויקי המעריצים In Search of Adventure. הספר ההוא מתרחש כתריסר שנים אחרי אוגדן הכללים: סטפאן כבר "
    "מלך, וספקולארום נקראת מירוס. כאן כתוב דוכס וספקולארום, כמו בשנת 1000.",
    "החגים של שאר הארצות הם מרשימת החגים של Poor Wizard's Almanac לשנת 1012 ושל ספר אתנגר (GAZ12), כפי שהיא "
    "מובאת בבלוג Gamers in Mystara; התיאורים של נוומונט עד אמצע תאומונט – מלוח השנה של האלמנך, כפי שהוא מובא "
    "באתר Mystaran Adventures. לחגים שאחריהם יש במקורות שמצאנו רק שם ותאריך; השמות כאן מתורגמים, ואת התיאור "
    "לא המצאנו. השופט יכול לתאר אותם כרצונו.",
    "הבדלים בין המקורות: תחילת עונת השיט בתיאטיס – 25 בוואטרמונט באלמנך, 28 בבלוג; חופשת האביב בגלאנטרי – "
    "8–14 בתאומונט בבלוג, ואולי 14–16 בלוח של האלמנך (הטקסט שם פגום). אצלנו 25 ו־8–14. ליריד הסוסים הגדול "
    "הבלוג לא כותב ארץ. האלמנך מתאר את שנות 1010 ואילך, ולכן יש בו גם הלדאן (הטריטוריות ההלדאניות) ואלפי הצללים.",
    "יום האימה התחיל רק אחרי מלחמת בני האלמוות (Wrath of the Immortals, 1992), ולכן יש לו מתג משלו, כבוי כברירת "
    "מחדל. לאלפהיים, לילארום ולשבטי אטרוחין לא מצאנו חגים.",
    "גביית המסים היא מנהג של קרמאיקוס, אחת לשלושה חודשים. בחוקי הדומיניון של הספר ההכנסות והתשלום לאדון הם בכל "
    "חודש (עמ׳ 139–140).",
    "חג בדומיניון לפי הספר הוא חג שהשליט מכריז עליו ומשלם עליו (עמ׳ 141). כשהשליט משלם על חג קבוע – מסמנים "
    "„חג בדומיניון” ביום שלו.",
]

# ---------------------------------------------------------------- weather
# Conditions: (key, Hebrew, effect). Effects from Weather Control (pp. 42, 53; data/spell_notes.py); "clear" and
# "cloudy" have no game effect; "storm" is rain and strong winds together (our reading).
WEATHER = [
    ("clear", "בהיר", ""),
    ("cloudy", "מעונן", ""),
    ("rain", "גשם", "−2 לכל הירי. אחרי 3 תורים – בוץ: חצי מהירות."),
    ("storm", "סערה", "גשם ורוחות עזות: אין ירי ואין מעוף, חצי מהירות; אחרי 3 תורים – בוץ."),
    ("snow", "שלג", "ראות 7 מ׳, חצי מהירות; נהרות ופלגים עלולים לקפוא; אחרי ההפשרה – בוץ."),
    ("fog", "ערפל", "ראות 7 מ׳, חצי מהירות; אפשר ללכת לאיבוד."),
    ("heat", "חום עז", "חצי מהירות; מים עודפים (גשם, שלג, בוץ) מתייבשים."),
    ("wind", "רוחות עזות", "אין ירי ואין מעוף; חצי מהירות. במדבר – סופת חול: ראות 7 מ׳."),
]

# Our land weather table: 1d20 per season, (high roll, key). Seasons in SEASONS order.
LAND = [
    [(6, "clear"), (11, "cloudy"), (15, "rain"), (17, "fog"), (19, "wind"), (20, "storm")],                # spring
    [(9, "clear"), (13, "cloudy"), (16, "heat"), (18, "rain"), (19, "wind"), (20, "storm")],               # summer
    [(5, "clear"), (10, "cloudy"), (14, "rain"), (16, "fog"), (18, "wind"), (20, "storm")],                # autumn
    [(4, "clear"), (9, "cloudy"), (11, "rain"), (15, "snow"), (16, "fog"), (18, "wind"), (20, "storm")],   # winter
]

# Climates change the result of the table (our rule). Karameikos, Thyatis, Darokin and the Shires are temperate.
CLIMATES = [
    ("temperate", "ממוזג", "קרמאיקוס, תיאטיס, דרוקין, חמשת המחוזות, גלאנטרי"),
    ("cold", "קר", "הממלכות הצפוניות, אתנגר, הרי הגמדים"),
    ("hot", "חם ויבש", "ילארום ומדבריות"),
]

CONTINUE = 2     # 1d6: on 1-2 yesterday's weather goes on (our rule)

WEATHER_RULES = [
    ("היום", "בתחילת כל יום ⟦1ק6⟧: ב1–2 מזג האוויר של אתמול נמשך. אחרת ⟦1ק20⟧ בטבלת העונה."),
    ("אקלים קר", "גשם בחורף הופך לשלג; באביב ובסתיו – ב1–3 על ⟦1ק6⟧."),
    ("אקלים חם ויבש", "שלג וגשם הופכים לבהיר, חוץ מ1 על ⟦1ק6⟧ (אז גשם); בקיץ בהיר הופך לחום עז ב1–3 "
                      "על ⟦1ק6⟧; רוחות עזות הן סופת חול."),
    ("בים", "⟦2ק6⟧ בטבלת שינויי התנועה במים (עמ׳ 90): כמה רחוק מפליגה ספינה היום."),
    ("שה״מ מחליט", "אפשר תמיד לבחור מזג אוויר ביד במקום לגלגל."),
]

# ---------------------------------------------------------------- dominion time (pp. 139-142)
MONTH_END = [
    ("הכנסות", "הכנסה רגילה (10 פ״ז למשפחה), מס (1 פ״ז) ומשאבים, בסוף כל חודש (עמ׳ 139)."),
    ("הוצאות", "20% מההכנסה לאדון, לרוב כחיילים; 10% מעשר לשלטון הדת; יועצים, מבקרים, חגים, חיילים "
               "(עמ׳ 140). כל ההוצאות יורדות מהאוצר בסוף החודש."),
    ("אוכלוסייה", "הגידול לפי מספר המשפחות, ועוד 1–10 משפחות לכל משושה, לכאן או לכאן: מזג אוויר, יבול טוב "
                  "או רע (עמ׳ 139)."),
    ("נקודות ניסיון", "השליט מקבל נק״נ כהכנסה ממס וממשאבים, בסוף כל חודש (עמ׳ 140)."),
    ("רמת האמון", "אפשר לשנות אותה בכל חודש בעקבות מעשי השליט ואירועים: עד ±50 בחודש, ±10 לכל גורם. מזג "
                  "האוויר ומספר החגים הם בין הגורמים (עמ׳ 141)."),
]
YEAR_START = [
    ("בדיקת אמון", "בתחילת כל שנת משחק נקבעת רמת האמון מחדש: ⟦1ק100 + 150⟧ ועוד סכום התכונות של השליט, "
                   "ומפעילים את ההשפעות של הרמה, בלי גלגול (עמ׳ 141)."),
    ("אירועים", "שה״מ בוחר או מגריל ⟦1ק4⟧ אירועים לשנה הבאה, טבעיים ולא טבעיים, ומאזן: ארבעה אסונות בשנה "
                "אחת יכולים למחוק דומיניון (עמ׳ 142)."),
    ("חגים", "שלטון הדת מכריז בדרך כלל על שני חגים בשנה, והמלך (אם יש) על אחד. רוזן ומטה משלם 1 פ״ז לאיכר "
             "(5 למשפחה), דוכס ומעלה 2 פ״ז לאיכר (עמ׳ 141). חג צפוי שבוטל גורם לבדיקת אמון."),
]

# Natural and unnatural events (p. 142): (English, Hebrew from the Hebrew edition, chance %, disaster).
# Flood is "10-50%" in the book: the chance depends on the land; we roll it at 30%.
NATURAL = [
    ("Comet", "כוכב שביט", 30, False),
    ("Death (Official, Ruler, etc.)", "מוות (אדם חשוב, שליט וכדומה)", 10, False),
    ("Earthquake", "רעידת אדמה", 10, True),
    ("Explosion", "פיצוץ", 10, False),
    ("Fire, Minor", "שרפה משנית", 50, False),
    ("Fire, Major", "שרפה ראשית", 10, True),
    ("Flood", "שטפון", 30, False),
    ("Hurricane", "הוריקן", 15, True),
    ("Market Glut", "עודף בשוק", 20, False),
    ("Market Shortage", "מחסור בשוק", 25, False),
    ("Meteor Strike (major)", "נפילת מטאורים (ראשית)", 1, True),
    ("Meteor Shower (minor)", "מטר מטאורים (משני)", 20, False),
    ("Plague", "מגפה", 25, True),
    ("Population Change (double normal)", "תוספת או אובדן באוכלוסייה (פי שניים מהרגיל)", 20, False),
    ("Resource Lost", "משאב אבד", 10, False),
    ("Resource, New", "משאב חדש", 10, False),
    ("Sinkhole", "מפולת", 5, False),
    ("Storm", "סערה", 80, False),
    ("Tornado", "טורנדו", 25, True),
    ("Trade Route Lost", "דרך מסחר אבודה", 15, False),
    ("Trade Route, New", "דרך מסחר חדשה", 15, False),
    ("Volcano", "הרגעש", 2, True),
    ("Waterspout", "פרץ מים", 25, False),
    ("Whirlpool", "מערבולת", 25, False),
]
UNNATURAL = [
    ("Assassination", "רצח", 10),
    ("Bandits", "שודדים", 50),
    ("Birth in Ruling Family", "לידה במשפחה השולטת", 20),
    ("Border Skirmish", "פשיטות בגבול", 40),
    ("Cultural Discovery", "גילוי תרבותי", 10),
    ("Fanatic Cult", "כת פנאטית", 10),
    ("Insurrection", "קשירת קשר למרד", 10),
    ("Lycanthropy", "ליקנתרופיה", 15),
    ("Magical Happening", "אירוע קסמי", 30),
    ("Migration", "הגירה", 10),
    ("Pretender / Usurper", "טוען לכתר / מתחזה", 10),
    ("Raiders from other Dominion", "פושטים מדומיניונים אחרים", 25),
    ("Rebellion (minor)", "מהפכה (משנית)", 10),
    ("Resident Specialist, New", "תושב מומחה חדש", 20),
    ("Spy Ring", "רשת ריגול", 60),
    ("Traitor", "בוגד", 30),
    ("Accidental Death of Official", "מוות בתאונה של בעל תפקיד", 25),
    ("VIP Visitor", "אורח חשוב", 10),
    ("Wandering Monsters, 20 HD +", "מפלצות משוטטות, 20+ קוביות פגיעה", 75),
]

EVENT_RULES = [
    ("כמה", "⟦1ק4⟧ אירועים לשנה (עמ׳ 142)."),
    ("איזה", "לכל אירוע בוחרים באקראי טבלה (טבעית או לא טבעית) ושורה בה, ומגלגלים ⟦1ק100⟧ מול הסיכוי שלה; "
             "אם הגלגול גבוה מהסיכוי – בוחרים שורה אחרת. כך אירוע שכיח (סערה, 80%) עולה יותר מנדיר. שטפון "
             "(10–50% לפי המקום) מגולגל ב30%. אותו אירוע לא חוזר באותה שנה."),
    ("מתי", "לכל אירוע חודש אקראי, ⟦1ק12⟧. הספר לא קובע מתי; שה״מ יכול להזיז."),
    ("איזון", "יותר מאסון אחד (מסומן „אסון”) מקבל אזהרה: הספר ממליץ לאזן. בדומיניון אידיאלי יש 25% שאסון לא "
              "יקרה (עמ׳ 141)."),
]
