# Rules Cyclopedia in Hebrew: reference and record sheets

**Site: <https://itaiag.github.io/rc-sheets/index.html>**

A Hebrew web reference for the D&D Rules Cyclopedia (TSR 1071, 1991), plus printable A4 record sheets:
character sheets for all nine classes (cleric, fighter, magic-user, thief, dwarf, elf, halfling, druid, mystic,
each with its level table), five more from the Gazetteers (dwarf-cleric, halfling Master, Ethengar shaman, shadow elf, shadow elf shaman) and
dominion and army sheets.

`index.html` is the home page. Every page has the same sidebar: a search box, a "כלים למנחה" (referee tools) folder, a "כלים לשחקן" (player tools) folder, a "דפי דמות" (character sheets) folder, a "פרקי הספר" (the book's chapters) folder, a "תוספות" folder and a "רשומונים" folder.
Every page sits in a folder, none at the top level (the owner's choice); a folder is closed unless the page shown is
in it. "פרקי הספר" (`reference.BOOK`, `BOOK_HEAD`) lists the chapters as subheadings inside the one folder (no
folders inside folders), and the home page does the same: one "פרקי הספר" section with a subheading per chapter. The book is in chapter order
(chapter names from the Hebrew edition's contents, pp. 2-3): 1 character creation, 2 classes, 3 spells, 4 equipment, 5 other character abilities (weapon mastery,
general skills), 6 movement,
7 encounters and evasion, 8 combat, 9 mass combat, 10 experience, 11 retainers, mercenaries and
specialists, 12 strongholds and dominions (building strongholds), 13 DM procedures (checks, special conditions), 14 monsters (how to read an entry, the monster list), 16 treasure (treasure types, magical items), 17 campaigning, 19 variant rules. After it comes the "תוספות · לא מתוך הספר" folder
(additions, not from the book): the ascending armor class page, making the thief stronger and the adventure modules. Anything the group adds that
is not in the Rules Cyclopedia goes there; its pages use the eyebrow `reference.EXTRAS`, which also switches the
footer to say the page is an addition. Below it, the "רשומונים" folder (`reference.GAZETTEERS`, closed unless a Gazetteer page is shown) holds the Gazetteer summaries, each labelled with its number ("GAZ1 · …", from `reference.GAZ_LIST`), whose eyebrow is "רשומונים · GAZn"; the home page has a section of the same name. On phones the menu folds under "תוכן העניינים".
The tools folder (`reference.TOOLS`, a `<details>` at the top of the menu, open only on a tool page; its heading is `reference.TOOLS_HEAD`) holds the calendar, the encounter and treasure rollers, NPC and retainer generators,
monster cards, referee screen, turn tracker, and the army and dominion sheets. Tools are listed only in their tools
folder, not under their chapter (the owner's choice); the home page has a
"כלים למנחה" section, a "כלים לשחקן" section (`reference.PLAYER_TOOLS`, `PLAYER_TOOLS_HEAD`: the character
creation wizard, the encumbrance calculator and the spell cards), then a "דפי דמות" section (`SHEETS_HEAD`, the nine character sheets and the five Gazetteer classes from
`reference.CHARACTER_SHEETS`, also a menu folder, with two subheadings like the chapters in "פרקי הספר":
"THAC0 · כמו בספר" and "דרג״ש עולה", the `-aac` copies), before the additions.
On wide screens (84rem and up) a second menu, "בדף זה", sits on the left with the current page's sections and
marks the one being read; on narrower screens those sections stay nested under the page in the right-hand menu.

Text size: the "אא" button in the top bar, next to the light/dark button, cycles the reference pages through three
sizes (normal, 115%, 130%), for reading on a phone. Everything on those pages is in rem, so `data-font` on `<html>`
scales the whole page; the choice is saved per device under `rc-sheets:font` and set in `<head>` (`reference.FONT_HEAD`,
`FONT_JS`) so the page never jumps. The A4 sheets in `sheets/` don't change (they scale with the screen; pinch-zoom
there). On phones the site name keeps its normal size and its subtitle hides at the larger sizes, so the bar fits
360 px. Check a layout change at the largest size too: no page may scroll sideways on a 360 px phone.

Every web page's footer and every sheet's on-screen note carry a disclaimer (`rulers.DISCLAIMER`): an unofficial
fan aid, not affiliated with Wizards of the Coast or Mitzuv International, © 1991, 1994 TSR Inc. and the Hebrew
edition's producer as printed on the Hebrew edition's credits page, the trademarks, and that it is meant to be used
alongside the book. It is not printed on the sheets.

## Search

No Quarto needed: `reference.py` writes `search-index.js` (one row per page, section, spell, weapon, armor and gear
item, monster and magical item (with armor powers, weapon talents and sword powers), plus one row per monster kind such as זאב-אדם: title, English name, kind, link, text), and `search.js` (inlined in every page) searches it in the browser.
Matching is substring over normalised Hebrew: niqqud removed, final letters folded (ם = מ), geresh and gershayim
dropped (נקפ finds נק״פ), hyphens as spaces (אל מתים finds אל-מתים). Title matches rank above English names, which
rank above text matches; text matches show a snippet. Keys: `/` jumps to the box, arrows move, Enter opens, Esc
clears. `?q=…` in the URL fills it.

## Offline

The whole site works without a connection, so a phone at the table needs no signal. `offline.py` writes `sw.js`, a
service worker at the site root, and every page registers it (pages opened from disk, `file:`, don't). On the first
visit it downloads every page and sheet, the search index and the Assistant font in the background, about 2 MB
compressed; from then on pages open from the browser's cache. The home page footer says so once it is done. `sw.js`
carries a hash of all the files, so every rebuild that changes a page makes the browser fetch the new set (the first
visit after a change still shows the old pages; the next one shows the new). What players type into sheets stays in
local storage, as before.

It can also be added to a phone's home screen as an app: `manifest.webmanifest` (also written by `offline.py`)
names it אוגדן הכללים and opens it full-screen at the home page. On Android, Chrome's menu → "Add to home screen" (or
"Install app"); on iPhone, Safari's share button → "Add to Home Screen". The app icon is the painting of the Hebrew
edition's cover (the dragon and the knight, cut square with no logo in it); Android shows it on a dark brown splash
screen (the manifest's `background_color`, `offline.SPLASH_BG`), and iOS opens with the whole cover on that brown
(`icons/splash/*.jpg`, one image per iPhone and iPad screen size in `offline.SPLASH`, named in `apple-touch-startup-image`
tags). The browser tab's favicon stays our own: the letter א in the accent colour, on paper. All are made by
`tools/make_icons.py` (it needs the Hebrew PDF); run it only to change the design, the images are committed.
Installed apps keep their old icon for a while: Android refreshes it by itself, iOS only when the app is re-added.

## Images and rights

The home page shows the Hebrew edition's cover, small (`images/cover-he.jpg`, 360 px wide, rendered from the PDF's
first page; `reference.COVER`), to name the book, as fan archives do. It is not licensed: it is used under WotC's
Fan Content Policy, so the footer disclaimer (`rulers.DISCLAIMER`, also on the sheets) carries its notice (unofficial
fan content, not approved by Wizards, portions © Wizards of the Coast LLC) and says anything is removed on the
rights holder's request. Keep such images small and only to identify a book; no full-size scans.
Each Gazetteer page shows that Gazetteer's cover the same way (`images/covers/gaz<n>.jpg`, 360 px wide, the first page
of the scan in the owner's Drive folder, rendered by `tools/make_covers.py`, run by hand for a new Gazetteer;
`reference.gaz_cover()`).
The installed app's icon and splash screens use the same cover (see above), by the owner's choice; the icon is cut
from the painting alone, leaving out the D&D logo and the TSR and publisher's marks, so the app is not branded with
WotC's trademarks; the iOS splash shows the whole cover, as the home page does.

Ten book pages (monsters, combat, magic-user and druid spells, magic items, fighter, encounters, treasure, movement,
planes) show a public-domain book illustration in the header (`data/art.py`, `images/art/<id>.webp`,
`reference.page_art()`): Batten, Doré, Howard Pyle, H. J. Ford, Rackham and Olaus Magnus, taken from Wikimedia Commons.
Every artist died before 1956 (Israel protects works for the author's life + 70 years) and every book was printed
before 1930 (public domain in the US), so no licence is needed; the caption still names the artist, the book and the
year, and links the Commons file. Pages that show a cover (the home page, the Gazetteers) get no illustration.
`python tools/art.py [id ...]` downloads and crops the files (run by hand when `data/art.py` changes). Black-ink
drawings are blended into the paper and inverted in dark mode; colour and tone pictures are shown as they are.

Every Gazetteer page has a "מפה" section (two maps on the Orcs of Thar and Shadow Elves pages) after its first section: Thorfinn Tait's
replica of the Gazetteer's poster map from the [Atlas of Mystara](https://atlasofmystara.com/), with the place names
in Hebrew (`images/maps/<id>.webp`, `reference.gaz_map()`). Tait's maps are under CC BY-NC-SA 4.0, so ours are too:
the caption credits him, links his page and the license, and says the Hebrew names were added here; his title block
stays on the map. The originals sit in `maps/` (git-ignored; his site refuses scripts, so they are downloaded by
hand). `tools/maps.py` builds the images: `ocr` drafts the English labels with Windows' OCR (`tools/ocr.ps1`) into
`data/map_labels/<id>.tsv`, which is then corrected by hand; `build` erases each label's ink and draws the Hebrew from
`data/maps.py` in Assistant. Names follow the Gazetteer pages; altitudes become metres; the dates of battles
("AC 994") are left as on the map.

The home page's "רשומונים" section and the Known World section of `ref/world.html` show Tait's replica of the Rules
Cyclopedia's own Known World map (pp. 270-271, 24 miles a hex), cut below the Thyatian islands (the empty sea, the
legend and the Isle of Dread left out), with Hebrew names (the RC's: "שבטי אטרוחין", "הרפובליקה של דרוקין", "האמירויות
של ילארום"). Every country is a link: to its Gazetteer page, or, for the Heldann Freeholds, the Atruaghin Clans and
Thyatis (no Gazetteer summary yet), to its entry on the world page; the shadow elves, who live underground, are named
in the caption. The areas are traced from the map's red borders by `python tools/maps.py regions known-world` into
`data/map_labels/known-world-regions.json` and drawn as an SVG over the image (`reference.known_world_map()`).

## Search engines and analytics

The site is kept out of search engines on purpose (the owner's choice, for copyright reasons): `seo.py` gives every
page `<meta name="robots" content="noindex, nofollow">`, and there is no sitemap, canonical link or structured data.
A `robots.txt` would not help: crawlers read it only at `itaiag.github.io/robots.txt`, never under `/rc-sheets/`,
and a page blocked from crawling is never seen to carry its noindex. Pages Google indexed earlier drop out when it
next crawls them; Search Console's Removals tool hides them sooner.

`seo.py` still gives every page a description and Open Graph tags (the preview card when a link is shared in
WhatsApp, Discord and the like, with the site icon). The sheets are built by `make_sheets.document()` without their
file name, so it leaves `<!--seo-->` in their `<head>` and `seo.finish()` fills it in, with the home page row's
description.

Analytics are off until IDs are set in `seo.py`: `GA_ID` (Google Analytics 4, `G-…`) adds the tag to every page,
counted only on `itaiag.github.io` (not from disk or a local server); `GSC_TOKEN` adds Search Console's
`google-site-verification` meta tag to the home page (kept so the site stays verified for the Removals tool).

## Pages

- `ref/ascending-ac.html` (addition, text in `data/ascending_ac.py`): ascending AC = 19 − AC, attack bonus = 19 − THAC0
  ("תוסף התקפה", from the BFRPG Hebrew glossary; the RC has no such term), the AC conversion table, the bonus for
  every row of the Attack Rolls Tables (pp. 106-107), and where the plain sum differs from those tables (the 20 and
  30 plateaus, 2, 1 and extra damage) with two ways to play: as the book (look up the gap) or simple (no table).
  Interpretation: dexterity and shields add to ascending AC; attack roll modifiers are unchanged.
- `ref/house-rules.html` (addition, text in `data/house_rules.py`, script `houserules.js`): our campaign's house
  rules, version 0.1, written by the referee: ascending AC, XP tables at a tenth (computed from `data/tables.py`,
  levels 2-9), XP for treasure (and, at the referee's choice, for reaching the group's goals), treasure XP only once it is brought to a safe place, a flat 200 cn plus armour and shield, coins only (gems and jewelry 0)
  with the p. 88 movement table, maximum hit points at level 1, death save at 0 hp, a hit die healed by a night's
  sleep, local reputation, four saving throws instead of five (the Magic
  Wands save dropped; endurance, physical resistance, evasion, mind & magic). Each rule has a checkbox (in the list at the top and at its section); unchecked rules
  are greyed, can be hidden, and are left out of print. Saved under `rc-sheets:house-rules`; "העתקת קישור" copies a
  link with `?on=<ids>` that gives anyone who opens it the same choice. Our edits to the referee's text are wording
  only: RC terms (זוטון, התאמת הכושר, דרישה ראשית, מט׳, the save "קרן מוות"), metres instead of feet.
  Two rules are translated from Shadowdark RPG (The Arcane Library), not from the RC or the referee's document.
  (A rule listed in `PROPOSED` starts off and is marked "הצעה"; now `bonds` and `principle-flaw`.)
  - **הילולה (carousing, Shadowdark pp. 91-93)**: seven events (30-1,800 gp, bonus +0 to +6), 1d8 + bonus on the
    outcome table. Our changes and interpretations: XP is a share of the cost each character paid (Shadowdark's flat
    2/3/4/5/6 XP become 50/75/100/125/150%, rounded down), because Shadowdark needs only 10 × level XP per level and
    the RC gives 1 XP per gp. With the tenth rule on, the carousing XP is divided by 10 too (5-15% of the cost; the cost stays), so carousing is worth the same against the level table either way and cannot buy a level. Each participant
    pays the full cost from their own money ("each participant pitches in" read that way). It is an explicit exception
    to "treasure already awarded gives no XP". One carousing between adventures, in a safe place; the RC maximum rate
    (p. 129, one level at a time) applies. Smallest settlement per event (ours, from the event wording and the p. 257
    sizes): village for +0/+1, small town +2/+3, large town +4/+5, city +6. "Total wealth" = coins, gems and jewelry,
    not land, strongholds, gear or magic items. The magic item: one roll on the RC Magic Items main table on 13, two
    rolls keeping one on 14+ (Shadowdark's 80-100 / 90-100 on its own treasure table). Results 8 and 10 give a luck
    token, or one XP step higher (125% / 150%) when the luck token rule is off. The thieves' guild is the local one.
    The Wizards and Thieves gambling game (p. 94) is left out.
  - **אסימון מזל (luck token, Shadowdark p. 79)**: as written (one at a time, reroll a roll you just made and keep
    the new result, may be given to a companion, 2-3 per player per session in a heroic game). Ours: only the
    player's own rolls during play (not ability scores, level-up hit points or the referee's rolls), no second
    reroll of the same roll; Shadowdark's Bless source is not imported (the RC Bless differs).
  - **קשרים בין הדמויות (character bonds, proposed)**: requested by the owner; the idea, and resolving a bond with the
    other player's agreement, from Dungeon World. Two bonds per character; a bond that changed what the character did,
    or that was resolved in play, earns a luck token, at most one reward per session. Eighty bonds of our own, 1d8
    theme and 1d10 bond (`BONDS`). The referee may give XP instead of the token (owner); the amount is our choice: the
    RC role-playing bonus (p. 127, 1/20 of the XP to the next level, once per session), on the tenth table when that
    rule is on.
  - **עיקרון וחולשה (principle and flaw, proposed)**: requested by the owner; inspired by the Ideal and the Flaw of
    D&D 5th edition (2014). One of each per character. Acting on either at a real cost (the referee judges it) earns
    a luck token at once, one per session for both together and apart from the bonds reward. The player always
    chooses; there is no roll to resist (owner). Ours: harming a companion needs that player's agreement, the rule
    works only with the luck token rule, and two 1d20 lists (`PRINCIPLE_LIST`, `FLAW_LIST`).
- `ref/thief-options.html` (addition, text in `data/thief_options.py`): the forum complaint that the RC thief is too
  weak (low skills at level 1, the table spread over 36 levels, d4 hit dice, a backstab that never grows) and the
  book's answer (fastest XP, reading languages and scrolls, the referee need not roll, p. 151); common house rules
  with what each changes, its source, for and against (Dexterity bonus, Dexterity as table rows, the Expert set
  pace, one percentage for all, d6 skill points, rolling only when it matters, heavier armor with penalties,
  backstab multiplier by level, any weapon, weapon mastery, d6 hit dice, XP for skill use, extra general skills),
  a level 1 comparison computed from `data/tables.py`, a suggested package and the source links. Interpretations
  (ours, not the sources'): the Dexterity bonus is 5% per point of the Dexterity adjustment and leaves out Find
  Traps and Hear Noise; the B/X "use Hear Noise for everything" rule is moved to the RC Hear Noise percentage;
  96-00 as the only failure that causes a mishap; the gentler weapon mastery and general skill variants.
  Skill points (ours, adapting AD&D 2nd edition's discretionary points to the RC table): at level 1 each of the
  seven skills other than Climb Walls starts 5% below the book and the 35 points are shared out again; each new
  level gives what the book's table adds on average over those seven skills (35 at levels 2-5, 30 at 6-9, 25 at
  10-14, 20 at 15-24, 15 at 25-36, rounded from the table); at most 15% into one skill per level; unspent points
  are lost; Climb Walls still rises by the book and may also take points. An even split gives the book's row.
  A calculator on the page (`thiefpoints.js`) keeps the points per level and shows the current percentages, with
  the optional Dexterity bonus, next to the book's row; it is saved in localStorage (`rc-sheets:thief-options`).
  The thief page links to it under its skill table.
- `ref/monsters-by-hd.html` (chapter 14 menu; a sorted view the book doesn't have, `reference.byhd_sections()` over `data/monsters.py`): every monster kind in
  one table sorted by hit dice (number, then +/− hit points, then asterisks; ranges by the low end; 1 hp, 1/4 and
  1/2 HD under "less than 1"; "variable" last), grouped by HD, with AC, move, attacks, damage, morale and XP, each
  name linking to its entry on `ref/monsters.html`.
- `ref/npc-generator.html` (addition, tables in `data/npc_generator.py`, script `npcgen.js`): one click makes an NPC
  with name, height and weight, looks, a distinguishing mark, a habit, character, want, fear, a rumour, pocket contents,
  first reaction, abilities and a secret (hidden until clicked, with whether the rumour is true). Every line can be
  rerolled alone; the current NPC and a saved list are kept in localStorage (`rc-sheets:npc-generator`); "copy as
  text" puts it on the clipboard. Book rolls: class 1d12 and alignment 1d6 for human NPCs (p. 155), 3d6 in order
  (p. 6) with adjustments (p. 9), hit dice + Constitution (p. 7), height/weight rows (p. 12), the reaction bands
  (p. 92). Ours: names, looks, marks, habits, secrets, rumours, age bands (scaled to the maximum ages, p. 143),
  race weights (70% human), 25% adventurers, adventurer level 1d6, pocket money. Gendered Hebrew is "{m|f}".
- `ref/mini-games.html` (addition, text in `data/mini_games.py`, script `minigames.js`): eight tavern games and contests
  for the referee: arm wrestling, a dice game (תריסר), drinking, knife throwing, insults and boasts, riddles, a board
  game and a race. Each has short rules, three ready opponents with stakes, and buttons that roll for the opponent and
  keep score; the player's real die can be typed in, an empty field rolls. Nothing is saved. From the book: 1d20 equal
  or under, 1 always and 20 never succeeds, and in a contest of skills the lower successful roll wins (chapter 5);
  the Gambling and Cheating skills. Ours: using that contest for bare abilities, and everything else (steps, points,
  penalties, opponents, riddles, lines, stakes).
- `ref/settlement-generator.html` (addition, tables in `data/settlement.py`, script `settlement.js`): one click makes a
  village, town or city: size and population, water and site, age and buildings, walls, government and ruler, places,
  people and businesses (with a named tavern), languages, history, notable NPCs with hidden secrets, specialists for
  hire, rumours and three people on the street. Size, wilderness/settled and trade route can be chosen; every line can
  be rerolled; current and saved settlements in localStorage (`rc-sheets:settlement-generator`). From the book: sizes
  and populations (p. 257), water, buildings, walls of 3-10 m with at least two gates (p. 258), market, general store,
  trade market, guilds, caravans of 1-100 wagons and the treasury's 10% (p. 258), the businesses and languages lists
  (p. 258), history topics (p. 257), the NPC roles to prepare (p. 258), governments (p. 259), noble titles (p. 135),
  Thieves' Guild branches (none in villages and small towns, one per 1,000 residents, p. 134), specialists and pay
  (p. 133), City Encounters (p. 98). Ours: the city's upper bound of 50,000, size weights, all chances and counts
  (walls, moat, gates, guilds, temples, businesses, languages, specialists), which businesses a village lacks, ruler
  titles per size and ruler levels (name level 9 and up), settlement and tavern names, history events. NPC names,
  traits, wants, secrets and rumours come from the NPC generator's tables.
- `ref/adventure-generator.html` (addition, tables in `data/adventure_seeds.py`, script `advgen.js`): one click makes an
  adventure seed after the book's steps for designing adventures: a scenario and a setting (pp. 259-260, with a
  specific situation, the book's own examples among them), three suggested special monsters to choose from (the book
  says choose, not roll), the map (hexes outside, 3 m squares underground, p. 260) and dungeon type (p. 261), a 1d6
  wandering monster table with the special monster first (p. 260), a patron, a reward, urgency and a hidden twist.
  The party's level can be set; saved under `rc-sheets:adventure-generator`. Monsters come from the Wandering Monster
  Tables (pp. 93-97): underground sites use the dungeon level table by party level (1, 2, 3, 4-5, 6-7, 8+); outdoor
  sites the main table and subtables of a terrain (ours: which terrain per site), without castle and city
  encounters, and only monsters of HD from half the party's level minus 1 to the level plus 3 (ours; all of them
  if too few fit). Ours: the situations not from the book, the site details, patrons, rewards (100 gp × level ×
  1d4 each), urgency, twists and the dungeon type weights per site.
- `ref/dungeon-stocker.html` (addition, tables in `data/dungeon_stock.py`, script `dungeon.js`): stocks a dungeon level
  of any number of rooms with the Room Contents Table (two 1d6 per room, p. 260): empty, trap, monster or special,
  and whether there is treasure. Monsters: 1d20 on the level's dungeon table (pp. 93-94; level 8 and deeper use
  levels 8-10), number rolled, stat block from chapter 14, "Human" from subtable 3's settled column as in the
  encounter roller; their treasure is their treasure type. Other treasure: the Unguarded Treasure Table (p. 260),
  each kind with its own percentile roll, kept in a hiding place (the book's locked chest and hollow table leg,
  others ours). Traps and specials are the book's lists (p. 260), traps placed on a door, wall, ceiling, floor,
  furniture or the treasure (ours: pits on the floor, falling objects from the ceiling, half the traps in a room
  with treasure on it); on the first level poison gas and the poison needle are marked not deadly (p. 260: no deadly
  traps before the second level). Plus a room detail per room (ours) and a 1d6 wandering table of six different
  monsters from the level's table (pp. 260-261). Rooms reroll one by one; printing opens every stat block; saved
  under `rc-sheets:dungeon-stocker`.
- `ref/shops.html` (addition, tables in `data/shops.py`, script `shops.js`): a shop generator and a tavern generator for
  a settlement size (starting from the settlement generator's current settlement). Shop: one of seven kinds (smith,
  bowyer, armorer, general store, tailor, stables, temple shop; names from the businesses list, p. 258), a named shop
  and owner, every item it sells at the book's chapter 4 prices (pp. 62-70) times its price level, what is in stock
  and how many, a curio, sometimes thieves' tools under the counter. Out of stock armor, shields and weapons are
  ordered at an armorer's pace (one suit, 3 shields or 5 weapons a month, p. 133). Tavern: tavern or inn, quality,
  owner, features, house dish, menu with prices, the people in the room from the City Encounters subtable (p. 98),
  someone interesting, tonight's event, people looking for work as retainers (p. 132: found at the inn, never above
  half the party's level) and rumours. The RC has no inn prices: ours are scaled from its prices of standard rations
  (5 gp a week, 21 meals) and wine (1 gp a litre, p. 69). Ours: which shop sells what and from which settlement size,
  stock chances (45/65/85/97%, half for items of 50 gp or more) and counts, price levels (90-150%), the haggling
  roll, names, curios, tavern qualities (×½ to ×5), features, events, dishes, staff, patron and applicant counts
  (30% of applicants with a class). Saved under `rc-sheets:shops`.
- `ref/retainer-generator.html` (addition, tables in `data/retainers.py`, script `retainers.js`, data from
  `reference.rt_data()`): choose a class (or random) and a level, optionally the employer's Charisma and level, and
  it makes a whole retainer: name, sex, age (the NPC generator's age bands, weighted by level: `AGE_WEIGHTS`,
  ours; mostly young at levels 1-2, old only from level 10) and looks, a trait, habit, want and fear (the NPC generator's tables),
  alignment 1d6 (p. 155), abilities 3d6 in order (p. 6), hit points by level (p. 7), AC, THAC0, saves, XP for the
  level and the XP adjustment, thief skills, mystic table, turning undead, spells per day and a rolled spell book,
  class abilities by level, armor and one or two weapons (the hiring bonus, p. 132), languages, morale by the
  employer's Charisma (p. 10) and the offer rolled on the Retainer Reaction Table (p. 132). It warns when the level
  is above half the employer's (p. 132). A printable card like the character wizard's, a saved list, and "fill the
  character sheet" (the same keys the wizard writes). Saved under `rc-sheets:retainer-generator`.
  Interpretations: a score below the class minimum is rolled again; the spell book has at least what the teacher
  gives (p. 43) and at least as many spells of each level as can be memorised; demihumans stop at their last level
  (no attack ranks). Ours: the kits, the wage asked (1d6: 15/20/30 gp a month per level; the RC has no retainer
  wages) and the share of treasure asked.
- `ref/treasure-roller.html` (addition, script `treasureroll.js`, data from `reference.troll_data()` built from
  `data/treasure.py` and `data/magic_items.py`): pick a treasure type A–V and it rolls every column of the
  Treasure Types Table (p. 225; lair coins in thousands, carried types per bearer, with a bearer count), gem values
  and names (p. 226), jewelry value, ±15% variation and type (p. 227), special treasure (p. 227) and magical items
  through the main table and every subtable, each item linking to its entry on `ref/magic-items.html` or its section
  on `ref/magic-weapons.html` (armor powers, missile talents, weapon talents, opponents and sword powers link to
  their rows; spells on a spell scroll link to the spell pages). Every 1d100 against a chance is shown. Options:
  average party level below 9 (−10 on gem and jewelry value rolls), and the simple weapon generation table (p. 230,
  for levels 1–10) instead of the full subtables. The last 12 rolls are kept in localStorage
  (`rc-sheets:treasure-roller`); `#H` in the URL rolls that type; "copy as text" copies the result. Linked from the
  treasure types section of `ref/treasure.html`. Interpretations (also on the page, "איך זה מגלגל"): gem "special"
  (98–00) is 1d2 starstone (a 1,000+ gp gem other than diamond, double value) or tristal (1d100 × 1,000 gp); the
  variable gem size and quality table is not rolled; each jewel is rolled alone, not in groups of 3–5, and its type
  column is chosen by the value before variation; "1 sword, armor or weapon" (type B) is 1d100 within 63–00 of the
  main table, so missiles count; "any but weapons" (F) rerolls missiles, swords and miscellaneous weapons, not
  armor; "scale mail and shield" etc. are two pieces with their own bonus, power and curse rolls; missiles and
  missile weapons are never cursed; duplicate sword powers are rerolled except extra damage and healing, which add
  up; the spells on a spell scroll are picked at random from that level's list (druidic scrolls from the druid
  list); special treasure valued per stick, flask or m² is shown per unit and left out of the total, spice is per cn
  times its encumbrance; wand 2d10 and staff 3d10 charges.
- `ref/encounter-roller.html` (addition, script `encounterroll.js`, data from `reference.eroll_data()` built from
  `data/encounters.py` and `data/monsters.py`): pick a dungeon level or a wilderness terrain (or the air) and it
  rolls the monster (1d20 on the level table, pp. 93-94; or 1d8 on the Wilderness Encounters Table and 1d12 on the
  subtable column of that terrain, pp. 95-97, 1d10 for dragons at sea; settled lands can give a castle patrol,
  subtable 10, and cities a citizen, subtable 11), how many (the dungeon column, or the monster's wilderness number
  in brackets), hit points (1d8 per hit die), surprise (1d6 each side, 1-2), distance (Encounter Distances Table by
  light; 1d4 × 3 m / × 10 m when someone is surprised) and the monster reaction (2d6, p. 92, with up to two more
  rolls adding the −4/0/+4 of the last result, the speaker's Charisma and the party's behaviour). It shows the stat
  line of the kind (`EROLL_KIND` maps the encounter keys to chapter 14 kinds) and links to the entry; a phrase about
  surprise in the monster's summary is shown as a reminder. Optional first roll: the Chance of Encounter Table (1d6
  by day, 1d12 at night). The last 12 rolls are kept in localStorage (`rc-sheets:encounter-roller`). Linked from the
  dungeon section of `ref/encounters.html`. Interpretations (also on the page): "Human" in the dungeon tables rolls
  on subtable 3 (settled column) with the dungeon number (1d3); "select any one type" (levels 8-10) picks at random
  (the six usual giants, land lycanthropes, snakes but the sea snake, any golem, statue, salamander or spider, and a
  dragon of the six colours); dragons are always small; city humans use the settled column of subtable 3; barren,
  mountain, hill meets on 1-2 (the book gives 1-3 for mountains); water termites by terrain (fresh water in
  rivers, salt water at sea, swamp in swamps); a level title (acolyte, veteran) is 6-15 (1d10+5); cleric, fighter,
  magic-user, adventurer and merchant have no number in the book and are left to the referee.
- `ref/calendar.html` (addition, script `calendar.js`, data from `reference.cal_data()` built from
  `data/thyatian_calendar.py`, `data/movement.py` WATER and the dominion events of p. 142): the campaign date in the
  Known World calendar, with day/week/month steps and a jump to any date; a 4 × 7 month grid where each day takes a
  weather, a sea roll, a note and a holiday mark; a dominion panel (what happens at each month end and each year
  start, pp. 139-141; days left; the year's events, rolled or added by hand, with a warning for more than one
  disaster; the year's holidays); a log of noted days; export to and import from a JSON file
  (`format: "rc-sheets-calendar"`). Saved in localStorage under `rc-sheets:calendar`. Moving forward lists every
  month that ended (dominion accounts), a new year (confidence check, events) and a new season.
  **Not from the Rules Cyclopedia**: Appendix 1 has no calendar. The months (Nuwmont … Kaldmont, 28 days), the
  weekdays (Lunadain … Soladain) and the year count AC 1000 are the Thyatian calendar of the Gazetteers (GAZ1,
  Karameikos); the Hebrew names are our transliterations. Interpretations (also on the page): seasons as in GAZ1
  (winter starts in Kaldmont, spring in Thaumont; the Glantri Gazetteer puts them a month later); the land weather
  table is ours (1d20 per season; yesterday's weather goes on at 1-2 on 1d6; cold and hot-dry climates change rain
  and snow), with the effects of the Weather Control spell (pp. 42, 53), and "storm" = rain plus strong winds; the
  sea uses the book's Water Movement Modification Table (2d6, p. 90); dominion events: 1d4 a year, each a random
  row of a random table kept if 1d100 is within its chance, no repeats, a random month (1d12) each, flood rolled at
  30% (the book: 10-50% by place).
  Moon phases (also not from the RC): Matera, the visible moon, is new on the 1st of every month, first quarter on
  the 8th, full on the 15th and last quarter on the 22nd (Vaults of Pandius calendar tables); the grid draws the four
  key days, the date and the chosen day show the phase and the days to the full moon, moving forward lists every
  full moon passed, and on a full moon the page lists what the RC ties to it: weresharks must change (p. 190),
  undead pawns are freed at moonrise (p. 217), elves gather oil of moonlight (p. 146). The other lycanthropes are
  not tied to the full moon in the RC.
  Holidays of Karameikos (also not from the RC): the Karameikan calendar of Karameikos: Kingdom of Adventure (1994),
  as reproduced on the fan wiki In Search of Adventure: New Year (Nuwmont 1), tax collection every three months
  (Vatermont, Yarthmont, Fyrmont, Eirmont 1), the start of spring and shipping and the gnome caravan from Highforge
  (Thaumont 1, 11, 15), Beast's Day (Felmont 1, Traladaran), the ruler's birthday in Specularum (Sviftmont 28) and the
  Day of Dread (Kaldmont 28, no spells). They show on the grid, on the day, on the date and in the notices when the
  date passes them; a box turns them off (a campaign outside Karameikos). Interpretations: that set is about AC 1012,
  so the page writes duke and Specularum (the set has king and Mirros); the Day of Dread only exists after the Wrath
  of the Immortals and has its own box, off by default; a fixed holiday is not a dominion holiday unless the ruler
  pays for it, so the "חג בדומיניון" mark stays the player's.
  Holidays of the other nations (Thyatis, Darokin, Glantri, Rockhome, the Northern Reaches, the Five Shires, Ierendi,
  Minrothad, Ethengar, Sind, Alphatia, Heldann, the Pearl Islands, the shadow elves, and worldwide days such as the
  solstices): the festival list of the Poor Wizard's Almanac AC 1012 and GAZ12 as listed on the blog Gamers in
  Mystara, with descriptions only where the almanac's text is quoted (Mystaran Adventures, Nuwmont to mid-Thaumont);
  later festivals have a translated name and date, no made-up description. "חגים של…" picks the nations shown
  (Karameikos and worldwide by default; saved as `nat`); a festival of several days shows on every day and is
  announced on its first. Glantri's festivals are described from GAZ3 (pp. 52-57), which also adds the ones the
  almanac lacks: the four tax days, the Night of the Red Moon (linked to the Glantri page), Feria de Toros,
  Kronfeest, Raising the Walls, Necromantia, the Boldavian Procession, Alexander's Day and the Bells of Doom; the
  almanac's "Day of the Procession" is GAZ3's army parade. Differences between the sources (Thyatian shipping
  season Vatermont 25 or 28; Glantri's Spring Break 8-14 or maybe 14-16 Thaumont, Nuwmont 14 in GAZ3; Night of
  Fire Klarmont 28, Ambyrmont 26 in GAZ3; Ice Games Kaldmont 14-15, Eirmont 14 in GAZ3; the Great Horse Fair has no
  nation) are listed on the page; the almanac's dates are kept and GAZ3's are given in the descriptions. Ierendi's
  three festivals are described from GAZ4 (p. 15, linked to the Ierendi page), which gives no dates: Rebirth keeps
  the almanac's Thaumont 1-7; Days of Right ("three days at the winter solstice") is Kaldmont 1-3; the Celebration
  of the Sea ("in the fall, after the harvest", two days) is Eirmont 7-8, our choice, the day after Darokin's
  Harvest Day. Rockhome's holidays are described from GAZ6 (p. 27, linked to the Rockhome page), which adds
  the Sardal anniversary (Felmont 16) and the tax day (Kaldmont 1); GAZ6's first caravans leave on Thaumont 15,
  the almanac's 14th is kept. The Five Shires' holidays are from GAZ8 (p. 16, linked to the Five Shires page): Winter
  Gifts (Nuwmont 1, already in the almanac) is described from it, and it adds First Blooming (Flaurmont 16), the
  Sword-Drawing (Klarmont 22), Midsummer (Felmont 15-28), Heroes' Day (Fyrmont 1), the Fast and Feast (Ambyrmont 1-12)
  and the Harvest (Eirmont 22); GAZ8's seasons start a month later than ours, noted on the page. The holidays table now
  renders the «label|key» links (it used plain `fix()`, so the GAZ4/GAZ6 links showed as raw text). Alfheim has no national days of celebration (GAZ5 p. 33: an elf's life is one long holiday);
  no holidays were found for Ylaruam or the Atruaghin Clans. The Minrothad holidays are from GAZ9 (PB pp. 13-15,
  linked to the Minrothad page), placed by assuming the Minrothad year (11 months of 30 days and the 6-day Mitwok) starts
  on Nuwmont 1, which puts the Silver Purge (Tomun 8) exactly on the almanac's Vatermont 10: Merchant-Princes' Day
  Flaurmont 10, Minrothad Day Yarthmont 27, the tax assessment and All's Reckless Day Felmont 26-27, Bask Day
  Ambyrmont 27, Midwinter (the Mitwok) Kaldmont 23-28; each holiday gives the book's date in its text. The Darokin holidays
  have GAZ11's descriptions (DM p. 31, linked to the Darokin page; its dates and seasons match ours), and GAZ11 adds
  the income tax (Thaumont 1), the Great Reckoning (starts Sviftmont 15, counting done by Eirmont 28, worth tax due
  Kaldmont 28, in years ending in 3 and 8) and the contract month (Kaldmont); its local holidays and the dwarves'
  First of Hralin have no date and are only mentioned in the sources. The shadow elves' days are from GAZ13 (DM pp. 4-5,
  linked to the Shadow Elves page): their calendar has 14 months of 24 days, and 1 Gathering is 1 Nuwmont, so the
  almanac's two days (the Fast, Nuwmont 1, and the Discovery, Thaumont 1) fall exactly on Gathering 1 and Refuge 9
  and get GAZ13's text. GAZ13 adds the other fasti (good) and ne fasti (bad) days, with two new kinds, "פאסטי" and
  "נה פאסטי": the day of remembrance, the fall of Aengmor, the month of crystals, the month of birth, the month of
  the wanderers and its day of rejection, the cornerstone of Rafiel's temple, the return of the two expeditions,
  the muster, the two kings' birthdays, the plague, the day of shame and the feast of plenty. Their names are ours,
  taken from what each day remembers (the book gives only dates); each text gives the shadow elf date. A month that
  spans two Thyatian months is two rows. GAZ13's conversion example calls Sviftmont "the fourth month"; ours is the
  tenth (GAZ1), noted on both pages.
- `ref/character-wizard.html` (addition, script `wizard.js`, data from `reference.wz_data()` and
  `data/creation.py` `WIZARD_CLASSES`): the creation steps of p. 6 for a 1st-level character. Roll abilities (3d6 in
  order, the book's way; "3d6 and arrange" and "4d6 drop the lowest" are offered as house rules, marked "not from
  the book, only if the referee agrees"), see which classes the rolls allow (p. 7), adjust (pp. 6-7), roll hit
  points and money once, buy equipment from the chapter 4 tables limited by class, with gold left, AC, encumbrance
  and movement; then weapon choices (if the group uses weapon mastery), the spell book, languages and general skills
  (optional), name, alignment and description. Every roll, rerolls included, goes in a log on the page, because the
  referee watches every roll (p. 6). At the end it writes the sheet's fill-in fields (`rc-sheets:<class>.html`: name,
  player, alignment, description, XP adjustment, abilities; it asks before replacing a saved character, and the
  sheet keeps one character per class), saves the purchases as a list in the encumbrance calculator, and prints a
  card with everything written in pencil (HP, AC, THAC0, saves, money, gear, languages, thief skills). The work in
  progress is saved under `rc-sheets:character-wizard`. Interpretations (for the referee): the druid is not offered
  (it starts as a cleric); the mystic is marked "if the referee allows"; a prime requisite is never lowered to raise
  another, and nothing is lowered below the class minimum; the mystic may raise Dexterity as a prime requisite
  (p. 6 names only the thief and the halfling, from before the mystic); HP at least 1; the magic-user and elf
  choose two 1st-level spells (p. 42; p. 7 says they know one, which is the one memorized a day); demihumans get no
  weapon choices (p. 75); a dwarf may buy both crossbows ("crossbows", p. 22) and any small or medium melee weapon,
  including two-handed ones; a halfling only small melee weapons, the short bow and the light crossbow, so no sling
  (p. 26); a thief any one-handed weapon and any missile weapon; the magic-user's note-w weapons are offered "with
  the referee's leave"; with several armors bought, the best one counts.
- `ref/encumbrance.html` (addition, script `encumbrance.js`, catalogue from `reference.enc_data()`): what a character
  carries. Items are picked from the equipment tables (weapons, ammunition, armor, adventuring gear, gems and
  jewelry) or typed in with a weight in cn; quantity and weight can be edited in the table. Coins are entered per
  type (1 cn each, p. 62; their value in gp is shown). The total gives the movement band of p. 88 (normal,
  encounter and running speed) and km per day in clear terrain, with how much to drop to reach the faster band.
  Several named lists (one per character) are saved in localStorage (`rc-sheets:encumbrance`); a list exports to a
  JSON file and imports from one (as a new list). Interpretations: clothes, cloaks, belts and boots (`**` on p. 69)
  are added as worn and not counted, with a checkbox to count them packed; ammunition is offered in the standard
  loads (20 arrows = 10 cn, p. 63) and silvered shots singly; a weapon's own weight already includes its standard
  ammunition (note a, p. 63); net and whip by the medium net (2×2 m, 36 cn) and 3 m of whip; jewelry by value band
  (10/25/50 cn, p. 227); km per day = normal speed in feet per turn ÷ 5 miles, rounded like the Hebrew edition.
- `ref/adventures.html` (addition, list in `data/adventures.py`): the classic D&D modules (B, X, CM, M, IM, solos,
  O, AC, DA, DDA) by boxed set, with levels, first English year, the Mitzuv International Hebrew edition and year
  where one exists (B5, B6, B11, B12, X1–X5, M1, AC7, and the Hebrew-only HCM1/HCM2 by Geva Peri), and a one-line
  summary of our own; then the short adventures printed inside the Gazetteers (`GAZETTEER`, GAZ1's twenty-one ideas with the book's level groups (Basic, Expert 4-9, Expert 10-14, Companion); GAZ2's fifteen Kirkuk scenarios (no levels given, shown as "לא צוין") and nine Ylari tales (B/X/CM/M codes as level ranges); GAZ3's twenty story adventures and the sample graduation test (level 9 magic-user); GAZ4's twenty-six boxed adventures (Basic/Expert/Companion/Master as level ranges); GAZ5's six scenarios and six outlines, levels from the boxed set the book names; GAZ6's three adventures and thirteen ideas, with the levels the book gives; GAZ7's three adventures, levels 1-14 since the book names only Basic and Expert play; GAZ8's fourteen adventures with the book's levels, all linking to the adventures section; GAZ9's eleven adventures under the book's Basic/Expert/Companion/Master headings as level ranges, the Harbor Inhabitants 1-14 since it is Basic if talked out and Expert if fought; GAZ10's ten adventures, the Temple of Oenkmar with no level and the others as the book words them (low, low to mid, mid, high; shown as "נמוכות", "בינוניות", "גבוהות"); GAZ11's seven adventures, two each under the book's Basic, Expert and Companion headings and one for Master, as level ranges; GAZ12's three adventures (only "Box of Rain" gives levels, 1-3) and its nineteen untitled adventure ideas, one row each with the book's group heading (Basic, Expert, Companion, Masters, Other Gazetteers) as the English title and the group's level range); GAZ13's six adventure outlines with the book's labels as level ranges (Basic/low Expert 1-9, Expert 4-14, High Expert 10-14, Companion 15-25, low and high Expert read as GAZ1's split)), linking to our Gazetteer page. Sources: Wikipedia's module list, the TSR Archive Hebrew pages, the Acaeum. Hollow World,
  Thunder Rift and the Gazetteers are not listed.
- `ref/titles.html` (addition, data in `data/titles.py`): the level titles of the BECMI books, which the RC
  dropped (cleric עוזר … פטריארך, fighter חייל … לורד, and so on), as an all-classes table and one table per class.
  Hebrew from the Mitzuv editions: the Basic Player's Manual (levels 1-3, p. 30) and the Expert players' booklet
  "החוברת למתקדם" (levels 1-14, pp. 4, 10, 17-19); English names for levels 1-3 from the English Basic Player's
  Manual only (no English Expert book was at hand). Above 9th level the books write "<9th-level title> בדרגה N".
  Fixes: the fighter table's "מירמידין" and the halfling table's "רב גבורים" are written מירמידון / רב גיבורים,
  as in the other tables. Druid, mystic and the name-level fighter choices have no titles in any book.
  The character sheets' level tables carry the same titles in a "תואר" column (`make_sheets.level_title()`):
  the title up to 9th level (8th for the halfling), then a ditto mark (״) on the higher levels, empty on attack rank rows;
  druid and mystic sheets have no column.
- `ref/karameikos.html` (addition, data in `data/gaz_karameikos.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ1 *The Grand Duchy of Karameikos* (TSR 9193, Aaron Allston, 1987), in our own words, not a
  translation: the play tables and rules are given in full (family standing, Traladaran or Thyatian, home town,
  demihuman backgrounds, the Magicians' Guild spell list, noble ranks and how to climb them, crimes and punishments,
  trials and rights, the army in War Machine terms, the Chevall and the Nosferatu), the rest condensed (history, the
  Song of King Halav and what really happened, peoples, the Shearing, churches, the Order of the Griffon, guilds,
  dress, economy and coins, the land, every town, about 40 characters with a line on how each enters a campaign,
  where the RC monsters live, adventure ideas by level). Secrets are marked "למנחה". Names follow `data/world.py`
  and `data/thyatian_calendar.py`, spell and monster names the Hebrew RC; others are our transliteration. Heights
  and distances converted to metric and rounded. The calendar days and holidays are on `ref/calendar.html`, not
  repeated. The world page links here from its intro. The other Gazetteers (except GAZ10) are in the owner's Drive
  folder and can be read with `tools/book.py` (`gaz2` … `gaz14`).
- `ref/ylaruam.html` (addition, data in `data/gaz_ylaruam.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ2 *The Emirates of Ylaruam* (TSR 9194, Ken Rolston, 1987), built like the Karameikos page. In full:
  the noble titles, the crimes and sentences, the poll tax, the four special cleric spells, the dervishes (desert
  druids) with their spell list and Shift Sand, the riding rating, travel rates, heat exhaustion, honor XP,
  storytelling, the Alasiyan steeds, legend lore, the feast at Bayt Saddam and Yasir's brigands. Condensed: history
  and what really happened, the six emirates (area converted to km²), climate and terrain, peoples, economy, Al-Kalim
  and the Eternal Truth, the Military Orders, society and honor, courtesy, government and the voucheries, foreign
  relations, what everyone knows, name and tribe lists, the village of Kirkuk (map key, NPCs, Barimoor, scenario
  ideas), campaign advice, the monster list with links, fabled treasures and adventure tales. DM-only parts are marked
  "למנחה". The book has no text layer; everything was read from page images. The page lists where GAZ2 and the RC
  disagree (magic is forbidden in the RC, a regulated craft in GAZ2; malik = duke or archduke; how the sultan is
  chosen). Interpretations, also on the page: Know Destiny is a 3rd-level spell (the book gives no level; it sits
  with the 3rd-level spell, replaces one and is 3rd level on the dervish list, but characters get it at 6th level,
  when a cleric first casts 3rd-level spells); Poetic Inspiration replaces Bless (the book names no lost spell);
  storytelling results 51-59 count as tedious (the chart has a gap). Signs are written before the number as
  elsewhere on the site.
- `ref/glantri.html` (addition, data in `data/gaz_glantri.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ3 *The Principalities of Glantri* (TSR 9208, Bruce Heard, 1987), built like the other Gazetteer
  pages. In full: the principalities table (area in km²), dominion income and taxes (Utterance Right, Chancellor's
  Bill), the War Machine division and garrisons, voting points, the Order of Radiance distances, titles and council
  charges, the guilds table and the thugs' contract, the city key with the monster-parts price list and constable
  stats, licences, laws and penalties, magic for the home, the holidays and sky events, the Night of the Red Moon,
  the Infantile Catastrophe Table, the School (tuition, courses, wizard XP, duels), spell research and enchanting
  (cost list, materials, libraries, book appearance), the Seven Secret Crafts (circle chart and every ability), the
  Radiance spells, drain table and the Nucleus, the graduation test (rooms, victory points, keys) and the imp,
  manikin and vampire rose. Condensed: history, land, the ten Houses, about sixty people, the adventures A-T and
  the four handouts. DM-only parts are marked "למנחה". Everything was read from page images (the text layer is
  lossy; the pull-out pages 69-76 sit at PDF indexes 89-96). The page lists where GAZ3 and the RC disagree (Morphail
  a nosferatu, not a vampire; Etienne secretly the Immortal Rad; research and enchanting differences; seasons two
  months earlier than our calendar and some holiday dates; GAZ3 dates the gold rush both 802 and 926 AC).
  Interpretations: the Imp is "שדונון" (the RC uses "שד" for the Haunt); Summon Radiance keeps the book's 90 miles
  for a marquis although the steps are otherwise 24 miles; the manikin bonus keeps the book's "maximum 12%"; the
  Nosferatu links to the Karameikos page instead of being repeated.
- `ref/ierendi.html` (addition, data in `data/gaz_ierendi.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ4 *The Kingdom of Ierendi* (TSR 9215, Anne Gray McCready, 1987), built like the other Gazetteer
  pages. No Hebrew edition of GAZ4 was published. In full: the islands table (area in km²), the government and its
  departments, letters of marque, taxes, the crimes and punishments table and the courts, the coins, the three
  holidays, the navy and the Guard (War Machine BR and troop class), the naval battle rules from the DM pull-out
  (ship values, modifiers, movement, combat result table, damage, morale, recovery, building costs, the ports table,
  the armored fireship and the twelve-entry chance table), the breakwater, the Safari Island licences and both
  adventure-park arenas, the Whitenight druids, the ether weird and birch dove, the Makai magics Doze and Mau-mau
  Bane, and the Honor Island patrols. Condensed: history and the true history, geography, economy, society, religion,
  the Hall of Fame, the city and every island, the twenty-six boxed adventures and the players' travel brochure. DM-only
  parts are marked "למנחה". The page lists where GAZ4 and the RC disagree (the coral palace is orange, not white;
  the lizard men and the Nithians) and where GAZ4 contradicts itself (the first settlement in 500 or 570, the
  Kikianu eruption in 2000 BC or the second century BC with four or three islands, the timeline's 1700 and 1720 BC
  in reverse order, three names for one interior office, Utter's insects, "humans only" in the Tournament, Port
  Siers destroyed in 786 yet the naval academy's harbour, the overlapping Whitenight druid levels, the white apes
  with snow ape stats). Interpretations: the chance table is rolled on 1d12 (the book gives no die); ship movement
  in hexes is our computation (the RC speed in feet per round / 20, rounded down, at sail speed); a 200' hex is 60
  m; "damage" on the damage belts means the character's hit points; Days of Right is "ימי הצדיק"; the Department of
  the Interior and of Internal Affairs are one office, משרד הפנים; Doze affects one person per slice; Mau-mau Bane's
  cure is permanent and the area stays clear for one day; the "Observations from the Crater Rim" chart is not
  printed in our copy.
- `ref/alfheim.html` (addition, data in `data/gaz_alfheim.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ5 *The Elves of Alfheim* (TSR 9223, Steve Perrin, 1988), built like the other Gazetteer pages; the
  PDF has no text layer, so it was read from page images and every number checked against them. No Hebrew
  edition of GAZ5 was published. In full: the timeline, the elven strongholds against the dominion rules (150
  elves, 60 families of two, 10 gp standard and 2 gp resource income per family, 10% to the clan, visit costs) and
  their Unnatural Events table, the elven longsword, bow, arrow, cloak and boots, the War Machine figures of a
  warband (BR 175) and the seven Guards, the extra skills with their modifier table, clan skills and the abstract
  battle table, the nine elven spell lists, the Elf Magic Experience Table to level 20, the new spells, use-names,
  the Tree of Life, half elves, the chevall, elven war horse, shadowelf and wyrd, the orc drinking game and the
  adventures' stat blocks. Condensed: history, the Elven Way, geography and the magic points, Alfheim Town and its
  82 places, economy, the clans, the personalities, campaigning and the adventures. DM-only parts are marked
  "למנחה". Differences with the RC: the elf's spells at levels 6 and 8-10 and the magic levels 11-20, secret doors
  and anything searched for on 1-2, the elven cloak seen on 1 in 10 (RC 1 in 6), the Tree of Life turning undead as
  a 5th-level cleric and recovering 1-5' a day (RC 15th level, 5'), no killing spells for elves. GAZ5 against
  itself: Moorkroft's conquest (200 or 600 AC), Doriath's reign (about 300 or 200 years), Shieldtree 2,000 or 3,000,
  six or ten Mother Trees, minor clans 8% or 20,000 elves, how Alfheim Town was founded, the town orcs, who named
  Canolbarth, 60 or 50 miles into the forest, a bare or densely carpeted floor, 1,800 or 1,500 years, Belfin or
  Balin, Weather Control listed at 6th level and described at 8th, the half-elf rule, four infants or 900 children,
  60 x 2 gp "about 100 gp", an acknowledged heir though no king was succeeded by his child, and free raise dead
  yet no cleric able to raise dead fully. Interpretations: Weather Control is a 6th-level elf spell (the list);
  Longstride lasts 1d4+4 hours (the text; the heading says 3-8); the obscure duration line is a misprint;
  Clanmaster, Clan Holder and Guardian are ראש השבט, בעל המאחז and הנוטר; English-word names are translated (עץ המגן,
  רצי המרחקים); new spells have our Hebrew names (טקס, מילת פקודה, רעות, צעד ארוך, ממטר, צופה, סלע); a map hex is
  13 km, the Sump map's 1.6 km.
- `ref/rockhome.html` (addition, data in `data/gaz_rockhome.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ6 *The Dwarves of Rockhome* (TSR 9227, Aaron Allston, 1988), built like the other Gazetteer pages.
  In full: the dwarf-cleric class (experience table, attack ranks, spells), the seven clans with the clan roll,
  family standing, names and home town tables, the general skills with the skill level table, the dwarven ages, the
  ranks of society, the army list, the jobs and income table, coins, the law (crimes and punishments), the dwarven
  months and holidays, the glossary, the craft, construction and enchanting rules with their tables and worked
  examples, the dwarven catapult, and the stat blocks of the people, the choker, klinta, Rockhome lizard, Kruagg and
  Denwarf. Condensed: the history and timeline, Dengar and the other caves, towns and forts, the personalities,
  campaigning and the three adventures (Race for the City, The Lost Caverns, Clan War) and the adventure ideas.
  DM-only parts are marked "למנחה". Differences with the RC: the RC has no dwarf-clerics, and the dwarf-cleric's
  attack ranks run the other way round (half damage from spells at rank C, two attacks at G); detection becomes a
  general skill; mining and engineering are compulsory and a natural 1 always succeeds; Rockhome dwarves use no level
  titles. GAZ6 against itself or our pages: the moon coin worth a gold piece, year 1508 since Sardal (1492 by the
  dates), the 10th or 11th king, 20 or 25 years of persecution in Glantri, Lhyrrast or Lyrrast, two accounts of the
  light in Dwarfheart, Smaggeft's 500 or 250 garrison, a standing army of 10,000 against garrisons of about 5,250,
  the plate armour example (1,000 printed, 10,000 by the formula), the +2 hammer's 15 days, the construction row
  "1-250", relation "B", Throic's clan, Balin's and Balis's commands, Dwalur and Dia's wedding, Morur Blackbeard or
  Blackheart, Irena's surname, the mechanical dragon's 3d8 for 3-18, and the caravan day (15 Thaumont; our
  calendar's almanac gives the 14th). Interpretations: the moon coin's value is left to the referee; the relation
  "B" is read as bitter; the year is 1492 since Sardal; the hammer takes 25 days, as the craft table gives; the
  construction row is 126-250; the armour base is 10,000; both caravan dates are shown; Bahrlin and Barrlin are
  באהרלין and בארלין; a map hex is 13 km.
- `ref/northern-reaches.html` (addition, data in `data/gaz_northern.py`): **not from the RC**. A Hebrew summary of
  the Gazetteer GAZ7 *The Northern Reaches* (TSR 9230, Ken Rolston and Elizabeth Danforth, 1988), both the DM's book
  and the Player's Book, built like the other Gazetteer pages. In full: Northman character creation (personality
  traits and their table, the clan tables of all three nations, the training background and skills, family status,
  Heyday gifts, the afflictions, past experience, character building and combat experience tables, names), the
  weregild, the holmgang, the cults of Odin, Thor, Frey and Freyja, Loki and Hel with the berserk and fist of Thor
  spells, raising the dead, the wise women's spell list, rune magic (the four rune spells, the rituals and the 24 power
  runes of Odin), the dominion tables of Ostland, Vestland and Soderfjord (areas in km²), the Ostland War Machine
  entry, the population table, Overland Trade Route caravans, shelters and tolls, the Falun artifact tables, and the
  stat blocks of the adventures (kobolds, dogs, trolls, gnolls). Condensed: what everyone knows, society and customs,
  history and timeline, geography, the nations' places and current events, the dwarves, Modrigswerg, trolls, gnolls
  and kobolds, the Court of Cnute, the Nine Worlds, and the three adventures (Falun Caverns, The Defense of Otkel's
  Stead, The Jarl's Hall). DM-only parts are marked "למנחה". Differences with the RC: skills (four at level 1, two
  from the background table, no automatic success on a 1, Hunting and Craft on Dexterity); kobold "wiccas" are the
  RC's wokani; "detect lies" is not an RC spell; the replaced cleric spells (Odin, Thor) and Frey's druids. GAZ7
  against itself: Hord's first wife died childless or in childbirth; the kobold conquest in 490 AC or BC; the giants'
  arrival; the council twice a year or two weeks a year; Cnute the Bold or Bear-chest; Bridenfjord or Bridleford; the
  Ostman clan on Noslo or Kalslo; Jotunvalk Pass 30 or 50 miles; the Ostfold Scarp's height; the share of dwarves;
  why the Modrigswerg were exiled; the Ostland division of 882 with one unit of 120; rust monsters hunted or avoided;
  the Shining One's plate or silver suit; the wolf riders' morale 10 or 8; Shadrak's 20 XP (35 by the RC); Otkel's
  broadsword or longsword; names (Bornbank, Stemkel/Skamkel, two Kalfs, Helega/Helaga); sheep dogs saving as F3;
  the Jarl's Hall page in the contents; and the "Annual Training" table. Interpretations: "Annual Training" means
  the past experience tables; detect lies is left to the referee; the wicca is the wokan; a demihuman's attack ranks count
  as levels (5% each) for recognition; Sowelu raises the dead down to −11 hp; 200' is 60 m and 20' is 6 m; Hadmark (Soderfjord)
  is האדמרק to tell it from Ostland's Hedmark (הדמרק); the troll damage is written out in words; a map hex is 13 km.
- `ref/five-shires.html` (addition, data in `data/gaz_shires.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ8 *The Five Shires* (TSR 9232, Ed Greenwood, 1988), the Player's Booklet and the DM's Booklet, built
  like the other Gazetteer pages (the PDF has no text layer: read with Windows OCR, every number checked against the
  page image). In full: the hin's morale and the denial with its table, clan ranks and Influence Points, the Sheriffs'
  rod and arrows of justice, the known runes, storytelling with its table, the coins, the Master subclass (level table,
  notes, spell lists by level and the 14 new spells), the Blackflame and the making of hin magic items with the five
  items, the armed forces in War Machine terms, the navy in the Ierendi naval system, the Shireton Port siege engines
  and the flail ammunition, the calendar and holidays, the dragging, the non-hin starting location table, the six new
  monsters (deep glaurant, feywing, nightgleet, rockfang, seergar, wychlamp) and the Black Eagle forces of adventure
  14. Condensed: what everyone knows, the people and clans, law, language and culture, history and timeline, the land,
  the neighbours, the people of the Shires (with their ability scores), pirate life, the visitor's guide to every
  settlement, the encounter guide and the 14 adventures. DM-only parts are marked "למנחה". Differences: the Eastshire
  Sheriff is מירה צחקוקים in the RC and Maeragh Littlelaughs in GAZ8; GAZ8's seasons start a month later than our
  calendar's (and its own text puts the Fast "on the first day of autumn", in a month its table calls summer); midsummer
  "a week" or the last two weeks of Goldaun; Clabbas or Clabbass; a Thyatian spy "in the days of Gunzuth", before
  Thyatis existed; overlapping clan rank ranges (Veteran and Witness) and a gap between 22,000 and 25,000; the
  storytelling table prints single scores; the feywing's 450 XP (550 by the RC); the seergar no one can train (yet
  Jalassa trained eight) and its 190' infravision; the rockfang's one tail sting or two; a "ring of flying" that the RC
  doesn't have; the Striker force class given by Battle Rating (the RC uses BFR); the Flur navigable only up to Sateeka
  or past Flagonford; Shireton Port twice in the thief's starting table; Arcathae printed "fD11"; the Shireton Port
  siege engines fire faster than the RC's and cost more ammunition. Interpretations: the storytelling ranges (51–69 is
  tedious); Arcathae is a druid of level 11, Jalassa a halfling of level 6; the seergar's infravision is 90' (30 m);
  the Fast and the seasons are left to the referee (both readings given); earthgrip damage is "5 to 20"; item-making
  XP "by the formula" (3,000 XP per day of enchanting plus 1d6 × 1,000); the monsters' stats as printed; a map hex is
  13 km.
- `ref/minrothad.html` (addition, data in `data/gaz_minrothad.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ9 *The Minrothad Guilds* (TSR 9236, Deborah Christian and Kimber Eastland, 1988), the Adventurer's
  Guide (Player's Booklet) and the DM's Booklet, built like the other Gazetteer pages (the PDF's text layer was read,
  every number and table checked against the page image). In full: the crimes and sentences, the Minrothad calendar
  with its holidays, the skill rules (Ship Sailing, Boat Sailing and the rest), the castes, the privateer ranks and
  shares, the sea battle with the artillery and hull tables, the merchant-prince class (level table, all 41 spells,
  the three items), the guild ranks, the ships table, speculative trade (ports, fees, merchants, goods, precious goods,
  animals, supply and demand for 34 ports, price adjustment, passengers), the sailing rules (charts, wind, weather
  conditions and changes, unusual weather, the damage table, hull damage and movement, wave damage, navigation, sea
  encounters, the chain of command), the Pearl of Power and the Carven Oak (artifact powers, handicaps and penalties),
  and the people's stat lines. Condensed: the guide's lands, economy, society and religions, the races, guilds and
  politics, the DM's history and timeline, the government, factions and Thieves' Guild, the trader's tour of every
  town, the people and the 11 adventures. DM-only parts are marked "למנחה". Differences: the RC's government of guild
  masters against GAZ9's ruling guild master; the Silver Purge on Tomun 8 (Minrothad calendar) against Vatermont 10 on
  our calendar, with no alignment of the two calendars given; skill slots (3 plus 2-4 by Intelligence against the RC's
  4 plus 1-3), new skills for elves and halflings at other XP, Bargaining and Piloting on Intelligence; Warp Wood
  called a 1st-level druid spell (2nd in the RC); an Entangle said to differ from the RC's, which already controls
  ropes; the timeline's Verdier joining in 1720 BC before the 1700 BC flood they came after, and "Cove Haven" in 880;
  the player's elf history (deliberately) against the DM's; weres purged (PB) yet still breaking out (DM); Verdon or
  Verdun, Redtop or Mount Thymas; overlapping precious goods and unusual weather ranges; a cord of "12-foot" logs; the
  supply and demand modifiers called percentile but used on 3d6; "1d1" hull damage (1d10); a one-day penalty listed
  among the Carven Oak's handicaps; the Tree of Life quest pointing to GAZ4 (it is GAZ5); city walls "400 to 600 feet"
  high. Interpretations: on our calendar the two years start on the same day (Tomun 8 = Vatermont 10); the artillery skill penalty is −1 to the score per AC point
  below 10; yards are metres; the galley's two speeds (oars or sail) as printed; "1d1" is 1d10; the Silver Purge keeps
  our date and the book's is given; Hamilvar (not Harnilvar) Kasan; the adventures' level groups are the RC's sets (the
  Harbor Inhabitants Basic or Expert); the sailing hexes stay 50 miles (80 km).
- `ref/orcs-of-thar.html` (addition, data in `data/gaz_thar.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ10 *The Orcs of Thar* (TSR 9241, Bruce Heard, 1988), the Players' Guide (with Thar's Manual of Good
  Conduct) and the DM's Booklet, built like the other Gazetteer pages (the PDF has no text layer: it was read with
  OCR only to find things, and text, numbers and tables were read from the page images). In full: the ten tribes with
  their upper and lower lands, life, armies and hordes; humanoid player characters (ability limits and modifiers,
  natural AC, the experience table per race with titles, new creatures), looks (sizes, breeds, the d% physical
  details), Command and the racial tolerance table, the 51 skills and languages, tribal standing and the minor
  hordes, names and forms of address, oversized weapons, patchwork armor and its failure, the legacy; Thar's code of
  conduct; the shamans and wokani (apprenticeship, the personal sacrifice table, the extra XP, the patrons and their
  gifts); Oenkmar with its coins and the 32-area street key; the NPCs' stat lines; running hordes (growth, food,
  starvation), war machines and the siege weapons table, experience for raids, new hordes, land and building, the
  demi-races, the age table, the Path of the Conqueror; the temple key (areas 33-45) and the tlachtli ball game with
  the other team. Condensed: the legend, the land, the DM's true history and the timeline, the ORCWARS! board game
  (it needs the box's map and counters), the campaign advice and the ten adventures. DM-only parts are marked
  "למנחה"; the book's "wicca" is the RC's wokan, "ווקאני". Differences: Ogremoor founded "AC 1269" (PG) or 1269 BC
  (timeline); the book's troop class names (BR 95 Average, 45 Poor, 110 and 125 Good, 145 Excellent) against the RC's
  bands (Oenkmar's BR 95 is "Good", as in the RC); natural AC against the RC's monster AC (the book explains it); the
  reference to tribal standing on p. 38 (p. 39); the Urgath Command example's −7 that does not give 9; the Gnarsht
  raid example leaving out the treasure; "Hogobland"; Gambling on Charisma (RC Wisdom) and the common orc's
  "Endurance (In)"; 1701 BC listed after 1700 BC and the timeline running to AC 1200 (X10); Xoteczuma female and male,
  a hobgoblin and a goblin, and her wokan level above her own; HG and HO for hobgoblin; the map sheet's typical good
  war machine (three light ballistae at 54 hull points, not the rule's weapons); the siege weapons from the Master
  Players' Book against the RC's siege table (the heavy ram has 30 hull points, the RC's ram 50). Interpretations:
  wicca = the RC's ווקאני; the shaman's chance to learn a new spell is a d100 roll (the book names no die); the
  book's troop class names are kept, the BR decides; siege ranges are converted with the RC's feet × 0.3; the adventures' levels are given as the book
  words them; the "Expert Mastery" of the NPCs is the RC's Expert level of weapon mastery.
- `ref/darokin.html` (addition, data in `data/gaz_darokin.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ11 *The Republic of Darokin* (TSR 9250, Scott Haring and William W. Connors, 1989), the DM's Book and
  the Player's Book, built like the other Gazetteer pages (the PDF's text layer is garbled, so text, numbers and
  tables were read from the page images). In full: the timeline, the table of worth and the Great Reckoning, the five
  armies with their legions (War Machine figures), crimes and punishments, the great houses with their rank, seat and
  arms, the holidays, starting money by race and class, the 50 skills with their abilities and the racial skill lists,
  the Darokin merchant class (a secondary class with its own merchant XP: level table, titles, all 29 merchant spells),
  and the caravan trade (pack and draft animals, carts and wagons, extras, running costs, appraisal, bargaining,
  broker points, the six steps, merchants, trade goods, precious goods, animals, supply and demand for 29 cities,
  price adjustment, terrain, weather and road conditions), and the 12 sample NPCs' stat lines. Condensed: what
  everyone knows (the four guides), the history, land and climate, government, diplomacy, taxes, courts, economy,
  houses and guilds, society, every town and fort, the places of interest and the Merchants' Guild Hall, the 7
  adventures. The trade map's goods symbols are not transcribed (the supply and demand table carries them). DM-only
  parts are marked "למנחה". Differences: the Chancellor named by a council (timeline) or elected by all voters (p. 10);
  the Attlesons' 400 or 350 years against 635 in the timeline; "about 25,000" soldiers against 29,732 in the legions;
  the book's troop classes Fair (BR 73) and Excellent (BR 182) against the RC's Average and Elite; four Mauntea
  chancellors of the first six against three in the timeline; the canal 30 or 15 miles; the lake islands; the
  Orclands placed northwest and northeast; the Guild Hall's room numbers (room "19" for 72, 13, 37 and 41 twice) and
  p. 54 reprinting p. 50; skill slots (3 plus 1-3 by Intelligence against the RC's 4 plus 1-3), new skills for elves
  and halflings at other XP, Bargaining and Gambling on Intelligence; carts and wagons carrying more than the RC's;
  "Appraise" in the NPCs' merchant spells though not in the list, and Embezzle at level 3 for one NPC; mishaps (and
  "Load Shift") promised but no mishap table; Soderfjord with no city class, Akesoli's misprinted tea and salt, and
  four cities whose modifiers differ from GAZ9's table; the cord of "12-foot" logs. Interpretations: the Magistrate
  of the Borders is "נציב הגבול" (שופט is the referee); the book's troop class names are kept, the BR decides; room 55
  teleports to room 72; merchant spells are special abilities used the number of times given, not memorized; the
  hundredweight is 100 cn; Akesoli's tea −2 and salt +3; Soderfjord's class is the referee's; a lone "tea" or "coffee"
  in the supply table is the tea, coffee and tobacco row; Kelven is Kelvin; the cord is of 12-inch logs; mishaps are
  the referee's to invent.
- `ref/ethengar.html` (addition, data in `data/gaz_ethengar.py`): **not from the RC**. A Hebrew summary of the
  Gazetteer GAZ12 *The Golden Khan of Ethengar* (TSR 9246, Jim Bambra, 1989), the Players' Guide, the DM's Guide and
  the map and poster sheets, built like the other Gazetteer pages (the PDF's text layer is garbled, so text, numbers
  and tables were read from the page images). In full: character creation steps, the horse warrior, bratak and
  hakomon, the five new cleric spells, the shaman (illness table, spirit guides, advantages, experience and spell
  table, spell lists, all 24 new shaman spells and the Fate table), the tribe roll, clan standing and its
  modifiers, starting gear, weapons, the lasso, the 63 skills with their abilities, training backgrounds, the calendar
  (months, seasons, sky omens, the holidays), the NPCs' stat lines, the hordes in the War Machine (with the Envelop
  column for Ethengars) and BATTLESYSTEM, the spirits' stat blocks, the animals and horses, the clan events table, the
  adventures' stat lines, and from the poster the tribal arrows (the scan cuts the sheet, so some values are missing),
  the humanoid raiders' armour and the ogre-sized weapons. Condensed: what everyone knows, lifestyle and the yurt,
  history, geography, politics and secrets, steppe life, the Golden Court's areas, the humanoids, the Spirit World,
  campaigning, the three adventures and the adventure ideas. DM-only parts are marked "למנחה". Differences: the
  Ethengar seasons a month later than our calendar, and holidays missing there (the Day of the Golden Khan, the Great
  Horse Fair, the court's moves); Gambling on Charisma; no lasso for the Honored clan's gear; six families against
  1d12; the GAZ10 timeline for Akkila Khan and Loark; the Kaeruts' allies (PG p. 21 against DM p. 11); Jaku's page;
  "Non-Humans of the Steppes"; Tenakki, who is not among the NPCs; the greater spirit's Hit Dice against its arrow
  table; the evil spirit's flying speed; "Marriage" missing from the clan events table; Batu Khan and the Sliktors;
  protection from fire and cone of cold, which are not RC spells. Interpretations: the shaman's and hakomon's hit
  points as printed ("9d4+1 maximum"); the Fate table on 1d10; animal language once a day per four levels, rounded up;
  the Ethengars' tactics results as the first value of each pair, like the RC's table; the Taijit warriors' damage as
  printed; the hakomon Ckartai at level 12; the light and flame arrows' missing values left blank.
- `ref/shadow-elves.html` (addition, data in `data/gaz_shadow_elves.py`): **not from the RC**. A Hebrew summary of
  the Gazetteer GAZ13 *The Shadow Elves* (TSR 9287, Carl Sargent and Gary Thomas, 1990), the Players' Guide and the
  DM's Guide with its insert "What Everyone Knows", built like the other Gazetteer pages (the PDF has no usable text
  layer: it was OCRed only to find things, and text, numbers and tables were read from the page images; notes in
  `tools/out/gaz13/`). In full: the shadow elf character and its experience table (levels 1-36 with attack ranks and
  spells), the skills with their abilities, the elf spell lists and all the new and changed spells, the shaman (rules,
  experience and spell table, spell lists, new spells), the fourteen-month calendar and its special days, the true
  timeline, the shaman orders, the soul crystals and the four spells of the Radiance, the soul crystal table, the
  travel routes, obstacle and giant slug tables, the army and its watches, gravity artillery, the Stone Door spell,
  the skinwing, Boneless and darksnap stat blocks, the NPCs' stat lines, and the Crown of Corruption adventure's stat
  lines and key. Condensed: the shadow elves' own history, a day in the City of Stars, the Way of the Shamans, the
  fourteen verses, the true history, geography and places, the City of Stars key and the temple, the four "What
  Everyone Knows" monologues, fungi and fauna, the plot against Alfheim and the Serpent's Eyes, the other lands, the
  campaign types and the six adventures. DM-only parts are marked "למנחה". Differences: level 17 at 2,250,000 XP
  (2,350,000 in the RC and GAZ5); combat options at 830,000 or 850,000 XP; Table 1 note (a) unspecified; Acting on
  Intelligence (Charisma in the RC), sound imitation on Dexterity (the RC's Mimicry on Intelligence), Teaching on
  Wisdom (PG) or Intelligence (DM p. 11); Rock Door's text saying "druid"; Raise Dead Fully "like the 8th-level raise
  dead"; Call Upon Souls one level per ten souls in the crystal (PG) against one level per soul called (DM); 1-100
  souls in a crystal (PG) against at most 40 in the table; the month list's "Refuge, Stone" (15 names for 14 months)
  and "Names 2"; the conversion example's "fourth month"; gestation 12 months or 28 weeks; Aengmor finished 1332 BC
  (timeline) or 1352 BC (DM p. 44, GAZ10), first contact 130 or 131; the cavern's height; the skinwing's 7-9 HD
  flying speed; two places where the text breaks off (the acolyte rite, DM p. 13, and Stone Door); GAZ5's Chaotic
  alignment, which the DM's Guide calls untrue; the reference to "GAZ 3, The Elves of Alfheim" (GAZ5); and the towns
  Dendronel and Pilinyl in the text, Dendromel and Piliny on the poster maps (the text's names are used on our maps).
  Two maps: the territories and the City of the Stars cavern, both from the Atlas of Mystara; names that appear only
  on the maps are our transliteration. Interpretations: the surface dates of the shadow elf months are ours, from the book's rule (1 Gathering = 1
  Nuwmont); both versions of Call Upon Souls are given, for the referee to choose; the skinwing row as printed; the
  "Radiance" as GAZ3's "הקרינה"; the druj, dusanu and elemental drakes of the adventures, and the book's giant shroud
  spider (no stats given), left as plain names since the RC has no such monsters; "low" and "high" Expert in the
  adventure levels read as 4-9 and 10-14.

| Class | Pages |
|---|---|
| Dwarf | sheet, level table, inventory |
| Cleric | sheet, level table, turn undead, inventory, 2 spell pages |
| Magic-user | sheet, level table, inventory, 4 spellbook pages |
| Thief | sheet, level table, thief abilities, inventory |
| Fighter | sheet, level table, inventory |
| Elf | sheet, level table (1-10 and attack ranks, spells per day), inventory, 2 spellbook pages (magic-user spells 1-5) |
| Halfling | sheet, level table (1-8 and attack ranks), inventory |
| Druid | sheet, level table (9-36, the cleric's), inventory, 3 spell pages |
| Mystic | sheet, level table (with AC, move, attacks, unarmed damage, new ability), mystic abilities, inventory |
| Dwarf-cleric (GAZ6) | sheet, level table (1-12 and attack ranks, spells per day 1-6), inventory, 2 spell pages (cleric spells 1-6) |
| Halfling Master (GAZ8) | sheet, level table (halfling 1-8, then Master levels מ1-מ35 with attack ranks, spells per day 1-7, infravision and notes), turn undead, inventory, 2 spell pages (the GAZ8 list); shares the halfling sheet's saved character (`<meta name="rc-store">`, read by `sheet.js`) |
| Ethengar shaman (GAZ12) | sheet, level table (1-36, spells per day 1-7, animal language uses a day), spirit guide page (the d20 guide and d6 illness tables, the advantages), inventory, 3 spell pages (the GAZ12 lists) |
| Shadow elf (GAZ13) | sheet, level table (1-20, attack ranks from 10th, spells per day 1-9), inventory, 3 spellbook pages (the GAZ13 lists) |
| Shadow elf shaman (GAZ13) | as the shadow elf, plus the shaman page (rules, Table 3, shaman level) after the level table and 2 shaman spell pages |

**Classes from the Gazetteers** (an addition, not from the RC; `make_sheets.GAZ_CLASSES`): the tables are the ones
on the Gazetteer pages (`data/gaz_rockhome.py`, `data/gaz_shadow_elves.py`), read from the page images. The footer
names the Gazetteer instead of the RC. On the shadow elf spell pages a spell described in GAZ13 (new, or changed from
the RC spell of the same name) is tagged "רשומון", with GAZ13's range and duration; the others are the RC spell's.
Interpretations, for the referee:
- **Dwarf-cleric saves** are the dwarf's (GAZ6 p. 7); after 12th level hit dice, saves and spells stay as at 12th, as
  for the dwarf. The book has no row for 1,600,000 XP (1,400,000 is followed by 1,800,000); the sheet keeps that.
- **Dwarf-cleric spells**: every cleric spell of levels 1-6 is listed, since GAZ6 allows any human cleric spell "with
  the DM's approval"; no turning undead page.
- **Shadow elf saves** are the elf's (GAZ13 says to follow the Basic rules except where it differs), as at 10th level
  from there on, on both paths.
- **Shadow elf hit points**: 2 a level after 9th on both paths, since Table 1 counts levels 11-20 for both.
- **Shadow elf THAC0** in the table is the fighter's (attack ranks from 10th); a magic-user stays at 13 (the text
  says so). Breath damage halved at 1,600,000 XP is put with the fighter path, as the RC elf's is an attack rank
  ability. Note (a) at 600,000 XP, "same as a Fighter of levels 22-24", says nothing about in what, and is left off the
  sheet. Level 17 keeps GAZ13's 2,250,000 XP with a star (2,350,000 in the RC and GAZ5).
- **Shadow elf infravision** is 30 m (90' / 3, the RC's conversion); the GAZ13 page said 27 m and was fixed.
- **Halfling Master**: the table's notes give the attack ranks (B at Master 8, 300,000 XP, the RC halfling's B; C at
  11 … K at 35); the rank stays A from Master 1 to 7. Hit points are the halfling's 8d6 plus 1 a Master level (GAZ8
  p. 19: "+1 hit point at Master level 1 and 1 more each level"), on top of the halfling's. Saves stay the
  halfling's at 8th level. Turning undead uses the Master level as the cleric's level. Spells: the GAZ8 list, nine a
  level; an RC spell takes its RC range and duration even where the Master casts it at another spell level; the
  starred ones are tagged "רשומון", with GAZ8's range and duration (Produce Fire with its new reverse, Quench Fire;
  Remove Curse and Feeblemind as the RC's). Infravision 3 m a Master level from the 2nd.
- **Ethengar shaman hit points**: GAZ12 p. 16 says "1d4+1 per level, 9d4+1 maximum, +1 per level thereafter"; read as
  1d4+1 every level (as the hakomon's, p. 12, and on average a cleric's d6), so 9ק4+9 at 9th and +1 a level after.
- **Ethengar shaman weapons**: "may use swords" (p. 14) is read as the cleric's blunt weapons plus swords; armor is
  leather only (no metal armor, no shield). Prime requisite Wisdom with the cleric's XP bonus, since GAZ12 names none
  and says shamans are "similar to clerics". Spells are prepared each day like a cleric's, from any spell on the list
  the shaman's level allows ("spirit guides empower them with the correct knowledge once they attain the required
  level"). Animal language uses a day = one per four levels, rounded up (p. 15: once at 1st-4th, three at 9th-12th).
- **Shaman**: a separate sheet, since only a marked shadow elf can be one; it fights as a magic-user shadow elf after
  10th level (no attack ranks, GAZ13 p. 26).

Under the current hit points the player circles "נותרו" (hit points left) or "נזק שספג" (damage taken so far),
whichever way they keep count; on screen a click circles it and it is saved and printed. Page 1 has a small "החבורה" panel under the saving throws (three rows: character, class, player) for the rest of
the group. On the inventory page the first two rows of the gear table are armor and shield, with their rating in
the quantity column, and the last row above the total is coins (every coin is 1 מט׳, p. 226), so armor,
shield and coins all count in the carried total. Its side column has a "מומחיות בנשק" box (pp. 75-86): three weapons, each
with its mastery level and lines for the special effects it gives (הטייה, פירוק מנשק …), and lines for other special
abilities.

Interpretations on the new sheets, for the referee:
- **Druid spells** (p. 28: "any spell that affects good or evil" is barred): the sheet leaves out גילוי רוע, הגנה מרוע,
  הגנה מרוע בטווח 3 מ׳ and ביטול רוע. מילת קדושה (Holy Word) and ידיעת נטייה (Know Alignment) stay in, since they work
  on alignment (law and chaos), not good and evil. Cleric and druid spells share one list per level, druid spells tagged.
- **Druid level table** starts at 9th level, the earliest a cleric can become a druid; it is the cleric's table (p. 29).
- **Mystic thief abilities** are the five the book names (p. 30), with the thief's percentages for the same level;
  the sheet also has a line for acrobatics (3 × Dexterity + 2 × level, only for acrobat mystics).
- **Elf spellbook** lists the magic-user spells of levels 1-5 only, the highest level an elf ever casts.

**Ascending AC copies** (an addition): every class also has `sheets/<class>-aac.html`, the same sheet with ascending
armor class (דרג״ש עולה) and an attack bonus (תוסף התקפה) instead of THAC0, following `ref/ascending-ac.html`.
Page 1 has an attack bonus panel (bonus + Strength for melee, bonus + Dexterity for missiles) and the ascending
"how to attack" text; the level table shows the bonus; the mystic's AC column is ascending; the halfling's AC bonus
against large creatures reads +2 to ascending AC. The bonus is 19 minus the row of the Attack Rolls Table (p. 106),
not 19 minus the class table's THAC0: the two agree down to THAC0 3, but where the class tables stop at 2 or 1 the
row goes on improving, as on the ascending AC page (e.g. a 36th-level fighter has +22). Both copies of a class
share the saved data, so the same character opens in either. The home page lists one row per class with both links
side by side (`reference.sheet_list()`); the ascending AC page and
each sheet's screen note.

## Ruler sheets

Two more sheets for high-level characters, with automatic calculations as you type (`rulers.py`, `rulers.js`, `rulers.css`):

- **Dominion** (`sheets/dominion.html`, 3 pages): hexes, families and resources; standard, tax and resource income;
  liege share, tithe, staff pay, holidays and visitors; treasury; confidence level from d% + 150 + the ruler's
  six ability scores, with the level's effects applied to income. Page 2 lists staff and specialists with the
  book's pay, page 3 is a reference (confidence levels, population growth, resources, visitors).
  Rules: Hebrew Rules Cyclopedia pp. 133 and 138-142.
- **Army** (`sheets/army.html`): one War Machine page per force (add or delete forces on screen) that works out
  the basic force rating, troop class and battle rating from the force's make-up, leader, training and gear;
  plus a summary page with every force, the battle modifiers and the combat results table. Rules: pp. 117-120.

## Spell cards

`sheets/spell-cards.html` (an addition, linked from chapter 3 and each spell page; `spellcards.py`, `spellcards.js`,
`spellcards.css`): every spell as a 63 × 88 mm card (playing card size), nine to an A4 sheet with crop marks, text
only. A picker on screen (by class and level; "עוצמה N" selects the whole level; `#c`, `#d`, `#m` open a list) chooses
the spells, saved in localStorage (`rc-sheets:spell-cards.html`). Each card has the level, Hebrew and English name,
range, duration, effect, the description from `data/spell_notes.py` and "הפיך" for reversible spells. The script
fits each card's text by shrinking the font (about 9 pt down to 6 pt, 5.7 pt for a near miss), measured on a hidden
210 mm sheet so phone and paper agree; a description that still does not fit goes on to a continuation card
("המשך"), split between paragraphs or word by word (tables move whole). With every spell chosen: 203 cards, 23 sheets
(Prismatic Wall and Reincarnation take two cards).

## Monster cards

`sheets/monster-cards.html` (an addition, linked from chapter 14, the monsters page and the encounters page;
`monstercards.py`, `monstercards.css`, with the spell cards' `spellcards.js` and `spellcards.css`): every monster
kind of chapter 14 as a 63 × 88 mm card, nine to an A4 sheet with crop marks, so the referee can print the monsters
an adventure or an encounter table may bring. One card per kind (giants, dragons and lycanthropes get a card each;
the whole entry's summary goes on every one); the two rules-only entries (dragons in general, gemstone dragons) have
no card. The picker has a search box (Hebrew or English) and the monsters in Hebrew alphabetical order with their
hit dice; clicking a monster's name selects all its kinds. `monster-cards.html#m-orc` opens the picker at a monster.
Saved in localStorage (`rc-sheets:monster-cards.html`). Each card has the Hebrew and English name, the twelve stats
(short labels: דרג״ש, קו״פ, מספר, ניצל כ…; moves in metres), the summary, the Hebrew page and a line to write hit
points in pencil. With every monster chosen: 297 cards on 33 sheets, none needing a continuation card.

## Referee screen

`sheets/referee-screen.html` (A4 portrait) and `sheets/referee-screen-landscape.html` (A4 landscape), an addition
(`screen.py`, `screen.css`), listed in the menu and on the home page under the additions. "מסך שליט המבוך", the
Hebrew edition's name for the DM. Four panels, one per page, numbered from the right (RTL), for the pockets of a
clear screen or to tape side by side; both files hold the same blocks, laid out per orientation (`screen.PANELS`),
with text at the same printed size (about 7.7 pt). Every block shows its book page.
1. Combat: attack rolls for monsters (by HD) and characters (by class and attack rank) against AC 9 to −5, computed
   by `reference.need()` like the combat page; the combat round; attack modifiers and cover.
2. Saving throws (the fighter's table, which monsters use), morale, special conditions, maneuvers, turn undead.
3. Encounters: the game turn, chance of encounter, surprise and distance, monster reactions, evasion, and the
   dungeon wandering monster tables for levels 1-10.
4. Doors, listening and searching, encumbrance, overland travel in km per day, the wilderness encounter table
   (main table only; subtables on the encounters page), XP for monsters, ability and Charisma adjustments.
Shortened wording, our choices: the rules lines are condensed from the book's text; morale lists the usual checks
only; the wilderness subtables and the AC columns past −5 are left to the reference pages.

Notes: the Hebrew edition leaves out the "Healthy" confidence level (300-349); the sheet calls it "בריא".
Distances use the Hebrew edition's 30 m for the book's 100'. Percentages of a force count the officers and troops,
not the leader, and fractions are rounded up, as in the book's examples.

## Turn tracker

`sheets/turn-tracker.html`, an addition (`turntracker.py`, `turntracker.css`, `turntracker.js`), listed in the menu
and on the home page under the additions. One A4 page, "מעקב זמן במבוך", after the idea of the Old-School
Essentials Dungeon Time Tracker, rebuilt for the Rules Cyclopedia: 24 hours of six numbered turn boxes (144 turns,
one game day, p. 87). Marks: מ – wandering monster check every second turn (p. 90); ל – a torch burns out after six
turns (p. 69); ש – a lantern's flask of oil after 24 turns (p. 68). Below: the game turn checklist (p. 90), time
units, common durations (torch, lantern, light for cleric and magic-user, potion 1d6+6 turns p. 231, thrown burning
oil p. 64), wandering monsters, actions in a turn, a strip of 60 rounds in groups of six (minutes), a list of
running effects with the turn they end on, and notes. On screen the boxes can be ticked and the fields typed in,
saved in localStorage (`rc-sheets:turn-tracker.html`).
Our choices: the OSE sheet's "rest one turn an hour" mark is left out, since the RC has no such rule (normal
movement already includes resting, p. 87); exhaustion after 30 rounds of running (3 turns of rest, p. 88) is listed
instead. The RC gives no time for listening, opening a lock or finding traps; the sheet says the referee decides.

## Reference (ספר עזר)

Web pages for reading on screen (they also print), in `ref/`, built by `reference.py`:

- `creation.html` (chapter 1, pp. 6-12): the twelve steps of character creation, abilities and the bonus table, class
  requirements, adjusting scores, hit dice, money, armor class, attack rolls and saving throws, Intelligence and
  languages, Charisma, alignment, name and background, heights and weights, and experience bonuses.
- `classes.html`: all eight classes at a glance, and how to read the tables.
- One page per class (fighter, cleric with the druid, magic-user, thief, dwarf, elf, halfling, mystic): requirements,
  experience table with hit dice, THAC0 and spells per day (demihuman attack ranks included), saving throws,
  special abilities, and the class's own tables (turn undead, thief skills, mystic abilities, traveling fighters).
- `equipment.html`: money, weapons (Hebrew edition's note letters, with the legend), ammunition, armor,
  adventuring gear, riding animals and land gear, ships, encumbrance and movement.
- `weapons-armor.html` (chapter 4, pp. 63-68): the Weapon Special Effects Table (עילפון, הימום, עיכוב, סיבוך,
  האטה), every weapon description in Hebrew alphabetical order (`#w-bola`, `#w-lance` …), nets with the net size
  table, polearms and their kinds, shield weapons with the breakage roll, using a one-handed weapon with two hands,
  armor descriptions (`#a-chain` …), suit armor, and barding (the barding and barding encumbrance tables, barding
  for other creatures). Weapon and armor names on `equipment.html` link to their descriptions.
  The Hebrew edition's griffon barding example prints the cost as 200 gp; it is 400 × 5 = 2,000 gp (English
  p. 67), and the page shows 2,000. Mounts' movement is feet / 3 like the rest of the site (riding horse 80 m
  (27 m)), where the Hebrew barding table rounds the round speed to 25 m. The misprint is also noted on the page,
  under the example.
- `spells-cleric.html` (56), `spells-druid.html` (28), `spells-magic-user.html` (117): every spell by level with
  range, duration, effect (the book's "Effect" line, "השפעה" in the Hebrew edition), a reversible mark, and a Hebrew
  description of what the spell does at the table: saving throws, damage and its cap, what changes with level, limits
  and exceptions, the reversed form in its own paragraph, and the spell's tables where the book has one (teleport,
  contact outer plane, holy word, confusion, charm duration, maze, prismatic wall, reincarnation, weather control,
  pass plant, symbol, meteor swarm, dance, polymorph any object). A contents block at the top lists them all; each
  spell has its own anchor (`#s-fireball`).

- `monster-rules.html` (chapter 14 opening, pp. 152-156): what each line of a monster entry means (asterisks,
  sizes, number appearing in dungeon and lair, save-as letters, morale, treasure in parentheses), the description
  lines (monster type and rarity, diet words, terrain words, load, barding multiplier), abbreviated listings with
  the Hebrew edition's example, the special attacks (`#sa-energy-drain`, `#sa-swallow` …), special defenses, the
  monster types (`#mt-undead` …), and the Type of Human and NPC Reasons for Appearing checklists. Links go to the
  spells, conditions, morale, treasure and monsters it names.
- `monster-variants.html` (end of chapter 14, pp. 214-218): the eight ways to vary monsters with the book's
  examples, the Monster Intelligence Table, size modifiers with the gorgon example and the XP rule, age,
  environmental variations, monster spellcasters (shamans and wokani: rules, the Maximum Spellcaster Ability Table
  linked to the monsters, notes a-g, and the shaman and wokan spell lists linked to the spell pages), lycanthrope
  and undead spellcasters, and undead lieges and pawns: limits, procedure, the Undead Attempts to Control Other
  Undead Table, benefits to a liege, the War Machine factors for an undead army, turning pawns, duration of
  control and energy drainers. Interpretations and corrections: the control table is computed from its diagonal
  (3-5-7-9-11) and matches the English table; the Hebrew edition swaps the wight (נקזן) and wraith (רפא) rows of
  that table, the page follows the English book and the Hebrew text ("a spectre could control up to 12 wights")
  and says so; the Hebrew edition leaves out note [a] for the greater efreeti, the page has it; range of control
  is 40 km per Hit Die, as the Hebrew edition gives 24 miles.
- `campaign.html` (chapter 17, "ניהול מערכה", pp. 256-262): campaign tone and goals (campaign, strategic and
  tactical), character goals, designing the setting (the map in eight steps with the town sizes table, towns and
  cities with the list of trades, history, languages with the list of common languages, important NPCs, the forms of
  government, Immortals), adapting the game (classes, spells, monsters, optional rules), designing adventures (six
  steps, ten scenarios, sites, special monsters, planning), designing dungeons (types, random stocking, the Room
  Contents and Unguarded Treasure tables, traps, specials, wandering monsters) and running adventures (group size,
  mixing levels, the pre-game checklist, "be fair", the DM's roles, reactions, ending an adventure). The chapter is
  advice in prose, so the page keeps most of the Hebrew edition's text instead of summarising it (the owner asked for
  that). Corrections: the Hebrew Unguarded Treasure Table prints the silver column as "1ק6 + 100"; the English book
  has 1d6 × 100 and the page uses ×. The Hebrew edition leaves out the paragraph on announcing the treasure and
  working out experience while the players divide it (English p. 262); the page translates it and says so.
  Distances as the Hebrew edition gives them: 36 km and 12 km hexes, town walls 3-10 m.
- `planes.html` (chapter 18, "מישורי הקיום", pp. 263-265, data in `data/planes.py`): nearly the full text, not a
  summary: arrangement of the planes, interplanar adventures (time, gravity, vortexes and wormholes), the Ethereal
  Plane with its movement table, the elemental planes (components and survival tables), dominance and opposition,
  spell notes, the Astral Plane and the outer planes. Corrections to the Hebrew edition, from the English book: a
  wormhole adventure is vertical, not horizontal (the Hebrew swaps them twice); the root-like network of wormholes
  joins the elemental plane, not the Prime Plane; the Plane of Air has corrosive gas ("מאכל"; the Hebrew prints
  "אכיל", edible); on the Astral Plane the −5 save penalty against Immortal magic is for all mortals (the Hebrew says
  all Immortals). Distances as the Hebrew edition gives them (wormholes 15 km and longer, light 10 m, fly 40 m).
- `world.html` (Appendix 1, "עולם המשחק של מו״ד", pp. 268-290, data in `data/world.py`): nearly the full text of the
  Known World (feudalism; Karameikos, Ylaruam, Glantri, Alfheim, Rockhome, the northern kingdoms, the Five Shires,
  Thyatis, Alphatia, each with description, ruler, population, cities and adventure opportunities; eleven other
  areas), the Hollow World (its nature and eleven areas) and the sources list. The maps (pp. 270-288) are not
  reproduced. Names as the Hebrew edition writes them; it spells Thyatis both תיאטיס and תיאתיס, the page uses
  תיאטיס. Corrections from the English book: Minrothad's trade relations with Thyatis are cordial (the Hebrew says
  tense); the explorers who came back from the Hollow World did not publicize it (the Hebrew says they did); the
  Neathar language is the common tongue of the whole Hollow World (the Hebrew says it is not); Karameikos' Duke's
  Park is walled off. Thanegioth is about 1,600 km south (1,000 miles).
- `variant-rules.html` (chapter 19, "חוקים משתנים", pp. 266-267): ability scores and saving throws, death in the
  campaign, keeping characters alive, demihumans and mystics to level 36 with the Extended Experience Table (marks
  and notes) and the per-class guidelines, and nonlethal combat. The dwarf, elf, halfling and mystic pages and the
  unarmed combat section of `combat.html` link to it.
- `race-class.html` (Appendix 2, "המרה למשחק מו״ד מורחב", pp. 291-293, data in `data/adnd.py`): only the race
  and class part of the AD&D conversion appendix. AD&D separates race and class; the page has that difference, the
  conversion principle, the Optional Class Conversions (combination single classes, multiclass demihumans, dual-class
  humans, druids and paladins, gnomes) and the class/race rows of the Converting Characters Table with its notes.
  The book recommends these only for characters coming from AD&D; using them for new characters is the referee's
  house rule. Correction: the Hebrew note on AD&D spheres lists "לוחם" where the English has avenger; the page says
  נוקם. Interpretations (the "קריאה מוצעת" section, not from the book): the allowed combinations are the AD&D 2nd
  edition Player's Handbook ones in RC classes; level limits are the race's (dwarf 12, elf 10, halfling and gnome 8);
  after the limit the character earns the race's attack ranks at the race's XP amounts and attacks by them; saving
  throws use the race's table (as the book says for gnomes), the best table for multiclass; attacks by the class,
  the better class for multiclass; racial abilities stay, the elf's spells belong to the class; ability minimums and
  weapon/armor limits of both race and class apply. Hit point, level, armor and monster conversions are not on the site.
- `monsters.html`: all 187 entries of chapter 14 in Hebrew alphabetical order, with a contents block by letter.
  Each monster has its Hebrew page number, its combat statistics (a list for one kind, a table with one column per
  kind for several, at most four side by side) and a short Hebrew summary. Anchors use the English name
  (`#m-lycanthrope`, `#m-dragon-red`).

- `magic-items.html`: chapter 16's general rules and main table, then potions, scrolls (with the spell scroll
  levels), wands/staves/rods, rings and miscellaneous items: each group's rules, its 1d100 subtable as a compact list
  and a short Hebrew summary per item, with the class limitation and the Hebrew page (`#potions-healing`).
- `magic-weapons.html`: the simple Magical Weapon Generation Table (levels 1-10), then armor and shields, missile
  weapons and missiles, swords (intelligence, alignment, will power, primary and extraordinary powers),
  miscellaneous weapons, and the additional modifiers (opponents and talents). Armor powers, missile talents and
  weapon talents have summaries and anchors (`#wt-flaming`).
- `magic-making.html` (pp. 249-255): artifacts (rules, the Artifacts Table, the Mask of Bachraeus), making
  magical items (requirements, chance of success), magical armor and weapons and miscellaneous items (rules, the
  book's cost summaries and worked examples), magical constructs, huge magical items (buildings and vessels), spell
  research, and experience for all of these. Arithmetic is shown left to right (`⟦…⟧` in `data/enchanting.py`).
- `treasure.html` (chapter 16, pp. 224-228 and 249-250): dividing and choosing treasure, the random treasure
  checklist and the rocs example, the treasure types tables (in lairs A-O, carried P-V; each type has an anchor,
  `#tt-H`, and the treasure types on `monsters.html` link to it), average values, coins, gems (values, variable
  size and quality, damaged gems), jewelry (values, types and definitions), special treasure, and cashing treasure.
- `experience.html` (chapter 10, pp. 127-131): the five ways to gain XP, the Experience Points for Monsters
  table and the asterisk rules, XP for treasure and for selling magical items, rate of gain, maximum hit points,
  paths to Immortality, and creating high-level characters (the twelve steps, magical item prices).
- `mastery.html` (chapter 5, pp. 75-81): weapon choices by level, levels of mastery and attack bonuses, training
  time, cost and chance of success, the whole Weapons Mastery Table (every weapon at the five levels: range,
  damage, defense, special effects), the special effects and the three special effects tables, other polearms,
  the despair effect, weapon-using monsters and retroactive mastery.
- `skills.html` (chapter 5, pp. 81-86): skill slots, skill rolls, improving and learning skills, the sample skills
  by ability, a short description of every skill, the optional language rule, vessel types, and the DM's rules
  (modifiers, time, using skills together and against each other).
- `movement.html` (chapter 6, pp. 87-90): game time, distances and maps, movement rates and encumbrance,
  overland movement (terrain effects, km per day by terrain and mount, resting, getting lost, food), swimming and
  drowning, ships and aerial travel, and the optional water movement (weather) table.
- Roll buttons: every roll table on the reference pages (one die roll in the first header, the first column
  covering every result once) has a "גלגול" button above it that rolls and marks the row: encounters, reactions,
  magic items and their subtables, treasure, NPC tables, spells such as Confusion and Reincarnation, and Gazetteer
  tables (`reference.roll_die()`).
- `npcs.html` (chapter 11, pp. 132-133): retainers (hiring step by step, the Retainer Reaction Table, morale,
  treasure and experience), the Mercenaries Table by race, and specialists with their monthly pay and skills.
- `strongholds.html` (chapter 12, pp. 134-139): who may build a stronghold and how, by class; independent
  strongholds and the Ruler Reactions Table; noble and royal titles and forms of address; the construction process
  (clearing the area, plans, costs, time, engineers); the Fortifications Table with finishing details, footnotes
  and notes on each detail; stronghold retainers by class; the stronghold staff (servitors, peasants, the advisors
  and officials with pay and who they answer to, squires and ladies-in-waiting); and after the stronghold is built.
  The dominion rules that follow (pp. 139-142) are on the dominion sheet.
- `procedures.html` (chapter 13, pp. 143-151, for players as much as for the referee): ability checks, climbing,
  doors and secret doors, listening, how thief abilities are rolled; the special conditions (blindness, deafness,
  invisible foes, paralysis, prone, sleep, stunning) with a summary table, starvation and dehydration; haste and
  other speed effects, charm person and the Duration of Charm Table, anti-magic, damage to magical items; aging and
  maximum ages, alignment changes, creating, retiring and transferring characters, the magic-user's first spells
  and lost spell books; demihuman clan relics; and the DM's advice (arguments, clues, mapping, records). Each
  condition has an anchor (`#c-paralysis`) and a search row.
- `encounters.html` (chapter 7, pp. 91-101): the encounter, game turn and game day checklists, chance of encounter,
  surprise and encounter distances, monster reactions, the dungeon tables (levels 1-10), the wilderness table with
  subtables 1-9 (each monster linked to its entry on `monsters.html`), castle encounters and reactions, city
  encounters, evasion and pursuit (with ships), and balancing encounters.
- `combat.html` (chapter 8, pp. 102-115): the round and combat sequence, initiative, morale, movement, combat
  maneuvers, the attack roll checklist and modifiers, the attack roll tables for characters and monsters (AC 19 to
  −20, computed from the book's rule), missile fire and cover, magic and saving throws, two-weapon combat, striking
  and wrestling with their mastery tables, and aerial, naval and underwater combat. Siege combat links to
  `siege.html`.
- `war-machine.html` (chapter 9, pp. 117-122): the War Machine rules for players and referee: how it works, the
  five factors of the basic force rating with their formulas, troop class, the battle rating statements with the
  book's elf-prince example, quick battle ratings, dividing a force, every battle modifier (troop ratio, morale,
  environment, terrain, defender, immunities, fatigue), the Combat Results Table and applying it, simple sieges,
  the optional rules (Tactics Table, mercy, character actions: information, surprise, leader loss, PC heroics),
  other notes (PCs in battle, spells and charges, XP, staff of health, rod of victory), troop movement with the
  Forced Marches Table and maneuvering, and the order of events. The army sheet does the arithmetic.
- `siege.html` (pp. 72-74, 115-116, 120, 122-126): siege weapons and miscellaneous siege equipment with their tables
  and descriptions (the Hebrew edition's metric ranges, sizes and per-30-cm costs), pitch shot, siege specialists,
  structural damage (attack and target kinds, the Special Attacks Checklist, special damage types), fire and fire
  fighting, the War Machine's simple siege rules, and the Siege Machine: attacker and defender options, preparations,
  order of events, results by tactic, casualties, BR bonuses of siege equipment, ammunition, payroll and sustenance
  with the Clerics and the Create Food Spell Table, concealed information, special squads, field construction,
  post-siege damage and attacks on part of a fortification. Linked from `equipment.html`, `combat.html` and the
  army sheet. The book prints 215 for a 12th level cleric's maximum on the create food table (2 × 108 = 216); the
  page keeps 215 and notes it.

Data: `data/tables.py` (classes), `data/equipment.py` (chapter 4 and p. 88), `data/spells.py` (lists, range,
duration) and `data/spell_notes.py` (effect line and description, as `(effect, [paragraphs and tables])`).

About the spell descriptions: they are written for this project from the English descriptions, using the Hebrew
edition's terms; they cover what is needed at the table, but the book still wins. They are not the Hebrew edition's
text. Saving throws are vs. spells unless named. Outdoor yards are written as metres, as the Hebrew edition does
(pass plant, earthquake); the Hebrew weather control says 80 m where the book has 240 yards, and the page keeps
240 m. Areas and volumes follow the same feet / 3 rule (1,200 square feet → about 130 m², a 20' cube → 7×7×7 m).
Control temperature changes the air by up to 50 °F in the English book; the Hebrew edition says 10 °C, which reads
50 °F as a temperature rather than a change, so the page gives about 28 °C. The magic-user's hold person has
"1 turn per level" in its heading and nine turns in its text; the page keeps the heading and notes the text.
The gate's duration is 1d10 × 10 turns, or one turn to an outer plane (the old list cell said only "1d10"). Where the Hebrew edition has no term the summaries use plain Hebrew
("סימולקרום", "יציר (קונסטרוקט)"). Armor classes of created walls drop the book's second number in brackets. Pages are screen-first, with a
contents sidebar; tables wider than a phone scroll inside their own box.
A sun/moon button in the sidebar switches between a light and a dark background; the choice is kept in
`localStorage` (`rc-sheets:theme`), applies to every page and to the desk around the sheets, and falls back to the
system setting.

Decisions and corrections (worth telling the referee):
- Weapon ranges use the Hebrew edition's own metres (long bow 25/45/70). Exception: the Hebrew bola reads 5/15/20;
  the English 20/40/60' is the spear's range, so the page uses the spear's 7/15/20.
- The Hebrew net note converts badly (1 sp per m², a 2×2 m net at 3.6 gp); the page says a medium 2×2 m net costs
  3.6 gp and 36 cn, about 1 gp and 10 cn per m². Rafts: the Hebrew 1 gp per m² and 6×6 m sections are fixed to
  100 gp per 3×3 m section (the book's 1 gp per square foot, 10'×10').
- Encounter speeds are feet / 3 (13, 10, 7, 3, 2 m per round); the Hebrew table prints 15 and 5 for some rows while
  its text says 13.
- Elf hit points at 10th level: +2 (Hebrew summary and English class details), not the +1 of the English summary.
- War Machine: in the Hebrew edition's "dividing a force" example the elves are printed as BR 38; the English
  book has 83, which the page uses. Tactics results C1-C3 and C-1 are read as percentage points added to or taken
  from the Combat Results Table casualties (20% becomes 30% with C1), never below 0. The Hebrew Tactics Table prints
  the same cells as the English one, mirrored: in each cell the right-hand result is side A's. The Hebrew text
  still says the left-hand result is side A's (copied from the English), which with its mirrored table would give
  each side the other's result (withdrawing against Attack+ would earn +20 instead of C3). The page follows the
  English book and says so under the table. Distances: the 24-mile
  hex is 36 km, contact range 1.6 km (8 km with 5,000 troops), a terrain unit without a map 1.6 km.
- The druid's tables equal the cleric's from 9th level, so the druid is a section of the cleric page.
- Monsters: numbers from the English book, names and terms from the Hebrew edition; movement in metres (feet / 3,
  rounded). Summaries are written for this project, like the spell summaries. Where the English book is missing a
  number the Hebrew edition's is used: gargantuan gargoyle AC 1 and ML 11, mountain giant IN 11, every kind of men
  IN 11 (English gives it only for dervishes), manticore AC 4, revener ML 11 (the Hebrew AC 4 is kept as the
  English −4), druj ML 11, wraith ML 11. English printed page 196 is blank in the scan, so the Neanderthal,
  nekrozon and nightshades come from the Hebrew edition (pp. 157, 196, 206). The medium pterosaur's move is fixed
  from 240' (120') to 240' (80'). The elf's XP of 6 is kept as printed in both editions.
- Magical items: numbers from the English book, names from the Hebrew subtables (pp. 228-231). The Hebrew edition
  sorts each group's descriptions alphabetically, so its description pages differ from the English ones; the
  pages shown are the Hebrew ones. Its sword table swaps the rolls of clairaudience and clairvoyance (01-10/11-20);
  the page follows the English. The wand subtable marks every wand (ק), magic-user only, while the text says a
  wand is for a magic-user or an elf; the page keeps the table's mark and says so in the wand rules. The Hebrew
  descriptions head the delusion ring "תעתוע"; the page uses the subtable's "הזיות".
- Making magical items: the book's own examples disagree with its rules in a few places, and the page says so.
  The shield +2 with charm person costs 4,000 gp in the book, without the 5× permanency cost that the dryad example
  and the cost summary add (9,000 gp by the summary; the referee decides). The crystal ball's ESP chance is
  printed 72%; the formula gives 70%. The English wand of polymorph others takes "31 days"; one week plus 14 is 21,
  as the Hebrew edition prints. The dryad sword's 25.2 extra days come out as 32 days in the book, though rounding up
  gives 33. A nonrechargeable item is −20% of the initial enchantment cost in the text, of the total cost in the
  summary box; both are shown. The chain mail's 5,333 gp is not rounded up to tens as the rule says. The minimum
  armor cost (3,000 gp) is applied after multiplying by the bonuses, as in the shield example. The Hebrew
  artifacts table calls the handicap "מגבלה" and the text "נכות"; the page shows "מגבלה (נכות)". The bronze golem
  keeps the monsters chapter's name "גולם ברונזה" (the making text says "ארד"). The 20' cube of dispel magic is 7 m,
  as in the Hebrew edition. XP for spell research is allowed but the book gives no amount.
- Encounters: the Hebrew edition sorts every wilderness subtable alphabetically in Hebrew, so its d12 rolls differ
  from the English book's (same odds); the page keeps the English order. The city subtable has no numbers, so it
  keeps the Hebrew edition's own order. The Hebrew wilderness table reads "חיה" for roll 8 in the barren column;
  the page follows the English Dragon. Its castle subtable sorts the demihumans as elf, dwarf, halfling; the page
  follows the English (1-2 dwarf 12th, 3-4 elf 10th, 5-6 halfling 8th). Scouts lower the evasion chance by 15% in
  the table and 10% in the text; the page shows the table's number and says so. Ship speeds and the closing rate
  are in metres (30' a round = 10 m), outdoor yards as metres, as the Hebrew edition does. "Dervish" is shown as
  the subtable's "בדואי"; merchant and trader are both "סוחר" in the Hebrew edition.
- Combat: the attack roll tables are generated from the rule on p. 105 (20 and 30 hold for five steps, 2 for raw
  2 to −2, then 1, then extra damage with † or *, 10† holding for five steps), checked against the printed
  tables. The demihuman attack ranks use the Hebrew letters (א–מ). Encounter, wrestling and naval distances
  are feet / 3.
- Character creation: the height and weight table is the Hebrew edition's own metric one (metres, weights in
  coins). The druid's experience bonus is the cleric's (Wisdom), as in the English table. The druid's maximum is
  30th level, reached only after the special challenge (Hebrew p. 12).
- Weapon mastery: the table's numbers are from the English book's page images; weapon names are the equipment
  page's (the Hebrew mastery table sometimes uses others: גרזן קרב, פטיש מלחמה, תלת קלשון). Ranges are feet / 3
  rounded, 5' = 1.5 m; the Hebrew mastery table rounds a few differently (35' as 11 m). The book marks some damage
  values with ✱ (the legend's "melee weapon, may be thrown") without saying what it means there; the page keeps
  the mark and says so (ask the referee). Typos fixed: tusked shield and normal sword encumbrance printed in gp
  (275, 60) are cn. Whip and net costs are per 30 cm and about per m². In the Hebrew edition's other-polearm list
  the bill and gisarme are כילף and מנקור.
- General skills: English printed page 84 is blank in the scan, so Hunting to Persuasion are summarised from the
  Hebrew edition (pp. 83-85). The Hebrew term is "מיומנויות כלליות"; the combat and encounter pages now use it.
  Skill penalties are written as the book does, "+1" to the roll is worse (roll under the ability).
- Treasure: numbers from the English book's page images, gem, jewelry and special treasure names from the Hebrew
  edition (brooch is its "פריפה"). The book prints each treasure table in two parts and merges rows ("L,N,O",
  "J,K"); the page shows every letter on its own row. Special treasure prices are per square metre as in the
  Hebrew edition (the English book: square yard).
- Experience: the Hebrew edition says a human's maximum hit points come from eight Hit Dice; the English book
  (and its own table) says nine, and the page says nine. The book gives the mystic fighter hit points and a
  maximum of 113, but the mystic's class table rolls 1d6 (+2 a level after 9th), which gives 95; the page shows
  both (ask the referee). Rods are "קנה" as on the magical items page (the chapter 10 price table says "שרביט").
- Movement: travel distances are the English miles × 1.6, rounded to 5 km. The Hebrew table gives the ox 10 and
  5 km a day in mountains and desert; the English 8 and 6 miles make 15 and 10 km, and the page uses those. The
  overland rule is written as "the speed in metres a turn is about the km a day in open terrain" (40 m → 40 km).
  The English loaded-on-foot rows of the travel table do not match its own speed ÷ 5 rule; the page keeps the
  table. Flying travel is 120 km (mount) and 190 km (fast flyer) a day.
- NPCs: the Hebrew edition calls a retainer "מלווה" (and also "שכיר") and a mercenary "שכיר חרב"; the page uses
  both as it does. The mercenaries table is read from the English page image (– = not available for that race).
- Strongholds: the Fortifications Table is read from the English page image, with the Hebrew edition's names.
  Sizes are feet / 3. The Hebrew table writes the buildings' 120' of walls as 120 m for the stone building (40 m for
  wood), the wooden wall's BR bonus per 3 m instead of 7 m (20'), the exterior door 2 × 2.5 m instead of 2 × 1.5;
  the page uses 40 m, 7 m and 2 × 1.5. The book gives the keep as 60' a side and 80' high in the text but
  80' × 60' × 60' in the table; the page shows the table and notes the text. The map hex is the Hebrew edition's
  12 km and patrols reach 40 km. Staff titles are the dominion sheet's.
- DM procedures: both editions print the starvation table's movement for 75%-99% hit points lost as ×3/4, after
  ×3/4 and ×1/2; the page shows ×1/4 and says so (the referee decides). Distances are feet / 3: falling 1d6 per
  3 m, a secret door search covers 3 × 3 m a turn (the Hebrew edition says "3 square metres"), the relic's turning
  range is 120 m and drops 1.5 m a use, the lightship and the moonlight fabric fly 120 m a turn (the Hebrew
  edition says a round; the English book says a turn). The Hebrew edition turns the relic oils' ounces into grams
  at 2 g an ounce; the page says ounces (about 28 g). Cure serious wounds keeps the spell list's "ריפוי פצעים
  קשים", thief abilities the thief page's names.
- Ships list rowing and sailing speeds in separate columns, in the Hebrew edition's km per day.

## Filling in before printing

On screen, the character name, player name, alignment, the six ability scores and the description
(age, hair, eyes, height, weight) and the experience adjustment (התאמת נק״נ, e.g. 10%, from a high prime
requisite) can be typed in, and the portrait box
takes an uploaded image. The ability bonus is filled in from the score (Rules Cyclopedia p. 9).
The character name is copied to the name line at the top of every later page.
Everything else stays blank for pencil. What is typed is saved in the browser's local storage, per sheet,
and "ניקוי הדף" clears it.

## Files

- `make_sheets.py` builds `sheets/*.html`, then calls `reference.py`, which builds `index.html`, `ref/*.html` and
  `search-index.js`. Run `python make_sheets.py` after any change.
- `search.js` is the search box script, inlined into every reference page.
- `wizard.js` is the character creation wizard, inlined into `ref/character-wizard.html` with `window.WZ_DATA`.
- `treasureroll.js` is the treasure roller, inlined into `ref/treasure-roller.html` with `window.TR_DATA`.
- `encounterroll.js` is the encounter roller, inlined into `ref/encounter-roller.html` with `window.ER_DATA`.
- `calendar.js` is the Known World calendar, inlined into `ref/calendar.html` with `window.CAL_DATA`.
- `offline.py` writes `sw.js` (the offline service worker, generated last; don't edit it), `manifest.webmanifest`,
  the script that registers the worker and the icon and startup image tags in every page's `<head>`.
  `tools/make_icons.py` makes `icons/*.png` (from the cover; the favicon is our א) and `icons/splash/*.jpg`.
- `seo.py` writes the noindex, description and Open Graph tags and the optional analytics tag.
- `data/tables.py` holds XP, hit dice, THAC0, saving throws, spells per day, turn undead and thief abilities,
  transcribed from the book (page numbers in the comments).
- `data/war_machine.py` holds the War Machine (pp. 117-122); the tables the army sheet uses stay in `rulers.py`.
- `data/siege.py` holds the siege chapters (pp. 72-74, 115-116, 120, 122-126) as tables and (term, text) rows.
- `data/weapons_armor.py` holds the chapter 4 descriptions (pp. 63-68) as (id, term, text) rows and small tables.
- `data/variant_rules.py` holds chapter 19 (pp. 266-267).
- `data/monster_variants.py` holds the end of chapter 14 (pp. 214-218).
- `data/monster_rules.py` holds the chapter 14 opening (pp. 152-156) as (term, text) rows; «label|key» marks a link.
- `data/monsters.py` holds the monsters: Hebrew and English names, pages, statistics per kind and the summary.
- `data/magic_items.py` holds chapter 16: main table, subtables with summaries, and the weapon and armor tables.
- `data/enchanting.py` holds artifacts and the making rules (pp. 249-255) as (term, text) rows, cost summaries and
  examples.
- `data/mastery.py` holds chapter 5 (weapon mastery rules and table, special effects, general skills).
- `data/treasure.py` and `data/experience.py` hold the rest of chapter 16 (treasure types, gems, jewelry, special
  treasure, cashing) and chapter 10 (experience).
- `data/movement.py` and `data/npcs.py` hold chapters 6 (time, travel, terrain, water) and 11 (retainers,
  mercenaries, specialists).
- `data/strongholds.py` holds chapter 12 up to p. 139 (authorities, titles, Fortifications Table, retainers,
  staff).
- `data/procedures.py` holds chapter 13 (checks, conditions, starvation, magic, the character over time, relics,
  running the game).
- `data/creation.py` holds chapter 1 (steps, ability tables, alignment, heights and weights, experience bonuses).
- `data/encounters.py` and `data/combat.py` hold chapters 7 and 8 (tables, checklists and rules as (term, text)
  rows).
- `data/gaz_karameikos.py`, `data/gaz_ylaruam.py`, `data/gaz_glantri.py`, `data/gaz_ierendi.py`, `data/gaz_alfheim.py`, `data/gaz_rockhome.py`, `data/gaz_northern.py`, `data/gaz_shires.py`, `data/gaz_minrothad.py`, `data/gaz_thar.py`, `data/gaz_darokin.py`, `data/gaz_ethengar.py` and `data/gaz_shadow_elves.py` hold the GAZ1 to GAZ13 summaries in the prose block format of
  `data/world.py`.
- `data/spells.py` holds the cleric and magic-user spell lists with Hebrew names, range and duration.
- `sheet.js` is the fill-in script (fields, ability bonus, portrait upload). It is inlined into every sheet.
- `sheet.css` is the stylesheet of the Basic Fantasy Hebrew sheets (`bfrpg/printable-sheets`), with a few additions at the end.

## Translation

Hebrew terms follow the Hebrew edition of the Rules Cyclopedia ("אוגדן הכללים"): spell names, saving throws,
thief abilities, undead names, attack ranks (ג–מ) and weapon mastery ("שליטה בנשק").
Distances follow that edition too: feet / 3 in meters (120' = 40 m), except 10' = 3 m.
The Hebrew edition's cleric list misprints Create Water as "עצירת מים"; the sheet uses "יצירת מים" from the spell's own heading.

THAC0 is the "Armor Class 0" column of the book's Attack Rolls Table (p. 106). Page 1 has a row of boxes for
armor class −5 to 9 that the player fills in by hand, THAC0 under 0; the how-to note reminds that the book holds
20 for five armor classes before 21.
