/* Shop and tavern generators for ref/shops.html (D.haggle is HTML, already through bidi.fix()). Data: window.SH_DATA, built by reference.shop_data() from
   data/shops.py, data/equipment.py (chapter 4 prices, pp. 62-70), data/encounters.py (City Encounters, p. 98),
   data/npc_generator.py (names, traits, wants, secrets, rumours, occupations, NPC classes p. 155) and
   data/settlement.py (tavern names).
   Book: the prices; special orders at an armorer's pace (p. 133); retainers found at the inn, never above half the
   party's level (p. 132); the people in the room from the City Encounters subtable. The rest is ours.
   The settlement size starts from the settlement generator's current settlement (rc-sheets:settlement-generator).
   Saved under "rc-sheets:shops". */
(function () {
  var D = window.SH_DATA, KEY = "rc-sheets:shops";
  var shopOut = document.getElementById("sh-out"), tavOut = document.getElementById("tv-out"),
      list = document.getElementById("sh-saved");
  var sel = { size: document.getElementById("sh-size"), shop: document.getElementById("sh-type"),
              tsize: document.getElementById("tv-size"), kind: document.getElementById("tv-kind"),
              level: document.getElementById("tv-level") };
  if (!D || !shopOut) return;

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function between(a, b) { return a + Math.floor(Math.random() * (b - a + 1)); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function weighted(w) {
    var total = 0, i; for (i = 0; i < w.length; i++) total += w[i];
    var x = Math.random() * total;
    for (i = 0; i < w.length; i++) { x -= w[i]; if (x < 0) return i; }
    return w.length - 1;
  }
  function some(a, n) {
    var c = a.slice(), r = [];
    while (r.length < n && c.length) r.push(c.splice(Math.floor(Math.random() * c.length), 1)[0]);
    return r;
  }
  function g(s, sex) {
    return String(s || "").replace(/\{([^|}]*)\|([^}]*)\}/g, function (_, m, f) { return sex === "f" ? f : m; });
  }
  function person() {
    var r = D.npc.races[weighted(D.npc.races.map(function (x) { return x.w; }))];
    var p = { race: r.key, raceHe: r.he, sex: Math.random() < 0.5 ? "m" : "f" };
    var N = D.npc.names[p.race];
    p.name = g(pick(N[p.sex]) + " " + pick(N.family), p.sex);
    p.trait = pick(D.npc.traits); p.want = pick(D.npc.wants); p.secret = pick(D.npc.secrets);
    return p;
  }
  function who(p) { return p.name + " (" + (p.race === "human" ? "" : g(p.raceHe, p.sex) + ", ") + g(p.trait, p.sex) + ")"; }

  // ---------------------------------------------------------------- money
  function coins(cp) {                                   // 1 gp = 10 sp = 100 cp (p. 62)
    var gp = Math.floor(cp / 100), sp = Math.floor(cp % 100 / 10), c = cp % 10, p = [];
    if (gp) p.push(gp.toLocaleString("en") + " פ״ז");
    if (sp) p.push(sp + " פ״כ");
    if (c) p.push(c + " פ״נ");
    return p.join(" ו־") || "0";
  }
  function price(cp, pct) {             // rounded to whole cp, sp or gp as the price grows (ours)
    var v = cp * pct / 100, step = v < 100 ? 1 : v < 1000 ? 10 : 100;
    return Math.max(1, Math.round(v / step) * step);
  }

  // ---------------------------------------------------------------- shop
  function shopTypes(size) { return D.shops.map(function (s, i) { return i; }).filter(function (i) { return size >= D.shops[i][2]; }); }
  var SG = {
    name: function (s) {
      var r = Math.random();
      var em = pick(D.shopNameA[s.type]).split("/"), sex = em[1] || "m";
      em = em[0];
      s.name = r < 0.45 ? em + " " + g(pick(D.shopNameB), sex)
             : r < 0.8 ? em + " " + D.shopOwner.replace("{name}", s.owner.name.split(" ")[0])
             : D.shops[s.type][1] + " " + D.shopOwner.replace("{name}", s.owner.name.split(" ")[0]);
    },
    owner: function (s) { s.owner = person(); SG.name(s); },
    level: function (s) { s.pl = weighted(D.priceLevels.map(function (x) { return x[2]; })); },
    stock: function (s) {
      var chance = D.stock[s.size];
      s.items = D.shops[s.type][3].map(function (i) {
        var it = D.items[i], c = it[1] >= D.dear ? chance / 2 : chance;
        if (d(100) > c) return [i, 0];
        var big = ["armor", "animal", "land", "shield"].indexOf(it[2]) >= 0;
        return [i, big ? d(2 + s.size) : d(4 + 3 * s.size)];
      });
      var t = D.shops[s.type][0];
      s.secret = (t === "general" || t === "smith") && d(100) <= D.secretChance[s.size];
    },
    curio: function (s) { s.curio = pick(D.curios); }
  };
  function freshShop() {
    var s = { kind: "shop", size: +sel.size.value };
    var types = shopTypes(s.size);
    s.type = sel.shop.value !== "" ? +sel.shop.value : pick(types);
    ["owner", "level", "stock", "curio"].forEach(function (f) { SG[f](s); });
    s.id = Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
    return s;
  }
  function orderText(it) { return D.order[it[2]] ? "הזמנה: " + D.order[it[2]] : "הזמנה: כשבוע"; }
  function shopTitle(s) { return s.name + " · " + D.shops[s.type][1]; }
  function shopLine(s) { return D.sizes[s.size] + " · מחירים: " + D.priceLevels[s.pl][0] + " (" + D.priceLevels[s.pl][1] + "%)"; }
  function shopText(s) {
    var pct = D.priceLevels[s.pl][1], L = [shopTitle(s), shopLine(s), "בעלים: " + who(s.owner)];
    s.items.forEach(function (x) {
      var it = D.items[x[0]];
      L.push("- " + it[0] + ": " + coins(price(it[1], pct)) + (x[1] ? " · במלאי " + x[1] : " · אזל (" + orderText(it) + ")"));
    });
    if (s.secret) L.push("- " + D.secretItem[0] + ": " + D.secretItem[1]);
    L.push("על המדף: " + s.curio);
    return L.join("\n");
  }

  // ---------------------------------------------------------------- tavern
  var TG = {
    name: function (t) { t.name = Math.random() < 0.6 ? pick(D.tavA) + " " + pick(D.tavB) : pick(D.tavC); },
    owner: function (t) { t.owner = person(); t.staff = between(D.staff[t.size][0], D.staff[t.size][1]); },
    quality: function (t) { t.q = weighted(D.quality.map(function (x) { return x[2][t.size]; })); },
    look: function (t) {
      t.features = some(D.features, 2).map(function (f) { return f.replace("{monster}", pick(D.featureMonsters)); });
      t.dish = pick(D.dishes);
    },
    room: function (t) {                                                   // p. 98: 1d8, then 1d20
      t.count = between(D.patrons[t.size][0], D.patrons[t.size][1]);
      t.patrons = [];
      for (var i = 0; i < Math.min(D.patronsShown, t.count); i++) { var a = d(8), b = d(20); t.patrons.push([a, b, D.city[a - 1][b - 1]]); }
      t.notable = person();
    },
    rumours: function (t) {
      t.rumours = some(D.npc.rumours, 1 + d(2)).map(function (r) {
        return [r, D.npc.truth[weighted(D.npc.truth.map(function (x) { return x[1]; }))][0]];
      });
    },
    event: function (t) { t.event = pick(D.events); },
    hire: function (t) {                                                   // p. 132
      var n = between(D.applicants[t.size][0], D.applicants[t.size][1]), top = Math.max(1, Math.floor(t.level / 2));
      t.hire = [];
      for (var i = 0; i < n; i++) {
        var p = person();
        if (d(100) <= D.applicantLevel) {
          var c = D.npc.humanClass[weighted([2, 4, 2, 2, 1, 1])];        // p. 155, 1d12 bands as weights
          p.job = p.race === "human" ? g(c[2], p.sex) + " בדרגה " + d(top) : g(p.raceHe, p.sex) + " בדרגה " + d(top);
        } else p.job = g(pick(D.npc.occupations)[0], p.sex);
        t.hire.push(p);
      }
    }
  };
  function freshTavern() {
    var t = { kind: "tavern", size: +sel.tsize.value, level: Math.max(1, Math.min(36, Math.round(+sel.level.value) || 1)) };
    var kw = [[3, 1], [1, 1], [1, 2], [1, 2]][t.size];                       // ours
    t.inn = sel.kind.value !== "" ? +sel.kind.value : weighted(kw);
    ["name", "owner", "quality", "look", "room", "rumours", "event", "hire"].forEach(function (f) { TG[f](t); });
    t.id = Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
    return t;
  }
  function menu(t) {
    var pct = D.quality[t.q][1];
    return D.menu.filter(function (m) { return t.inn || !m[2]; }).map(function (m) { return [m[0], coins(price(m[1], pct))]; });
  }
  function tavTitle(t) { return D.kinds[t.inn][0] + " ״" + t.name + "״"; }
  function tavLine(t) { return D.sizes[t.size] + " · " + D.kinds[t.inn][1] + " · איכות: " + D.quality[t.q][0]; }
  function hireText(p) { return p.name + " – " + p.job; }
  function tavText(t) {
    var L = [tavTitle(t), tavLine(t), "בעלים: " + who(t.owner) + "; עוד " + t.staff + " עובדים", "מה רואים: " + t.features.join("; "),
             "מנת הבית: " + t.dish, "תפריט:"];
    menu(t).forEach(function (m) { L.push("- " + m[0] + ": " + m[1]); });
    L.push("הערב: " + t.count + " אנשים, ביניהם " + t.patrons.map(function (x) { return x[2]; }).join(", "),
           "מישהו מעניין: " + who(t.notable) + ", רוצה " + g(t.notable.want, t.notable.sex), "קורה הערב: " + t.event,
           "מחפשי עבודה: " + (t.hire.length ? t.hire.map(hireText).join("; ") : "אין"), "שמועות:");
    t.rumours.forEach(function (r) { L.push("- " + r[0] + " (" + r[1] + ")"); });
    return L.join("\n");
  }

  // ---------------------------------------------------------------- HTML
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function rr(f, label) {
    return '<button type="button" class="rr" data-f="' + f + '" title="גלגול מחדש: ' + label + '" aria-label="גלגול מחדש: ' + label + '">↻</button>';
  }
  function secret(text) {
    return ' <details class="npc-secret set-inline"><summary>סוד</summary><p>' + esc(text) + "</p></details>";
  }
  function tools(x, saved) {
    return saved ? '<p class="npc-tools"><button type="button" class="link" data-act="show" data-id="' + x.id + '">הצגה למעלה</button> · '
      + '<button type="button" class="link" data-act="del" data-id="' + x.id + '">הסרה</button></p>' : "";
  }
  function shopCard(s, saved) {
    var r = function (f, l) { return saved ? "" : rr(f, l); }, pct = D.priceLevels[s.pl][1];
    var rows = s.items.map(function (x) {
      var it = D.items[x[0]];
      return "<tr" + (x[1] ? "" : ' class="muted"') + "><td>" + esc(it[0]) + (it[3] ? ' <span class="muted">' + it[3] + "</span>" : "")
        + "</td><td>" + esc(coins(price(it[1], pct))) + "</td><td>" + (x[1] ? x[1] : "אזל · " + esc(orderText(it))) + "</td></tr>";
    }).join("");
    if (s.secret) rows += "<tr><td>" + esc(D.secretItem[0]) + "</td><td>" + esc(coins(D.secretCp)) + "</td><td>" + esc(D.secretItem[1]) + "</td></tr>";
    return '<article class="npc">'
      + '<h3 class="npc-name">' + esc(shopTitle(s)) + r("owner", "שם ובעלים") + "</h3>"
      + '<p class="npc-line">' + esc(shopLine(s)) + r("level", "רמת המחירים") + "</p>"
      + '<dl class="facts npc-facts"><dt>בעלים</dt><dd>' + esc(who(s.owner)) + ". רוצה " + esc(g(s.owner.want, s.owner.sex)).replace(/\.$/, "") + "."
        + secret(g(s.owner.secret, s.owner.sex)) + "</dd>"
      + "<dt>על המדף</dt><dd>" + esc(s.curio) + r("curio", "פריט מוזר") + "</dd></dl>"
      + '<div class="tbl"><table class="rolltbl sh-items"><thead><tr><th>פריט</th><th>מחיר</th><th>במלאי'
        + r("stock", "המלאי") + "</th></tr></thead><tbody>" + rows + "</tbody></table></div>"
      + '<p class="note">' + D.haggle + "</p>" + tools(s, saved) + "</article>";
  }
  function tavCard(t, saved) {
    var r = function (f, l) { return saved ? "" : rr(f, l); };
    var patrons = t.patrons.map(function (x) {
      return esc(x[2]) + ' <span class="muted">(<span class="num-ltr">' + x[0] + "/" + x[1] + "</span>)</span>";
    }).join(" · ");
    var hire = t.hire.length ? '<ul class="set-ul">' + t.hire.map(function (p) {
      return "<li>" + esc(hireText(p)) + ' <span class="muted">(' + esc(g(p.trait, p.sex)) + ")</span></li>";
    }).join("") + "</ul>" : "אין הערב.";
    var rumours = '<ul class="set-ul">' + t.rumours.map(function (x) {
      return "<li>" + esc(x[0]) + ' <details class="npc-secret set-inline"><summary>נכונה?</summary><p>' + esc(x[1]) + "</p></details></li>";
    }).join("") + "</ul>";
    var menuRows = menu(t).map(function (m) { return "<tr><td>" + esc(m[0]) + "</td><td>" + esc(m[1]) + "</td></tr>"; }).join("");
    return '<article class="npc">'
      + '<h3 class="npc-name">' + esc(tavTitle(t)) + r("name", "שם") + "</h3>"
      + '<p class="npc-line">' + esc(tavLine(t)) + r("quality", "איכות") + "</p>"
      + '<dl class="facts npc-facts">'
      + "<dt>בעלים</dt><dd>" + esc(who(t.owner)) + "; עוד " + t.staff + " עובדים." + r("owner", "בעלים") + secret(g(t.owner.secret, t.owner.sex)) + "</dd>"
      + "<dt>מה רואים</dt><dd>" + esc(t.features.join("; ")) + ". מנת הבית: " + esc(t.dish) + "." + r("look", "מה רואים") + "</dd>"
      + "<dt>הערב</dt><dd>" + t.count + " אנשים, ביניהם: " + patrons + r("room", "מי בחדר ומישהו מעניין")
        + "<br>מישהו מעניין: " + esc(who(t.notable)) + ", רוצה " + esc(g(t.notable.want, t.notable.sex)).replace(/\.$/, "") + "."
        + secret(g(t.notable.secret, t.notable.sex)) + "</dd>"
      + "<dt>קורה הערב</dt><dd>" + esc(t.event) + r("event", "אירוע") + "</dd>"
      + "<dt>מחפשי עבודה</dt><dd>" + hire + r("hire", "מחפשי עבודה") + "</dd>"
      + "<dt>שמועות</dt><dd>" + rumours + r("rumours", "שמועות") + "</dd></dl>"
      + '<div class="tbl"><table class="rolltbl narrow"><thead><tr><th>בתפריט</th><th>מחיר</th></tr></thead><tbody>'
      + menuRows + "</tbody></table></div>" + tools(t, saved) + "</article>";
  }

  // ---------------------------------------------------------------- state
  var state = { shop: null, tavern: null, saved: [] };
  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.saved) state = s; } catch (e) {}
    if (!state.shop) {                                   // start from the settlement generator's settlement
      try {
        var st = JSON.parse(localStorage.getItem("rc-sheets:settlement-generator") || "null");
        if (st && st.cur) { sel.size.value = st.cur.size; sel.tsize.value = st.cur.size; }
      } catch (e) {}
    } else { sel.size.value = state.shop.size; }
    if (state.tavern) { sel.tsize.value = state.tavern.size; sel.level.value = state.tavern.level; }
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function title(x) { return x.kind === "shop" ? shopTitle(x) : tavTitle(x); }
  function draw() {
    shopOut.innerHTML = state.shop ? shopCard(state.shop, false) : "";
    tavOut.innerHTML = state.tavern ? tavCard(state.tavern, false) : "";
    list.innerHTML = state.saved.length
      ? state.saved.map(function (x) {
          return '<li><details><summary><b>' + esc(title(x)) + '</b> <span class="npc-line">'
            + esc(x.kind === "shop" ? shopLine(x) : tavLine(x)) + "</span></summary>"
            + (x.kind === "shop" ? shopCard(x, true) : tavCard(x, true)) + "</details></li>";
        }).join("")
      : '<li class="note">עוד לא נשמרו חנויות ומסבאות.</li>';
  }
  function fillTypes() {                                 // only the shops a settlement of this size has
    var size = +sel.size.value, cur = sel.shop.value;
    sel.shop.innerHTML = '<option value="">אקראית</option>' + shopTypes(size).map(function (i) {
      return '<option value="' + i + '">' + D.shops[i][1] + "</option>";
    }).join("");
    if (cur !== "" && shopTypes(size).indexOf(+cur) >= 0) sel.shop.value = cur;
  }
  function save(x) {
    state.saved = state.saved.filter(function (y) { return y.id !== x.id; });
    state.saved.unshift(JSON.parse(JSON.stringify(x)));
    store(); draw();
  }
  function copy(btn, text) {
    if (!navigator.clipboard) return;
    navigator.clipboard.writeText(text).then(function () {
      var was = btn.textContent; btn.textContent = "הועתק"; setTimeout(function () { btn.textContent = was; }, 1500);
    }, function () {});
  }

  sel.size.addEventListener("change", fillTypes);
  document.getElementById("sh-new").addEventListener("click", function () { state.shop = freshShop(); store(); draw(); });
  document.getElementById("tv-new").addEventListener("click", function () { state.tavern = freshTavern(); store(); draw(); });
  document.getElementById("sh-save").addEventListener("click", function () { if (state.shop) save(state.shop); });
  document.getElementById("tv-save").addEventListener("click", function () { if (state.tavern) save(state.tavern); });
  document.getElementById("sh-copy").addEventListener("click", function (e) { if (state.shop) copy(e.target, shopText(state.shop)); });
  document.getElementById("tv-copy").addEventListener("click", function (e) { if (state.tavern) copy(e.target, tavText(state.tavern)); });
  function reroll(gen, x, e, out) {
    var b = e.target.closest && e.target.closest(".rr");
    if (!b || !x) return;
    gen[b.getAttribute("data-f")](x);
    store(); draw();
  }
  shopOut.addEventListener("click", function (e) { reroll(SG, state.shop, e); });
  tavOut.addEventListener("click", function (e) { reroll(TG, state.tavern, e); });
  list.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-act]");
    if (!b) return;
    var id = b.getAttribute("data-id"), act = b.getAttribute("data-act");
    var x = state.saved.filter(function (y) { return y.id === id; })[0];
    if (act === "del") state.saved = state.saved.filter(function (y) { return y.id !== id; });
    if (act === "show" && x) {
      state[x.kind] = JSON.parse(JSON.stringify(x));
      (x.kind === "shop" ? shopOut : tavOut).scrollIntoView({ block: "start" });
    }
    store(); draw();
  });

  load();
  fillTypes();
  if (!state.shop) state.shop = freshShop();
  if (!state.tavern) state.tavern = freshTavern();
  draw();
  window.RC_SHOPS = { shop: freshShop, tavern: freshTavern, shopText: shopText, tavText: tavText };  // for tests
})();
