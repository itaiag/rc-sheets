// Encumbrance calculator (ref/encumbrance.html). Data in window.ENC_DATA (reference.enc_data()).
// Lists are saved in this browser under rc-sheets:encumbrance; a list can be exported to and imported from a file.
// Rules: every coin is 1 cn (p. 62); worn clothes don't count (p. 69); movement bands p. 88.
(() => {
  const D = window.ENC_DATA, KEY = "rc-sheets:encumbrance", FORMAT = "rc-sheets-encumbrance";
  const $ = (id) => document.getElementById(id);
  const num = (v) => { const n = parseFloat(String(v).replace(",", ".")); return isFinite(n) && n > 0 ? n : 0; };
  const fmt = (n) => (Math.round(n * 10) / 10).toLocaleString("en-US");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const blank = (name) => ({ name: name || "", items: [], coins: {} });

  // A list from storage or from a file: keep only what we know, as numbers.
  const clean = (l) => ({
    name: typeof l.name === "string" ? l.name.slice(0, 80) : "",
    items: (Array.isArray(l.items) ? l.items : []).filter((it) => it && typeof it.n === "string" && it.n.trim())
      .map((it) => {
        const o = { n: it.n.slice(0, 120), w: num(it.w), q: num(it.q) || 1 };
        if (typeof it.note === "string" && it.note) o.note = it.note.slice(0, 120);
        if (it.wornable) { o.wornable = 1; o.worn = it.worn ? 1 : 0; }
        return o;
      }),
    coins: Object.fromEntries(D.coins.map(([k]) => [k, Math.floor(num(l.coins && l.coins[k]))]).filter(([, v]) => v)),
  });

  let st = null;
  try { st = JSON.parse(localStorage.getItem(KEY)); } catch (e) { st = null; }
  if (!st || !Array.isArray(st.lists) || !st.lists.length) st = { cur: 0, lists: [blank()] };
  st.lists = st.lists.map(clean);
  if (!(st.cur >= 0 && st.cur < st.lists.length)) st.cur = 0;
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage blocked */ } };
  const list = () => st.lists[st.cur];
  const label = (l, i) => l.name.trim() || `רשימה ${i + 1}`;
  const say = (t) => { $("enc-msg").textContent = t; };

  // ---- lists
  const showLists = () => {
    $("enc-list").innerHTML = st.lists.map((l, i) => `<option value="${i}">${esc(label(l, i))}</option>`).join("");
    $("enc-list").value = String(st.cur);
    $("enc-name").value = list().name;
  };
  $("enc-list").addEventListener("change", () => { st.cur = +$("enc-list").value; save(); say(""); render(); });
  $("enc-name").addEventListener("input", () => {
    list().name = $("enc-name").value;
    save();
    $("enc-list").options[st.cur].textContent = label(list(), st.cur);
  });
  $("enc-new").addEventListener("click", () => {
    st.lists.push(blank());
    st.cur = st.lists.length - 1;
    save(); say(""); render();
    $("enc-name").focus();
  });
  $("enc-del").addEventListener("click", () => {
    if (!confirm(`למחוק את ${label(list(), st.cur)}? אי אפשר לבטל.`)) return;
    st.lists.splice(st.cur, 1);
    if (!st.lists.length) st.lists.push(blank());
    st.cur = Math.min(st.cur, st.lists.length - 1);
    save(); say(""); render();
  });

  // ---- export and import (a JSON file)
  $("enc-export").addEventListener("click", () => {
    const l = list();
    const body = JSON.stringify({ format: FORMAT, version: 1, ...l }, null, 2);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([body], { type: "application/json" }));
    a.download = (l.name.trim() || "עומס").replace(/[\\/:*?"<>|]+/g, "_") + ".json";
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  $("enc-import").addEventListener("click", () => $("enc-file").click());
  $("enc-file").addEventListener("change", () => {
    const f = $("enc-file").files[0];
    $("enc-file").value = "";
    if (!f) return;
    f.text().then((text) => {
      const got = JSON.parse(text);
      const lists = Array.isArray(got.lists) ? got.lists : [got];   // one list, or a whole saved state
      const added = lists.filter((l) => l && typeof l === "object" && Array.isArray(l.items)).map(clean);
      if (!added.length) throw new Error("no list");
      const names = new Set(st.lists.map((l) => l.name));
      added.forEach((l) => {
        let n = l.name, i = 2;
        while (n && names.has(n)) n = `${l.name} (${i++})`;
        l.name = n;
        names.add(n);
      });
      // An empty first list (a new visitor) is replaced rather than kept.
      if (st.lists.length === 1 && !st.lists[0].items.length && !Object.keys(st.lists[0].coins).length
          && !st.lists[0].name) st.lists = [];
      st.lists.push(...added);
      st.cur = st.lists.length - 1;
      save(); render();
      say(added.length === 1 ? `נוספה הרשימה ${label(list(), st.cur)}.` : `נוספו ${added.length} רשימות.`);
    }).catch(() => say("הקובץ הזה אינו רשימת עומס שיוצאה מהדף הזה."));
  });

  // ---- adding items
  const pick = $("enc-pick");
  D.groups.forEach((g, gi) => {
    const og = document.createElement("optgroup");
    og.label = g.label;
    g.items.forEach(([n, w, note], ii) => og.append(new Option(`${n}${note ? ` (${note})` : ""} · ${fmt(w)} מט׳`, `${gi}:${ii}`)));
    pick.append(og);
  });
  const add = (it) => {
    const same = list().items.find((x) => x.n === it.n && x.w === it.w && !!x.wornable === !!it.wornable);
    if (same) same.q += it.q; else list().items.push(it);
    save(); render();
    say(`נוסף: ${it.q > 1 ? it.q + " × " : ""}${it.n}.`);
  };
  $("enc-pick-add").addEventListener("click", () => {
    const [gi, ii] = pick.value.split(":").map(Number);
    const [n, w, note, worn] = D.groups[gi].items[ii];
    const it = { n, w, q: Math.floor(num($("enc-pick-q").value)) || 1 };
    if (note) it.note = note;
    if (worn) { it.wornable = 1; it.worn = 1; }   // clothes are usually worn (p. 69)
    add(it);
    $("enc-pick-q").value = 1;
  });
  $("enc-own-add").addEventListener("click", () => {
    const n = $("enc-own-n").value.trim(), wRaw = $("enc-own-w").value.trim();
    if (!n) { say("צריך שם לפריט."); $("enc-own-n").focus(); return; }
    if (wRaw === "" || !(parseFloat(wRaw) >= 0)) { say("צריך עומס במט׳ (0 ומעלה)."); $("enc-own-w").focus(); return; }
    add({ n, w: num(wRaw), q: Math.floor(num($("enc-own-q").value)) || 1 });
    $("enc-own-n").value = ""; $("enc-own-w").value = ""; $("enc-own-q").value = 1;
    $("enc-own-n").focus();
  });
  ["enc-own-n", "enc-own-w", "enc-own-q"].forEach((id) => $(id).addEventListener("keydown", (e) => {
    if (e.key === "Enter") $("enc-own-add").click();
  }));

  // ---- the item table and the coins
  const tbody = $("enc-items").tBodies[0];
  const rowCn = (it) => (it.wornable && it.worn ? 0 : it.w * it.q);
  const showItems = () => {
    const items = list().items;
    tbody.innerHTML = items.map((it, i) => `<tr data-i="${i}"${it.wornable && it.worn ? ' class="worn"' : ""}>
      <td><input class="enc-n" data-f="n" value="${esc(it.n)}" aria-label="פריט">${it.note ? `<span class="enc-note">${esc(it.note)}</span>` : ""}</td>
      <td><input type="number" min="0" step="1" inputmode="numeric" data-f="q" value="${it.q}" aria-label="כמות"></td>
      <td><input type="number" min="0" step="any" inputmode="decimal" data-f="w" value="${Math.round(it.w * 1000) / 1000}" aria-label="מט׳ ליחידה"></td>
      <td class="enc-cn">${fmt(it.w * it.q)}</td>
      <td>${it.wornable ? `<input type="checkbox" data-f="worn"${it.worn ? " checked" : ""} aria-label="לבוש – לא נספר">` : ""}</td>
      <td><button type="button" class="enc-x" aria-label="הסרת ${esc(it.n)}">✕</button></td></tr>`).join("");
    $("enc-items").closest(".tbl").hidden = !items.length;
    $("enc-empty").hidden = !!items.length;
  };
  tbody.addEventListener("input", (e) => {
    const f = e.target.dataset.f, tr = e.target.closest("tr");
    if (!f || !tr) return;
    const it = list().items[+tr.dataset.i];
    if (f === "n") it.n = e.target.value;
    else if (f === "worn") it.worn = e.target.checked ? 1 : 0;
    else it[f] = num(e.target.value);
    tr.classList.toggle("worn", !!(it.wornable && it.worn));
    tr.querySelector(".enc-cn").textContent = fmt(it.w * it.q);
    save(); totals();
  });
  tbody.addEventListener("change", (e) => {   // an emptied name goes back to what it was
    const tr = e.target.closest("tr");
    if (e.target.dataset.f === "n" && tr && !e.target.value.trim()) showItems();
  });
  tbody.addEventListener("click", (e) => {
    const tr = e.target.closest("tr");
    if (!e.target.closest(".enc-x") || !tr) return;
    const [it] = list().items.splice(+tr.dataset.i, 1);
    save(); showItems(); totals();
    say(`הוסר: ${it.n}.`);
  });
  document.querySelectorAll("[data-coin]").forEach((el) => el.addEventListener("input", () => {
    const v = Math.floor(num(el.value));
    if (v) list().coins[el.dataset.coin] = v; else delete list().coins[el.dataset.coin];
    save(); totals();
  }));
  const showCoins = () => document.querySelectorAll("[data-coin]").forEach((el) => {
    el.value = list().coins[el.dataset.coin] || "";
  });

  // ---- totals and speed (p. 88)
  const totals = () => {
    const l = list();
    const items = l.items.reduce((s, it) => s + rowCn(it), 0);
    let coins = 0, cp = 0;
    D.coins.forEach(([k, , , value]) => {
      const n = l.coins[k] || 0;
      coins += n; cp += n * value;
      document.querySelector(`[data-coin-cn="${k}"]`).textContent = fmt(n);
    });
    const all = items + coins;
    $("enc-value").textContent = fmt(cp / 100);
    $("enc-t-items").textContent = fmt(items);
    $("enc-t-coins").textContent = fmt(coins);
    $("enc-t-all").textContent = fmt(all);
    $("enc-t-kg").textContent = all ? `(כ־${fmt(all / 20)} ק״ג)` : "";
    const b = D.bands.findIndex(([max]) => max === null || all <= max);
    const [max, normal, enc, run, km] = D.bands[b];
    $("enc-t-speed").innerHTML = normal
      ? `<b>${normal} (${enc}) מ׳</b>: ${normal} מ׳ לתור, ${enc} מ׳ לסיבוב בהיתקלות, ריצה ${run} מ׳ לסיבוב; כ־${km} ק״מ ליום בשטח פתוח.`
      : "<b>הדמות לא יכולה לזוז</b> עם עומס כזה.";
    $("enc-t-next").innerHTML = max === null
      ? '<span class="muted">אין – זה העומס הכבד ביותר.</span>'
      : `עוד <b>${fmt(max - all)}</b> מט׳ עד ${max.toLocaleString("en-US")}; מעבר לזה ${D.bands[b + 1][1] || 0} מ׳ לתור.`;
    if (b > 0) {
      const lower = D.bands[b - 1][0];
      $("enc-t-next").innerHTML += ` <span class="muted">להוריד ${fmt(Math.max(all - lower, 0))} מט׳ כדי לחזור ל־${D.bands[b - 1][1]} מ׳ לתור.</span>`;
    }
    document.querySelectorAll("#enc-bands [data-band]").forEach((tr) => tr.classList.toggle("on", +tr.dataset.band === b));
  };

  const render = () => { showLists(); showItems(); showCoins(); totals(); };
  render();
})();
