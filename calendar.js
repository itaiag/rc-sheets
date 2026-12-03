/* Known World calendar and campaign date for ref/calendar.html. Data: window.CAL_DATA, built by reference.cal_data()
   from data/thyatian_calendar.py (the Thyatian calendar of the Gazetteers, our land weather table), data/movement.py WATER
   (p. 90) and the dominion events of p. 142. A date is one number: days since Nuwmont 1 of year 0
   (year × 336 + month × 28 + day − 1); every month starts on Lunadain, so the weekday is (day − 1) mod 7.
   Everything is saved in this browser under rc-sheets:calendar and can be exported to a JSON file
   (format "rc-sheets-calendar"). Readings we made are listed on the page and in README.md. */
(function () {
  "use strict";
  const D = window.CAL_DATA, KEY = "rc-sheets:calendar", FORMAT = "rc-sheets-calendar";
  const $ = (id) => document.getElementById(id);
  if (!D || !$("cal-date")) return;
  const MD = 28, YD = 336;

  // ---------------------------------------------------------------- state
  function fresh() {
    const t = D.startYear * YD;
    return { v: 1, today: t, start: t, sel: t, view: Math.floor(t / MD), climate: "temperate", auto: true,
             nat: Object.fromEntries(D.defNat.map((k) => [k, true])), dread: false, days: {}, events: {} };
  }
  let st;
  try { st = JSON.parse(localStorage.getItem(KEY)); } catch (e) { st = null; }
  st = clean(st) || fresh();
  function clean(s) {
    if (!s || typeof s !== "object" || !Number.isFinite(s.today)) return null;
    const f = fresh();
    for (const k of ["today", "start", "sel", "view"]) f[k] = Number.isFinite(s[k]) ? Math.max(0, Math.floor(s[k])) : s.today;
    if (D.climates.some((c) => c[0] === s.climate)) f.climate = s.climate;
    f.auto = s.auto !== false;
    if (s.nat && typeof s.nat === "object") f.nat = s.nat;
    else if (s.kh === false) f.nat = { world: true };     // saved before nations existed: Karameikos switched off
    f.dread = s.dread === true;
    if (s.days && typeof s.days === "object") f.days = s.days;
    if (s.events && typeof s.events === "object") f.events = s.events;
    return f;
  }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage blocked */ } };
  const day = (a) => st.days[a] || (st.days[a] = {});
  function tidy(a) {                    // drop an empty day so the saved state stays small
    const x = st.days[a];
    if (x && !x.w && !x.sea && !x.note && !x.hol) delete st.days[a];
  }

  // ---------------------------------------------------------------- dates
  function parts(a) {
    const y = Math.floor(a / YD), r = a - y * YD;
    return { y: y, m: Math.floor(r / MD), d: r % MD };
  }
  const abs = (y, m, d) => y * YD + m * MD + d;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const n = (v) => '<span class="num-ltr">' + String(v).replace("-", "−") + "</span>";
  const monthName = (m) => D.months[m][0];
  const yearText = (y) => n(y) + " " + D.yearWord;
  function dateText(a, withDay) {
    const p = parts(a);
    return (withDay === false ? "" : "יום " + D.days[p.d % 7][0] + ", ") + n(p.d + 1) + " ב" + monthName(p.m) + " " +
      yearText(p.y);
  }
  const dz = (s) => String(s).replace(/(\d+)ק(\d+)/g, (_, x, y) =>   // like bidi.dice(), as in treasureroll.js
    '<span class="num-ltr"><span class="dice"><span dir="ltr">' + x + '</span>ק<span dir="ltr">' + y + "</span></span></span>")
    .replace(/= (\d+)/g, '= <span class="num-ltr">$1</span>');
  const shortDate = (a) => { const p = parts(a); return n(p.d + 1) + " ב" + monthName(p.m); };

  // ---------------------------------------------------------------- dice
  const d = (s) => 1 + Math.floor(Math.random() * s);
  const W = {};
  D.weather.forEach((w) => { W[w[0]] = w; });

  // Land weather for day a (our table and rules, data/thyatian_calendar.py): yesterday's goes on at 1-2 on 1d6, else 1d20 in
  // the season's table, then the climate changes the result.
  function rollWeather(a) {
    const p = parts(a), season = D.months[p.m][2], prev = st.days[a - 1] && st.days[a - 1].w;
    const steps = [];
    if (prev) {
      const c = d(6);
      if (c <= D.cont) return { w: prev, how: "1ק6 = " + c + ": מזג האוויר של אתמול נמשך" };
      steps.push("1ק6 = " + c);
    }
    const r = d(20);
    let w = D.land[season].find((row) => r <= row[0])[1];
    steps.push("1ק20 = " + r + " (" + D.seasons[season] + "): " + W[w][1]);
    if (st.climate === "cold" && w === "rain") {
      if (season === 3) { w = "snow"; steps.push("אקלים קר: שלג"); }
      else if (season !== 1) {
        const c = d(6);
        if (c <= 3) { w = "snow"; steps.push("אקלים קר, 1ק6 = " + c + ": שלג"); }
        else steps.push("אקלים קר, 1ק6 = " + c + ": גשם");
      }
    } else if (st.climate === "hot") {
      if (w === "rain" || w === "snow") {
        const c = d(6);
        w = c === 1 ? "rain" : "clear";
        steps.push("אקלים חם, 1ק6 = " + c + ": " + W[w][1]);
      } else if (w === "clear" && season === 1) {
        const c = d(6);
        if (c <= 3) { w = "heat"; steps.push("קיץ חם, 1ק6 = " + c + ": חום עז"); }
      }
    }
    return { w: w, how: steps.join(" · ") };
  }
  function setWeather(a) {
    const r = rollWeather(a), x = day(a);
    x.w = r.w; x.how = r.how;
  }
  function rollSea(a) {
    const r = d(6) + d(6), row = D.water.find((w) => r >= w[0] && r <= w[1]);
    day(a).sea = r;
    return row;
  }

  // Dominion events for a year (p. 142, our reading): 1d4 events; each picks a table and a row at random and keeps it
  // if 1d100 is at most its chance; no event twice in a year; a random month (1d12) for each.
  function rollEvents(y) {
    const count = d(4), out = [], seen = new Set();
    for (let k = 0; k < count; k++) {
      for (let tries = 0; tries < 500; tries++) {
        const t = d(2) === 1 ? "n" : "u", list = t === "n" ? D.natural : D.unnatural, i = d(list.length) - 1;
        if (seen.has(t + i)) continue;
        const r = d(100);
        if (r > list[i][2]) continue;
        seen.add(t + i);
        out.push({ t: t, i: i, m: d(12) - 1, r: r });
        break;
      }
    }
    out.sort((a, b) => a.m - b.m);
    st.events[y] = out;
    return count;
  }
  const eventRow = (e) => (e.t === "n" ? D.natural : D.unnatural)[e.i];
  const isDisaster = (e) => e.t === "n" && eventRow(e)[3];
  function eventHtml(e) {
    const row = eventRow(e);
    return esc(row[0]) + (isDisaster(e) ? ' <span class="cal-dis">אסון</span>' : "") +
      ' <span class="cal-kind">' + (e.t === "n" ? "טבעי" : "לא טבעי") + "</span>";
  }

  // ---------------------------------------------------------------- the moon
  // Matera goes round once a month (data/thyatian_calendar.py PHASES): new on the 1st, full on the 15th.
  const FULL = D.phases.find((ph) => ph[3] === "full")[0] - 1;   // day index of the full moon in a month
  const phase = (a) => { const dd = parts(a).d + 1; return D.phases.find((ph) => dd >= ph[0] && dd <= ph[1]); };
  const LIT = { new: "", first: "M5 .6A4.4 4.4 0 0 1 5 9.4Z", full: "M5 .6A4.4 4.4 0 0 1 5 9.4A4.4 4.4 0 0 1 5 .6Z",
                last: "M5 .6A4.4 4.4 0 0 0 5 9.4Z" };     // as seen in the north: waxing lit on the right
  function moonIcon(key) {
    const ph = D.phases.find((x) => x[3] === key);
    return '<svg class="cal-ph" viewBox="0 0 10 10" role="img" aria-label="' + ph[2] + '"><circle cx="5" cy="5" r="4.4"/>' +
      (LIT[key] ? '<path d="' + LIT[key] + '"/>' : "") + "</svg>";
  }
  function moonLine(a) {
    const ph = phase(a), dd = parts(a).d, left = (FULL - dd + MD) % MD;
    let html = (ph[3] ? moonIcon(ph[3]) : "") + "הירח (" + D.moon + "): <b>" + ph[2] + "</b>" +
      (left ? " · ירח מלא בעוד " + n(left) + (left === 1 ? " יום" : " ימים") : "");
    if (ph[3] === "full") html += "<ul>" + D.fullMoon.map((t) => "<li>" + t + "</li>").join("") + "</ul>";
    return html;
  }

  // ---------------------------------------------------------------- holidays of the Known World
  // D.holidays: [month, first day, last day, name, nations, who, text, kind] (data/thyatian_calendar.py HOLIDAYS).
  // A holiday shows when one of its nations is ticked; the Day of Dread ("dread") only when its own box is.
  function holidaysOf(a) {
    const p = parts(a), dd = p.d + 1;
    return D.holidays.filter((h) => h[0] === p.m && dd >= h[1] && dd <= h[2] &&
      (h[7] === "dread" ? st.dread : h[4].some((k) => st.nat[k])));
  }
  const span = (h) => h[2] > h[1] ? " (" + n(h[1]) + "–" + n(h[2]) + " ב" + monthName(h[0]) + ")" : "";
  const holidayHtml = (a) => holidaysOf(a).map((h) =>
    "<p><b>" + h[3] + "</b>" + span(h) + ' <span class="cal-kind">' + D.hkinds[h[7]] + " · " + h[5] + "</span>" +
    (h[6] ? "<br>" + h[6] : "") + "</p>").join("");

  // ---------------------------------------------------------------- moving the date
  let notices = [];
  function goTo(b, rollDays) {
    b = Math.max(0, b);
    const a = st.today;
    notices = [];
    if (b > a) {
      for (let k = Math.floor(a / MD); k * MD <= b; k++) {
        const inMonth = [];
        const full = k * MD + FULL;
        if (full > a && full <= b) inMonth.push([full, moonIcon("full") + "ליל ירח מלא, " + shortDate(full) + "."]);
        for (let x = Math.max(a + 1, k * MD); x <= Math.min(b, k * MD + MD - 1); x++)
          holidaysOf(x).filter((h) => h[1] === parts(x).d + 1)        // a festival of several days: its first day
            .forEach((h) => inMonth.push([x, "<b>" + h[3] + "</b> (" + h[5] + "), " + shortDate(x) + "."]));
        inMonth.sort((p1, p2) => p1[0] - p2[0]).forEach((x) => notices.push(x[1]));
        const boundary = (k + 1) * MD;
        if (boundary > b) break;
        const ended = parts(boundary - 1), now = parts(boundary);
        let text = "נגמר " + monthName(ended.m) + ": חשבון הדומיניון לחודש – הכנסות, הוצאות, אוכלוסייה, נק״נ.";
        if (now.m === 0) text += " <b>שנה חדשה, " + yearText(now.y) + ":</b> בדיקת אמון ואירועי השנה.";
        if (D.months[now.m][2] !== D.months[ended.m][2]) text += " מתחיל ה" + D.seasons[D.months[now.m][2]] + ".";
        const evs = (st.events[now.y] || []).filter((e) => e.m === now.m);
        if (evs.length) text += " אירועים ב" + monthName(now.m) + ": " + evs.map((e) => esc(eventRow(e)[0])).join(", ") + ".";
        notices.push(text);
        if (notices.length > 24) { notices.push("ועוד…"); break; }
      }
    }
    st.today = b;
    st.sel = b;
    st.view = Math.floor(b / MD);
    if (st.auto) {
      const from = rollDays && b > a ? a + 1 : b;
      for (let x = from; x <= b; x++) if (!(st.days[x] && st.days[x].w)) setWeather(x);
    }
    save(); render();
  }

  // ---------------------------------------------------------------- rendering
  function weatherLine(a, long) {
    const x = st.days[a];
    if (!x || !x.w) return "";
    const w = W[x.w];
    return "<b>" + w[1] + "</b>" + (long && w[2] ? " – " + w[2] : "");
  }
  function seaLine(a) {
    const x = st.days[a];
    if (!x || !x.sea) return "";
    const row = D.water.find((w) => x.sea >= w[0] && x.sea <= w[1]);
    return "בים (" + dz("2ק6") + " = " + n(x.sea) + "): <b>" + row[2] + "</b> – " + row[3];
  }
  function render() {
    const t = parts(st.today);
    $("cal-date").innerHTML = dateText(st.today);
    $("cal-sub").innerHTML = D.seasons[D.months[t.m][2]] + " · שבוע " + n(Math.floor(t.d / 7) + 1) + " בחודש · " +
      "עוד " + n(MD - t.d - 1) + " ימים לסוף החודש · יום " + n(st.today - st.start + 1) + " במערכה";
    $("cal-w").innerHTML = st.days[st.today] && st.days[st.today].w ? "מזג האוויר היום: " + weatherLine(st.today, true) : "";
    $("cal-moon").innerHTML = moonLine(st.today);
    $("cal-hday").innerHTML = holidayHtml(st.today);
    $("cal-dread").checked = st.dread;
    document.querySelectorAll("[data-nat]").forEach((c) => { c.checked = !!st.nat[c.dataset.nat]; });
    const on = D.nations.filter((x) => st.nat[x[0]]).map((x) => x[1]);
    $("cal-nat-sum").textContent = on.length ? on.join(", ") : "אף ארץ";
    $("cal-notices").innerHTML = notices.map((x) => "<li>" + x + "</li>").join("");
    $("cal-go-d").value = t.d + 1; $("cal-go-m").value = t.m; $("cal-go-y").value = t.y;
    $("cal-climate").value = st.climate; $("cal-auto").checked = st.auto;
    renderMonth(); renderDay(); renderDominion(); renderLog();
  }

  function renderMonth() {
    const k = st.view, y = Math.floor(k / 12), m = k - y * 12, base = k * MD;
    const evs = (st.events[y] || []).filter((e) => e.m === m);
    $("cal-month").innerHTML = monthName(m) + " " + yearText(y) +
      ' <span class="cal-en" lang="en" dir="ltr">' + D.months[m][1] + "</span>";
    $("cal-month-sub").innerHTML = D.seasons[D.months[m][2]] + (evs.length ? " · אירועי דומיניון החודש: " +
      evs.map((e) => esc(eventRow(e)[0])).join(", ") : "");
    let rows = "";
    for (let w = 0; w < 4; w++) {
      rows += "<tr>";
      for (let i = 0; i < 7; i++) {
        const a = base + w * 7 + i, x = st.days[a] || {};
        const hs = holidaysOf(a);
        const cls = [a === st.today ? "today" : "", a === st.sel ? "sel" : "", x.hol ? "hol" : "",
                     hs.length ? "kh" : ""].join(" ").trim();
        rows += '<td><button type="button" data-a="' + a + '"' + (cls ? ' class="' + cls + '"' : "") +
          (a === st.sel ? ' aria-pressed="true"' : ' aria-pressed="false"') + ">" +
          '<span class="cal-n">' + (D.phases.some((ph) => ph[3] && ph[0] === w * 7 + i + 1) ?
            moonIcon(phase(a)[3]) : "") + (w * 7 + i + 1) + "</span>" +
          (hs.length ? '<span class="cal-hn">' + hs.map((h) => h[3]).join(" · ") + "</span>" : "") +
          '<span class="cal-wx">' + (x.w ? W[x.w][1] : "") + "</span>" +
          '<span class="cal-mk">' + (x.hol ? "חג" : "") + (x.note ? (x.hol ? " · " : "") + "רשומה" : "") +
          (a === st.today ? (x.hol || x.note ? " · " : "") + "היום" : "") + "</span></button></td>";
      }
      rows += "</tr>";
    }
    $("cal-grid").tBodies[0].innerHTML = rows;
  }

  function renderDay() {
    const a = st.sel, x = st.days[a] || {};
    $("cal-sel").innerHTML = dateText(a) + (a === st.today ? " · היום" : "");
    $("cal-sel-moon").innerHTML = moonLine(a);
    $("cal-sel-hol").innerHTML = holidayHtml(a);
    $("cal-sel-today").hidden = a === st.today;
    $("cal-wsel").value = x.w || "";
    $("cal-weff").innerHTML = x.w ? (W[x.w][2] || "אין השפעה על המשחק.") + (x.how ? '<span class="cal-how">' + dz(x.how) + "</span>" : "") : "";
    $("cal-sea").innerHTML = seaLine(a);
    $("cal-note").value = x.note || "";
    $("cal-hol").checked = !!x.hol;
  }

  function renderDominion() {
    const t = parts(st.today), evs = st.events[t.y] || [];
    $("cal-dom-year").innerHTML = yearText(t.y);
    $("cal-dom-left").innerHTML = "עוד " + n(MD - t.d - 1) + " ימים לסוף " + monthName(t.m) + " (חשבון החודש), ועוד " +
      n(YD - t.m * MD - t.d - 1) + " ימים לתחילת שנת " + n(t.y + 1) + " (בדיקת אמון).";
    $("cal-events").innerHTML = evs.length ? evs.map((e, i) =>
      '<li class="' + (e.m === t.m ? "now" : e.m < t.m ? "past" : "") + '"><span class="cal-em">' + monthName(e.m) +
      "</span> " + eventHtml(e) + (e.r ? ' <span class="cal-how">' + dz("1ק100") + " = " + n(e.r) + "</span>" : "") +
      ' <button type="button" class="enc-x" data-del="' + i + '" aria-label="הסרה">×</button></li>').join("")
      : '<li class="cal-none">עוד לא נקבעו אירועים לשנה הזאת.</li>';
    const dis = evs.filter(isDisaster).length;
    $("cal-ev-warn").textContent = dis > 1 ? "יש השנה " + dis + " אסונות. הספר ממליץ לאזן: ארבעה אסונות בשנה אחת יכולים למחוק דומיניון." : "";
    const hols = Object.keys(st.days).map(Number).filter((a) => st.days[a].hol && Math.floor(a / YD) === t.y).sort((a, b) => a - b);
    $("cal-hols").innerHTML = (hols.length ? "חגים השנה (" + n(hols.length) + "): " +
      hols.map((a) => '<a href="#month" data-go="' + a + '">' + shortDate(a) + "</a>" + (st.days[a].note ? " – " + esc(st.days[a].note.split("\n")[0]) : "")).join(" · ")
      : "לא סומנו חגים השנה.") + " בדרך כלל: שניים של שלטון הדת ואחד של המלך.";
    $("cal-monthend").classList.toggle("now", t.d === MD - 1);
    $("cal-yearstart").classList.toggle("now", t.m === 0 && t.d === 0);
  }

  function renderLog() {
    const keys = Object.keys(st.days).map(Number).filter((a) => st.days[a].note || st.days[a].hol).sort((a, b) => b - a);
    $("cal-log").innerHTML = keys.map((a) => {
      const x = st.days[a];
      return '<li><a href="#month" data-go="' + a + '">' + dateText(a) + "</a>" + (x.hol ? ' <span class="cal-dis">חג</span>' : "") +
        (x.w ? ' <span class="cal-kind">' + W[x.w][1] + "</span>" : "") +
        (x.note ? '<span class="cal-text">' + esc(x.note) + "</span>" : "") + "</li>";
    }).join("");
    $("cal-log-empty").hidden = keys.length > 0;
  }

  // ---------------------------------------------------------------- controls
  document.querySelectorAll("[data-step]").forEach((b) => b.addEventListener("click", () => {
    const s = +b.dataset.step;
    goTo(st.today + s, true);
  }));
  $("cal-go").addEventListener("click", () => {
    const y = Math.max(0, Math.floor(+$("cal-go-y").value || 0));
    goTo(abs(y, +$("cal-go-m").value, +$("cal-go-d").value - 1), false);
  });
  $("cal-climate").addEventListener("change", () => { st.climate = $("cal-climate").value; save(); });
  $("cal-auto").addEventListener("change", () => { st.auto = $("cal-auto").checked; save(); });
  document.querySelectorAll("[data-nat]").forEach((c) => c.addEventListener("change", () => {
    if (c.checked) st.nat[c.dataset.nat] = true; else delete st.nat[c.dataset.nat];
    save(); render();
  }));
  $("cal-dread").addEventListener("change", () => { st.dread = $("cal-dread").checked; save(); render(); });
  $("cal-start").addEventListener("click", () => { st.start = st.today; save(); render(); });
  document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => {
    const v = b.dataset.view;
    st.view = v === "today" ? Math.floor(st.today / MD) : Math.max(0, st.view + +v);
    save(); renderMonth();
  }));
  $("cal-grid").addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-a]");
    if (!b) return;
    st.sel = +b.dataset.a;
    save(); renderMonth(); renderDay();
  });
  $("cal-sel-today").addEventListener("click", () => goTo(st.sel, false));
  $("cal-wsel").addEventListener("change", () => {
    const x = day(st.sel);
    x.w = $("cal-wsel").value; delete x.how;
    if (!x.w) delete x.w;
    tidy(st.sel); save(); render();
  });
  $("cal-wroll").addEventListener("click", () => { setWeather(st.sel); save(); render(); });
  $("cal-searoll").addEventListener("click", () => { rollSea(st.sel); save(); renderDay(); });
  $("cal-note").addEventListener("input", () => {
    const x = day(st.sel);
    x.note = $("cal-note").value;
    if (!x.note.trim()) delete x.note;
    tidy(st.sel); save(); renderMonth(); renderDominion(); renderLog();
  });
  $("cal-hol").addEventListener("change", () => {
    const x = day(st.sel);
    if ($("cal-hol").checked) x.hol = 1; else delete x.hol;
    tidy(st.sel); save(); renderMonth(); renderDominion(); renderLog();
  });
  $("cal-ev-roll").addEventListener("click", () => {
    const y = parts(st.today).y;
    if ((st.events[y] || []).length && !confirm("להחליף את אירועי השנה בגלגול חדש?")) return;
    rollEvents(y); save(); render();
  });
  $("cal-ev-add").addEventListener("click", () => {
    const v = $("cal-ev-pick").value;
    if (!v) return;
    const y = parts(st.today).y, list = st.events[y] || (st.events[y] = []);
    list.push({ t: v[0], i: +v.slice(1), m: +$("cal-ev-month").value });
    list.sort((a, b) => a.m - b.m);
    save(); render();
  });
  $("cal-events").addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-del]");
    if (!b) return;
    const y = parts(st.today).y;
    st.events[y].splice(+b.dataset.del, 1);
    save(); render();
  });
  document.addEventListener("click", (ev) => {
    const g = ev.target.closest("a[data-go]");
    if (!g) return;
    const a = +g.dataset.go;
    st.sel = a; st.view = Math.floor(a / MD);
    save(); renderMonth(); renderDay();
  });

  // ---- export, import, clear
  $("cal-export").addEventListener("click", () => {
    const body = JSON.stringify(Object.assign({ format: FORMAT }, st), null, 1);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([body], { type: "application/json" }));
    a.download = "לוח-שנה-" + parts(st.today).y + ".json";
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  $("cal-import").addEventListener("click", () => $("cal-file").click());
  $("cal-file").addEventListener("change", () => {
    const f = $("cal-file").files[0];
    $("cal-file").value = "";
    if (!f) return;
    f.text().then((text) => {
      const got = JSON.parse(text);
      if (got.format !== FORMAT) throw new Error("format");
      const s = clean(got);
      if (!s) throw new Error("state");
      if (!confirm("לטעון את הקובץ במקום התאריך והרשומות שבדפדפן הזה?")) return;
      st = s; notices = []; save(); render();
      $("cal-msg").textContent = "נטען: " + parts(st.today).y + ".";
    }).catch(() => { $("cal-msg").textContent = "הקובץ הזה אינו לוח שנה שיוצא מהדף הזה."; });
  });
  $("cal-clear").addEventListener("click", () => {
    if (!confirm("למחוק את התאריך, מזג האוויר, הרשומות והאירועים מהדפדפן הזה?")) return;
    st = fresh(); notices = []; save(); render();
  });

  if (st.auto && !(st.days[st.today] && st.days[st.today].w)) { setWeather(st.today); save(); }
  render();
})();
