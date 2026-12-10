/* Settlement generator for ref/settlement-generator.html. Data: window.SET_DATA, built by reference.settle_data()
   from data/settlement.py, data/campaign.py (pp. 257-259), data/npcs.py (p. 133), data/encounters.py (p. 98) and
   data/npc_generator.py (names, traits, wants, secrets, rumours).
   Book: sizes and populations (p. 257), water, buildings and walls (p. 258), places, the 1-100 wagon caravans and
   the treasury's tenth (p. 258), businesses and languages (p. 258), history (p. 257), NPCs to prepare (p. 258),
   government (p. 259), Thieves' Guild branches (p. 134), specialists (p. 133), City Encounters (p. 98).
   Chances, counts, names and events are ours. Saved under "rc-sheets:settlement-generator". */
(function () {
  var D = window.SET_DATA, KEY = "rc-sheets:settlement-generator";
  var out = document.getElementById("set-out"), list = document.getElementById("set-saved");
  var sel = { size: document.getElementById("set-size"), where: document.getElementById("set-where"),
              trade: document.getElementById("set-trade") };
  if (!D || !out) return;
  var PLACE = ["הכפר", "העיירה", "העיירה", "העיר"];

  // ---------------------------------------------------------------- dice
  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function roll(n, s) { var t = 0; for (var i = 0; i < n; i++) t += d(s); return t; }
  function between(a, b) { return a + Math.floor(Math.random() * (b - a + 1)); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function chance(p) { return Math.random() * 100 < p; }
  function weighted(items, w) {
    var total = 0, i; for (i = 0; i < items.length; i++) total += w(items[i], i);
    var x = Math.random() * total;
    for (i = 0; i < items.length; i++) { x -= w(items[i], i); if (x < 0) return i; }
    return items.length - 1;
  }
  function some(a, n) {  // n distinct items of a
    var c = a.slice(), r = [];
    while (r.length < n && c.length) r.push(c.splice(Math.floor(Math.random() * c.length), 1)[0]);
    return r;
  }

  // ---------------------------------------------------------------- people (tables of the NPC generator)
  function g(s, sex, x) {
    return String(s || "").replace(/\{place\}/g, x && x.place || "").replace(/\{n\}/g, x && x.n || "")
      .replace(/\{lv\}/g, x && x.lv || "")
      .replace(/\{([^|}]*)\|([^}]*)\}/g, function (_, m, f) { return sex === "f" ? f : m; });
  }
  function person(role) {
    var r = D.npc.races[weighted(D.npc.races, function (x) { return x.w; })];
    var p = { race: r.key, raceHe: r.he, sex: Math.random() < 0.5 ? "m" : "f", role: role || "" };
    var N = D.npc.names[p.race];
    p.first = pick(N[p.sex]); p.family = pick(N.family);
    p.age = D.npc.ages[weighted(D.npc.ages, function (x) { return x.w; })].he;
    p.trait = pick(D.npc.traits); p.want = pick(D.npc.wants); p.secret = pick(D.npc.secrets);
    return p;
  }

  // ---------------------------------------------------------------- one generator per part
  var GEN = {
    name: function (s) {
      s.name = Math.random() < 0.6 ? pick(D.nameHead) + " " + pick(D.nameTail) : pick(D.nameForeign);
    },
    site: function (s) { s.water = weighted(D.water, function (x) { return x[1]; }); GEN.biz(s); GEN.spec(s); },
    build: function (s) {
      s.age = between(0, D.age.length - 1);
      s.years = between(D.age[s.age][1][0], D.age[s.age][1][1]);
    },
    wall: function (s) {                                                      // p. 258
      var c = D.wallChance[s.size][s.wild ? 0 : 1];
      if (!chance(c)) { s.wall = null; return; }
      var kinds = D.walls.filter(function (w) { return s.size >= w[1] && s.size <= w[2]; });
      var k = pick(kinds), stone = k === D.walls[D.walls.length - 1];
      s.wall = { kind: k[0], h: between(3, 10), gates: 2 + (D.extraGates[s.size] ? d(D.extraGates[s.size]) : 0),
                 siege: stone && chance(50), moat: k !== D.walls[0] && chance(D.moat) };
    },
    gov: function (s) {                                                       // p. 259
      var w = [D.feudalWeight].concat(D.govWeights);
      var i = weighted(w, function (x) { return x; }) - 1;                     // -1 = feudal
      if (s.size === 0 && i >= 0 && Math.random() < 0.5) i = -1;               // ours: most villages have a lord
      s.gov = i;
      GEN.ruler(s);
    },
    ruler: function (s) {
      var opts = s.gov < 0 ? D.rulers.feudal[s.size] : D.rulers[s.gov];
      s.rulerT = pick(opts);
      s.rulerN = 2 + d(4);
      s.rulerLv = 8 + d([4, 6, 8, 12][s.size]);
      s.ruler = person("");
    },
    places: function (s) {                                                    // p. 258, counts ours
      var G = D.guilds[s.size], T = D.temples[s.size];
      s.guilds = G ? roll(G[0], G[1]) + G[2] : 0;
      s.mages = chance(D.mageGuild[s.size]);
      s.temples = T[0] ? roll(T[0], T[1]) + T[2] : T[2];
      s.wagons = d(100); s.weeks = d(D.caravanWeeks[1]);
    },
    biz: function (s) {                                                       // p. 258, counts ours
      var open = D.water[s.water][2];
      var pool = D.businesses.filter(function (b) {
        return D.always.indexOf(b) < 0 && (open || D.waterOnly.indexOf(b) < 0)
          && (s.size > 0 || D.notInVillage.indexOf(b) < 0);
      });
      var c = D.bizCount[s.size];
      s.biz = D.always.concat(some(pool, between(c[0], c[1]) - D.always.length));
      s.biz.sort(function (a, b) { return a.localeCompare(b, "he"); });
      GEN.tavern(s);
    },
    tavern: function (s) {
      s.tavern = Math.random() < 0.6 ? pick(D.tavernA) + " " + pick(D.tavernB) : pick(D.tavernC);
    },
    lang: function (s) {                                                      // p. 258, chances ours
      var c = D.langCount[s.size], names = Object.keys(D.langWeights), r = [];
      var n = between(c[0], c[1]);
      while (r.length < n) {
        var x = names[weighted(names, function (k) { return D.langWeights[k]; })];
        if (r.indexOf(x) < 0) r.push(x);
      }
      s.langs = r;
    },
    history: function (s) {                                                   // p. 257, events ours
      s.war = pick(D.wars); s.warN = between(10, Math.max(12, Math.min(s.years - 1, 200)));
      s.recent = pick(D.recent); s.recentN = between(2, 15);
    },
    people: function (s) {                                                    // p. 258
      var roles = some(D.roles, D.notableCount[s.size]);
      var secrets = some(D.npc.secrets, roles.length), wants = some(D.npc.wants, roles.length);
      s.people = roles.map(function (r, i) { var p = person(r); p.secret = secrets[i]; p.want = wants[i]; return p; });
      s.people.forEach(function (p) { if (/חנות/.test(p.role)) p.shop = pickShop(s); });
    },
    spec: function (s) {                                                      // p. 133, chances ours
      var open = D.water[s.water][2];
      s.spec = D.specialists.filter(function (x) { return (!x[2] || open) && chance(x[1][s.size]); })
        .map(function (x) { return x[0]; });
    },
    rumours: function (s) {
      s.rumours = some(D.npc.rumours, D.rumourCount[s.size]).map(function (r) {
        return [r, D.npc.truth[weighted(D.npc.truth, function (x) { return x[1]; })][0]];
      });
    },
    street: function (s) {                                                    // p. 98: 1d8, then 1d20
      s.street = [];
      for (var i = 0; i < D.streetCount; i++) { var a = d(8), b = d(20); s.street.push([a, b, D.city[a - 1][b - 1]]); }
    }
  };
  function pickShop(s) {
    var b = s.biz.filter(function (x) { return x !== "איכר"; });
    return b.length ? pick(b) : "";
  }

  function fresh() {
    var s = {};
    s.size = sel.size.value !== "" ? +sel.size.value : weighted(D.sizeWeight, function (x) { return x; });
    s.wild = sel.where.value !== "" ? sel.where.value === "wild" : Math.random() < 0.5;
    s.trade = sel.trade.value !== "" ? sel.trade.value === "yes" : chance([25, 50, 80, 100][s.size]);  // ours
    var P = D.population[s.size], r = Math.random();
    s.pop = Math.round(P[0] + (P[1] - P[0]) * (s.size === 3 ? r * r : r));
    s.water = weighted(D.water, function (x) { return x[1]; });
    ["name", "build", "wall", "gov", "places", "biz", "lang", "history", "people", "spec", "rumours", "street"]
      .forEach(function (f) { GEN[f](s); });
    s.id = Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
    return s;
  }

  // ---------------------------------------------------------------- text
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function num(n) { return n.toLocaleString("en"); }
  function place(s) { return PLACE[s.size]; }
  function sizeLine(s) {
    return D.sizes[s.size] + " · " + num(s.pop) + " תושבים · " + (s.wild ? "ליד שטח פראי מסוכן" : "באזור מיושב")
      + (s.trade ? " · על דרך מסחר" : "");
  }
  function siteText(s) { return D.water[s.water][0] + ". " + D.farms; }
  function buildText(s) {
    return D.age[s.age][0] + ", נוסד לפני " + num(s.years) + " שנה. " + (s.age ? D.buildOld : D.buildNew) + " "
      + D.streets[s.size] + (s.size > 0 ? " " + D.quarters : "");
  }
  function wallText(s) {
    var w = s.wall;
    if (!w) return "אין חומה.";
    return w.kind + ", בגובה " + w.h + " מ׳, עם " + w.gates + " שערים; לכל שער צריח, לרוב מאבן."
      + (w.siege ? " " + D.siege : "") + (w.moat ? " מסביב חפיר עם גשרים נפתחים." : "");
  }
  function who(p) { return (p.race === "human" ? "" : g(p.raceHe, p.sex) + ", ") + g(p.age, p.sex); }  // race unless human
  function rulerName(p) { return g(p.first + " " + p.family, p.sex); }
  function govName(s) { return s.gov < 0 ? D.feudal[0] : D.govs[s.gov][0]; }
  function govText(s) { return s.gov < 0 ? D.feudal[1] : D.govs[s.gov][1]; }
  function rulerText(s) {
    var p = s.ruler, t = g(s.rulerT, p.sex, { place: place(s), n: s.rulerN, lv: s.rulerLv });
    var lead = /^(מועצה|אספת)/.test(t) ? "; בראשה – " : ": ";
    return t + lead + rulerName(p) + " (" + who(p) + ", " + g(p.trait, p.sex) + ")";
  }
  function placeList(s) {                                                     // p. 258
    var r = [];
    r.push(s.size ? "כיכר השוק: האיכרים מביאים את תוצרתם מוקדם בכל בוקר, וזמן קצר אחרי עלות השחר באים הקונים."
                  : "יום שוק פעם בשבוע: האיכרים מהסביבה מביאים את תוצרתם.");
    if (s.size === 1) r.push("חנות כל־בו שבה אפשר לקנות את רוב הפריטים.");
    if (s.size >= 2 || s.trade) r.push("שוק מסחרי: סוחרים ובעלי מלאכה בדוכנים ובחנויות קטנות לאורך רחוב או שניים – רועש, צבעוני ומלא גנבים.");
    if (s.guilds) r.push("גילדות בעלי מלאכה: " + s.guilds + ". סודותיהן שמורים ואינם למכירה.");
    if (s.mages) r.push("גילדת קוסמים.");
    r.push(s.size < 2 ? "אין מחבוא של גילדת הגנבים."
                      : "גילדת הגנבים: " + Math.floor(s.pop / 1000) + " שלוחות, אחת לכל 1,000 תושבים.");
    if (s.trade) r.push("שיירת סוחרים של " + s.wagons + " עגלות מגיעה בערך כל " + (s.weeks > 1 ? s.weeks + " שבועות" : "שבוע") + ".");
    if (s.size) r.push("אוצר " + place(s) + ": מי שמגיע עם שקי זהב או אבני חן כדאי שיפקיד אותם כאן מיד; האוצר גובה עשירית מהערך.");
    r.push(s.temples > 1 ? s.temples + " מקדשים; בהם מקבלים ריפוי כוהני תמורת כסף או שירות."
                         : "מקדש אחד; בו מקבלים ריפוי כוהני תמורת כסף או שירות.");
    return r;
  }
  function bizText(s) {
    return s.biz.map(function (b) { return b === "מסבאה" ? "מסבאה ״" + s.tavern + "״" : b; }).join(" · ");
  }
  function langText(s) {
    var o = s.langs.map(function (l) { return D.langNames[l] || l; });
    return "השפה הנפוצה של האזור" + (o.length ? "; מדברים גם " + o.join(", ") : "") + ".";
  }
  function histText(s) {
    return s.war.replace("{n}", s.warN) + ". לאחרונה: " + s.recent.replace("{n}", s.recentN) + ".";
  }
  function personLine(p) {
    return g(p.role, p.sex) + (p.shop ? " (" + p.shop + ")" : "") + ": " + rulerName(p) + " – " + who(p) + ", " + g(p.trait, p.sex) + ". רוצה " + g(p.want, p.sex).replace(/\.$/, "") + ".";
  }
  var NO_SPEC = "אין כאן מומחים לשכירה; צריך לחפש ביישוב גדול יותר.";
  function specText(s) {
    return s.spec.length ? s.spec.map(function (n) { return n + " (" + D.specPay[n] + " פ״ז לחודש)"; }).join(" · ") : NO_SPEC;
  }
  function specHtml(s) {
    return s.spec.length ? s.spec.map(function (n) {
      return esc(n) + ' <span class="muted">(<span class="num-ltr">' + esc(D.specPay[n]) + "</span> פ״ז לחודש)</span>";
    }).join(" · ") : esc(NO_SPEC);
  }
  function asText(s) {
    var L = [s.name, sizeLine(s), "מיקום: " + siteText(s), "בנייה: " + buildText(s), "חומה: " + wallText(s),
             "שלטון: " + govName(s) + ". " + rulerText(s), "מקומות:"];
    placeList(s).forEach(function (x) { L.push("- " + x); });
    L.push("אנשים ועסקים: " + bizText(s), "שפות: " + langText(s), "תולדות: " + histText(s), "דב״שים:");
    s.people.forEach(function (p) { L.push("- " + personLine(p) + " סוד: " + g(p.secret, p.sex)); });
    L.push("מומחים: " + specText(s), "שמועות:");
    s.rumours.forEach(function (r) { L.push("- " + r[0] + " (" + r[1] + ")"); });
    L.push("ברחוב: " + s.street.map(function (x) { return x[2]; }).join(", "));
    return L.join("\n");
  }

  // ---------------------------------------------------------------- HTML
  function rr(f, label, i) {
    return '<button type="button" class="rr" data-f="' + f + '"' + (i != null ? ' data-i="' + i + '"' : "")
      + ' title="גלגול מחדש: ' + label + '" aria-label="גלגול מחדש: ' + label + '">↻</button>';
  }
  function ul(items) { return '<ul class="set-ul">' + items.map(function (x) { return "<li>" + x + "</li>"; }).join("") + "</ul>"; }
  function card(s, saved) {
    var r = function (f, l, i) { return saved ? "" : rr(f, l, i); };
    var people = s.people.map(function (p, i) {
      return esc(personLine(p)) + r("person", "דב״ש", i) + ' <details class="npc-secret set-inline"><summary>סוד</summary><p>'
        + esc(g(p.secret, p.sex)) + "</p></details>";
    });
    var rumours = s.rumours.map(function (x) {
      return esc(x[0]) + ' <details class="npc-secret set-inline"><summary>נכונה?</summary><p>' + esc(x[1]) + "</p></details>";
    });
    var street = s.street.map(function (x) {
      return esc(x[2]) + ' <span class="muted">(<span class="num-ltr">' + x[0] + "/" + x[1] + "</span>)</span>";
    });
    var tools = saved
      ? '<p class="npc-tools"><button type="button" class="link" data-act="show" data-id="' + s.id + '">הצגה למעלה</button> · '
        + '<button type="button" class="link" data-act="del" data-id="' + s.id + '">הסרה</button></p>'
      : "";
    return '<article class="npc">'
      + '<h3 class="npc-name">' + esc(s.name) + r("name", "שם") + "</h3>"
      + '<p class="npc-line">' + esc(sizeLine(s)) + "</p>"
      + '<dl class="facts npc-facts">'
      + "<dt>מיקום</dt><dd>" + esc(siteText(s)) + r("site", "מיקום") + "</dd>"
      + "<dt>בנייה</dt><dd>" + esc(buildText(s)) + r("build", "בנייה") + "</dd>"
      + "<dt>חומה</dt><dd>" + esc(wallText(s)) + r("wall", "חומה") + "</dd>"
      + "<dt>שלטון</dt><dd><b>" + esc(govName(s)) + "</b> – " + esc(govText(s)) + r("gov", "שלטון")
        + "<br>" + esc(rulerText(s)) + r("ruler", "השליט") + "</dd>"
      + "<dt>מקומות</dt><dd>" + ul(placeList(s).map(esc)) + r("places", "מקומות") + "</dd>"
      + "<dt>אנשים ועסקים</dt><dd>" + esc(bizText(s)) + r("biz", "אנשים ועסקים") + "</dd>"
      + "<dt>שפות</dt><dd>" + esc(langText(s)) + r("lang", "שפות") + "</dd>"
      + "<dt>תולדות</dt><dd>" + esc(histText(s)) + r("history", "תולדות") + "</dd>"
      + "<dt>דב״שים</dt><dd>" + ul(people) + r("people", "כל הדב״שים") + "</dd>"
      + "<dt>מומחים</dt><dd>" + specHtml(s) + r("spec", "מומחים") + "</dd>"
      + "<dt>שמועות</dt><dd>" + ul(rumours) + r("rumours", "שמועות") + "</dd>"
      + "<dt>ברחוב</dt><dd>" + street.join(" · ") + r("street", "מי ברחוב") + "</dd>"
      + "</dl>" + tools + "</article>";
  }

  // ---------------------------------------------------------------- state
  var state = { cur: null, saved: [] };
  function load() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.saved) state = s; } catch (e) {}
  }
  function store() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function draw() {
    out.innerHTML = state.cur ? card(state.cur, false) : "";
    list.innerHTML = state.saved.length
      ? state.saved.map(function (s) {
          return '<li><details><summary><b>' + esc(s.name) + '</b> <span class="npc-line">' + esc(sizeLine(s))
            + "</span></summary>" + card(s, true) + "</details></li>";
        }).join("")
      : '<li class="note">עוד לא נשמרו יישובים. ״שמירה ברשימה״ מוסיף את היישוב שלמעלה.</li>';
  }

  document.getElementById("set-new").addEventListener("click", function () { state.cur = fresh(); store(); draw(); });
  document.getElementById("set-save").addEventListener("click", function () {
    if (!state.cur) return;
    state.saved = state.saved.filter(function (s) { return s.id !== state.cur.id; });
    state.saved.unshift(JSON.parse(JSON.stringify(state.cur)));
    store(); draw();
  });
  var copyBtn = document.getElementById("set-copy");
  copyBtn.addEventListener("click", function () {
    if (!state.cur || !navigator.clipboard) return;
    navigator.clipboard.writeText(asText(state.cur)).then(function () {
      copyBtn.textContent = "הועתק"; setTimeout(function () { copyBtn.textContent = "העתקה כטקסט"; }, 1500);
    }, function () {});
  });
  out.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".rr");
    if (!b || !state.cur) return;
    var f = b.getAttribute("data-f"), s = state.cur;
    if (f === "person") {
      var i = +b.getAttribute("data-i"), p = person(s.people[i].role);
      if (/חנות/.test(p.role)) p.shop = pickShop(s);
      s.people[i] = p;
    } else GEN[f](s);
    store(); draw();
  });
  list.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-act]");
    if (!b) return;
    var id = b.getAttribute("data-id"), act = b.getAttribute("data-act");
    if (act === "del") state.saved = state.saved.filter(function (s) { return s.id !== id; });
    if (act === "show") {
      state.cur = JSON.parse(JSON.stringify(state.saved.filter(function (s) { return s.id === id; })[0]));
      out.scrollIntoView({ block: "start" });
    }
    store(); draw();
  });

  load();
  if (!state.cur) state.cur = fresh();
  draw();
  window.RC_SETTLE = { fresh: fresh, asText: asText };  // for tests
})();
