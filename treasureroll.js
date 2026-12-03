/* Treasure roller for ref/treasure-roller.html. Data: window.TR_DATA, built by reference.troll_data() from
   data/treasure.py (treasure types p. 225, gems p. 226, jewelry and special treasure p. 227) and
   data/magic_items.py (main table and subtables pp. 228-231, armor p. 242, swords pp. 245-247, weapons p. 247).
   Rows in the data are [low, high, ...] roll ranges. The latest rolls are kept in localStorage under
   "rc-sheets:treasure-roller". Readings we made are listed on the page ("איך זה מגלגל") and in README.md. */
(function () {
  var D = window.TR_DATA, KEY = "rc-sheets:treasure-roller", KEEP = 12;
  var out = document.getElementById("tr-out"), hist = document.getElementById("tr-hist");
  if (!D || !out) return;
  var people = document.getElementById("tr-people"), low = document.getElementById("tr-low"),
      method = document.getElementById("tr-method");
  var letters = [].slice.call(document.querySelectorAll(".tr-letters button"));
  var current = null, saved = [];

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function roll(n, s) { var t = 0; for (var i = 0; i < n; i++) t += d(s); return t; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function band(rows, v) {
    for (var i = 0; i < rows.length; i++) if (v >= rows[i][0] && v <= rows[i][1]) return rows[i];
    return rows[rows.length - 1];
  }
  function inRange(r, v) { return v >= r[0] && v <= r[1]; }

  // A Hebrew dice expression: "2ק6", "1ק4×10", "(1ק8 + 4) × 10", "1,000". Dice are rolled, then + − × and brackets.
  function evalExpr(s) {
    var t = String(s).replace(/,/g, "").replace(/×/g, "*").replace(/\s+/g, "")
      .replace(/(\d*)ק(\d+)/g, function (_, n, k) { return String(roll(+(n || 1), +k)); });
    var i = 0;
    function num() {
      var m = /^\d+(\.\d+)?/.exec(t.slice(i));
      if (!m) throw new Error("treasure roller: cannot read " + s);
      i += m[0].length; return +m[0];
    }
    function atom() { if (t[i] === "(") { i++; var v = sum(); i++; return v; } return num(); }
    function prod() { var v = atom(); while (t[i] === "*") { i++; v *= atom(); } return v; }
    function sum() {
      var v = prod();
      while (t[i] === "+" || t[i] === "-") { var op = t[i++], w = prod(); v = op === "+" ? v + w : v - w; }
      return v;
    }
    return sum();
  }
  // "5ק6 למקל" -> {expr: "5ק6", unit: "למקל"}; the unit is a Hebrew word starting with ל after a space.
  function amount(s) {
    var m = /^(.*?)\s+(ל.*)$/.exec(s);
    return m ? { expr: m[1], unit: m[2] } : { expr: s, unit: "" };
  }

  // ---------------------------------------------------------------- bidi-safe pieces of HTML
  function n(v) { return '<span class="num-ltr">' + Math.round(v).toLocaleString("en-US").replace("-", "−") + "</span>"; }
  function pct(v) { return '<span class="num-ltr">' + v + "%</span>"; }
  function sign(b) { return '<span class="num-ltr">' + (b < 0 ? "−" : "+") + Math.abs(b) + "</span>"; }
  function diceHtml(s) {   // like bidi.dice_in(), the whole expression kept left to right
    return '<span class="num-ltr">' + String(s).replace(/(\d*)ק(\d+)/g, function (_, a, b) {
      return '<span class="dice">' + (a ? '<span dir="ltr">' + a + "</span>" : "") + 'ק<span dir="ltr">' + b +
        "</span></span>";
    }) + "</span>";
  }
  function fx(text) {      // like bidi.fix() for the few names put together here ("חרב רגילה +1, +3 כנגד …")
    return String(text).replace(/(^|[\s(])([+−]\d+)/g, function (_, a, b) { return a + '<span class="num-ltr">' + b + "</span>"; })
      .replace(/(\d*)ק(\d+)/g, function (m) { return diceHtml(m); });
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function link(href, html) { return href ? '<a href="' + href + '">' + html + "</a>" : html; }
  function plural(k, one, many) { return k === 1 ? one : n(k) + " " + many; }

  // ---------------------------------------------------------------- gems, jewelry, special treasure (pp. 226-227)
  function gem(lowLevel) {
    var x = Math.max(1, d(100) - (lowLevel ? 10 : 0)), row = band(D.gems, x);
    if (row[2] !== null) return { roll: x, value: row[2], name: pick(row[3]) };
    if (d(2) === 1) {                        // starstone: a gem of 1,000 gp or more, not a diamond, worth double
      var y = 46 + d(51), r = band(D.gems, y);
      var names = r[3].filter(function (g) { return g !== "יהלום"; });
      return { roll: x, value: r[2] * 2, name: "אבן כוכבית (" + pick(names) + ")" };
    }
    return { roll: x, value: d(100) * 1000, name: "טריסטאל" };   // 1,000 to 100,000 gp
  }
  function jewel(lowLevel) {
    var x = Math.max(1, d(100) - (lowLevel ? 10 : 0)), row = band(D.jewelValue, x), base = row[2];
    var up = d(6) >= 4, k = d(6), pct = k <= 2 ? 15 : k <= 4 ? 10 : 5;
    var col = band(D.jewelTypes, base);
    return { roll: x, base: base, pct: up ? pct : -pct, value: Math.round(base * (1 + (up ? pct : -pct) / 100)),
             enc: row[3], name: col[3][d(10) - 1], rarity: col[2] };
  }
  function special() {
    var x = d(100), row = band(D.special, x);
    var enc = amount(row[3]), val = amount(row[4]);
    var cn = evalExpr(enc.expr), gp = evalExpr(val.expr), total = null, note = "";
    if (!val.unit) total = gp;
    else if (/מט׳/.test(val.unit)) { total = gp * cn; note = n(gp) + " פ״ז לכל מט׳"; }
    else note = "ליחידה";
    if (/†/.test(row[2])) { note = "ליחידה (מ״ר)"; total = null; }
    return { roll: x, name: row[2], cn: cn, cnUnit: enc.unit, gp: gp, gpUnit: val.unit, total: total, note: note };
  }

  // ---------------------------------------------------------------- magical items (pp. 228-249)
  function mainRow(id) { for (var i = 0; i < D.main.length; i++) if (D.main[i][3] === id) return D.main[i]; }
  function groupItem(id) {
    var it = band(D.groups[id], d(100)), x = it[5], notes = [];
    if (it[3]) notes.push(it[3]);
    if (x.charges) notes.push("מטענים: " + n(evalExpr(x.charges)) + " (" + diceHtml(x.charges) + ")");
    else if (x.charges === null) notes.push("בלי מטענים");
    if (x.spells) notes.push(spellScroll());
    return { kind: mainRow(id)[2], html: link(it[4], it[2]), notes: notes };
  }
  function spellScroll() {                  // p. 229
    var t = band(D.scrollTypes, d(100)), k = d(3), list = [];
    for (var i = 0; i < k; i++) {
      var lv = band(D.scrollLevels[t[2] === "m" ? "m" : "c"], d(100))[2], ss = D.spells[t[2]][lv];
      if (!ss) ss = D.spells[t[2]][Math.max.apply(null, Object.keys(D.spells[t[2]]).map(Number))];
      var s = pick(ss);
      list.push(link(s[1], esc(s[0])) + " (עוצמה " + n(lv) + ")");
    }
    return "מגילה " + t[3] + ", " + plural(k, "לחש אחד", "לחשים") + ": " + list.join(", ");
  }
  function mod(col, bonus) {                // Additional Weapon Modifiers, Opponents, Talents (pp. 247-249)
    var x = d(100), m;
    for (var i = 0; i < D.mods.length; i++) if (inRange(D.mods[i][col], x)) m = D.mods[i];
    if (m[2]) {
      var o = band(D.opponents, d(100));
      return { name: sign(bonus + m[2]) + " כנגד " + o[2], note: "בונוס נגד יריב: " + link(o[3], o[2]) };
    }
    return { name: "", note: "כשרון: " + talent(D.talents) };
  }
  function talent(rows) { var t = band(rows, d(100)); return link(t[3], t[2]); }
  function bonusRow(rows, col, x) {
    for (var i = 0; i < rows.length; i++) if (inRange(rows[i][1][col], x)) return rows[i];
    return rows[0];
  }
  function simple(kind) {                   // Magical Weapon Generation Table, p. 230
    var r = band(D.gen[kind], d(100));
    var name = r[2].replace(/\((\d*ק\d+)\)/, function (_, e) { return "(" + evalExpr(e) + ")"; });
    return { kind: mainRow(kind)[2], html: link("magic-weapons.html#generation", fx(esc(name))), notes: [] };
  }
  function armor() {                        // pp. 229-230, 242
    var A = D.armor, size = band(A.size, d(100)), type = band(A.type, d(100));
    return type[3].map(function (p) {
      var row = bonusRow(A.bonus, p[1], d(100)), b = row[0], notes = [];
      var name = esc(p[0]) + " " + sign(b) + (size[2] !== "אדם" ? " (" + size[2] + ")" : "");
      notes.push(p[2] === null ? "מוריד " + n(b + 1) + " מהדרג״ש" : "דרג״ש " + n(p[2] - b));
      if (d(100) <= row[2]) { var pw = band(A.powers, d(100)); notes.push("כוח מיוחד: " + link(pw[3], pw[2])); }
      var cursed = d(8) === 1;
      if (cursed) notes.push("<b>מקולל</b>: בקרב הראשון הבונוס פועל הפוך, והשריון לא יורד עד הסרת קללה");
      return { kind: mainRow("armor")[2], html: link("magic-weapons.html#armor", name), notes: notes, cursed: cursed };
    });
  }
  function missile() {                      // pp. 230, 243-244
    if (method.value === "simple") return simple("missiles");
    var M = D.missiles, it = band(M.items, d(100)), x = d(100), notes = [], name, i;
    if (it[3] === "A") {
      var row; for (i = 0; i < M.ammoBonus.length; i++) if (inRange(M.ammoBonus[i][1], x)) row = M.ammoBonus[i];
      var count = evalExpr(row[2]);
      name = esc(it[2]) + " " + sign(row[0]) + " (" + n(count) + ")";
      if (d(100) <= row[3]) notes.push("כשרון: " + talent(M.talents));
    } else {
      var wr; for (i = 0; i < M.weaponBonus.length; i++) if (inRange(M.weaponBonus[i][1], x)) wr = M.weaponBonus[i];
      name = esc(it[2]) + " " + sign(wr[0]);
      var r = d(4) + wr[0], rg = band(M.range, r);
      notes.push("מכפלת טווח: " + rg[2] + " (" + diceHtml("1ק4") + " + בונוס = " + n(r) + ")");
      if (d(100) <= wr[2]) { var m = mod(1, wr[0]); if (m.name) name += ", " + m.name; notes.push(m.note); }
    }
    return { kind: mainRow("missiles")[2], html: link("magic-weapons.html#missiles", name), notes: notes };
  }
  function sword() {                        // pp. 230, 245-247
    if (method.value === "simple") return simple("swords");
    var S = D.swords, t = band(S.types, d(100)), row = bonusRow(S.bonus, t[3], d(100)), b = row[0], notes = [];
    var name = esc(t[2]) + " " + sign(b);
    if (d(100) <= row[2]) { var m = mod(0, b); if (m.name) name += ", " + m.name; notes.push(m.note); }
    var it = band(S.int, d(100));
    if (it[2]) {
      var al = d(20), ego = d(12), pw = swordPowers(it[5]);
      var line = "תבונה " + n(it[2]) + ", " + it[3] + ", אגו " + n(ego) + ", נטייה " +
        (al <= 13 ? "סדר" : al <= 18 ? "נייטרלית" : "תוהו") +
        (it[4] ? ", שפות: " + n(evalExpr(it[4])) + " (" + diceHtml(it[4]) + ")" : "") +
        ", כוח רצון " + n(it[2] + ego + pw.extra);
      notes.push(line);
      if (pw.list.length) notes.push("כוחות: " + pw.list.join(", "));
    }
    var cursed = d(20) <= 2;
    if (cursed) notes.push("<b>מקוללת</b>: הבונוס יורד מההתקפה ומהנזק, והמחזיק חייב לשמור אותה");
    return { kind: mainRow("swords")[2], html: link("magic-weapons.html#swords", name), notes: notes, cursed: cursed };
  }
  // Primary and extraordinary powers of an intelligent sword. Duplicates are rolled again, except extra damage and
  // healing, which add up; "roll 2/3 times more" works once, later ones are ignored (rolled again). p. 246.
  function swordPowers(spec) {
    var got = {}, order = [], extra = 0, S = D.swords;
    function add(row) {
      var key = row[2];
      if (got[key] && row[4] !== "stack") return false;
      if (!got[key]) { got[key] = { row: row, k: 0 }; order.push(key); }
      got[key].k++; return true;
    }
    function one(table, more, isExtra) {
      for (var guard = 0; guard < 50; guard++) {
        var row = band(table, d(100)), k = row[4];
        if (k === "extra1") { one(S.extra, true, true); return; }
        if (k === "more2" || k === "more3") {
          if (!more) continue;
          for (var j = 0; j < (k === "more2" ? 2 : 3); j++) one(table, false, isExtra);
          return;
        }
        if (add(row)) { if (isExtra) extra++; return; }
      }
    }
    for (var i = 0; i < spec.p; i++) one(S.primary, true, false);
    for (i = 0; i < spec.e; i++) one(S.extra, true, true);
    var list = order.map(function (key) {
      var g = got[key]; return link(g.row[3], g.row[2]) + (g.k > 1 ? " ×" + n(g.k) : "");
    });
    if (spec.rm) list.push("קריאת קסם");
    return { list: list, extra: extra };
  }
  function weapon() {                       // pp. 230-231, 247
    if (method.value === "simple") return simple("weapons");
    var W = D.weapons, w = band(W.items, d(100)), row = bonusRow(W.bonus, w[3], d(100)), b = row[0], notes = [];
    var name = fx(esc(w[2])) + " " + sign(b);
    if (d(100) <= row[2]) {
      if (row[3]) notes.push("כשרון: " + talent(D.talents));
      else { var m = mod(1, b); if (m.name) name += ", " + m.name; notes.push(m.note); }
    }
    var cursed = d(20) === 1;
    if (cursed) notes.push("<b>מקולל</b>: הבונוס יורד מההתקפה ומהנזק, כמו חרב מקוללת");
    return { kind: mainRow("weapons")[2], html: link("magic-weapons.html#weapons", name), notes: notes, cursed: cursed };
  }
  var MAKE = { armor: armor, missiles: missile, swords: sword, weapons: weapon };
  var WEAPONS = { missiles: 1, swords: 1, weapons: 1 };
  function magicItem(kind) {
    var id;
    if (D.groups[kind]) id = kind;
    else if (kind === "weapon") id = band(D.main, 62 + d(38))[3];          // 63-00: armor, missiles, swords, weapons
    else for (var g = 0; g < 50; g++) { id = band(D.main, d(100))[3]; if (kind !== "noweapon" || !WEAPONS[id]) break; }
    var r = D.groups[id] ? groupItem(id) : MAKE[id]();
    return [].concat(r);
  }

  // ---------------------------------------------------------------- one treasure type
  var COLS = ["פ״נ", "פ״כ", "פ״א", "פ״ז", "פ״פ"];
  function rollType(letter, count, lowLevel) {
    var T = D.types[letter], reps = T.lair ? 1 : count;
    var res = { letter: letter, lair: T.lair, count: reps, low: lowLevel, checks: [], coins: [0, 0, 0, 0, 0],
                gems: [], jewels: [], special: [], magic: [], method: method.value };
    function check(label, cell, fn) {
      if (!cell) { res.checks.push({ label: label, nil: true }); return; }
      var c = { label: label, chance: cell[0], amount: cell[1], hits: 0, rolls: [], got: 0 };
      for (var p = 0; p < reps; p++) {
        var x = cell[0] >= 100 ? null : d(100);
        if (x !== null) c.rolls.push(x);
        if (x === null || x <= cell[0]) { c.hits++; c.got += fn(cell[1]); }
      }
      res.checks.push(c);
    }
    T.coins.forEach(function (cell, i) {
      check(D.coins[i], cell, function (e) { var v = evalExpr(e) * (T.lair ? 1000 : 1); res.coins[i] += v; return v; });
    });
    check("אבני חן", T.gems, function (e) {
      var k = evalExpr(e); for (var i = 0; i < k; i++) res.gems.push(gem(lowLevel)); return k;
    });
    check("תכשיטים", T.jewels, function (e) {
      var k = evalExpr(e); for (var i = 0; i < k; i++) res.jewels.push(jewel(lowLevel)); return k;
    });
    check("אוצר מיוחד", T.special, function (e) {
      var k = evalExpr(e); for (var i = 0; i < k; i++) res.special.push(special()); return k;
    });
    if (T.magic) {
      check("חפצי קסם", [T.magic[0], T.magic[1]], function (spec) {
        var before = res.magic.length;
        spec.forEach(function (part) {
          var k = evalExpr(part[0]);
          for (var i = 0; i < k; i++) res.magic = res.magic.concat(magicItem(part[1]));
        });
        return res.magic.length - before;
      });
    } else check("חפצי קסם", null);
    res.when = new Date().toISOString();
    return res;
  }

  // ---------------------------------------------------------------- rendering
  function totals(r) {
    var gp = 0, cn = 0, i;
    for (i = 0; i < 5; i++) { gp += r.coins[i] * D.coinGp[i]; cn += r.coins[i]; }
    r.gems.forEach(function (g) { gp += g.value; cn += 1; });
    r.jewels.forEach(function (j) { gp += j.value; cn += j.enc; });
    r.special.forEach(function (s) { if (s.total !== null) gp += s.total; cn += s.cn; });
    return { gp: gp, cn: cn };
  }
  function checkCell(c) {
    if (c.nil) return '<td colspan="3" class="tr-nil">אין</td>';
    var chance = c.chance >= 100 ? "תמיד" : pct(c.chance);
    var rolled = !c.rolls.length ? "–" : c.rolls.length === 1 ? n(c.rolls[0])
      : n(c.hits) + " מתוך " + n(c.rolls.length);
    return "<td>" + chance + "</td><td>" + rolled + "</td><td>" + (c.hits ? "✓ " : "") + amountText(c) + "</td>";
  }
  function amountText(c) {
    if (!c.hits) return '<span class="tr-nil">לא נמצא</span>';
    var i = COLS.indexOf(c.label);
    if (i >= 0) return n(c.got) + " " + c.label;
    if (c.label === "אבני חן") return plural(c.got, "אבן אחת", "אבנים");
    if (c.label === "תכשיטים") return plural(c.got, "תכשיט אחד", "תכשיטים");
    if (c.label === "אוצר מיוחד") return plural(c.got, "פריט אחד", "פריטים");
    return plural(c.got, "חפץ אחד", "חפצים");
  }
  function table(head, rows, cls) {
    return '<div class="tbl"><table class="rolltbl ' + (cls || "") + '"><thead><tr>' +
      head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) { return "<tr>" + r.map(function (v) { return "<td>" + v + "</td>"; }).join("") + "</tr>"; }).join("") +
      "</tbody></table></div>";
  }
  function render(r) {
    var t = totals(r), h = "";
    var who = r.lair ? "אוצר במאורה" : "אוצר נישא, " + plural(r.count, "נושא אחד", "נושאים");
    h += '<div class="tr-res"><h3 class="tr-head">סוג ' + r.letter + ' <span class="tr-sub">' + who +
      (r.low ? " · דרגה נמוכה מ־" + n(9) : "") + "</span></h3>";
    h += '<p class="tr-total"><b class="enc-big">' + n(t.gp) + "</b> פ״ז בלי חפצי הקסם · עומס " + n(t.cn) + " מט׳" +
      (r.magic.length ? " · " + plural(r.magic.length, "חפץ קסם אחד", "חפצי קסם") : "") + "</p>";
    h += table(["עמודה", "סיכוי", "גלגול " + diceHtml("1ק100"), "נמצא"],
               [], "tr-checks").replace("<tbody></tbody>", "<tbody>" + r.checks.map(function (c) {
                 return "<tr><td>" + c.label + "</td>" + checkCell(c) + "</tr>";
               }).join("") + "</tbody>");
    if (r.magic.length) {
      h += "<h4>חפצי קסם</h4><ol class=\"tr-magic\">" + r.magic.map(function (m) {
        return "<li" + (m.cursed ? ' class="cursed"' : "") + '><span class="tr-kind">' + m.kind + ":</span> " + m.html +
          (m.notes.length ? '<span class="tr-notes">' + m.notes.join(" · ") + "</span>" : "") + "</li>";
      }).join("") + "</ol>";
    }
    if (r.gems.length) {
      var by = {}, vals = [];
      r.gems.forEach(function (g) {
        if (!by[g.value]) { by[g.value] = []; vals.push(g.value); }
        by[g.value].push(g.name);
      });
      vals.sort(function (a, b) { return b - a; });
      h += "<h4>אבני חן</h4>" + table(["ערך (פ״ז)", "כמה", "אילו", "סך הכול"], vals.map(function (v) {
        var names = {}; by[v].forEach(function (x) { names[x] = (names[x] || 0) + 1; });
        return [n(v), n(by[v].length), Object.keys(names).map(function (x) {
          return x + (names[x] > 1 ? " ×" + n(names[x]) : "");
        }).join(", "), n(v * by[v].length)];
      }));
    }
    if (r.jewels.length) {
      var js = r.jewels.slice().sort(function (a, b) { return b.value - a.value; });
      h += "<h4>תכשיטים</h4>" + table(["תכשיט", "ערך (פ״ז)", "לפני הסטייה", "עומס (מט׳)"], js.map(function (j) {
        return [j.name + ' <span class="tr-sub">(' + j.rarity + ")</span>", n(j.value),
                n(j.base) + ' <span class="num-ltr">(' + (j.pct < 0 ? "−" : "+") + Math.abs(j.pct) + "%)</span>", n(j.enc)];
      }));
    }
    if (r.special.length) {
      h += "<h4>אוצר מיוחד</h4>" + table(["פריט", "עומס (מט׳)", "ערך (פ״ז)"], r.special.map(function (s) {
        var val = s.total !== null ? n(s.total) + (s.note ? ' <span class="tr-sub">(' + s.note + ")</span>" : "")
          : n(s.gp) + ' <span class="tr-sub">' + (s.gpUnit || "") + " · " + s.note + "</span>";
        return [s.name, n(s.cn) + (s.cnUnit ? " " + s.cnUnit : ""), val];
      }));
    }
    if (r.method === "simple") h += '<p class="note">נשק קסום – בשיטה הפשוטה (עמ׳ 230).</p>';
    return h + "</div>";
  }

  function show(r) { out.innerHTML = render(r); }
  function load() {
    try { saved = JSON.parse(localStorage.getItem(KEY) || "[]") || []; } catch (e) { saved = []; }
    if (!Array.isArray(saved)) saved = [];
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved.slice(0, KEEP))); } catch (e) {} }
  function drawHistory() {
    hist.innerHTML = saved.slice(1).map(function (r) {
      var t = totals(r), when = new Date(r.when);
      var stamp = isNaN(when) ? "" : when.toLocaleString("he-IL", { day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" });
      return '<li><details><summary><b>סוג ' + r.letter + '</b><span class="npc-line">' + n(t.gp) + " פ״ז" +
        (r.magic.length ? " · " + plural(r.magic.length, "חפץ קסם אחד", "חפצי קסם") : "") + " · " + stamp +
        "</span></summary>" + render(r) + "</details></li>";
    }).join("");
    var empty = saved.length < 2;
    hist.hidden = empty;
    document.getElementById("tr-clear").hidden = empty;
  }
  function go(letter) {
    current = letter;
    letters.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-t") === letter)); });
    var k = Math.max(1, Math.min(500, Math.floor(+people.value) || 1));
    var r = rollType(letter, k, low.checked);
    saved.unshift(r); saved = saved.slice(0, KEEP); store();
    show(r); drawHistory();
    try { history.replaceState(null, "", "#" + letter); } catch (e) {}
  }

  letters.forEach(function (b) { b.addEventListener("click", function () { go(b.getAttribute("data-t")); }); });
  document.getElementById("tr-roll").addEventListener("click", function () { go(current || "A"); });
  document.getElementById("tr-clear").addEventListener("click", function () { saved = saved.slice(0, 1); store(); drawHistory(); });
  document.getElementById("tr-copy").addEventListener("click", function () {
    var text = out.innerText.replace(/\n{3,}/g, "\n\n").trim();
    if (!text) return;
    var done = function () { var b = document.getElementById("tr-copy"), l = b.textContent; b.textContent = "הועתק"; setTimeout(function () { b.textContent = l; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
  });

  load();
  var want = decodeURIComponent(location.hash.slice(1)).toUpperCase();
  if (D.types[want]) {
    if (saved.length && saved[0].letter === want) { current = want; show(saved[0]); drawHistory(); }
    else go(want);
    letters.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-t") === want)); });
  } else if (saved.length) {
    current = saved[0].letter; show(saved[0]); drawHistory();
    letters.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-t") === current)); });
  } else drawHistory();
})();
