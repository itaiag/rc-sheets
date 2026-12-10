/* Adventure seed generator for ref/adventure-generator.html. Data: window.AG_DATA, built by reference.advgen_data()
   from data/adventure_seeds.py, data/campaign.py (scenarios, sites, dungeon types, pp. 259-261), data/encounters.py
   (Wandering Monster Tables, pp. 93-97), data/monsters.py and data/npc_generator.py (names).
   Book: the scenario and the site; special monsters are suggested, for the referee to choose (pp. 259-260); the map
   (p. 260); a wandering monster table with the special monsters in it (p. 260); dungeon types (p. 261).
   Ours: the details, patron, reward, urgency, twist, HD window and table choice per site.
   Saved under "rc-sheets:adventure-generator". */
(function () {
  var D = window.AG_DATA, KEY = "rc-sheets:adventure-generator";
  var out = document.getElementById("ag-out"), list = document.getElementById("ag-saved");
  var sel = { scen: document.getElementById("ag-scen"), site: document.getElementById("ag-site"),
              level: document.getElementById("ag-level") };
  if (!D || !out) return;

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function weighted(w) {
    var total = 0, i; for (i = 0; i < w.length; i++) total += w[i];
    var x = Math.random() * total;
    for (i = 0; i < w.length; i++) { x -= w[i]; if (x < 0) return i; }
    return w.length - 1;
  }
  function distinct(pool, n, skip) {   // n different monster indices from a pool with repeats (weights)
    var r = [], tries = 0;
    while (r.length < n && tries++ < 500) {
      var m = pick(pool);
      if (r.indexOf(m) < 0 && (!skip || skip.indexOf(m) < 0)) r.push(m);
    }
    return r;
  }
  function g(s, sex, x) {
    return String(s || "").replace(/\{gp\}/g, x && x.gp ? x.gp.toLocaleString("en") : "")
      .replace(/\{([^|}]*)\|([^}]*)\}/g, function (_, m, f) { return sex === "f" ? f : m; });
  }

  // ---------------------------------------------------------------- monsters
  function dungeonLevel(L) {
    for (var i = 0; i < D.byLevel.length; i++) if (L >= D.byLevel[i][0] && L <= D.byLevel[i][1]) return D.byLevel[i][2];
    return D.byLevel[D.byLevel.length - 1][2];
  }
  function pool(a) {
    var t = D.siteTable[a.site][0];
    if (t === "dungeon") return D.dungeon[dungeonLevel(a.level)];   // the level's table is already graded
    var all = D.terrain[t], lo = Math.max(0, Math.floor(a.level / 2) - 1), hi = a.level + 3;   // ours
    var fit = all.filter(function (m) { var h = D.monsters[m][4]; return h >= lo && h <= hi; });
    var uniq = fit.filter(function (m, i) { return fit.indexOf(m) === i; });
    return uniq.length >= D.specialCount + D.wanderCount ? fit : all;
  }

  // ---------------------------------------------------------------- one generator per part
  var GEN = {
    scen: function (a) { a.detail = pick(D.details[a.scen]); },
    site: function (a) {
      a.sight = [];
      var det = D.siteDetails[a.site].slice();
      while (a.sight.length < 2) a.sight.push(det.splice(Math.floor(Math.random() * det.length), 1)[0]);
      GEN.map(a); GEN.special(a);
    },
    map: function (a) {
      var w = D.typeWeights[a.site];
      a.dtype = D.siteTable[a.site][1] === "grid" ? weighted(w || [3, 1, 1, 1]) : -1;
    },
    special: function (a) { a.special = distinct(pool(a), D.specialCount); GEN.wander(a); },
    wander: function (a) { a.wander = distinct(pool(a), D.wanderCount - 1, a.special); },
    patron: function (a) {
      var r = D.races[weighted(D.races.map(function (x) { return x[2]; }))];
      a.pSex = Math.random() < 0.5 ? "m" : "f";
      a.patron = pick(D.patrons);
      a.pName = g(pick(D.names[r[0]][a.pSex]) + " " + pick(D.names[r[0]].family), a.pSex);
    },
    reward: function (a) { a.reward = pick(D.rewards); a.gp = 100 * a.level * d(4); },
    urgency: function (a) { a.urgency = pick(D.urgency); },
    twist: function (a) { a.twist = pick(D.twists); }
  };

  function fresh() {
    var a = {};
    a.scen = sel.scen.value !== "" ? +sel.scen.value : Math.floor(Math.random() * D.scenarios.length);
    a.site = sel.site.value !== "" ? +sel.site.value : Math.floor(Math.random() * D.sites.length);
    a.level = Math.max(1, Math.min(36, Math.round(+sel.level.value) || 1));
    ["scen", "site", "patron", "reward", "urgency", "twist"].forEach(function (f) { GEN[f](a); });
    a.id = Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
    return a;
  }

  // ---------------------------------------------------------------- text
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function title(a) { return D.scenarios[a.scen][0] + " · " + D.sites[a.site]; }
  function sub(a) {
    var t = D.siteTable[a.site][0];
    return "לחבורה בדרגה " + a.level + " · מפלצות מ" + (t === "dungeon" ? "טבלת המבוך, " + D.dungeonNames[dungeonLevel(a.level)]
                                                            : "טבלת המרחבים, " + D.terrainNames[t]);
  }
  function mapText(a) {
    return D.siteTable[a.site][1] === "grid"
      ? "מבוך על נייר משבצות (משבצת 3 × 3 מ׳). " + D.dtypes[a.dtype][0] + ": " + D.dtypes[a.dtype][1]
      : "בחוץ, על נייר משושים; כל משושה כמה עשרות או כמה מאות מטרים.";
  }
  // "ק״פ 2, מופיעים 1ק6 (2ק8)", without the parts a monster has none of (people, classes); html uses x[5], x[6]
  function stats(x, html) {
    var p = [];
    if (x[2]) p.push("ק״פ " + (html ? x[5] : x[2]));
    if (x[3]) p.push("מופיעים " + (html ? x[6] : x[3]));
    return p.join(", ");
  }
  function monText(m) { var x = D.monsters[m], t = stats(x, false); return x[0] + (t ? " (" + t + ")" : ""); }
  function monHtml(m) {
    var x = D.monsters[m], name = x[1] ? '<a href="' + x[1] + '">' + esc(x[0]) + "</a>" : esc(x[0]);
    var t = stats(x, true);
    return name + (t ? ' <span class="muted">(' + t + ")</span>" : "");
  }
  function patronText(a) { return g(a.patron, a.pSex) + (/שמועה/.test(a.patron) ? "" : " – " + a.pName); }
  function asText(a) {
    var L = [title(a), sub(a), "עלילה: " + D.scenarios[a.scen][1], "כאן: " + a.detail + ".",
             "האתר: " + D.sites[a.site] + " – " + a.sight.join("; ") + ".", "מפה: " + mapText(a),
             "מפלצות מיוחדות (לבחור אחת): " + a.special.map(monText).join("; "), "טבלת משוטטים (1ק6):",
             "1. המפלצת המיוחדת (1ק4 מהן)"];
    a.wander.forEach(function (m, i) { L.push((i + 2) + ". " + monText(m)); });
    L.push("פטרון: " + patronText(a), "שכר: " + g(a.reward, a.pSex, a), "זמן: " + a.urgency, "טוויסט: " + a.twist);
    return L.join("\n");
  }

  // ---------------------------------------------------------------- HTML
  function rr(f, label) {
    return '<button type="button" class="rr" data-f="' + f + '" title="גלגול מחדש: ' + label + '" aria-label="גלגול מחדש: ' + label + '">↻</button>';
  }
  function die(n, s) { return '<span class="dice"><span dir="ltr">' + n + '</span>ק<span dir="ltr">' + s + "</span></span>"; }  // as bidi.dice()
  var DIE4 = die(1, 4), DIE6 = die(1, 6);
  function card(a, saved) {
    var r = function (f, l) { return saved ? "" : rr(f, l); };
    var wander = '<ol class="ag-wander"><li>המפלצת המיוחדת שבחרת (' + DIE4 + " מהן)</li>"
      + a.wander.map(function (m) { return "<li>" + monHtml(m) + "</li>"; }).join("") + "</ol>";
    var tools = saved
      ? '<p class="npc-tools"><button type="button" class="link" data-act="show" data-id="' + a.id + '">הצגה למעלה</button> · '
        + '<button type="button" class="link" data-act="del" data-id="' + a.id + '">הסרה</button></p>'
      : "";
    return '<article class="npc">'
      + '<h3 class="npc-name">' + esc(title(a)) + "</h3>"
      + '<p class="npc-line">' + esc(sub(a)) + "</p>"
      + '<dl class="facts npc-facts">'
      + "<dt>עלילה</dt><dd>" + esc(D.scenarios[a.scen][1]) + "<br><b>כאן:</b> " + esc(a.detail) + "." + r("scen", "העלילה") + "</dd>"
      + "<dt>האתר</dt><dd>" + esc(a.sight.join("; ")) + "." + r("site", "פרטי האתר") + "</dd>"
      + "<dt>מפה</dt><dd>" + esc(mapText(a)) + (a.dtype >= 0 ? r("map", "סוג המבוך") : "") + "</dd>"
      + "<dt>מפלצות מיוחדות</dt><dd>" + a.special.map(monHtml).join(" · ") + r("special", "מפלצות")
        + '<br><span class="muted">לבחור אחת (או אחרת) שמתאימה לעלילה; היא המכשול העיקרי.</span></dd>'
      + "<dt>משוטטים " + DIE6 + "</dt><dd>" + wander + r("wander", "טבלת המשוטטים") + "</dd>"
      + "<dt>פטרון</dt><dd>" + esc(patronText(a)) + r("patron", "פטרון") + "</dd>"
      + "<dt>שכר</dt><dd>" + esc(g(a.reward, a.pSex, a)) + r("reward", "שכר") + "</dd>"
      + "<dt>זמן</dt><dd>" + esc(a.urgency) + r("urgency", "זמן") + "</dd>"
      + '<dt>טוויסט</dt><dd><details class="npc-secret"><summary>לחיצה לגילוי</summary><p>' + esc(a.twist)
        + r("twist", "טוויסט") + "</p></details></dd>"
      + "</dl>" + tools + "</article>";
  }

  // ---------------------------------------------------------------- state
  var state = { cur: null, saved: [] };
  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.saved) state = s; } catch (e) {}
    if (state.level) sel.level.value = state.level;
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function draw() {
    out.innerHTML = state.cur ? card(state.cur, false) : "";
    list.innerHTML = state.saved.length
      ? state.saved.map(function (a) {
          return '<li><details><summary><b>' + esc(title(a)) + '</b> <span class="npc-line">' + esc(sub(a))
            + "</span></summary>" + card(a, true) + "</details></li>";
        }).join("")
      : '<li class="note">עוד לא נשמרו הרפתקאות. ״שמירה ברשימה״ מוסיף את ההרפתקה שלמעלה.</li>';
  }

  document.getElementById("ag-new").addEventListener("click", function () {
    state.cur = fresh(); state.level = state.cur.level; store(); draw();
  });
  document.getElementById("ag-save").addEventListener("click", function () {
    if (!state.cur) return;
    state.saved = state.saved.filter(function (a) { return a.id !== state.cur.id; });
    state.saved.unshift(JSON.parse(JSON.stringify(state.cur)));
    store(); draw();
  });
  var copyBtn = document.getElementById("ag-copy");
  copyBtn.addEventListener("click", function () {
    if (!state.cur || !navigator.clipboard) return;
    navigator.clipboard.writeText(asText(state.cur)).then(function () {
      copyBtn.textContent = "הועתק"; setTimeout(function () { copyBtn.textContent = "העתקה כטקסט"; }, 1500);
    }, function () {});
  });
  out.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".rr");
    if (!b || !state.cur) return;
    var f = b.getAttribute("data-f"), det0 = out.querySelector(".npc-secret"), keep = f === "twist" || (det0 && det0.open);
    GEN[f](state.cur);
    store(); draw();
    if (keep) { var det = out.querySelector(".npc-secret"); if (det) det.open = true; }
  });
  list.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-act]");
    if (!b) return;
    var id = b.getAttribute("data-id"), act = b.getAttribute("data-act");
    if (act === "del") state.saved = state.saved.filter(function (a) { return a.id !== id; });
    if (act === "show") {
      state.cur = JSON.parse(JSON.stringify(state.saved.filter(function (a) { return a.id === id; })[0]));
      out.scrollIntoView({ block: "start" });
    }
    store(); draw();
  });

  load();
  if (!state.cur) state.cur = fresh();
  draw();
  window.RC_ADV = { fresh: fresh, asText: asText };  // for tests
})();
