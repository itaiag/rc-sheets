# rc-sheets — notes for AI assistants

Printable Hebrew A4 sheets for the D&D **Rules Cyclopedia** (TSR 1071, 1991; Hebrew edition "אוגדן הכללים"),
published at **https://itaiag.github.io/rc-sheets/** from the `main` branch root (GitHub Pages, `.nojekyll`).
Read `README.md` for what exists. This file is how the work is done, so a new session can continue it.

## The people
- The owner (Itai) writes to you in English; everything on the sheets is in **Hebrew**. Code, comments, commit
  messages and this file are in English.
- The owner does not know these rules well. A referee (שופט) in his group plays them and sends requests in Hebrew.
  When a request is rules-heavy, read the rules, decide the sensible reading, build it, and then **list the
  interpretations you made** so the owner can pass them to the referee. Don't stop to ask about every detail.
- The site is for the **whole group, players as well as the referee**. Write pages so a player can use them at the
  table (what my character can do, how far we get, what it costs), and don't pitch features or summaries as
  "for the referee" only. Interpretations still go to the referee, because he rules on them. The tools are split by
  who mainly uses them (the owner's choice): "כלים למנחה" (`TOOLS`) and "כלים לשחקן" (`PLAYER_TOOLS`); put a new
  tool in the folder of its main user only, not in its book chapter (the owner wants tools only in the tools folders).
- Design taste: restrained and editorial — paper, ink, thin rules, one accent colour (`#7b2a1c`). No gradients,
  rounded "cards", pills, emoji or glow. He called the earlier rounded-card index "too much like vibe coding".
- Scope: do what was asked. Fill-in fields were added only to the RC sheets on purpose ("no need for the other
  projects at this stage"); on character sheets only name, player, alignment, the description (age, hair, eyes, height, weight), the XP adjustment (התאמת נק״נ), abilities
  (+ auto bonus), the hit point counting mode (`data-choice`) and the portrait are editable, because everything else changes during play and is written in pencil.

## Sources — the books
Both PDFs sit in the repo root, **git-ignored** (copyrighted; never commit them):
- `אוגדן-הכללים.pdf` — Hebrew edition. Original: `G:\My Drive\Books\RPG\Dungeons & Dragons BECMI Edition\אוגדן הכללים.pdf`.
  PDF index = printed page number (e.g. War Machine 117–120, dominion 138–142).
- `Rules-Cyclopedia.pdf` — English original (archive.org copy). Page index is close to the printed number; check.

Use `tools/book.py` (`find`, `page`, `image`; usage in its docstring). It also opens the Gazetteers in the owner's
Drive folder as `gaz1` … `gaz14` (GAZ10 has no text layer); their text layer is garbled OCR, so read them as rendered images
(`image gaz1 <page> 1.8`; PDF index = printed page). **The Hebrew PDF is reversed OCR**: the
script flips lines back, which reverses digits/Latin inside them, and OCR mixes ם/ס, ו/ן, ה/ח. So:
take **numbers and tables from the English book** (or from a rendered page image of the Hebrew book — use
`image` and look at the PNG), and take **wording from the Hebrew book**. Every table in `data/` and `rulers.py`
carries a page number comment; keep doing that.

When the RC has nothing on a subject (the Known World calendar, moon, holidays), other sources may be used:
the Gazetteers and other official Mystara books first, then fan pages that quote them (Vaults of Pandius, fan
wikis). Then: say on the page and in `README.md` that it is not from the RC and name the source; translate what the
source says and invent nothing (a festival with only a name stays a name); list where sources disagree; and give
house rules (like the land weather table) as "ours". Fandom wikis refuse the web-fetch agent (HTTP 402) — read them
in the built-in browser.

## Terminology (the owner cares about this)
1. Hebrew Rules Cyclopedia wording wins, even where it differs from the Basic Fantasy (BFRPG) Hebrew glossary.
2. Only when the Hebrew RC has no term: BFRPG glossaries in `C:\Users\itaiag\git\node\bfrpg\translator\glossary-*.json`,
   the BFRPG Hebrew book `bfrpg\he\*.qmd`, then the campaign vault `C:\Users\itaiag\git\obsidian\snw-campaign\Spells`.
3. When the Hebrew edition is wrong or missing something, fix it and say so in `README.md` (examples there:
   "יצירת מים" misprint, the missing "בריא" confidence band).
4. Distances: feet / 3 in metres (120' → 40 m), 10' → 3 m, 100' → 30 m — as the Hebrew edition does.
Dice are written Hebrew style: `2ק6`, `1ק8+2`.

## Layout and files
| File | Role |
|---|---|
| `make_sheets.py` | Builds `sheets/*.html` (one character sheet per class, `CLASSES`; demihumans' attack ranks via `demi_levels()`), then calls `reference.write_pages(character_rows, ruler_rows)`. Run after any change. |
| `data/tables.py`, `data/spells.py` | Transcribed class tables and spell lists (with page numbers). |
| `rulers.py` / `rulers.js` / `rulers.css` | Dominion and army sheets: HTML builder, live calculations, styles. `write_pages()` returns the index rows. |
| `reference.py` | Builds the home page `index.html`, the web reference `ref/*.html` (classes, spells, equipment) and `search-index.js`. `MENU` is the sidebar in book chapter order; `home_sections()` the home page; `search_index()` the search rows. Screen-first pages with their own inline CSS, not A4 sheets. |
| `search.js` | Client-side search over `window.RC_INDEX` (normalised Hebrew substring match), inlined into every reference page. |
| `data/equipment.py` | Equipment tables (ch. 4) and the movement/encumbrance table, with page numbers. |
| `data/monster_rules.py` | Chapter 14 opening, pp. 152-156: `STATS`, `DESCRIPTION`, `TERRAIN`, `ATTACKS`/`DEFENSES`/`TYPES` `(id, name, text)`, human NPC checklists. `«label\|key»` links via `reference.MONSTER_RULE_LINKS` (or `m:English` for a monster). Shown on `ref/monster-rules.html` (anchors `#sa-`, `#sd-`, `#mt-`). |
| `data/monster_variants.py` | End of chapter 14, pp. 214-218: `WAYS` to vary monsters, `INTELLIGENCE_TABLE`, size (`SIZE_TABLE`, `GORGON`), age, environment, `SPELLCASTER_TABLE` (English monster key, Hebrew, shaman cleric/druid level, wokan `W`/`M` level, note letters), `SHAMAN_SPELLS`/`WOKAN_SPELLS` (English names from `data/spells.py`), undead lieges and pawns (`reference.control_cell()` computes the control table). Shown on `ref/monster-variants.html`. |
| `data/campaign.py` | Chapter 17, Campaigning ("ניהול מערכה"), pp. 256-262: mostly full Hebrew paragraphs (lists of strings) and `(term, text)` rows: tone, goals, map steps, `TOWN_SIZES`, `BUSINESSES`, `COMMON_LANGUAGES`, `GOVERNMENTS`, `SCENARIOS`, `ROOM_CONTENTS`, `UNGUARDED`, `TRAPS`, `SPECIALS`, `CHECKLIST`. «label\|key» links via `reference.CAMPAIGN_LINKS`. Shown on `ref/campaign.html`. |
| `data/planes.py`, `data/world.py` | Chapter 18, The Planes of Existence (pp. 263-265), and Appendix 1, The D&D Game World (the Known World and the Hollow World, pp. 268-290): nearly the full Hebrew text, not summaries. `SECTIONS = [(id, title, blocks)]`, blocks rendered by `reference.prose()` (paragraph str, `("h3", id, title)`, `("rules", rows)` where an empty term continues the entry above, `("table", head, rows)`, `("bullets", items)`, `("note", text)`, `("en", name)`). «label\|key» links via `reference.PROSE_LINKS`: `m:` monster, `smu:`/`scl:`/`sdr:` spell by English name, `i:`/`w:` magic item anchor. Shown on `ref/planes.html` and `ref/world.html`; headings become search rows (`prose_rows()`). |
| `data/variant_rules.py` | Chapter 19, Variant Rules ("חוקים משתנים"), pp. 266-267: ability saves, death, keeping alive, `DWARF_XP`/`ELF_XP`/`HALFLING_XP`/`MYSTIC_XP` (levels 1-36) with `MARKS` and `MARK_NOTES`, `CLASS_RULES`, nonlethal combat. Shown on `ref/variant-rules.html`. |
| `data/monsters.py` | Chapter 14: `M = [(English, Hebrew, English page, Hebrew page, kinds, summary)]`, kinds `(en, he, "AC \| HD \| MV \| … \| XP")` with Hebrew values (MV in feet, converted when rendered). Shown on `ref/monsters.html`. |
| `data/magic_items.py` | Chapter 16: `MAIN`, `GROUPS` (potions, scrolls, wands, rings, misc: `(roll, English, Hebrew, class code, Hebrew page, summary)`), armor/weapon roll tables, armor powers, talents, sword powers. Shown on `ref/magic-items.html` and `ref/magic-weapons.html`. The Hebrew edition sorts descriptions alphabetically, so Hebrew pages differ from English ones. |
| `data/enchanting.py` | Chapter 16, pp. 249-255: artifacts and the making rules as `(term, text)` rows (a list as text = bullets), cost summaries and worked examples; text between ⟦ ⟧ is arithmetic shown left to right (`reference.rich()`). Shown on `ref/magic-making.html`. |
| `data/weapons_armor.py` | Chapter 4, pp. 63-68: `EFFECTS` (Weapon Special Effects Table), `WEAPONS` `(id, Hebrew, English, text, names in equipment.WEAPONS)`, nets, polearms, shield weapons, two-handed use, `ARMOR_KINDS`, `SUIT`, `BARDING`. Shown on `ref/weapons-armor.html`; the equipment tables link to `#w-<id>` and `#a-<id>`. |
| `data/siege.py` | Siege equipment (pp. 72-74), siege combat (pp. 115-116) and the Siege Machine (pp. 122-126): `WEAPONS` (one row with cost, AC, hp, crew, metric range, damage, BR+, ammo/week), `EQUIPMENT`, `SPECIAL`, `FIRE`, `ORDER`, `RESULTS`, `ACCOUNTING`, `CREATE_FOOD`. «label\|key» links via `reference.SIEGE_LINKS`. Shown on `ref/siege.html`. |
| `data/movement.py` | Chapter 6, pp. 87-90: time, distance, overland (terrain effects, `TRAVEL` in English miles per day, converted by `reference.km()`), swimming, ships, the water weather table. Shown on `ref/movement.html`. |
| `data/npcs.py` | Chapter 11, pp. 132-133: retainers (hiring steps, reaction table), `MERCENARIES` (gp/month by race, None = not available), `SPECIALISTS`. Shown on `ref/npcs.html`. Retainer = מלווה, mercenary = שכיר חרב. |
| `data/strongholds.py` | Chapter 12, pp. 134-139: authorities by class, `REACTIONS` (Ruler Reactions Table), titles and forms of address, construction, `FORTIFICATIONS` `(name, cost, AC, hp, BR+, description)` and `FINISHING`, retainers, `ADVISORS` (staff with pay and superior). Shown on `ref/strongholds.html`; the dominion rules are `rulers.py`. `reference.dims()` keeps sizes like `7 × 1.5 × 30` in written order. |
| `data/procedures.py` | Chapter 13, pp. 143-151: ability checks, climbing, doors, listening, thief rolls, `CONDITIONS` `(id, name, bullets)` and a summary, starvation tables, haste, charm (duration table), anti-magic, item damage, aging, alignment, relics, running the game. Shown on `ref/procedures.html` (anchors `#c-<id>`). |
| `data/creation.py` | Chapter 1, pp. 6-12: creation steps, ability, language, Charisma, height/weight and experience-bonus tables, alignment and background as `(term, text)` rows. Shown on `ref/creation.html`. |
| `data/mastery.py` | Chapter 5, pp. 75-86: weapon mastery rules, `GROUPS` (the Weapons Mastery Table: `(English, Hebrew, P, tags, cost, enc, 5 rows of (range in feet, damage, defense, effects))`), special effects and their tables, and `SKILLS` `(English, Hebrew, abilities, summary)`. Shown on `ref/mastery.html` and `ref/skills.html`. |
| `data/treasure.py` | Chapter 16, pp. 224-228, 249-250: dividing, choosing (checklist, example), `LAIR`/`CARRIED` treasure types `{letter: ([5 coins], [gems, jewelry, special, magic])}` with `(chance, amount)` or None, averages, coins, gems, jewelry, special treasure, cashing. Shown on `ref/treasure.html` (rows `#tt-A`, linked from the monsters' treasure types). |
| `data/experience.py` | Chapter 10, pp. 127-131: the five ways, monster XP steps and `XP_TABLE` `(HD, base, bonus per asterisk)`, treasure, exceptional actions, rate, maximum hit points, Immortality paths, high-level characters and magical item prices. Shown on `ref/experience.html`. |
| `data/encounters.py` | Chapter 7, pp. 91-101: checklists, surprise, distances, reactions, dungeon and wilderness tables (English roll order), castle and city subtables, evasion, balancing. Monsters are English keys; `NAMES` maps them to (chapter 14 entry or class page, Hebrew). Shown on `ref/encounters.html`. |
| `data/combat.py` | Chapter 8, pp. 102-115: sequence, initiative, morale, maneuvers, modifiers, missile and cover, striking and wrestling, aerial, naval, underwater. The attack roll tables are computed by `reference.need()` from the row THAC0s, not transcribed. Shown on `ref/combat.html`. |
| `data/thief_options.py` | Making the thief stronger (an addition): the complaint, the book's answer, house rules as `(id, name, what, source, for, against)` in `SKILLS`/`COMBAT`/`OTHER`, `PACKAGE`, `SOURCES`, and the skill points option (`POINTS`, `POINTS_CAP`, `POINTS_FIRST`). «label\|key» links via `reference.TO_LINKS`. Shown on `ref/thief-options.html` (anchors `#o-<id>`); its points calculator is `thiefpoints.js`, inlined with `window.TP_DATA` (`reference.tp_data()`), saved under `rc-sheets:thief-options`. |
| `data/house_rules.py`, `houserules.js` | Our campaign's house rules (an addition, by the referee): `RULES` `(id, title, blocks)` in the prose block format, with "XP", "HP", "MOVE" as computed tables (`reference.house_rule_sections()`); always-on `PRINCIPLES` and `UPDATES`. Each rule gets a `data-rule` checkbox; the choice is saved under `rc-sheets:house-rules` (the rules turned off, and the turned-on ids of `PROPOSED` rules, which are not yet approved by the referee and start off) and shared as `?on=<ids>`. Shown on `ref/house-rules.html`, first in the extras. A new rule is a new `RULES` row. |
| `data/npc_generator.py`, `npcgen.js` | NPC generator (an addition): name, look, mark, habit, secret and rumour tables with `{m|f}` gendered Hebrew; book rolls from pp. 6-7, 12, 92, 143, 155. `npcgen.js` is inlined into `ref/npc-generator.html` with the data as `window.NPC_DATA` (`reference.npcgen_data()`). |
| `data/settlement.py`, `settlement.js` | Settlement generator (an addition): our chances, counts, names and events; the book parts come from `data/campaign.py` (pp. 257-259), `data/npcs.py` (specialists), `data/encounters.py` (`CITY`), and NPCs from `data/npc_generator.py`. `settlement.js` is inlined into `ref/settlement-generator.html` with `window.SET_DATA` (`reference.settle_data()`, which asserts the tables match the book lists); saved under `rc-sheets:settlement-generator`. |
| `data/retainers.py`, `retainers.js` | Retainer generator (an addition): class and level in, a whole retainer out. `CLASS_HE`, `HP_AFTER_9`, kits (`ARMOR` by level, `WEAPONS` per class, asserted allowed by `wz_allowed()`), `WAGE`/`SHARE` (ours), `LEVEL_NOTES` (class abilities by level, with pages), `RULES`. `reference.rt_data()` builds `window.RT_DATA` from the class tables, the wizard's shop and the NPC generator's tables; the card reuses the wizard's `.wz-card` styles and prints with `html.rt-printing`. Shown on `ref/retainer-generator.html`; current retainer and list saved under `rc-sheets:retainer-generator`; "fill the sheet" writes `rc-sheets:<class>.html` like the wizard. |
| `data/adventure_seeds.py`, `advgen.js` | Adventure seed generator (an addition): `SCENARIO_DETAILS` and `SITE_DETAILS` follow the order of `campaign.SCENARIOS` / `campaign.SITES`; `SITE_TABLE` gives each site "dungeon" or a terrain index of `encounters.TERRAINS`. `reference.advgen_data()` flattens the Wandering Monster Tables into monster pools (`[Hebrew, link, HD, number appearing, lowest HD, HD html, number html]`); `advgen.js` is inlined into `ref/adventure-generator.html` as `window.AG_DATA`; saved under `rc-sheets:adventure-generator`. |
| `data/dungeon_stock.py`, `dungeon.js` | Dungeon stocker (an addition): trap places, `TRAP_FIXED`, `DEADLY`, hiding places and room details; the book tables come from `data/campaign.py` (`ROOM_CONTENTS`, `UNGUARDED`, `TRAPS`, `SPECIALS`, p. 260) and the monsters from `reference.eroll_data()` (dungeon tables, stat blocks). `reference.dg_data()` builds `window.DG_DATA`; `dungeon.js` is inlined into `ref/dungeon-stocker.html`; saved under `rc-sheets:dungeon-stocker`. |
| `data/shops.py`, `shops.js` | Shop and tavern generators (an addition): `SHOPS` `(key, Hebrew, smallest size, sells rules)` (`gear:` names split by `|`), stock and price tables, tavern tables and `MENU` (cp at an ordinary tavern). `reference.shop_data()` builds the item catalogue from `data/equipment.py` and `window.SH_DATA`; `shops.js` is inlined into `ref/shops.html`; saved under `rc-sheets:shops`; it reads the settlement generator's size. |
| `data/spell_notes.py` | Hebrew spell descriptions (`CLERIC`, `DRUID`, `MU`) keyed by the English names in `data/spells.py`: `(effect, body)`, the book's Effect line and a list of paragraphs (a reversed form starts with "הפוך:") and `(head, rows)` tables; rendered by `reference.spell_body()` on `ref/spells-*.html`. Don't put a sign right after a Hebrew prefix letter ("ו+1"): `bidi.fix()` skips it, so write "ובונוס +1". |
| `spellcards.py` / `spellcards.js` / `spellcards.css` | Spell cards (an addition): `sheets/spell-cards.html`, every spell from `data/spells.py` + `data/spell_notes.py` as a 63×88 mm card in a `<template>`; the script shows the picker, fits each card's font (`--fs`, in cqi) on a hidden 210 mm sheet, splits overflow onto continuation cards and lays out nine per A4. `write_page()` returns the home page row (appended to the ruler rows). |
| `monstercards.py` / `monstercards.css` | Monster cards (an addition): `sheets/monster-cards.html`, one card per monster kind from `data/monsters.py`, with a searchable picker. Reuses `spellcards.js` and `spellcards.css`; the picker's `data-store`/`data-one`/`data-many`/`data-empty` attributes give the storage key and wording, `data-all` buttons select a group, `[data-filter]` + `data-text` do the search. |
| `screen.py` / `screen.css` | Referee screen (an addition): `sheets/referee-screen.html` (portrait) and `sheets/referee-screen-landscape.html` (landscape, `@page` A4 landscape, `.sheet.land`). `BLOCKS` are functions returning `(title, book pages, html)` built from the data modules; `PANELS` lays them out per orientation as rows of columns. Table classes are prefixed `t-` (plain names like `.turn`, `.saves` collide with `sheet.css`). `write_pages()` returns the home page row. |
| `turntracker.py` / `.css` / `.js` | Turn tracker (an addition): `sheets/turn-tracker.html`, one A4 page of 144 numbered turn boxes with wandering monster, torch and lantern marks, the turn checklist, durations, a 60-round strip and running effects. Boxes are `<button data-t>` / `data-r`; ticks and fields saved under `rc-sheets:turn-tracker.html`. `write_page()` returns the home page row. |
| `wizard.js` | Character creation wizard (an addition): `ref/character-wizard.html`, built by `reference.wz_sections()`; `window.WZ_DATA` from `reference.wz_data()` (classes from `data/creation.py` `WIZARD_CLASSES` with level-1 saves, the shop from `data/equipment.py` with `[name, cp, cn, note, {class: 1 allowed / 2 with the referee's leave}]` from `reference.wz_allowed()`, mastery weapons, spells, skills, heights, names). Writes the class sheet's keys (`rc-sheets:<class>.html`) and a list in `rc-sheets:encumbrance`; its own state in `rc-sheets:character-wizard`. `fix()`/`dice()` in it mirror `bidi.py` for text built in JS. |
| `encumbrance.js` | Encumbrance calculator (an addition): `ref/encumbrance.html`, built by `reference.enccalc_sections()`; the item catalogue, coins and movement bands are `window.ENC_DATA` (`reference.enc_data()`, from `data/equipment.py` and `data/treasure.py`). Named lists saved under `rc-sheets:encumbrance`, exported/imported as JSON (`format: "rc-sheets-encumbrance"`). |
| `treasureroll.js` | Treasure roller (an addition): `ref/treasure-roller.html`, built by `reference.troll_sections()`; `window.TR_DATA` from `reference.troll_data()` (treasure types, gem/jewelry/special tables, the magic item main table and subtables with link targets `magic-items.html#<group>-<slug>` and `magic-weapons.html#ap-/mt-/wt-/op-/pp-/ep-`; rows are `[low, high, …]` from `rr()`). `TROLL_MAGIC` maps every "כל" magic cell of `data/treasure.py` to `[count, kind]`: add a row there when a new wording appears. Rolls saved under `rc-sheets:treasure-roller`. |
| `encounterroll.js` | Encounter roller (an addition): `ref/encounter-roller.html`, built by `reference.eroll_sections()`; `window.ER_DATA` from `reference.eroll_data()` (dungeon level tables, wilderness main table per terrain with the subtable column chosen by `EROLL_COLS`, subtables, castle and city, the monsters' stat lines as HTML). Table cells are `[Hebrew, monster, link, kind indices, number]`, `{pick}` or `{sub, col}`; `EROLL_KIND` maps encounter keys to chapter 14 kinds (add one when a key's entry has several kinds). Rolls saved under `rc-sheets:encounter-roller`. |
| `data/thyatian_calendar.py`, `calendar.js` | Known World calendar (an addition; not named `calendar.py`, which would shadow the standard library): `MONTHS` `(English, Hebrew, season)`, `DAYS`, our `LAND` weather table and `CLIMATES`, `NATIONS` and `HOLIDAYS` `(month, first day, last day, Hebrew, nations, who, text, kind)` (Karameikos from Karameikos: Kingdom of Adventure, 1994; the others from the Poor Wizard's Almanac AC 1012 and GAZ12), `PHASES` of the moon Matera and `FULL_MOON` rules (`«label|key»` links via `reference.CAL_LINKS`), `WEATHER` effects (Weather Control, pp. 42, 53), dominion steps `MONTH_END`/`YEAR_START` and `NATURAL`/`UNNATURAL` events (p. 142). Months and days come from GAZ1, not the RC. `calendar.js` is inlined into `ref/calendar.html` with `window.CAL_DATA` (`reference.cal_data()`); a date is one number, year × 336 + month × 28 + day − 1; saved under `rc-sheets:calendar`. |
| `data/adventures.py` | Classic adventure modules (an addition): `SETS` `(id, heading, rows)`, rows `(code, English, levels, year, Hebrew title or None, Hebrew year, summary)`, `HEBREW` notes on the Mitzuv editions, `SOURCES`, `GAZETTEER` (adventures printed in the Gazetteers: `(code, English, levels, year, Hebrew, link, summary)`). Shown on `ref/adventures.html`; search rows from `reference.adventure_rows()`. |
| `data/titles.py` | BECMI level titles (an addition; the RC has none): `CLASSES` `(id, Hebrew, class page, max level, Expert booklet page, [(level, Hebrew, English or None)], note)`, `NOTES`. Hebrew from the Mitzuv Basic and Expert player books in the Drive folder (the Expert booklet "החוברת-למתקדם.pdf" has no text layer: render it). Shown on `ref/titles.html`. |
| `data/gaz_karameikos.py` | Gazetteer GAZ1, The Grand Duchy of Karameikos (an addition, not from the RC): our Hebrew summary, tables and rules in full, in the `data/world.py` block format (`SECTIONS`, rendered by `reference.prose()`); page comments are GAZ1's printed pages. «label\|key» links via `reference.GK_LINKS` (a `ProseLinks` with `calendar`, `world`, `skills`, `war`, `adventures`, `nosferatu`; `gk_sections()` swaps it in for `PROSE_LINKS`). Shown on `ref/karameikos.html`, listed in the "רשומונים" folder (`GAZETTEERS`). A later Gazetteer is a `data/gaz_<land>.py` built the same way: follow the skill `.claude/skills/gazetteer/SKILL.md` (steps, conventions, check scripts). |
| `data/gaz_ylaruam.py` | Gazetteer GAZ2, The Emirates of Ylaruam (an addition, not from the RC), built like `data/gaz_karameikos.py`: `SECTIONS` in the prose block format, rules and tables in full (titles, crimes, special cleric spells, dervishes, riding, heat, storytelling, steeds, legend lore, the Kirkuk feast). «label\|key» links via `reference.GY_LINKS` (`gy_sections()` swaps it in; in-page anchors such as `detect-water` are keys there). Shown on `ref/ylaruam.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_glantri.py` | Gazetteer GAZ3, The Principalities of Glantri (an addition, not from the RC), built like `data/gaz_ylaruam.py`: `SECTIONS` in the prose block format; the houses (`HOUSES`, rendered by `_houses()`, anchors `h-<house>`), the Seven Secret Crafts (`CRAFTS`, rendered by `_crafts()`) and the critters (`_critter()`) are built by helpers. «label\|key» links via `reference.GL_LINKS` (`gl_sections()` swaps it in; in-page anchors are keys there). PDF indexes 89-96 are the pull-out pages 69-76. Shown on `ref/glantri.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_ierendi.py` | Gazetteer GAZ4, The Kingdom of Ierendi (an addition, not from the RC), built like `data/gaz_glantri.py`: `SECTIONS` in the prose block format, one section per island (anchors are the island ids, `ierendi-island` for the main one); the naval battle rules, chance table, ports and fireship in full; the ether weird and birch dove by `_critter()`. «label\|key» links via `reference.GI_LINKS` (`gi_sections()` swaps it in). PDF index = printed page. Shown on `ref/ierendi.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_alfheim.py` | Gazetteer GAZ5, The Elves of Alfheim (an addition, not from the RC), built like `data/gaz_ierendi.py`: `SECTIONS` in the prose block format; people are a table whose name cells carry anchors (`_p()`, `#p-<name>`), the skills `_s()` (`#skill-<id>`); the elven spell lists are built by `_spell()` from `_LISTS` and `_SP` (English → Hebrew, link key: RC spells link out, new ones to `#sp-<id>`); new spells by `_new()`, monsters by `_beast()` (one or two stat columns). Dice like `1ק6/1ק6` or `0 (1ק3)` in table cells need `N()` (num-ltr): `bidi.fix()` doesn't catch them. «label\|key» links via `reference.GA_LINKS` (`ga_sections()`). The PDF has no text layer: OCR notes in `tools/out/gaz5/`. Shown on `ref/alfheim.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_rockhome.py` | Gazetteer GAZ6, The Dwarves of Rockhome (an addition, not from the RC), built like `data/gaz_alfheim.py`: `SECTIONS` in the prose block format; people are a table whose name cells carry anchors (`_p()`, `#p-<name>`), monsters by `_beast()`. Dice in table cells are plain text (`bidi.fix()` wraps them); `N()` only for other numbers. «label\|key» links via `reference.GR_LINKS` (`gr_sections()`). Notes per page in `tools/out/gaz6/`. Shown on `ref/rockhome.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_northern.py` | Gazetteer GAZ7, The Northern Reaches (an addition, not from the RC; DM's book and Player's Book), built like `data/gaz_rockhome.py`: `SECTIONS` in the prose block format; dominion tables by `_dom()` (square miles → km²), monster stat blocks with one column per group by `_stats()`, the 24 power runes as `POWER_RUNES`. A die list like `1ק6/1ק6/1ק10` breaks in a cell even inside `N()`: write it in words. «label\|key» links via `reference.GN_LINKS` (`gn_sections()`). Notes in `tools/out/gaz7/notes.md`. Shown on `ref/northern-reaches.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_shires.py` | Gazetteer GAZ8, The Five Shires (an addition, not from the RC; Player's and DM's Booklets), built like `data/gaz_northern.py`: `SECTIONS` in the prose block format; towns by `_town()` (a rules row: Hebrew name, then English, population and clans as plain text — rules rows are escaped, so no `EN()`/`N()` in them), the Blackflame items by `_items()`, monsters by `_beast()`, the Master table by `_master_rows()`. «label\|key» links via `reference.GS_LINKS` (`gs_sections()`). The PDF has no text layer: OCR notes in `tools/out/gaz8/notes.md`. Shown on `ref/five-shires.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_minrothad.py` | Gazetteer GAZ9, The Minrothad Guilds (an addition, not from the RC; Adventurer's Guide and DM's Booklet), built like `data/gaz_shires.py`: `SECTIONS` in the prose block format; towns by `_town()` (port class and population), the merchant-prince spells by `_sp()` into `MP_SPELLS` (rendered per level by `_mp_spells()`), the level table by `_mp_rows()`. Signs after a maqaf prefix are written "בעונש −4". «label\|key» links via `reference.GM_LINKS` (`gm_sections()`; guild keys such as `tutorial` point to `#political-guilds`). PDF has a garbled text layer; notes and the Hebrew parts in `tools/out/gaz9/`. Shown on `ref/minrothad.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_thar.py` | Gazetteer GAZ10, The Orcs of Thar (an addition, not from the RC; Players' Guide with Thar's Manual of Good Conduct, and DM's Booklet), built like `data/gaz_darokin.py`: `SECTIONS` in the prose block format; the tribes by `_tribe()` (upper and lower land, life, army, hordes table; anchors are the tribe ids such as `orcus-rex`), the NPCs as rules rows from `_npc()` (stat line first). The book's wicca is the RC's wokan, "ווקאני". Rules rows have no anchors, so the Oenkmar street key and the temple areas are linked as `#oenkmar-areas` and `#temple`. «label\|key» links via `reference.GT_LINKS` (`gt_sections()`; skill keys `skill-<id>` point to `skills.html`). The PDF has no text layer: OCR notes and the parts in `tools/out/gaz10/`. Shown on `ref/orcs-of-thar.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `data/gaz_darokin.py` | Gazetteer GAZ11, The Republic of Darokin (an addition, not from the RC; DM's Book and Player's Book), built like `data/gaz_minrothad.py`: `SECTIONS` in the prose block format; towns by `_towns()` (`TOWNS` `(id, name, population, text)`, an empty id continues the town above), places by `_places()`, the adventures by `_adventures()`, the merchant spells as one table per level, the NPCs as rules rows from `_npc()`. The Magistrate of the Borders is "נציב הגבול" (שופט is the referee). «label\|key» links via `reference.GD_LINKS` (`gd_sections()`). The text layer is garbled: notes and the parts in `tools/out/gaz11/`. Shown on `ref/darokin.html`, listed in the "רשומונים" folder (`GAZETTEERS`). |
| `offline.py` | Offline mode: `write_worker()` (called last in `make_sheets.main()`) writes `sw.js`, a cache-first service worker listing `index.html`, `search-index.js`, `ref/*.html`, `sheets/*.html` and the Google Fonts URLs, versioned by a hash of the files. `register(root)` is the script in both `document()` functions; on the home page it unhides `[data-offline]` (`reference.OFFLINE_LINE`). It also writes `manifest.webmanifest` (`MANIFEST_DATA`); `head(root)` adds the manifest, favicon, apple-touch-icon and theme-color tags to both `document()` heads. Icons in `icons/` are drawn by `tools/make_icons.py` (run by hand, PNGs committed). A new top-level file a page needs must be added to `files()`. |
| `seo.py` | Keeps search engines out (the owner's choice, copyright worries: no sitemap, canonical or structured data; don't add them back) and analytics: `head(path, title, description)` (`noindex, nofollow` robots tag, Open Graph, the GA4 tag when `GA_ID` is set, the Search Console tag on the home page when `GSC_TOKEN` is set) in `reference.document()`; sheets get `<!--seo-->` from `make_sheets.document()`, filled by `finish(rows)`. |
| `bidi.py` | `ltr`, `dice`, `dice_in`, and `fix()` (dice, ranges like `1–2` and signed numbers in Hebrew text). |
| `sheet.css` | Base stylesheet, copied from `bfrpg/printable-sheets` (a sister project with BFRPG sheets), additions at the end. |
| `sheet.js` | Fill-in script for character sheets. |
| `tools/book.py`, `tools/check.py` | Read the books; render/verify the sheets. `tools/out/` is ignored. |

Generated HTML is committed (Pages serves it). Each sheet is **one self-contained file**: CSS and JS are inlined by
`document()`; only Google Fonts (Assistant) is external. Write files with `newline="\n"`.

### How a sheet page is built
- Each printed page is a `<section class="sheet">` (A4). Sizes are **em off a container-relative font size**
  (`1.55cqi`), so the sheet scales on screen. In print it takes the full printable width in the A4 shape (exactly
  210×297 mm with margins "none"), so it also fits when the print dialog adds margins. Don't use px inside a sheet.
  After layout changes, check in print media at 210 mm and 190 mm widths that nothing reaches below the `.foot`
  top (thief page 1 and the inventory page are the tightest).
- `@page { size: A4; margin: 0 }`; users print with margins "none", double-sided, flip on long edge.
- **Bidi in RTL text** — the most common bug:
  - numbers/Latin that must stay in order: wrap in `ltr()` → `<span class="num-ltr">`;
  - dice: `dice()` / `dice_in()` (otherwise `1ק8` shows as `ק18`);
  - signed numbers (`+10`, `−5`, `+25%`): `rulers.signs()` wraps them automatically in ruler pages. Use the real
    minus `−` (U+2212). Write "+ 150 +" rather than "+150+".
- Roll buttons ("גלגול 2ק6", `ROLL_JS`, added only to pages that have one): `table()`, `described()` and
  `roll_index()` add one by themselves when `roll_die()` accepts the table: the first header is one die roll (`2ק6`,
  `1ק100`) and the first column's numbers or ranges (`6–8`, `00` = 100) cover every result exactly once. Tables with
  group rows, multi-part tables or anything else don't qualify; for a table split into columns put
  `roll_button(count, sides)` before the wrapper (as the jewelry values do). The script marks a row in every table or
  list inside the element right after the button; marks in other tables stay, for rolls in a chain.
- Screen-only things (buttons, notes, placeholders) get `.screen-only` / hidden under `@media print`.

### Fill-in and calculated sheets
- Inputs carry `data-key="…"`, computed outputs `data-out="…"`. Values are saved in `localStorage` under
  `"rc-sheets:" + file name`, always inside try/catch (storage can be blocked). A "ניקוי הדף" button clears it.
  The ascending AC copies (`<class>-aac.html`, `sheet_pages(key, aac=True)`, text swaps in `AAC_SWAPS`) share the
  key of the book version, so `-aac` is stripped from the name. When class text mentions THAC0 or AC, add a swap.
- `rulers.js` recomputes everything on every input from the saved `data` object. Army forces use keys `f{i}.…`
  and are cloned from `<template id="force-tpl">` with `__I__` placeholders; deleting a force shifts the keys down.
- Every rule implemented in JS has a page-number comment. Rules decided by interpretation are listed in `README.md`.

## Verifying (do this before saying something is done)
1. `python make_sheets.py`
2. `python tools/check.py` — reports JS errors per page and writes PNG per page + PDF to `tools/out/`.
   **Open the PNGs/PDF and look**: overflowing boxes, a page spilling onto a second sheet, reversed numbers.
3. For calculations, reproduce the **book's own worked examples** with Playwright (`page.fill('[data-key=…]')`,
   read `[data-out=…]`). Already verified: dominion p.140 example (3,200 gp, 1,200 XP, +40 families);
   War Machine elf-prince force (BFR 86 → troop class טובה, BR 140). Re-run the relevant one after touching the maths.
   Use `wait_until="load"`, not `networkidle` (the font request can hang it).
Playwright runs Edge (`channel="msedge"`); `pymupdf` and `playwright` are installed.

## Publishing
The owner has been happy for each finished feature to be committed and pushed to `main` (that deploys).
Commit messages: plain English summary line. Then confirm it is live:
```
gh api repos/itaiag/rc-sheets/pages/builds/latest --jq '.status+" "+.commit[0:7]'   # wait for "built <sha>"
curl -s https://itaiag.github.io/rc-sheets/ | grep -o "<h1>[^<]*</h1>"
```
Every page sits in a menu folder; none at the top level (the owner's choice). Add every new page to `MENU` in `reference.py`: a book page under its chapter in `BOOK`, the "פרקי הספר" folder (chapters are subheadings inside it, not folders of their own) (a calculator, generator or printable aid goes only in
`TOOLS`, the "כלים למנחה" folder at the top of the menu (`TOOLS_HEAD`; the owner chose this name), and the home page's section of the same name; a tool for players goes in `PLAYER_TOOLS`, the "כלים לשחקן" folder and section, instead) (Hebrew chapter names from the
Hebrew edition's contents, pp. 2-3), and to `home_sections()`; character sheets go in the "דפי דמות" folder (`CHARACTER_SHEETS`, `SHEETS_HEAD`) and home section; anything else not from the book goes in the "תוספות · לא מתוך הספר" folder (`reference.EXTRAS`, used as the page eyebrow); Gazetteer summaries go in the "רשומונים" folder (`GAZETTEERS`, `GAZ_HEAD`), a folder at the bottom of the menu after the extras (the owner's choice), and the home section of the same name (their eyebrow is `GAZ_HEAD`; the footer still calls them an addition). Sheets keep
a back link `← חזרה לאוגדן הכללים` in their screen note. New searchable things (monsters, magic items) are rows
added in `search_index()`: `[title, English, kind, path from root, text]`, with an anchor id on the page.
Update `README.md` too.

## Gotchas met so far
- Bash heredocs mangle quotes and `\n` in Python/JS; write scripts and code with the file-writing tool instead.
- A wrapper element inside the centred sheet grid collapsed to zero width → give it `width:100%`.
- A `position:fixed; inset:0` element that is a grid child with `align-self:start` sizes to its content, not the
  screen, so `overflow:auto` never scrolls (the mobile menu bug). Give it `align-self:stretch` and `height:100dvh`.
  Test phone menus with a scroll check (`scrollHeight` > `clientHeight`), not only screenshots.
- Query selectors on the root element itself (`doc.querySelector(".r-doc")` from inside `.r-doc`) return null.
- Don't name a module in `data/` after a standard library module (`calendar.py`, `random.py`, …): `data/` is first on
  `sys.path`, so it would shadow the real one for every import. Hence `data/thyatian_calendar.py`.
- `git add` prints an "LF will be replaced by CRLF" warning for every generated file; it is harmless (check
  `git show --stat` if in doubt), and a full rebuild touches every `ref/*.html` because the menu is on every page.
- The sister project `C:\Users\itaiag\git\node\bfrpg` must be rebuilt (`node build-he.js`) before its sheets change
  on its site; the Obsidian vault has its own copy of the BFRPG sheets in `.scripts/character_sheets/`.

## Possible next steps (ideas, not commitments — ask the owner which)
A Siege Machine calculator on the army sheet, levelling up in the wizard (level 2+ HP, spells) (data in `data/siege.py`), weapon mastery tracker, a stronghold cost calculator (from `data/strongholds.py`),
a players' side for the referee screen,
a calculator for magical item cost and chance of success, special treasure.
