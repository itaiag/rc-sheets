/* Tavern games for ref/mini-games.html. Data: window.MG_DATA, built by reference.mg_data() from data/mini_games.py.
   From the book (chapter 5, General Skills): 1d20 equal or under the score succeeds, 1 always, 20 never; in a contest
   the lower successful roll wins. Everything else (steps, points, penalties, opponents' choices) is ours. */
(function () {
  var D = window.MG_DATA;
  if (!D) return;

  function d(s) { return 1 + Math.floor(Math.random() * s); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
  function num(n) { return '<span class="num-ltr">' + String(n).replace("-", "\u2212") + "</span>"; }
  function made(roll, score) { return roll === 1 || (roll !== 20 && roll <= score); }
  function said(ok) { return ok ? "הצלחה" : "כישלון"; }

  [].forEach.call(document.querySelectorAll(".mg[data-game]"), function (box) {
    var id = box.getAttribute("data-game"), G = D.games[id], S;
    var foeSel = box.querySelector(".mg-foe"), scoreIn = box.querySelector(".mg-score"),
        rollIn = box.querySelector(".mg-roll"), stateEl = box.querySelector(".mg-state"),
        logEl = box.querySelector(".mg-log"), extra = box.querySelector(".mg-extra");

    function foe() { return G.foes[+foeSel.value]; }
    function name() { return esc(foe().name.split(",")[0]); }
    function score() { var v = parseInt(scoreIn.value, 10); return isNaN(v) ? 12 : v; }
    function myRoll() {                       // the die the player rolled, or ours when the field is empty
      var v = parseInt(rollIn.value, 10);
      rollIn.value = "";
      return v >= 1 && v <= 20 ? v : d(20);
    }
    function log(html) {
      var li = document.createElement("li");
      li.innerHTML = html;
      logEl.insertBefore(li, logEl.firstChild);
    }
    function state(html) { stateEl.innerHTML = html; }
    function finish(who) {                    // who: 1 player, -1 opponent, 0 draw
      S.over = true;
      state("<b>" + (who > 0 ? "ניצחון לשחקן!" : who < 0 ? "הניצחון של " + name() + "." : "תיקו.") + "</b>");
      buttons();
    }
    function buttons() {
      [].forEach.call(box.querySelectorAll("button[data-act]"), function (b) {
        var a = b.getAttribute("data-act");
        b.disabled = a !== "new" && (S.over || (P.off ? P.off(a) : false));
      });
    }

    // One contest roll. Returns 1 player, -1 opponent, 0 nobody, null a tie to roll again; logs both rolls.
    function contest(mine, theirs, label) {
      var a = myRoll(), b = d(20), x = made(a, mine), y = made(b, theirs), w;
      if (x && y) w = a === b ? null : a < b ? 1 : -1; else w = x ? 1 : y ? -1 : 0;
      log(label + ": השחקן " + num(a) + " (" + said(x) + "), " + name() + " " + num(b) + " (" + said(y) + "). "
        + (w === null ? "תיקו, מגלגלים שוב." : w > 0 ? "לטובת השחקן." : w < 0 ? "לטובת " + name() + "." : "שניהם נכשלו."));
      return w;
    }

    var PLAY = {
      arm: {
        start: function () { S = { pos: 0, n: 0, foeAll: false }; this.next(); },
        next: function () {                   // the opponent declares before the roll, so the player can answer
          S.foeAll = S.pos > 0 && Math.random() < 0.5;
          state((S.pos === 0 ? "הידיים באמצע." : S.pos > 0 ? "צעד אחד לטובת השחקן." : "צעד אחד לטובת " + name() + ".")
            + (S.foeAll ? " <b>מכריז על הכול או כלום:</b> " + name() + "." : ""));
        },
        act: function (a) {
          var all = a === "all" || S.foeAll, w = contest(score(), foe().score, "סיבוב " + num(++S.n) + (all ? ", הכול או כלום" : ""));
          if (w === null) { S.n--; return; }
          S.pos += w * (all ? 2 : 1);
          if (w && (all || Math.abs(S.pos) >= 2)) finish(w); else this.next();
        }
      },

      twelve: {
        show: function () { return num(S.hand.join(" + ") + " = " + S.total) + (S.burned ? ", נשרף" : ""); },
        start: function () { S = { hand: null }; extra.innerHTML = ""; state("לוחצים „יד חדשה” אחרי ששמים את ההימור."); },
        off: function (a) { return a !== "deal" && (!S.hand || S.fold) || a === "raise" && S.raised; },
        act: function (a) {
          var F = foe(), h, t;
          if (a === "deal") {
            h = [d(6), d(6)];
            var sum = function () { return h.reduce(function (x, y) { return x + y; }, 0); };
            while (sum() <= F.t) h.push(d(6));
            var again = "";
            if (F.score && sum() > 12 && made(d(20), F.score)) {   // Gambling skill: reroll the highest die
              h[h.indexOf(Math.max.apply(null, h))] = d(6);
              again = " אחת הקוביות גולגלה מחדש (מיומנות הימורים).";
            }
            t = sum();
            S = { hand: h, total: t, burned: t > 12 };
            S.foeRaise = !S.burned && t >= 11 ? Math.random() < 0.8 : Math.random() < F.bluff;
            state(name() + ": " + (h.length === 2 ? "בלי קוביות נוספות." : h.length === 3 ? "עוד קובייה אחת." : "עוד " + num(h.length - 2) + " קוביות.")
              + again + (S.foeRaise ? " <b>מעלה את ההימור.</b>" : " לא מעלה."));
            extra.innerHTML = '<details class="npc-secret"><summary>הצצה ליד (למנחה)</summary><p>' + this.show() + "</p></details>";
          } else if (a === "raise") {
            S.raised = true;
            t = S.total;
            var call = S.burned ? Math.random() < F.bluff / 2 : t >= 10 || (t >= 8 && Math.random() < 0.5) || S.foeRaise;
            if (call) state(name() + ": <b>משווה.</b> אפשר לחשוף.");
            else { S.fold = true; state("<b>פרישה של " + name() + ".</b> הקופה לשחקן."); log("פרישה של " + name() + "."); }
          } else {
            log(name() + ": " + this.show());
            state("היד של " + name() + ": " + this.show());
            extra.innerHTML = "";
            S.hand = null;
          }
        }
      },

      drink: {
        start: function () { S = { cup: 1, me: 0, foe: 0 }; this.show(); },
        show: function () {
          state("כוס " + num(S.cup) + (S.cup > 1 ? ", עונש " + num(1 - S.cup) : "") + ". השחקן: " + (S.me ? "שיכור" : "פיכח")
            + ". " + name() + ": " + (S.foe ? "כישלון אחד" : "בלי כישלונות") + ".");
        },
        act: function (a) {
          if (a === "quit") { log("השחקן פורש ונשאר על הרגליים."); finish(-1); return; }
          var pen = S.cup - 1, r = myRoll(), q = d(20), x = made(r, score() - pen), y = made(q, foe().score - pen);
          log("כוס " + num(S.cup) + ": השחקן " + num(r) + " (" + said(x) + "), " + name() + " " + num(q) + " (" + said(y) + ").");
          S.me += !x; S.foe += !y; S.cup++;
          if (S.me > 1 || S.foe > 1) finish(S.me > 1 && S.foe > 1 ? 0 : S.foe > 1 ? 1 : -1); else this.show();
        }
      },

      knives: {
        start: function () { S = { n: 1, me: 0, foe: 0 }; this.show(); },
        show: function () {
          state((S.n > 3 ? "הטלה מכריעה" : "הטלה " + num(S.n) + " מתוך " + num(3)) + ". השחקן " + num(S.me) + ", " + name() + " " + num(S.foe) + ".");
        },
        act: function (a) {
          var f = foe().score, hard = f - 8 > f / 3;             // the better average: 3 points at -8 or 1 point
          if (S.n === 3) { if (S.foe < S.me) hard = true; else if (S.foe > S.me) hard = false; }
          var r = myRoll(), q = d(20), mine = a === "hard";
          var x = made(r, score() - (mine ? 8 : 0)), y = made(q, f - (hard ? 8 : 0));
          log((S.n > 3 ? "הכרעה" : "הטלה " + num(S.n)) + ": השחקן, מטרה " + (mine ? "קשה" : "קלה") + ", " + num(r) + " (" + (x ? "פגיעה" : "החטאה") + "). "
            + name() + ", מטרה " + (hard ? "קשה" : "קלה") + ", " + num(q) + " (" + (y ? "פגיעה" : "החטאה") + ").");
          S.me += x ? (mine ? 3 : 1) : 0; S.foe += y ? (hard ? 3 : 1) : 0;
          if (S.n >= 3 && S.me !== S.foe) {
            var end = "התוצאה: " + num(S.me) + " מול " + num(S.foe) + ".";
            log(end); finish(S.me > S.foe ? 1 : -1);
          } else { S.n++; this.show(); }
        }
      },

      insults: {
        start: function () { S = { n: 1, me: 0, foe: 0, used: [] }; this.show(); },
        show: function () {
          var kind = box.querySelector(".mg-kind").value;
          var left = D.retorts[kind].filter(function (l) { return S.used.indexOf(l) < 0; });
          if (!left.length) { S.used = []; left = D.retorts[kind]; }
          S.line = pick(left); S.used.push(S.line);
          state("השחקן " + num(S.me) + ", " + name() + " " + num(S.foe) + ".<br>" + name() + ": „" + esc(S.line) + "”");
        },
        act: function () {
          var bonus = +box.querySelector(".mg-bonus").value;
          var w = contest(score() + bonus, foe().score, "סיבוב " + num(S.n) + (bonus ? ", בונוס " + num("+" + bonus) : ""));
          if (w === null) return;
          box.querySelector(".mg-bonus").value = "0";
          S.n++; if (w > 0) S.me++; if (w < 0) S.foe++;
          if (S.me > 2 || S.foe > 2) finish(w); else this.show();
        }
      },

      riddles: {
        start: function () { S = { used: [], me: 0, n: 0 }; extra.innerHTML = ""; this.show(); },
        off: function (a) { return a === "ask" ? !!S.cur || S.n >= 3 : a === "back" ? !!S.backed : !S.cur || a === "hint" && S.hinted; },
        show: function () { state("נשאלו " + num(S.n) + " מתוך " + num(3) + " חידות. נקודות לחבורה: " + num(S.me) + "."); },
        act: function (a) {
          var r, ok;
          if (a === "ask") {
            var left = D.riddles.filter(function (x) { return seen.indexOf(x[0]) < 0; });
            if (!left.length) { seen = []; left = D.riddles; }
            S.cur = pick(left); seen.push(S.cur[0]); S.hinted = false; S.n++;
            extra.innerHTML = '<p class="mg-riddle">„' + esc(S.cur[0]) + '”</p><details class="npc-secret"><summary>התשובה (למנחה)</summary><p>'
              + esc(S.cur[1]) + "</p></details>";
            this.show();
          } else if (a === "hint") {
            r = myRoll(); ok = made(r, score()); S.hinted = true;
            log("גלגול לרמז: " + num(r) + " (" + said(ok) + ").");
            if (ok) extra.insertAdjacentHTML("beforeend", "<p><b>רמז:</b> " + esc(S.cur[2]) + "</p>");
          } else if (a === "back") {
            var pen = +box.querySelector(".mg-diff").value;
            S.backed = true;
            r = d(20); ok = made(r, foe().score - pen);
            log("חידה בחזרה, " + name() + (pen ? ", עונש " + num(-pen) : "") + ": " + num(r) + ". " + (ok ? "נפתרה." : "לא נפתרה, נקודה לחבורה."));
            if (!ok) S.me++;
            this.check();
          } else {
            log("חידה " + num(S.n) + ": " + (a === "right" ? "החבורה פתרה." : "החבורה לא פתרה.") + " התשובה: " + esc(S.cur[1]) + ".");
            if (a === "right") S.me++;
            S.cur = null; extra.innerHTML = "";
            this.check();
          }
        },
        check: function () {
          this.show();
          if (S.me >= 2) { extra.innerHTML = ""; finish(1); }
          else if (S.n >= 3 && !S.cur) {
            if (S.backed || !S.me) finish(-1);
            else state(stateEl.innerHTML + " החידות נגמרו. נשארה רק חידה בחזרה.");
          }
        }
      },

      board: {
        start: function () { S = { n: 1, me: 0, foe: 0 }; this.show(); },
        show: function () { state("סיבוב " + num(S.n) + ". השחקן " + num(S.me) + ", " + name() + " " + num(S.foe) + ". היריב כבר בחר מהלך."); this.choose(); },
        choose: function () {
          var w = foe().w, x = Math.random() * (w[0] + w[1] + w[2]);
          S.move = x < w[0] ? 0 : x < w[0] + w[1] ? 1 : 2;
        },
        act: function (a) {
          var M = ["התקפה", "הגנה", "מלכודת"], m = +a, f = S.move;   // each move beats the next one
          var edge = m === f ? 0 : (m + 1) % 3 === f ? 1 : -1;
          var w = contest(score() + (edge > 0 ? 4 : 0), foe().score + (edge < 0 ? 4 : 0),
            "סיבוב " + num(S.n) + ", " + M[m] + " מול " + M[f] + (edge ? " (" + num("+4") + " לטובת " + (edge > 0 ? "השחקן" : name()) + ")" : ""));
          if (w === null) return;                                    // the moves stand, only the dice are rolled again
          S.n++; if (w > 0) S.me++; if (w < 0) S.foe++;
          if (S.me > 1 || S.foe > 1) finish(w); else this.show();
        }
      },

      race: {
        start: function () { S = { n: 0, me: 0, foe: 0 }; this.show(); },
        off: function (a) { return a === "sprint" ? S.n < 3 : S.n >= 3; },
        show: function () {
          state((S.n < 3 ? ["היציאה", "האמצע", "הישורת האחרונה"][S.n] : "שוויון על הקו, צריך גלגול הכרעה") + ". השחקן " + num(S.me)
            + " צעדים, " + name() + " " + num(S.foe) + ".");
        },
        act: function (a) {
          if (a === "sprint") { var w = contest(score(), foe().score, "הכרעה"); if (w) finish(w); return; }
          var F = foe(), short = Math.random() < F.bold;
          if (S.n === 2 && S.me - S.foe >= 2) short = true;          // far behind on the last leg: nothing to lose
          var mine = a === "short", r = myRoll(), q = d(20);
          var x = made(r, score() - (mine ? 4 : 0)), y = made(q, F.score - (short ? 4 : 0));
          var go = function (s, ok) { return s ? (ok ? 4 : 0) : ok ? 2 : 1; }, way = function (s) { return s ? "קיצור" : "דרך בטוחה"; };
          log("קטע " + num(S.n + 1) + ": השחקן, " + way(mine) + ", " + num(r) + ", מתקדם " + num(go(mine, x)) + ". " + name() + ", " + way(short) + ", "
            + num(q) + ", התקדמות " + num(go(short, y)) + ".");
          S.me += go(mine, x); S.foe += go(short, y); S.n++;
          if (S.n === 3 && S.me !== S.foe) { log("התוצאה: " + num(S.me) + " מול " + num(S.foe) + "."); finish(S.me > S.foe ? 1 : -1); }
          else this.show();
        }
      }
    };
    var P = PLAY[id], seen = [];

    function restart() { logEl.innerHTML = ""; P.start(); buttons(); }
    box.addEventListener("click", function (e) {
      var b = e.target.closest("button[data-act]");
      if (!b) return;
      var a = b.getAttribute("data-act");
      if (a === "new") restart(); else { P.act(a); buttons(); }
    });
    foeSel.addEventListener("change", restart);
    var kind = box.querySelector(".mg-kind");
    if (kind) kind.addEventListener("change", restart);
    restart();
  });
})();
