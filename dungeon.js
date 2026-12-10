/* Dungeon stocker for ref/dungeon-stocker.html. Data: window.DG_DATA, built by reference.dg_data() from
   data/campaign.py (Room Contents Table, Unguarded Treasure Table, traps, specials, p. 260), data/dungeon_stock.py
   and the encounter roller's dungeon tables (pp. 93-94) and stat blocks (chapter 14).
   Book: two 1d6 rolls per room (p. 260); the monster, its number and stats from the level's table; monster treasure
   by its treasure type (chapter 16); other treasure from the Unguarded Treasure Table; trap places; no deadly traps
   on the first level. Ours: the room details, hiding places beyond the book's two, trap place weights.
   Saved under "rc-sheets:dungeon-stocker". */
(function () {
  var D = window.DG_DATA, KEY = "rc-sheets:dungeon-stocker";
  var out = document.getElementById("dg-out"), list = document.getElementById("dg-saved");
  var inLevel = document.getElementById("dg-level"), inRooms = document.getElementById("dg-rooms");
  if (!D || !out) return;

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function roll(n, s) { var t = 0; for (var i = 0; i < n; i++) t += d(s); return t; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function band(rows, v) {
    for (var i = 0; i < rows.length; i++) if (v >= rows[i][0] && v <= rows[i][1]) return rows[i];
    return rows[rows.length - 1];
  }
  // "1ק6", "2ק4+1", "1ק4×10", "3ק6 × 100" -> a number; null if it is not dice.
  function evalDice(s) {
    var t = String(s || "").replace(/,/g, "").replace(/×/g, "*").replace(/−/g, "-").replace(/\s+/g, "");
    if (!/ק/.test(t) || !/^[\dק+\-*()]+$/.test(t)) return null;
    t = t.replace(/(\d*)ק(\d+)/g, function (_, n, k) { return String(roll(+(n || 1), +k)); });
    if (!/^[\d+\-*()]+$/.test(t)) return null;
    try { return Math.max(1, Function('"use strict";return (' + t + ")")()); } catch (e) { return null; }
  }
  function tableIndex(L) { return L <= 3 ? L - 1 : L <= 5 ? 3 : L <= 7 ? 4 : 5; }       // levels 1, 2, 3, 4-5, 6-7, 8+
  function treasureIndex(L) { return L === 1 ? 0 : L <= 3 ? 1 : L <= 5 ? 2 : L <= 7 ? 3 : 4; }  // 1, 2-3, 4-5, 6-7, 8+

  // ---------------------------------------------------------------- monsters (as the encounter roller)
  function resolve(c) {
    if (c.pick) c = pick(c.pick);
    if (c.sub) c = pick(D.human);                         // "Human": subtable 3, settled column (our reading)
    if (c.pick) c = pick(c.pick);
    var r = { he: c[0], mon: c[1], href: c[2] || "", na: c[4] || null, kind: null };
    if (r.mon) {
      var m = D.monsters[r.mon];
      r.kind = pick(c[3]); r.href = m.href;
      if (c[3].length > 1) r.he += " (" + m.kinds[r.kind][0] + ")";
    }
    return r;
  }
  function monster(L) {
    var x = d(20), row = band(D.dungeon[tableIndex(L)], x), r = resolve(row[2]);
    var expr = r.na || row[3];
    r.roll = x; r.expr = expr; r.count = evalDice(expr);
    if (row[4]) r.note = row[4];
    return r;
  }

  // ---------------------------------------------------------------- treasure
  function rollCell(s) {                                  // "50%: 1ק6 × 10", "1ק6 × 1,000", "2%: חפץ אחד"
    var m = /^(\d+)%:\s*(.*)$/.exec(s), what = s;
    if (m) { if (d(100) > +m[1]) return 0; what = m[2]; }
    var v = evalDice(what);
    return v == null ? 1 : v;
  }
  function unguarded(L) {                                 // p. 260
    var row = D.unguarded[treasureIndex(L)];
    return { sp: rollCell(row[1]), gp: rollCell(row[2]), gems: rollCell(row[3]), jewels: rollCell(row[4]),
             magic: rollCell(row[5]), hide: d(100) <= 40 ? pick(D.hiding.slice(0, 2)) : pick(D.hiding) };
  }

  // ---------------------------------------------------------------- a room
  function stock(n, L) {
    var c1 = d(6), c2 = d(6), row = band(D.contents, c1);
    var room = { n: n, c1: c1, c2: c2, kind: row[3], treasure: row[4].indexOf(c2) >= 0, dress: pick(D.dressing) };
    if (room.kind === "monster") room.mon = monster(L);
    if (room.kind === "trap") {
      room.trap = Math.floor(Math.random() * D.traps.length);
      var fixed = D.trapFixed[D.traps[room.trap][0]];
      room.place = fixed != null ? fixed
                 : room.treasure && d(100) <= D.trapOnTreasure ? D.trapPlaces.length - 1
                 : Math.floor(Math.random() * (D.trapPlaces.length - 1));
    }
    if (room.kind === "special") room.special = Math.floor(Math.random() * D.specials.length);
    if (room.treasure && room.kind !== "monster") room.loot = unguarded(L);
    return room;
  }
  function wander(L) {                                    // a 1d6 table from the level's own table
    var r = [], seen = {}, tries = 0;
    while (r.length < D.wanderCount && tries++ < 200) {
      var m = monster(L);
      if (!seen[m.he]) { seen[m.he] = 1; r.push(m); }
    }
    return r;
  }
  function fresh() {
    var L = Math.max(1, Math.min(36, Math.round(+inLevel.value) || 1));
    var N = Math.max(1, Math.min(200, Math.round(+inRooms.value) || 12));
    var g = { level: L, rooms: [], id: Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36) };
    for (var i = 1; i <= N; i++) g.rooms.push(stock(i, L));
    g.wander = wander(L);
    return g;
  }

  // ---------------------------------------------------------------- text
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function num(v) { return v.toLocaleString("en"); }
  function monLine(m) { return m.count != null ? num(m.count) + " × " + m.he : m.he + " (" + m.expr + ")"; }
  function lootParts(t) {
    var p = [];
    if (t.sp) p.push(num(t.sp) + " פ״כ");
    if (t.gp) p.push(num(t.gp) + " פ״ז");
    if (t.gems) p.push(t.gems === 1 ? "אבן חן" : t.gems + " אבני חן");
    if (t.jewels) p.push(t.jewels === 1 ? "תכשיט" : t.jewels + " תכשיטים");
    if (t.magic) p.push("חפץ קסם");
    return p;
  }
  function deadly(g, room) { return g.level === 1 && D.deadly.indexOf(D.traps[room.trap][0]) >= 0; }
  function roomText(g, r) {
    var L = ["חדר " + r.n + " (" + r.c1 + "/" + r.c2 + "): " + D.kindNames[r.kind]];
    if (r.mon) L[0] += " – " + monLine(r.mon);
    if (r.trap != null) L[0] += " – " + D.traps[r.trap][0] + ", " + D.trapPlaces[r.place] + (deadly(g, r) ? " (לא קטלנית)" : "");
    if (r.special != null) L[0] += " – " + D.specials[r.special][0];
    if (r.treasure) L.push("  אוצר: " + (r.mon ? "לפי סוג האוצר של המפלצת" : lootParts(r.loot).join(", ") + "; " + r.loot.hide));
    L.push("  " + r.dress);
    return L.join("\n");
  }
  function headText(g) { return "קומה " + g.level + " · " + g.rooms.length + " חדרים"; }
  function asText(g) {
    return [headText(g)].concat(g.rooms.map(function (r) { return roomText(g, r); }))
      .concat(["משוטטים (1ק6):"]).concat(g.wander.map(function (m, i) { return (i + 1) + ". " + (m.count != null ? m.expr + " × " + m.he : m.he + " (" + m.expr + ")"); }))
      .join("\n");
  }

  // ---------------------------------------------------------------- HTML
  function die(n, s) { return '<span class="dice"><span dir="ltr">' + n + '</span>ק<span dir="ltr">' + s + "</span></span>"; }  // as bidi.dice()
  function diceHtml(s) {                                    // like bidi.dice_in()
    return esc(s).replace(/(\d*)ק(\d+)/g, function (_, a, b) { return die(a || "", b); });
  }
  function rr(f, label, i) {
    return '<button type="button" class="rr" data-f="' + f + '"' + (i != null ? ' data-i="' + i + '"' : "")
      + ' title="גלגול מחדש: ' + label + '" aria-label="גלגול מחדש: ' + label + '">↻</button>';
  }
  function monHtml(m) {
    var name = m.href ? '<a href="' + m.href + '">' + esc(m.he) + "</a>" : esc(m.he);
    var stats = m.mon ? '<details class="dg-stats"><summary>נתונים</summary>' + D.monsters[m.mon].kinds[m.kind][1] + "</details>" : "";
    return (m.count != null ? '<span class="num-ltr">' + num(m.count) + "</span> × " + name + ' <span class="muted">('
            + diceHtml(m.expr) + ")</span>" : name + ' <span class="muted">(' + diceHtml(m.expr) + ")</span>") + stats
      + (m.note ? '<span class="muted"> ' + m.note + "</span>" : "");
  }
  function lootHtml(t) {
    var p = [];
    if (t.sp) p.push('<span class="num-ltr">' + num(t.sp) + "</span> פ״כ");
    if (t.gp) p.push('<span class="num-ltr">' + num(t.gp) + "</span> פ״ז");
    if (t.gems) p.push('<a href="' + D.links.gems + '">' + (t.gems === 1 ? "אבן חן" : t.gems + " אבני חן") + "</a>");
    if (t.jewels) p.push('<a href="' + D.links.jewels + '">' + (t.jewels === 1 ? "תכשיט" : t.jewels + " תכשיטים") + "</a>");
    if (t.magic) p.push('<a href="' + D.links.magic + '">חפץ קסם</a>');
    return p.join(" · ") + ' <span class="muted">– ' + esc(t.hide) + "</span>";
  }
  function roomHtml(g, r, saved) {
    var what = "<b>" + D.kindNames[r.kind] + "</b>";
    if (r.mon) what += ": " + monHtml(r.mon);
    if (r.trap != null) {
      what += ': <a href="' + D.links.traps + '">' + esc(D.traps[r.trap][0]) + "</a>, " + esc(D.trapPlaces[r.place]) + "."
        + '<span class="dg-text">' + D.traps[r.trap][1] + (deadly(g, r) ? " <b>" + esc(D.deadlyNote) + "</b>" : "") + "</span>";
    }
    if (r.special != null) {
      what += ': <a href="' + D.links.specials + '">' + esc(D.specials[r.special][0]) + "</a>."
        + '<span class="dg-text">' + D.specials[r.special][1] + "</span>";
    }
    var loot = !r.treasure ? ""
      : '<p class="dg-loot"><b>אוצר:</b> ' + (r.mon ? "לפי סוג האוצר של המפלצת (בנתונים; " + '<a href="' + D.links.troll + '">מגלגל אוצר</a>)'
                                                    : lootHtml(r.loot)) + "</p>";
    return '<li class="dg-room"><p class="dg-head"><b>חדר ' + r.n + '</b> <span class="muted">(' + die(1, 6) + ": "
      + '<span class="num-ltr">' + r.c1 + ", " + r.c2 + "</span>)</span>" + (saved ? "" : rr("room", "חדר " + r.n, r.n - 1))
      + "</p><p>" + what + "</p>" + loot + '<p class="muted dg-dress">' + esc(r.dress) + "</p></li>";
  }
  function card(g, saved) {
    var counts = {};
    g.rooms.forEach(function (r) { counts[r.kind] = (counts[r.kind] || 0) + 1; });
    var sum = ["monster", "trap", "special", "empty"].map(function (k) { return D.kindNames[k] + " " + (counts[k] || 0); }).join(" · ")
      + " · עם אוצר " + g.rooms.filter(function (r) { return r.treasure; }).length;
    var tools = saved
      ? '<p class="npc-tools"><button type="button" class="link" data-act="show" data-id="' + g.id + '">הצגה למעלה</button> · '
        + '<button type="button" class="link" data-act="del" data-id="' + g.id + '">הסרה</button></p>'
      : "";
    return '<article class="npc dg">'
      + '<h3 class="npc-name">' + esc(headText(g)) + "</h3>"
      + '<p class="npc-line">' + esc(sum) + "</p>"
      + '<ol class="dg-rooms">' + g.rooms.map(function (r) { return roomHtml(g, r, saved); }).join("") + "</ol>"
      + '<h4 class="dg-wh">מפלצות משוטטות בקומה (' + die(1, 6) + ")" + (saved ? "" : rr("wander", "המשוטטות")) + "</h4>"
      + '<ol class="ag-wander">' + g.wander.map(function (m) { return "<li>" + monHtml(m) + "</li>"; }).join("") + "</ol>"
      + tools + "</article>";
  }

  // ---------------------------------------------------------------- state
  var state = { cur: null, saved: [] };
  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.saved) state = s; } catch (e) {}
    if (state.cur) { inLevel.value = state.cur.level; inRooms.value = state.cur.rooms.length; }
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function draw() {
    out.innerHTML = state.cur ? card(state.cur, false) : "";
    list.innerHTML = state.saved.length
      ? state.saved.map(function (g) {
          return '<li><details><summary><b>' + esc(headText(g)) + "</b></summary>" + card(g, true) + "</details></li>";
        }).join("")
      : '<li class="note">עוד לא נשמרו קומות. ״שמירה ברשימה״ מוסיף את הקומה שלמעלה.</li>';
  }

  document.getElementById("dg-new").addEventListener("click", function () { state.cur = fresh(); store(); draw(); });
  document.getElementById("dg-save").addEventListener("click", function () {
    if (!state.cur) return;
    state.saved = state.saved.filter(function (g) { return g.id !== state.cur.id; });
    state.saved.unshift(JSON.parse(JSON.stringify(state.cur)));
    store(); draw();
  });
  var copyBtn = document.getElementById("dg-copy");
  copyBtn.addEventListener("click", function () {
    if (!state.cur || !navigator.clipboard) return;
    navigator.clipboard.writeText(asText(state.cur)).then(function () {
      copyBtn.textContent = "הועתק"; setTimeout(function () { copyBtn.textContent = "העתקה כטקסט"; }, 1500);
    }, function () {});
  });
  document.getElementById("dg-print").addEventListener("click", function () { window.print(); });
  window.addEventListener("beforeprint", function () {   // print every stat block
    [].forEach.call(out.querySelectorAll(".dg-stats"), function (x) { x.open = true; });
  });
  window.addEventListener("afterprint", function () {
    [].forEach.call(out.querySelectorAll(".dg-stats"), function (x) { x.open = false; });
  });
  out.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".rr");
    if (!b || !state.cur) return;
    var g = state.cur;
    if (b.getAttribute("data-f") === "room") {
      var i = +b.getAttribute("data-i");
      g.rooms[i] = stock(i + 1, g.level);
    } else g.wander = wander(g.level);
    store(); draw();
  });
  list.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-act]");
    if (!b) return;
    var id = b.getAttribute("data-id"), act = b.getAttribute("data-act");
    if (act === "del") state.saved = state.saved.filter(function (g) { return g.id !== id; });
    if (act === "show") {
      state.cur = JSON.parse(JSON.stringify(state.saved.filter(function (g) { return g.id === id; })[0]));
      out.scrollIntoView({ block: "start" });
    }
    store(); draw();
  });

  load();
  if (!state.cur) state.cur = fresh();
  draw();
  window.RC_DG = { fresh: fresh, asText: asText };  // for tests
})();
