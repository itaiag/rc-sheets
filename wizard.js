// Character creation wizard (ref/character-wizard.html). Data in window.WZ_DATA (reference.wz_data()).
// The steps of p. 6; the work in progress is saved under rc-sheets:character-wizard. At the end it writes the
// fill-in fields of the class sheet (rc-sheets:<class>.html, read by sheet.js) and a list in the encumbrance
// calculator (rc-sheets:encumbrance), and shows a card with everything that is written in pencil.
(() => {
  const D = window.WZ_DATA, KEY = "rc-sheets:character-wizard";
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const ltr = (s) => `<span class="num-ltr">${s}</span>`;
  const sign = (n) => (n > 0 ? "+" + n : n < 0 ? "−" + -n : "0");
  // Hebrew dice in RTL text, as bidi.dice(): '1ק8' would show as 'ק18' (or '8ק1') without the atoms.
  const dice = (v) => {
    const m = /^(\d*)ק(\d+)(?:([+−-])(\d+))?$/.exec(v);
    if (!m) return ltr(v);
    const at = (x) => `<span dir="ltr">${x}</span>`;
    return `<span class="dice">${m[1] ? at(m[1]) : ""}ק${at(m[2])}${m[3] ? `<span class="mod" dir="ltr">${m[3]}</span>${at(m[4])}` : ""}</span>`;
  };
  // Dice and signed numbers inside an (escaped) Hebrew text, as bidi.fix().
  const fix = (t) => t.replace(/\d*ק\d+(?:[+−-]\d+)?/g, dice)
    .replace(/(^|[^\w֐-׿>])([+−]\d+(?:[,.]\d+)*%?)/g, (_, a, b) => a + ltr(b));
  const STR = 0, INT = 1, WIS = 2, DEX = 3, CON = 4, CHA = 5;

  // Fair dice: crypto when the browser has it.
  const die = (s) => {
    if (window.crypto && crypto.getRandomValues) {
      const a = new Uint32Array(1), lim = Math.floor(4294967296 / s) * s;
      do crypto.getRandomValues(a); while (a[0] >= lim);
      return (a[0] % s) + 1;
    }
    return 1 + Math.floor(Math.random() * s);
  };
  const roll = (n, s) => Array.from({ length: n }, () => die(s));
  const pick = (a) => a[die(a.length) - 1];

  // Bonuses and Penalties Due to Abilities, p. 9.
  const bonus = (v) => (v <= 3 ? -3 : v <= 5 ? -2 : v <= 8 ? -1 : v <= 12 ? 0 : v <= 15 ? 1 : v <= 17 ? 2 : 3);
  // Extra languages (p. 10) and skill slots (p. 81) by Intelligence: 13-15 one, 16-17 two, 18 three.
  const intExtra = (v) => (v >= 18 ? 3 : v >= 16 ? 2 : v >= 13 ? 1 : 0);
  const money = (cp) => {
    const gp = Math.floor(cp / 100), sp = Math.floor((cp % 100) / 10), c = cp % 10;
    const out = [];
    if (gp || (!sp && !c)) out.push(`${gp.toLocaleString("en-US")} פ״ז`);
    if (sp) out.push(`${sp} פ״כ`);
    if (c) out.push(`${c} פ״נ`);
    return out.join(" ו־");
  };
  const fmt = (n) => (Math.round(n * 10) / 10).toLocaleString("en-US");

  // ---------------------------------------------------------------- state
  const blank = () => ({
    method: "order", dice: null, order: [0, 1, 2, 3, 4, 5], rolls: 0, cls: "", adj: [0, 0, 0, 0, 0, 0],
    hp: null, gold: null, cart: [], useMastery: false, choices: [], spells: [], langs: [], useSkills: false,
    skills: [], f: {}, log: [],
  });
  let st;
  try { st = Object.assign(blank(), JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) { st = blank(); }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage blocked */ } };
  const log = (s) => {
    st.log.push({ t: Date.now(), s });
    if (st.log.length > 300) st.log.splice(0, st.log.length - 300);
  };

  const cls = () => D.classes.find((c) => c.key === st.cls);
  const set = (i) => st.dice && st.dice[st.order[i]];
  // 4d6: the lowest die is dropped.
  const kept = (dice) => (dice.length === 4 ? dice.slice().sort((a, b) => a - b).slice(1) : dice);
  const base = (i) => (st.dice ? kept(set(i)).reduce((a, b) => a + b, 0) : 0);
  const score = (i) => base(i) + st.adj[i];
  const credit = () => st.adj.reduce((a, v) => a + (v < 0 ? -v / 2 : -v), 0);

  // Character Classes and Ability Requirements, p. 7 (on the rolled scores, before adjusting).
  const missing = (c) => Object.entries(c.need).filter(([i, v]) => base(+i) < v)
    .map(([i, v]) => `${D.abilities[i]} ${v}`);

  // Experience Bonuses and Penalties, p. 12.
  const xpAdj = (c, sc) => {
    const s = sc || score;
    if (c.xp === "elf") return s(STR) >= 13 ? (s(INT) >= 16 ? 10 : s(INT) >= 13 ? 5 : 0) : 0;
    if (c.xp === "halfling") return [s(STR) >= 13, s(DEX) >= 13].filter(Boolean).length * 5;
    const v = s(c.prime[0]);
    if (c.xp === "mystic") return v <= 5 ? -10 : v <= 8 ? -5 : v <= 12 ? 0 : v <= 15 ? 5 : 10;
    return v <= 5 ? -20 : v <= 8 ? -10 : v <= 12 ? 0 : v <= 15 ? 5 : 10;
  };
  const pct = (n) => (n ? ltr(sign(n) + "%") : "אין");

  // Adjusting ability scores, pp. 6-7. Our reading: a prime requisite is never lowered, a score never goes below
  // the class minimum, and the mystic may raise Dexterity, as one of his prime requisites.
  const canRaise = (c, i) => c.prime.includes(i) && (i !== DEX || ["thief", "halfling", "mystic"].includes(c.key))
    && st.adj[i] >= 0 && score(i) < 18 && credit() >= 1;
  const lowerWhy = (c, i) => {
    if (c.prime.includes(i)) return "דרישה ראשית";
    if (i === DEX || i === CON || i === CHA) return "לא יורדת";
    if (st.adj[i] > 0) return "";
    if (score(i) - 2 < Math.max(9, c.need[i] || 0)) return score(i) <= 10 ? "10 או פחות" : "לא מתחת ל־" + Math.max(9, c.need[i] || 0);
    return "";
  };

  // ---------------------------------------------------------------- shop
  const items = () => D.shop.flatMap((g, gi) => g.items.map((it, ii) => ({ g: gi, i: ii, it })));
  const item = (row) => D.shop[row.g] && D.shop[row.g].items[row.i];
  const allowed = (it, c) => (!c ? 1 : Object.keys(it[4]).length ? it[4][c.key] || 0 : 1);
  const spent = () => st.cart.reduce((a, r) => a + (item(r) ? item(r)[1] * r.q : 0), 0);
  const left = () => (st.gold ? st.gold.gp * 100 - spent() : 0);
  const coins = (cp) => Math.floor(cp / 100) + Math.floor((cp % 100) / 10) + (cp % 10);   // every coin 1 cn (p. 62)
  const load = () => st.cart.reduce((a, r) => a + (item(r) ? item(r)[2] * r.q : 0), 0) + coins(left());
  const band = (cn) => D.bands.find((b) => b[0] == null || cn <= b[0]);
  const ARMOR = 2;
  // Armor Types and Armor Class, p. 8: the armor, −1 for a shield, then the Dexterity bonus.
  const ac = (c) => {
    const worn = st.cart.filter((r) => r.g === ARMOR && item(r)).map((r) => item(r));
    const suits = worn.filter((it) => it[5] >= 0), shield = worn.some((it) => it[5] < 0);
    let base_ = c && c.key === "mystic" ? D.mysticAc : 9, what = c && c.key === "mystic" ? "טבלת המיסטיקן" : "ללא שריון";
    if (suits.length) {
      const best = suits.reduce((a, b) => (b[5] < a[5] ? b : a));
      base_ = best[5];
      what = best[0];
    }
    const b = bonus(score(DEX));
    return { ac: base_ - (shield ? 1 : 0) - b, what, shield, dex: b, many: suits.length > 1 };
  };

  // ---------------------------------------------------------------- 1. rolling
  const METHOD = {
    order: ["3ק6 לפי הסדר", "הדרך של הספר (עמ׳ 6): 3ק6 לכל תכונה, לפי הסדר."],
    arrange: ["3ק6 ולסדר", "חוק בית, לא מהספר – רק אם שה״מ מסכים: שש תוצאות של 3ק6, ומסדרים אותן בין התכונות בחצים."],
    "4d6": ["4ק6, בלי הנמוכה", "חוק בית, לא מהספר – רק אם שה״מ מסכים: 4ק6 לכל תוצאה, הקוביה הנמוכה לא נספרת, ומסדרים בחצים."],
  };
  const doRoll = () => {
    if (st.dice && !confirm("לגלגל את כל התכונות מחדש? הגלגול החוזר נרשם ביומן.")) return;
    const n = st.method === "4d6" ? 4 : 3;
    st.dice = Array.from({ length: 6 }, () => roll(n, 6));
    st.order = [0, 1, 2, 3, 4, 5];
    st.rolls++;
    st.adj = [0, 0, 0, 0, 0, 0];
    if (st.cls && missing(cls()).length) { st.cls = ""; st.hp = null; }
    log(`גלגול תכונות ${st.rolls > 1 ? "חוזר (" + st.rolls + ") " : ""}– ${METHOD[st.method][0]}: `
      + D.abilities.map((a, i) => `${a} ${set(i).join("+")}${n === 4 ? " (בלי " + Math.min(...set(i)) + ")" : ""} = ${base(i)}`).join(", "));
    save(); render();
  };
  const renderRoll = () => {
    document.querySelectorAll("[data-method]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.method === st.method));
    $("wz-method-note").innerHTML = fix(esc(METHOD[st.method][1]));
    $("wz-roll").textContent = st.dice ? "גלגול מחדש" : "גלגול התכונות";
    if (!st.dice) { $("wz-abilities").innerHTML = '<p class="note">עוד לא גולגל.</p>'; return; }
    const move = st.method !== "order";
    const rows = D.abilities.map((a, i) => {
      const d = set(i), low = d.length === 4 ? d.indexOf(Math.min(...d)) : -1;
      const shown = d.map((x, k) => (k === low ? `<s>${x}</s>` : x)).join(" ");
      const arrows = move ? `<td class="wz-move"><button type="button" data-up="${i}" aria-label="להעלות את ${a}" ${i ? "" : "disabled"}>▲</button>`
        + `<button type="button" data-down="${i}" aria-label="להוריד את ${a}" ${i < 5 ? "" : "disabled"}>▼</button></td>` : "";
      return `<tr><td>${a}</td><td class="wz-dice">${ltr(shown)}</td><td><b>${base(i)}</b></td><td>${ltr(sign(bonus(base(i))))}</td>${arrows}</tr>`;
    }).join("");
    $("wz-abilities").innerHTML = `<div class="tbl"><table class="rolltbl narrow"><thead><tr><th>תכונה</th><th>קוביות</th>`
      + `<th>ערך</th><th>בונוס</th>${move ? "<th>סידור</th>" : ""}</tr></thead><tbody>${rows}</tbody></table></div>`
      + (st.rolls > 1 ? `<p class="note">גולגל ${st.rolls} פעמים; כל הגלגולים ביומן שבתחתית הדף.</p>` : "");
  };
  const swap = (i, j) => {
    [st.order[i], st.order[j]] = [st.order[j], st.order[i]];
    st.adj = [0, 0, 0, 0, 0, 0];
    if (st.cls && missing(cls()).length) { st.cls = ""; st.hp = null; }
    save(); render();
  };

  // ---------------------------------------------------------------- 2. class
  const renderClasses = () => {
    if (!st.dice) { $("wz-classes").innerHTML = '<p class="note">קודם מגלגלים תכונות.</p>'; return; }
    const rows = D.classes.map((c) => {
      const miss = missing(c), on = c.key === st.cls;
      const need = Object.entries(c.need).map(([i, v]) => `${D.abilities[i]} ${v}`).join(" · ") || "אין";
      const btn = miss.length ? `<span class="muted">חסר: ${miss.join(" · ")}</span>`
        : `<button type="button" data-cls="${c.key}" aria-pressed="${on}">${on ? "נבחר" : "בחירה"}</button>`;
      return `<tr class="${on ? "on" : ""}${miss.length ? " off" : ""}"><td><a href="${c.file}">${c.name}</a>`
        + `${c.optional ? ' <span class="muted">(אם שה״מ מאפשר)</span>' : ""}</td>`
        + `<td>${c.prime.map((i) => D.abilities[i]).join(" ו")}</td><td>${need}</td>`
        + `<td>${dice("ק" + c.hd)}</td><td>${pct(xpAdj(c, base))}</td><td>${btn}</td></tr>`;
    }).join("");
    $("wz-classes").innerHTML = `<div class="tbl"><table class="rolltbl wz-cls"><thead><tr><th>מקצוע</th><th>דרישה ראשית</th>`
      + `<th>תנאי</th><th>קוביית פגיעה</th><th>בונוס נק״נ</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`
      + '<p class="note">בונוס הנק״נ לפי התכונות שגולגלו; התאמת התכונות (צעד 3) יכולה לשנות אותו. '
      + "הדרואיד מתחיל ככוהן נייטרלי ונעשה דרואיד רק מדרגה 9.</p>"
      + (cls() && cls().note ? `<p class="note"><b>${cls().name}:</b> ${cls().note}</p>` : "");
  };
  const choose = (key) => {
    if (key === st.cls) return;
    const had = st.cls;
    st.cls = key;
    st.adj = [0, 0, 0, 0, 0, 0];
    st.choices = []; st.spells = [];
    if (st.hp) { log(`החלפת מקצוע מ${D.classes.find((c) => c.key === had).name}: נקודות הפגיעה נמחקו, מגלגלים שוב`); st.hp = null; }
    log("מקצוע: " + cls().name);
    save(); render();
  };

  // ---------------------------------------------------------------- 3. adjusting
  const renderAdjust = () => {
    const c = cls();
    if (!c) { $("wz-adjust").innerHTML = '<p class="note">קודם בוחרים מקצוע.</p>'; return; }
    const rows = D.abilities.map((a, i) => {
      let act;
      if (c.prime.includes(i)) {
        const why = i === DEX && !canRaise(c, i) && !["thief", "halfling", "mystic"].includes(c.key) ? "זריזות לא עולה" : "";
        act = why ? `<span class="muted">${why}</span>`
          : `<button type="button" data-raise="${i}" ${canRaise(c, i) ? "" : "disabled"}>העלאה ב־1</button>`
            + (st.adj[i] > 0 ? ` <button type="button" data-unraise="${i}">ביטול</button>` : "");
      } else {
        const why = lowerWhy(c, i);
        act = (why ? `<span class="muted">${why}</span>` : `<button type="button" data-lower="${i}">הורדה ב־2</button>`)
          + (st.adj[i] < 0 ? ` <button type="button" data-unlower="${i}" ${credit() >= 1 ? "" : "disabled"}>ביטול</button>` : "");
      }
      const d = st.adj[i] ? ` <span class="muted">(${ltr(sign(st.adj[i]))})</span>` : "";
      return `<tr${c.prime.includes(i) ? ' class="prime"' : ""}><td>${a}${c.prime.includes(i) ? " <span class=\"muted\">· ראשית</span>" : ""}</td>`
        + `<td>${base(i)}</td><td><b>${score(i)}</b>${d}</td><td>${ltr(sign(bonus(score(i))))}</td><td>${act}</td></tr>`;
    }).join("");
    const cr = credit();
    $("wz-adjust").innerHTML = '<p class="note">אפשרות, לא חובה: מורידים 2 מתכונה אחרת ומעלים דרישה ראשית ב־1. '
      + "אחרי שממשיכים – לא מתאימים יותר.</p>"
      + `<div class="tbl"><table class="rolltbl narrow wz-adj"><thead><tr><th>תכונה</th><th>גולגל</th><th>עכשיו</th>`
      + `<th>בונוס</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`
      + `<dl class="facts"><dt>נקודות להעלאה</dt><dd><b>${cr}</b>${cr ? ' <span class="wz-warn">הורדתם בלי להעלות</span>' : ""}</dd>`
      + `<dt>בונוס נק״נ</dt><dd>${pct(xpAdj(c))}</dd></dl>`
      + (st.adj.some(Boolean) ? '<div class="npc-ctl"><button type="button" id="wz-adj-reset">ביטול כל ההתאמות</button></div>' : "");
  };

  // ---------------------------------------------------------------- 4. hit points and money
  const renderHp = () => {
    const c = cls();
    if (!c) { $("wz-hp").innerHTML = '<p class="note">קודם בוחרים מקצוע.</p>'; return; }
    const b = bonus(score(CON));
    const hp = st.hp
      ? `<p class="wz-big">${st.hp.total} <span class="muted">נקודות פגיעה</span></p><p class="note">${dice("ק" + st.hp.die)}: ${st.hp.roll}`
        + `${st.hp.bonus ? `, התאמת הכושר ${ltr(sign(st.hp.bonus))}` : ""}${st.hp.roll + st.hp.bonus < 1 ? ", ולפחות 1" : ""}.</p>`
      : `<div class="npc-ctl"><button type="button" class="primary" id="wz-hp-roll">גלגול נקודות פגיעה</button></div>`
        + `<p class="note">${dice("ק" + c.hd)} ${b ? "ועוד " + ltr(sign(b)) + " מהכושר" : ""}, לפחות 1. מגלגלים פעם אחת.</p>`;
    const gold = st.gold
      ? `<p class="wz-big">${st.gold.gp} <span class="muted">פ״ז</span></p><p class="note">${dice("3ק6")}: ${ltr(st.gold.dice.join("+"))} `
        + `= ${st.gold.dice.reduce((a, x) => a + x, 0)}, כפול 10. מלבדם יש לדמות בגדים רגילים.</p>`
      : `<div class="npc-ctl"><button type="button" class="primary" id="wz-gold-roll">גלגול כסף</button></div>`
        + `<p class="note">${dice("3ק6")} כפול 10 פיסות זהב.</p>`;
    $("wz-hp").innerHTML = `<div class="cal-two"><div><h3>נקודות פגיעה</h3>${hp}</div><div><h3>כסף</h3>${gold}</div></div>`;
  };
  const rollHp = () => {
    const c = cls(), r = die(c.hd), b = bonus(score(CON));
    st.hp = { die: c.hd, roll: r, bonus: b, total: Math.max(1, r + b) };
    log(`נקודות פגיעה: ק${c.hd} = ${r}${b ? ", כושר " + sign(b) : ""} → ${st.hp.total}`);
    save(); render();
  };
  const rollGold = () => {
    const d = roll(3, 6), s = d.reduce((a, x) => a + x, 0);
    st.gold = { dice: d, gp: s * 10 };
    log(`כסף: 3ק6 = ${d.join("+")} = ${s} → ${s * 10} פ״ז`);
    save(); render();
  };

  // ---------------------------------------------------------------- 5. equipment
  let shopGroup = 0;
  const renderShop = () => {
    const c = cls();
    if (!c || !st.gold) { $("wz-shop").innerHTML = '<p class="note">קודם בוחרים מקצוע ומגלגלים כסף.</p>'; return; }
    const g = D.shop[shopGroup];
    const opts = g.items.map((it, i) => [it, i]).filter(([it]) => allowed(it, c))
      .map(([it, i]) => `<option value="${i}">${esc(it[0])} – ${money(it[1])}${allowed(it, c) === 2 ? " (באישור שה״מ)" : ""}</option>`).join("");
    const cart = st.cart.map((r, k) => {
      const it = item(r);
      if (!it) return "";
      const ok = allowed(it, c);
      return `<tr${ok ? "" : ' class="bad"'}><td>${esc(it[0])}${it[3] ? `<span class="enc-note">${fix(esc(it[3]))}</span>` : ""}`
        + `${ok ? "" : `<span class="enc-note wz-warn">לא מותר ל${c.name}</span>`}${ok === 2 ? '<span class="enc-note">באישור שה״מ</span>' : ""}</td>`
        + `<td><input type="number" min="1" step="1" inputmode="numeric" value="${r.q}" data-q="${k}" aria-label="כמות"></td>`
        + `<td>${money(it[1] * r.q)}</td><td>${fmt(it[2] * r.q)}</td>`
        + `<td><button type="button" class="enc-x" data-x="${k}" aria-label="הסרה">✕</button></td></tr>`;
    }).join("");
    const a = ac(c), cn = load(), bd = band(cn);
    $("wz-shop").innerHTML = '<div class="er-where" role="group" aria-label="טבלה">'
      + D.shop.map((s, i) => `<button type="button" data-group="${i}" aria-pressed="${i === shopGroup}">${s.label}</button>`).join("") + "</div>"
      + (opts ? `<div class="npc-ctl"><label class="enc-wide">פריט <select id="wz-item">${opts}</select></label>`
        : `<p class="note">אין כאן דבר שה${c.name} יכול להשתמש בו.</p><div class="npc-ctl" style="display:none"><select id="wz-item"></select>`)
      + '<label>כמות <input id="wz-qty" type="number" min="1" step="1" value="1" inputmode="numeric"></label>'
      + '<button type="button" class="primary" id="wz-buy">קנייה</button></div>'
      + `<p class="note" id="wz-shop-msg" aria-live="polite"></p>`
      + (g.label === "כלי נשק" || g.label === "שריון ומגן" ? '<p class="note">מוצג רק מה שה' + c.name + " יכול להשתמש בו.</p>" : "")
      + (st.cart.length ? `<div class="tbl"><table class="rolltbl enc-items"><thead><tr><th>פריט</th><th>כמות</th><th>מחיר</th><th>מט׳</th><th></th></tr></thead><tbody>${cart}</tbody></table></div>`
        : '<p class="note">עוד לא נקנה דבר.</p>')
      + `<dl class="facts"><dt>כסף בהתחלה</dt><dd>${money(st.gold.gp * 100)}</dd><dt>הוצאה</dt><dd>${money(spent())}</dd>`
      + `<dt>נשאר</dt><dd><b>${money(left())}</b></dd>`
      + `<dt>דירוג שריון</dt><dd><b>${ltr(sign(a.ac).replace("+", ""))}</b> <span class="muted">${esc(a.what)}${a.shield ? " ומגן" : ""}`
      + `${a.dex ? ", זריזות " + ltr(sign(a.dex)) : ""}</span>${a.many ? ' <span class="wz-warn">נקנה יותר משריון אחד; נספר הטוב</span>' : ""}</dd>`
      + `<dt>עומס</dt><dd><b>${fmt(cn)}</b> מט׳ <span class="muted">כולל ${coins(left())} מטבעות</span></dd>`
      + `<dt>מהירות</dt><dd>${bd ? `${bd[1]} מ׳ לתור, ${bd[2]} מ׳ לסיבוב בהיתקלות` : '<span class="wz-warn">כבד מדי לזוז</span>'}</dd></dl>`;
  };
  const buy = () => {
    const sel = $("wz-item"), q = Math.max(1, Math.floor(+$("wz-qty").value || 1));
    if (!sel || sel.value === "") return;
    const it = D.shop[shopGroup].items[+sel.value];
    if (it[1] * q > left()) { $("wz-shop-msg").textContent = `אין מספיק כסף: ${it[0]} עולה ${money(it[1] * q)}, ונשארו ${money(left())}.`; return; }
    const row = st.cart.find((r) => r.g === shopGroup && r.i === +sel.value);
    if (row) row.q += q; else st.cart.push({ g: shopGroup, i: +sel.value, q });
    save(); render();
  };

  // ---------------------------------------------------------------- 6. weapons, spells, languages, skills
  const pickList = (key, n, options, label, distinct) => {
    const cur = st[key];
    return Array.from({ length: n }, (_, k) => {
      const v = cur[k] || "";
      const opts = options.map(([val, text]) => {
        const taken = distinct && val !== v && cur.includes(val);
        return `<option value="${esc(val)}"${val === v ? " selected" : ""}${taken ? " disabled" : ""}>${esc(text)}</option>`;
      }).join("");
      return `<label>${label} ${k + 1} <select data-list="${key}" data-k="${k}"><option value=""></option>${opts}</select></label>`;
    }).join("");
  };
  const renderExtras = () => {
    const c = cls();
    if (!c) { $("wz-extras").innerHTML = '<p class="note">קודם בוחרים מקצוע.</p>'; return; }
    let h = "<h3>אפשרויות נשק</h3>";
    if (c.choices) {
      h += `<label class="wz-check"><input type="checkbox" id="wz-use-mastery"${st.useMastery ? " checked" : ""}> משחקים עם חוקי המומחיות בנשק</label>`;
      if (st.useMastery) {
        const opts = D.mastery.filter((m) => m[1][c.key]).map((m) => [m[0], m[0] + (m[1][c.key] === 2 ? " (באישור שה״מ)" : "")]);
        h += `<p class="note">ל${c.name} ${c.choices} אפשרויות, כל אחת בכלי נשק אחר, ברמה בסיסית (עמ׳ 75).</p>`
          + `<div class="npc-ctl">${pickList("choices", c.choices, opts, "כלי", true)}</div>`;
      } else h += '<p class="note">בלי החוקים האלה הדמות משתמשת בכל נשק שהמקצוע מתיר.</p>';
    } else h += `<p class="note">ה${c.name} לא מקבל אפשרויות נשק: הוא יודע ברמה בסיסית כל נשק שמותר לו (עמ׳ 75).</p>`;
    if (c.spells) {
      h += "<h3>ספר הלחשים</h3>"
        + `<p class="note">${c.spells} לחשים מעוצמה 1, מהמורה. שה״מ אומר אילו, או מאשר את הבחירה (עמ׳ 42). `
        + 'בדרגה 1 זוכרים לחש אחד ביום. <a href="spells-magic-user.html">התיאורים</a>.</p>'
        + `<div class="npc-ctl">${pickList("spells", c.spells, D.spells.map((s) => [s, s]), "לחש", true)}</div>`;
    }
    const n = intExtra(score(INT)), lit = D.literacy[Math.min(6, [3, 5, 8, 12, 15, 17, 18].findIndex((x) => score(INT) <= x))];
    h += "<h3>שפות</h3><p>השפה המדוברת ושפת הנטייה" + (c.langs.length ? ", ועוד " + c.langs.join(", ") : "") + ".</p>"
      + `<p class="note">תבונה ${score(INT)}: ${esc(lit[1])}.</p>`;
    if (n) {
      h += `<div class="npc-ctl">${Array.from({ length: n }, (_, k) => `<label>שפה נוספת ${k + 1} <input list="wz-langs" data-lang="${k}" value="${esc(st.langs[k] || "")}" autocomplete="off"></label>`).join("")}</div>`
        + `<datalist id="wz-langs">${D.languages.map((l) => `<option value="${esc(l)}">`).join("")}</datalist>`;
    }
    const slots = 4 + intExtra(score(INT));
    h += "<h3>מיומנויות כלליות</h3>"
      + `<label class="wz-check"><input type="checkbox" id="wz-use-skills"${st.useSkills ? " checked" : ""}> משחקים עם מיומנויות כלליות</label>`;
    if (st.useSkills) {
      h += `<p class="note">${slots} חריצים (4, ועוד ${intExtra(score(INT))} מהתבונה). מיומנות שנבחרה פעמיים – ${ltr("+1")} לגלגול. `
        + 'אפשר גם לקנות שפה בחריץ (עמ׳ 81, 84). <a href="skills.html">רשימת המיומנויות</a>.</p>'
        + `<div class="npc-ctl">${pickList("skills", slots, D.skills.map(([s, ab]) => [s, `${s} (${ab})`]), "חריץ", false)}</div>`;
    }
    $("wz-extras").innerHTML = h;
  };

  // ---------------------------------------------------------------- 7. details (built once; typing doesn't redraw it)
  const FIELDS = [["name", "שם הדמות"], ["player", "שם השחקן"], ["age", "גיל"], ["hair", "שיער"], ["eyes", "עיניים"],
    ["height", "גובה"], ["weight", "משקל"]];
  const buildDetails = () => {
    const f = (k, l) => `<label${k === "name" ? ' class="enc-wide"' : ""}>${l} <input data-f="${k}" value="${esc(st.f[k] || "")}" autocomplete="off"></label>`;
    $("wz-details").innerHTML = `<div class="npc-ctl">${f("name", "שם הדמות")}`
      + `<label>מין <select data-f="sex"><option value="m">זכר</option><option value="f">נקבה</option></select></label>`
      + '<button type="button" id="wz-name">שם אקראי</button></div>'
      + `<div class="npc-ctl">${f("player", "שם השחקן")}<label>נטייה <select data-f="alignment"><option value=""></option>`
      + D.alignments.map((a) => `<option>${a}</option>`).join("") + `</select></label></div>`
      + `<div class="npc-ctl">${FIELDS.slice(2).map(([k, l]) => f(k, l)).join("")}</div>`
      + '<p class="note" id="wz-body"></p>'
      + '<p class="note">הנטייה נאמרת לשה״מ; לשחקנים האחרים לא חייבים לגלות (עמ׳ 11). <a href="creation.html#alignment">על הנטיות</a>.</p>';
    document.querySelectorAll("#wz-details select[data-f]").forEach((s) => { s.value = st.f[s.dataset.f] || (s.dataset.f === "sex" ? "m" : ""); });
  };
  const race = () => (cls() ? cls().race : "דמויות אנושיות");
  const renderBody = () => {
    const rows = D.heights[race()], sx = st.f.sex === "f" ? 2 : 1;
    const w = rows.map((r) => +String(r[sx]).replace(/,/g, ""));
    $("wz-body").innerHTML = `גובה ומשקל של ${race()} (עמ׳ 12): ${esc(rows[0][0])} עד ${esc(rows[rows.length - 1][0])}, `
      + `${Math.min(...w).toLocaleString("en-US")} עד ${Math.max(...w).toLocaleString("en-US")} מט׳ (מטבע = 50 גרם). כל ערך ששה״מ מסכים לו.`;
  };
  const randomName = () => {
    const N = D.names[D.race[race()]], sx = st.f.sex === "f" ? "f" : "m";
    const g = (s) => s.replace(/\{([^|}]*)\|([^}]*)\}/g, (_, m, f) => (sx === "f" ? f : m));
    st.f.name = `${pick(N[sx])} ${g(pick(N.family))}`;
    document.querySelector('[data-f="name"]').value = st.f.name;
    save(); renderFinish(); renderCard();
  };

  // ---------------------------------------------------------------- 8. finish
  const todo = () => {
    const c = cls(), out = [];
    if (!st.dice) out.push("לגלגל תכונות");
    if (!c) out.push("לבחור מקצוע");
    if (c && credit()) out.push("להשתמש בנקודות שהורדו, או לבטל את ההורדה");
    if (c && !st.hp) out.push("לגלגל נקודות פגיעה");
    if (!st.gold) out.push("לגלגל כסף");
    if (c && c.spells && st.spells.filter(Boolean).length < c.spells) out.push("לבחור לחשים לספר");
    if (c && c.choices && st.useMastery && st.choices.filter(Boolean).length < c.choices) out.push("לבחור אפשרויות נשק");
    if (!(st.f.name || "").trim()) out.push("לתת שם");
    if (!st.f.alignment) out.push("לבחור נטייה");
    return out;
  };
  const renderFinish = () => {
    const c = cls(), t = todo();
    const ready = c && st.dice;
    $("wz-finish").innerHTML = (t.length ? `<p>עוד נשאר: ${t.join(" · ")}.</p>` : "<p>הדמות מוכנה.</p>")
      + `<div class="npc-ctl"><button type="button" class="primary" id="wz-fill" ${ready ? "" : "disabled"}>מילוי דף הדמות</button>`
      + `<button type="button" id="wz-enc" ${st.cart.length || st.gold ? "" : "disabled"}>שמירת הציוד במחשבון העומס</button>`
      + `<button type="button" id="wz-print" ${ready ? "" : "disabled"}>הדפסת הכרטיס</button></div>`
      + '<p class="note" id="wz-done" aria-live="polite"></p>'
      + '<p class="note">דף הדמות שומר בדפדפן דמות אחת לכל מקצוע: השם, השחקן, הנטייה, המראה, התאמת הנק״נ והתכונות. '
      + "כל השאר – נקודות פגיעה, כסף, ציוד, שפות – נכתב בעיפרון, והכרטיס שלמטה מרכז אותו.</p>";
  };
  const sheetData = () => {
    const c = cls(), out = {};
    ["name", "player", "alignment", "age", "hair", "eyes", "height", "weight"].forEach((k) => { if ((st.f[k] || "").trim()) out[k] = st.f[k].trim(); });
    D.abilities.forEach((_, i) => { out["ab" + i] = String(score(i)); });
    const x = xpAdj(c);
    out.xpadj = x ? sign(x) + "%" : "אין";
    return out;
  };
  const fill = () => {
    const c = cls(), key = "rc-sheets:" + c.file;
    let old = null;
    try { old = JSON.parse(localStorage.getItem(key)); } catch (e) { old = null; }
    if (old && (old.name || [0, 1, 2, 3, 4, 5].some((i) => old["ab" + i]))
      && !confirm(`בדף ה${c.name} כבר שמורה דמות${old.name ? " – " + old.name : ""}. להחליף אותה? (גם התמונה תימחק.)`)) return;
    try { localStorage.setItem(key, JSON.stringify(sheetData())); } catch (e) { $("wz-done").textContent = "הדפדפן לא מאפשר לשמור."; return; }
    log(`דף הדמות של ה${c.name} מולא`);
    save(); renderLog();
    $("wz-done").innerHTML = `דף הדמות מולא. <a href="../sheets/${c.file}">פתיחת דף ה${c.name}</a> · `
      + `<a href="../sheets/${c.aac}">בנוסח דרג״ש עולה</a>`;
  };
  const toEnc = () => {
    const c = cls(), K = "rc-sheets:encumbrance";
    let e = null;
    try { e = JSON.parse(localStorage.getItem(K)); } catch (err) { e = null; }
    if (!e || !Array.isArray(e.lists)) e = { cur: 0, lists: [] };
    e.lists = e.lists.filter((l) => l && ((l.items && l.items.length) || l.name || Object.keys(l.coins || {}).length));
    const cp = left();
    const list = {
      name: (st.f.name || "").trim() || (c ? c.name : "דמות חדשה"),
      items: st.cart.filter(item).map((r) => { const it = item(r); const o = { n: it[0], w: it[2], q: r.q }; if (it[3] && !/ק\d/.test(it[3])) o.note = it[3]; return o; }),
      coins: Object.fromEntries([["gp", Math.floor(cp / 100)], ["sp", Math.floor((cp % 100) / 10)], ["cp", cp % 10]].filter(([, v]) => v)),
    };
    const at = e.lists.findIndex((l) => l.name === list.name);
    if (at >= 0 && !confirm(`במחשבון העומס כבר יש רשימה בשם "${list.name}". להחליף אותה?`)) return;
    if (at >= 0) e.lists[at] = list; else e.lists.push(list);
    e.cur = at >= 0 ? at : e.lists.length - 1;
    try { localStorage.setItem(K, JSON.stringify(e)); } catch (err) { $("wz-done").textContent = "הדפדפן לא מאפשר לשמור."; return; }
    $("wz-done").innerHTML = `הציוד נשמר ברשימה "${esc(list.name)}". <a href="encumbrance.html">פתיחת מחשבון העומס</a>`;
  };

  // ---------------------------------------------------------------- the card: everything written in pencil
  const renderCard = () => {
    const c = cls();
    if (!c || !st.dice) { $("wz-card").innerHTML = '<p class="note">הכרטיס מופיע אחרי שבוחרים מקצוע.</p>'; return; }
    const f = st.f, a = ac(c), cn = load(), bd = band(cn), x = xpAdj(c);
    const abil = D.abilities.map((n, i) => `<tr><td>${n}</td><td><b>${score(i)}</b></td><td>${ltr(sign(bonus(score(i))))}</td></tr>`).join("");
    const saves = D.saveNames.map((n, i) => `<tr><td>${n}</td><td><b>${c.saves[i]}</b></td></tr>`).join("");
    const gear = st.cart.filter(item).map((r) => { const it = item(r); return `<li>${r.q > 1 ? r.q + " × " : ""}${esc(it[0])} <span class="muted">${fmt(it[2] * r.q)} מט׳</span></li>`; }).join("");
    const list = (h, arr) => (arr.length ? `<p><b>${h}:</b> ${arr.map(esc).join(", ")}</p>` : "");
    const langs = ["השפה המדוברת", "שפת הנטייה" + (f.alignment ? ` (${f.alignment})` : "")].concat(c.langs, st.langs.filter((l) => (l || "").trim()));
    const skills = st.useSkills ? Object.entries(st.skills.filter(Boolean).reduce((o, s) => (o[s] = (o[s] || 0) + 1, o), {}))
      .map(([s, n]) => s + (n > 1 ? ` +${n - 1}` : "")) : [];
    let thief = "";
    if (c.key === "thief" || c.key === "mystic") {
      const idx = c.key === "thief" ? [0, 1, 2, 3, 4, 5, 6, 7] : [1, 2, 3, 4, 5];   // mystic: as a thief of his level (p. 30)
      thief = `<p><b>יכולות גנב:</b> ${idx.map((i) => `${D.thiefNames[i]} ${ltr(D.thief1[i] + "%")}`).join(" · ")}</p>`;
    }
    const hb = bonus(score(STR)), mb = bonus(score(DEX));
    $("wz-card").innerHTML = `<div class="wz-card">`
      + `<header><h3>${esc(f.name || "דמות בלי שם")}</h3><p>${c.name}, דרגה 1${f.alignment ? " · " + f.alignment : ""}${f.player ? " · שחקן: " + esc(f.player) : ""}</p></header>`
      + `<div class="wz-cols"><div><table class="rolltbl narrow"><thead><tr><th>תכונה</th><th>ערך</th><th>בונוס</th></tr></thead><tbody>${abil}</tbody></table>`
      + `<table class="rolltbl narrow"><thead><tr><th>גלגול הצלה</th><th>דרגה 1</th></tr></thead><tbody>${saves}</tbody></table>`
      + `<p class="muted">התאמת החוכמה (${ltr(sign(bonus(score(WIS))))}) חלה על ההצלה כנגד לחשים.</p></div>`
      + `<div><dl class="facts">`
      + `<dt>נקודות פגיעה</dt><dd><b>${st.hp ? st.hp.total : "—"}</b>${st.hp ? ` <span class="muted">(${dice("ק" + c.hd)})</span>` : ""}</dd>`
      + `<dt>דירוג שריון</dt><dd><b>${ltr(sign(a.ac).replace("+", ""))}</b> <span class="muted">${esc(a.what)}${a.shield ? " ומגן" : ""}</span>`
      + `${c.key === "halfling" ? ` <span class="muted">(${ltr("−2")} נוסף מול גדולים מאדם)</span>` : ""}</dd>`
      + `<dt>THAC0</dt><dd><b>19</b> <span class="muted">· בדרג״ש עולה: תוסף התקפה ${ltr("+0")}</span></dd>`
      + `<dt>להתקפה</dt><dd>קרב מגע ${ltr(sign(hb))} (וגם לנזק), ירי והטלה ${ltr(sign(mb))}${c.key === "halfling" ? `, ועוד ${ltr("+1")} לכלי קליעים` : ""}</dd>`
      + `<dt>נק״נ</dt><dd>0 · לדרגה 2: ${c.next.toLocaleString("en-US")} · התאמה ${pct(x)}</dd>`
      + `<dt>כסף</dt><dd>${st.gold ? money(left()) : "—"}</dd>`
      + `<dt>עומס</dt><dd>${fmt(cn)} מט׳${bd ? ` · ${bd[1]} מ׳ לתור, ${bd[2]} מ׳ לסיבוב, ריצה ${bd[3]} מ׳ לסיבוב` : ""}</dd>`
      + `</dl>${thief}${c.note ? `<p class="muted">${c.note}</p>` : ""}</div></div>`
      + (gear ? `<h4>ציוד</h4><ul class="wz-gear">${gear}<li class="muted">בגדים רגילים (לבושים)</li></ul>` : "")
      + list("אפשרויות נשק", st.useMastery ? st.choices.filter(Boolean) : [])
      + list("ספר הלחשים", st.spells.filter(Boolean))
      + list("שפות", langs)
      + list("מיומנויות כלליות", skills)
      + list("מראה", [["גיל", f.age], ["שיער", f.hair], ["עיניים", f.eyes], ["גובה", f.height], ["משקל", f.weight]]
        .filter(([, v]) => (v || "").trim()).map(([k, v]) => `${k} ${v.trim()}`))
      + "</div>";
  };

  // ---------------------------------------------------------------- log
  const renderLog = () => {
    const t = (ms) => { const d = new Date(ms); return d.toLocaleDateString("he-IL") + " " + d.toTimeString().slice(0, 5); };
    $("wz-log").innerHTML = st.log.length ? st.log.slice().reverse().map((e) => `<li><span class="muted">${ltr(t(e.t))}</span> ${fix(esc(e.s))}</li>`).join("")
      : '<li class="muted">עוד לא גולגל דבר.</li>';
  };

  const render = () => {
    renderRoll(); renderClasses(); renderAdjust(); renderHp(); renderShop(); renderExtras(); renderBody();
    renderFinish(); renderCard(); renderLog();
  };

  // ---------------------------------------------------------------- events
  document.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b || !b.closest("main")) return;
    const d = b.dataset, c = cls();
    if (d.method) {
      if (d.method === st.method) return;
      if (st.dice && !confirm("שינוי הדרך מוחק את הגלגול. להמשיך?")) return;
      st.method = d.method;
      if (st.dice) { st.dice = null; st.cls = ""; st.hp = null; st.adj = [0, 0, 0, 0, 0, 0]; }
      log("דרך הגלגול: " + METHOD[st.method][0]);
      save(); render();
    } else if (b.id === "wz-roll") doRoll();
    else if (b.id === "wz-restart") {
      if (!confirm("להתחיל דמות חדשה? כל מה שבאשף יימחק; היומן נשאר.")) return;
      const keep = st.log;
      st = blank(); st.log = keep; log("התחלה מחדש");
      save(); buildDetails(); render();
    } else if (d.up) swap(+d.up, +d.up - 1);
    else if (d.down) swap(+d.down, +d.down + 1);
    else if (d.cls) choose(d.cls);
    else if (d.raise) { if (canRaise(c, +d.raise)) { st.adj[+d.raise]++; save(); render(); } }
    else if (d.unraise) { if (st.adj[+d.unraise] > 0) { st.adj[+d.unraise]--; save(); render(); } }
    else if (d.lower) { if (!lowerWhy(c, +d.lower)) { st.adj[+d.lower] -= 2; save(); render(); } }
    else if (d.unlower) { if (st.adj[+d.unlower] < 0 && credit() >= 1) { st.adj[+d.unlower] += 2; save(); render(); } }
    else if (b.id === "wz-adj-reset") { st.adj = [0, 0, 0, 0, 0, 0]; save(); render(); }
    else if (b.id === "wz-hp-roll") rollHp();
    else if (b.id === "wz-gold-roll") rollGold();
    else if (d.group) { shopGroup = +d.group; renderShop(); }
    else if (b.id === "wz-buy") buy();
    else if (d.x) { st.cart.splice(+d.x, 1); save(); render(); }
    else if (b.id === "wz-name") randomName();
    else if (b.id === "wz-fill") fill();
    else if (b.id === "wz-enc") toEnc();
    else if (b.id === "wz-print") {
      document.documentElement.classList.add("wz-printing");
      window.print();
      document.documentElement.classList.remove("wz-printing");
    }
  });
  document.addEventListener("change", (e) => {
    const t = e.target;
    if (t.dataset.list) {
      st[t.dataset.list][+t.dataset.k] = t.value;
      save(); renderExtras(); renderFinish(); renderCard();
    } else if (t.id === "wz-use-mastery") { st.useMastery = t.checked; save(); renderExtras(); renderFinish(); renderCard(); }
    else if (t.id === "wz-use-skills") { st.useSkills = t.checked; save(); renderExtras(); renderCard(); }
    else if (t.dataset.q != null) {
      const r = st.cart[+t.dataset.q], q = Math.max(1, Math.floor(+t.value || 1)), it = item(r);
      const others = spent() - it[1] * r.q;
      if (others + it[1] * q > st.gold.gp * 100) { renderShop(); $("wz-shop-msg").textContent = "אין מספיק כסף לכמות הזאת."; return; }
      r.q = q; save(); render();
    } else if (t.dataset.f === "sex" || t.dataset.f === "alignment") {
      st.f[t.dataset.f] = t.value; save(); renderBody(); renderFinish(); renderCard();
    }
  });
  document.addEventListener("input", (e) => {
    const t = e.target;
    if (t.dataset.f && t.tagName === "INPUT") { st.f[t.dataset.f] = t.value; save(); renderFinish(); renderCard(); }
    else if (t.dataset.lang != null) { st.langs[+t.dataset.lang] = t.value; save(); renderCard(); }
  });
  window.addEventListener("afterprint", () => document.documentElement.classList.remove("wz-printing"));

  buildDetails();
  render();
})();
