"""Spot art for the reference pages (an addition): public-domain book illustrations from Wikimedia Commons.

Every artist died before 1956 (Israel: life + 70 years) and every book was printed before 1930 (US public domain),
so the pictures are free to use; the caption still names the artist, the book and the Commons file.
`tools/art.py` downloads the files and writes images/art/<id>.webp; reference.page_art() puts one in the page
header (not on pages that already show a cover). kind: "line" (black ink on white: inverted in dark mode),
"tone" or "color" (shown as they are).

(page, id, Commons file, crop (left, top, right, bottom) as fractions or None, kind, alt, caption)
"""

MAX_W, MAX_H = 16, 20   # rem: a tall picture is narrower, so none is taller than MAX_H


def display_rem(w, h):
    """Width in rem of a w × h picture in the page header."""
    return round(min(MAX_W, MAX_H * w / h), 2)


ART = [
    ("ref/monsters.html", "batten-giant", "Page 42 illustration in More English Fairy Tales (cropped).png", None, "line",
     "נער מניף חרב מול ענק בעל אלה בפתח מערה",
     "ג׳ון ד. בטן, מתוך ״עוד מעשיות אנגליות״ (1894)"),
    ("ref/combat.html", "dore-charge", "Orlando Furioso 18.jpg", (.012, .016, .988, .984), "line",
     "אביר על סוס דוהר בין חיילים מופלים",
     "גוסטב דורה, מתוך ״אורלנדו פוריוזו״ (1879)"),
    ("ref/spells-magic-user.html", "pyle-morgana", "Arthur-Pyle Queen Morgana le Fey.JPG", None, "line",
     "מכשפה בשמלה מעוטרת קוראת בספר",
     "הווארד פייל, ״המלכה מורגנה לה פיי״, מתוך ״סיפור המלך ארתור ואביריו״ (1903)"),
    ("ref/spells-druid.html", "dore-merlin", "Idylls of the King 10.jpg", (.015, .012, .985, .988), "tone",
     "קוסם זקן ואישה ביער עבות",
     "גוסטב דורה, ״מרלין וויויאן״, מתוך ״אידיליות המלך״ של טניסון (1868)"),
    ("ref/magic-items.html", "pyle-excalibur", "Arthur-Pyle Excalibur the Sword.JPG", None, "line",
     "יד עולה מן המים ואוחזת חרב זוהרת",
     "הווארד פייל, ״אקסקליבר החרב״, מתוך ״סיפור המלך ארתור ואביריו״ (1903)"),
    ("ref/fighter.html", "pyle-gawaine", "Arthur-Pyle Sir Gawaine the Son of Lot, King of Orkney.JPG", None, "line",
     "אביר בשריון עם מגן וקסדה מעוטרים",
     "הווארד פייל, ״סר גוויין״, מתוך ״סיפור המלך ארתור ואביריו״ (1903)"),
    ("ref/encounters.html", "ford-dragon", "The Yellow Fairy Book (1894) - p.39.png", None, "line",
     "דרקון מכונף עף מעל מחנה ועיר מוקפת חומה",
     "הנרי ג׳סטיס פורד, מתוך ״ספר המעשיות הצהוב״ של אנדרו לאנג (1894)"),
    ("ref/treasure.html", "rackham-gold", "The Rhinegold & The Valkyrie-Rackham-081.jpg", None, "color",
     "גמדים עמוסי זהב במערה",
     "ארתור רקהם, מתוך ״זהב הריין והוולקירה״ (1910)"),
    ("ref/movement.html", "carta-marina", "Carta Marina detail.jpeg", None, "color",
     "ספינות ומפלצות ים, ונחש ים אדום הכורך ספינה",
     "אולאוס מגנוס, מתוך מפת הים ״קרטה מרינה״ (1539)"),
    ("ref/planes.html", "ford-genie", "Arabian nights' entertainments (Longman 1898) Ford illustration at page 297.png",
     None, "line",
     "ג׳ין ענק עולה מתוך עשן מול נער כורע",
     "הנרי ג׳סטיס פורד, מתוך ״אלף לילה ולילה״ בעריכת אנדרו לאנג (1898)"),
]
