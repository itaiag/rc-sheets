/* Encounter roller for ref/encounter-roller.html. Data: window.ER_DATA, built by reference.eroll_data() from
   data/encounters.py (chance p. 92, surprise, distance and reactions p. 92, dungeon tables pp. 93-94, wilderness
   table and subtables pp. 95-97, castle p. 99, city p. 98) and data/monsters.py (stat blocks, chapter 14).
   Table cells are [Hebrew, monster key or null, link or null, kind indices, number override], {pick: [cells]}
   (one at random) or {sub, col} (roll on that subtable). The latest rolls are kept in localStorage under
   "rc-sheets:encounter-roller". Readings we made are listed on the page ("איך זה מגלגל") and in README.md. */
(function () {
  var D = window.ER_DATA, KEY = "rc-sheets:encounter-roller", KEEP = 12;
  var out = document.getElementById("er-out"), hist = document.getElementById("er-hist");
  if (!D || !out) return;
  var level = document.getElementById("er-level"), terrain = document.getElementById("er-terrain"),
      light = document.getElementById("er-light"), check = document.getElementById("er-check"),
      pre = document.getElementById("er-pre");
  var modes = [].slice.call(document.querySelectorAll(".er-where button"));
  var mode = "dungeon", saved = [];

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function roll(n, s) { var t = 0; for (var i = 0; i < n; i++) t += d(s); return t; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function band(rows, v) {
    for (var i = 0; i < rows.length; i++) if (v >= rows[i][0] && v <= rows[i][1]) return rows[i];
    return rows[rows.length - 1];
  }
  // A Hebrew dice expression: "2ק6", "1ק4+4", "1ק4×10", "(1ק6+1)×10", or a range "1–3". Null if it is not one.
  function evalExpr(s) {
    s = String(s).trim();
    var m = /^(\d+)–(\d+)$/.exec(s);
    if (m) return +m[1] + Math.floor(Math.random() * (+m[2] - +m[1] + 1));
    var t = s.replace(/,/g, "").replace(/×/g, "*").replace(/−/g, "-").replace(/\s+/g, "");
    if (!/^[\dק+\-*()]+$/.test(t)) return null;
    t = t.replace(/(\d*)ק(\d+)/g, function (_, n, k) { return String(roll(+(n || 1), +k)); });
    var i = 0;
    function num() { var x = /^\d+/.exec(t.slice(i)); if (!x) throw 0; i += x[0].length; return +x[0]; }
    function atom() { if (t[i] === "(") { i++; var v = sum(); if (t[i++] !== ")") throw 0; return v; } return num(); }
    function prod() { var v = atom(); while (t[i] === "*") { i++; v *= atom(); } return v; }
    function sum() {
      var v = prod();
      while (t[i] === "+" || t[i] === "-") { var op = t[i++], w = prod(); v = op === "+" ? v + w : v - w; }
      return v;
    }
    try { var v = sum(); return i === t.length ? Math.max(1, v) : null; } catch (e) { return null; }
  }

  // ---------------------------------------------------------------- bidi-safe pieces of HTML
  function n(v) { return '<span class="num-ltr">' + String(v).replace("-", "−") + "</span>"; }
  function diceHtml(s) {   // like bidi.dice_in(), the whole expression kept left to right
    return '<span class="num-ltr">' + String(s).replace(/(\d*)ק(\d+)/g, function (_, a, b) {
      return '<span class="dice">' + (a ? '<span dir="ltr">' + a + "</span>" : "") + 'ק<span dir="ltr">' + b +
        "</span></span>";
    }) + "</span>";
  }
  function rolled(expr, v) { return diceHtml(expr) + " = " + n(v); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function link(href, html) { return href ? '<a href="' + href + '">' + html + "</a>" : html; }

  // ---------------------------------------------------------------- the monster of a table cell
  // Returns {he, mon, kind, href, na, path: [lines]}; kind is an index into D.monsters[mon].kinds.
  function resolve(c, path) {
    if (c.pick) {
      c = pick(c.pick);
      path.push("סוג לבחירה – נבחר באקראי");
    }
    if (c.sub) {
      var x = d(12), cell = D.subs[c.sub].cols[c.col][x - 1];
      path.push("תת־טבלה " + n(c.sub) + " (" + D.subs[c.sub].title + ", " + D.subs[c.sub].heads[c.col] + "): " +
                rolled("1ק12", x));
      return resolve(cell, path);
    }
    var r = { he: c[0], mon: c[1], href: c[2], na: c[4], kind: null, path: path };
    if (r.mon) {
      var m = D.monsters[r.mon];
      r.kind = pick(c[3]);
      r.href = m.href;
      if (c[3].length > 1) r.he += " (" + m.kinds[r.kind][0] + ")";
    }
    return r;
  }

  // How many: the dungeon column, or the monster's wilderness number (in brackets; the first if that is 0).
  function howMany(r, dungeonNa, wild) {
    var m = r.mon && D.monsters[r.mon];
    if (r.mon === "NPC Party") {
      if (wild) {
        var k = roll(2, 10);
        return { expr: "1 + 2ק10", value: 1 + k, note: D.partyNote };
      }
      var na = m.kinds[0][2].split(" (")[0], v = evalExpr(na);
      return { expr: na, value: v, note: "חבורה אחת; זה מספר הדמויות בה (פרק 14)." };
    }
    var expr = dungeonNa || r.na;
    if (!expr && m) {
      var raw = m.kinds[r.kind][2], b = /^([^(]*?)\s*\((.*)\)$/.exec(raw);
      expr = b ? (wild && b[2].trim() !== "0" ? b[2] : (b[1].trim() !== "0" ? b[1] : b[2])) : raw;
    }
    if (!expr) return { expr: "", value: null, note: "בספר אין מספר – לבחירת שה״מ." };
    return { expr: expr, value: evalExpr(expr) };
  }

  // Hit points: 1d8 per hit die plus the bonus ("4+1" -> 4d8+1), at least 1 each.
  function hitPoints(r, count) {
    if (!r.mon || !count) return [];
    var hd = D.monsters[r.mon].kinds[r.kind][3], m = /^(\d+)([+−-]\d+)?\**(\s|$)/.exec(hd);
    if (!m) return [];
    var dice = +m[1], plus = m[2] ? +m[2].replace("−", "-") : 0, hp = [];
    for (var i = 0; i < Math.min(count, 60); i++) hp.push(Math.max(1, roll(dice, 8) + plus));
    return hp;
  }

  // ---------------------------------------------------------------- one encounter
  function rollEncounter() {
    var r = { when: Date.now(), mode: mode, level: +level.value, terrain: +terrain.value, light: +light.value,
              check: check.value, pre: pre.checked, lines: [] };
    var t = r.terrain, wild = mode === "wild";
    r.where = wild ? D.terrains[t] : D.dungeon[r.level][0];
    if (r.check) {                                       // Chance of Encounter Table, p. 92
      var die = +r.check, chance = wild ? D.chance[t] : 1, x = d(die);
      r.lines.push("בדיקת היתקלות: " + rolled("1ק" + die, x) + " – היתקלות ב־" +
                   n(chance === 1 ? "1" : "1–" + chance));
      if (x > chance) {
        r.none = true;
        if (wild && t === 8 && x === 2) r.noneNote = "באוקינוס 2 פירושו: אין היתקלות, אלא אם הספינה עוגנת בחוף בסוף " +
          "היום – אז היתקלות יבשתית (מגלגלים בשטח של החוף).";
        return r;
      }
    }
    var res, dungeonNa = null;
    if (!wild) {
      var y = d(20), row = band(D.dungeon[r.level][1], y);
      r.lines.push(D.dungeon[r.level][0] + ": " + rolled("1ק20", y));
      res = resolve(row[2], r.lines);
      dungeonNa = row[3] === "חבורה אחת" ? null : row[3];
      if (row[4]) r.tableNote = row[4];
    } else {
      var z = d(8), main = D.main[t][z - 1];
      r.lines.push("הטבלה הראשית, " + D.terrains[t] + ": " + rolled("1ק8", z) + " – " + main[2]);
      if (main[0] === "castle") return castle(r);
      if (main[0] === "city") return city(r);
      var sub = D.subs[main[0]], col = main[0] === 1 && r.pre ? 7 : main[1];
      var die12 = main[0] === 6 && t === 8 ? 10 : 12, w = d(die12);
      r.lines.push("תת־טבלה " + n(main[0]) + " (" + sub.title + ", " + sub.heads[col] + "): " + rolled("1ק" + die12, w));
      res = resolve(sub.cols[col][w - 1], r.lines);
    }
    r.he = res.he; r.mon = res.mon; r.kind = res.kind; r.href = res.href;
    var many = howMany(res, dungeonNa, wild);
    r.count = many.value; r.countExpr = many.expr; r.countNote = many.note || "";
    r.hp = hitPoints(res, r.count);
    surpriseAndDistance(r);
    r.reactions = [reaction(0)];
    return r;
  }

  function surpriseAndDistance(r) {                     // p. 92
    var p = d(6), m = d(6), mult = r.mode === "wild" ? 10 : 3;
    r.surprise = { party: p, monsters: m };
    if (p <= 2 || m <= 2) {
      var k = d(4);
      r.distance = { expr: "1ק4 × " + mult, v: k * mult };
    } else {
      var dice = [[4, 6], [2, 6], [1, 4]][r.light], v = roll(dice[0], dice[1]);
      r.distance = { expr: dice[0] + "ק" + dice[1] + " × " + mult, v: v * mult };
    }
  }

  function reaction(mod) {
    var x = roll(2, 6), total = Math.max(2, Math.min(12, x + mod));
    return { roll: x, mod: mod, total: total };
  }
  // The adjustment for the next roll after a result (p. 92): hostile −4, uncertain 0, neutral +4.
  function nextMod(total) { return total <= 6 ? -4 : total <= 9 ? 0 : 4; }
  function done(rs) {
    var last = rs[rs.length - 1].total;
    return last <= 3 || last >= 12 || rs.length >= 3;
  }

  function castle(r) {                                   // pp. 95, 98-99
    var C = D.castle, x = d(6), owner, lvl, cls;
    r.lines.push("בעל הטירה: " + rolled("1ק6", x));
    if (x === 3) {
      var y = d(6), dm = band(C.demi, y);
      r.lines.push("דמוי־אדם: " + rolled("1ק6", y));
      owner = dm[2]; lvl = dm[3]; cls = "דמוי־אדם";
    } else {
      var o = band(C.owners, x), lv = roll(1, 20);
      owner = o[2]; lvl = lv + 8; cls = o[4];
      r.lines.push("דרגה: " + rolled("1ק20 + 8", lvl));
    }
    var a = d(6), react = C.react[cls], pr = d(6), patrol = roll(2, 6);
    r.lines.push("נטייה: " + rolled("1ק6", a) + " · תגובה: " + rolled("1ק6", pr) + " · פטרול: " + rolled("2ק6", patrol));
    r.castle = { owner: owner, level: lvl, align: band(C.align, a)[2], patrol: patrol + " " + react[0],
                 react: pr >= react[3][0] ? "ידידות" : pr >= react[2][0] ? "התעלמות" : "רדיפה" };
    surpriseAndDistance(r);
    return r;
  }

  function city(r) {                                     // p. 98
    var s = d(8), p = d(20);
    r.lines.push("עיר: חלק " + rolled("1ק8", s) + ", " + rolled("1ק20", p));
    r.city = D.city[s - 1][p - 1];
    return r;
  }

  // ---------------------------------------------------------------- showing it
  function reactionHtml(r, live) {
    var rs = r.reactions, h = '<ol class="er-react">';
    rs.forEach(function (x, i) {
      var b = band(D.reactions, x.total);
      h += "<li>" + rolled("2ק6", x.roll) + (i && x.mod ? " " + n((x.mod < 0 ? "−" : "+") + Math.abs(x.mod)) + " = " + n(x.total) : "") +
        " – " + b[2] + "</li>";
    });
    h += "</ol>";
    var last = rs[rs.length - 1].total;
    if (rs.length >= 3 && last < 10 && last > 3) h += '<p class="er-end">שלושה גלגולים בלי 10 ומעלה: המפלצת תוקפת או הולכת.</p>';
    if (live && !done(rs)) {
      h += '<div class="npc-ctl er-again"><label>כריזמה של הדובר <select id="er-cha">' +
        [-2, -1, 0, 1, 2].map(function (v) {
          return '<option value="' + v + '"' + (v === 0 ? " selected" : "") + ">" + (v < 0 ? "−" : v ? "+" : "") + Math.abs(v) + "</option>";
        }).join("") + '</select></label><label>התנהגות החבורה <select id="er-beh">' +
        [[2, "ידידותית מאוד (+2)"], [1, "ידידותית (+1)"], [0, "רגילה"], [-1, "מאיימת (−1)"], [-2, "גסה ומאיימת (−2)"]]
          .map(function (o) { return '<option value="' + o[0] + '"' + (o[0] === 0 ? " selected" : "") + ">" + o[1] + "</option>"; })
          .join("") + '</select></label><button type="button" id="er-react">גלגול תגובה נוסף</button></div>';
    }
    return h;
  }

  function surpriseHtml(r) {
    var s = r.surprise, pS = s.party <= 2, mS = s.monsters <= 2, dist = r.distance;
    var h = "<dt>הפתעה</dt><dd>החבורה " + rolled("1ק6", s.party) + (pS ? " – <b>מופתעת</b>" : " – לא מופתעת") +
      " · המפלצות " + rolled("1ק6", s.monsters) + (mS ? " – <b>מופתעות</b>" : " – לא מופתעות");
    if (pS && mS) h += '<span class="tr-notes">שני הצדדים מאבדים סיבוב אחד, ואחריו ממשיכים כאילו איש לא הופתע.</span>';
    else if (pS) h += '<span class="tr-notes">המפלצות יכולות להתחמק, לתקוף בסיבוב חינם או לנצל את המצב אחרת.</span>';
    else if (mS) h += '<span class="tr-notes">החבורה יכולה להתחמק בלי שיבחינו בה, לתקוף בסיבוב חינם, או לנצל את המצב אחרת.</span>';
    if (r.mon && D.monsters[r.mon].surprise) h += '<span class="tr-notes">בתיאור המפלצת: ' + D.monsters[r.mon].surprise + "</span>";
    h += "</dd><dt>מרחק</dt><dd>" + rolled(dist.expr, dist.v) + " מ׳";
    if (pS !== mS) h += '<span class="tr-notes">הצד המופתע מבחין בצד השני רק במחצית המרחק – ' + n(Math.floor(dist.v / 2)) + " מ׳.</span>";
    return h + "</dd>";
  }

  function render(r, live) {
    var h = '<div class="tr-res er-res"><p class="tr-sub">' + esc(r.where) + "</p>";
    if (r.none) {
      return h + '<h3 class="tr-head">אין היתקלות</h3><p class="tr-total">' + r.lines.join("<br>") + "</p>" +
        (r.noneNote ? '<p class="note">' + r.noneNote + "</p>" : "") + "</div>";
    }
    if (r.city) {
      return h + '<h3 class="tr-head">' + r.city + '</h3><p class="tr-total">' + r.lines.join("<br>") + "</p>" +
        '<p class="note">בן עיר: הטבלה נותנת רק את המקצוע – את הדרגה, הכוונה והסיפור שה״מ מחליט. ' +
        '<a href="encounters.html#city">היתקלויות עירוניות</a></p></div>';
    }
    if (r.castle) {
      var c = r.castle;
      return h + '<h3 class="tr-head">פטרול מטירה: ' + c.patrol + '</h3><p class="tr-total">' + r.lines.join("<br>") + "</p>" +
        '<dl class="facts"><dt>בעל הטירה</dt><dd>' + c.owner + " בדרגה " + n(c.level) + ", " + c.align + "</dd>" +
        "<dt>תגובה</dt><dd><b>" + c.react + '</b> <a href="encounters.html#castle">(מה זה אומר)</a></dd>' +
        surpriseHtml(r) + "</dl></div>";
    }
    var m = r.mon && D.monsters[r.mon], k = m ? m.kinds[r.kind] : null;
    var count = r.count !== null && r.count !== undefined ? n(r.count) + " × " : "";
    h += '<h3 class="tr-head">' + count + link(r.href, r.he) +
      (m ? ' <span class="tr-sub">עמ׳ ' + n(m.pg) + "</span>" : "") + "</h3>";
    h += '<p class="tr-total">' + r.lines.join("<br>") + "</p>";
    h += '<dl class="facts"><dt>מספר</dt><dd>' +
      (r.countExpr ? (r.count !== null ? rolled(r.countExpr, r.count) : "לפי התיאור: " + diceHtml(r.countExpr)) : "–") +
      (r.countNote ? '<span class="tr-notes">' + r.countNote + "</span>" : "") +
      (r.tableNote ? '<span class="tr-notes">בטבלה: ' + r.tableNote + "</span>" : "") + "</dd>";
    if (r.hp && r.hp.length) h += "<dt>נקודות פגיעה</dt><dd>" + r.hp.map(n).join(", ") +
      (r.count > r.hp.length ? " …" : "") + "</dd>";
    h += surpriseHtml(r);
    h += "<dt>תגובה</dt><dd>" + reactionHtml(r, live) + "</dd></dl>";
    if (k) {
      h += k[1];
      h += '<details class="er-sum"><summary>תיאור קצר</summary><p>' + m.sum + ' <a href="' + m.href + '">התיאור במלואו</a></p></details>';
    } else if (r.href) {
      h += '<p class="note"><a href="' + r.href + '">הדף של המקצוע</a> – הנתונים לפי הדרגה.</p>';
    }
    return h + "</div>";
  }

  function title(r) {
    if (r.none) return "אין היתקלות";
    if (r.city) return r.city;
    if (r.castle) return "פטרול מטירה";
    return (r.count ? r.count + " × " : "") + r.he.replace(/<[^>]+>/g, "");
  }

  function show(r) {
    out.innerHTML = render(r, true);
    var b = document.getElementById("er-react");
    if (b) b.addEventListener("click", function () {
      var rs = r.reactions, cha = +document.getElementById("er-cha").value, beh = +document.getElementById("er-beh").value;
      rs.push(reaction(nextMod(rs[rs.length - 1].total) + cha + beh));
      store(); show(r);
    });
  }
  function load() {
    try { saved = JSON.parse(localStorage.getItem(KEY) || "[]") || []; } catch (e) { saved = []; }
    if (!Array.isArray(saved)) saved = [];
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(saved.slice(0, KEEP))); } catch (e) {} }
  function drawHistory() {
    hist.innerHTML = saved.slice(1).map(function (r) {
      var when = new Date(r.when);
      var stamp = isNaN(when) ? "" : when.toLocaleString("he-IL", { day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" });
      return '<li><details><summary><b>' + esc(title(r)) + '</b><span class="npc-line">' + esc(r.where) + " · " + stamp +
        "</span></summary>" + render(r, false) + "</details></li>";
    }).join("");
    var empty = saved.length < 2;
    hist.hidden = empty;
    document.getElementById("er-clear").hidden = empty;
  }
  function setMode(m) {
    mode = m;
    modes.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-mode") === m)); });
    [].forEach.call(document.querySelectorAll("[data-for]"), function (el) { el.hidden = el.getAttribute("data-for") !== m; });
  }
  function go() {
    var r = rollEncounter();
    saved.unshift(r); saved = saved.slice(0, KEEP); store();
    show(r); drawHistory();
  }

  modes.forEach(function (b) { b.addEventListener("click", function () { setMode(b.getAttribute("data-mode")); }); });
  document.getElementById("er-roll").addEventListener("click", go);
  document.getElementById("er-clear").addEventListener("click", function () { saved = saved.slice(0, 1); store(); drawHistory(); });
  document.getElementById("er-copy").addEventListener("click", function () {
    var el = out.cloneNode(true);
    [].forEach.call(el.querySelectorAll(".er-again, details"), function (x) { x.remove(); });
    out.appendChild(el); el.hidden = false;
    var text = el.innerText.replace(/\n{3,}/g, "\n\n").trim();
    el.remove();
    if (!text) return;
    var b = document.getElementById("er-copy"), l = b.textContent;
    var ok = function () { b.textContent = "הועתק"; setTimeout(function () { b.textContent = l; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(ok, function () {});
  });

  load();
  if (saved.length) {
    var s = saved[0];
    setMode(s.mode === "wild" ? "wild" : "dungeon");
    if (D.dungeon[s.level]) level.value = s.level;
    if (D.terrains[s.terrain]) terrain.value = s.terrain;
    light.value = s.light; check.value = s.check || ""; pre.checked = !!s.pre;
    try { show(s); } catch (e) { saved = []; store(); }
  }
  drawHistory();
})();
