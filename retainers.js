// Retainer generator (ref/retainer-generator.html). Data in window.RT_DATA (reference.rt_data()).
// Class and level are chosen; the rest is rolled: abilities 3d6 in order (p. 6), hit points (p. 7), alignment
// (p. 155), the class tables by level (pp. 14-31), the spell book (p. 43), the minimum equipment (p. 132), morale and
// the Retainer Reaction Table by the employer's Charisma (pp. 10, 132). Kits, wage and treasure share are ours.
// The current retainer and the saved list live under rc-sheets:retainer-generator.
(() => {
  const D = window.RT_DATA, KEY = "rc-sheets:retainer-generator";
  const $ = (id) => document.getElementById(id);
  if (!D || !$("rt-card")) return;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const ltr = (s) => `<span class="num-ltr">${s}</span>`;
  const sign = (n) => (n > 0 ? "+" + n : n < 0 ? "−" + -n : "0");
  // Hebrew dice in RTL text, as bidi.dice() (wizard.js has the same).
  const dice = (v) => {
    const m = /^(\d*)ק(\d+)(?:([+−-])(\d+))?$/.exec(v);
    if (!m) return ltr(v);
    const at = (x) => `<span dir="ltr">${x}</span>`;
    return `<span class="dice">${m[1] ? at(m[1]) : ""}ק${at(m[2])}${m[3] ? `<span class="mod" dir="ltr">${m[3]}</span>${at(m[4])}` : ""}</span>`;
  };
  const fix = (t) => t.replace(/\d*ק\d+(?:[+−-]\d+)?/g, dice)
    .replace(/(^|[^\w֐-׿>])([+−]\d+(?:[,.]\d+)*%?)/g, (_, a, b) => a + ltr(b));
  const num = (n) => Number(n).toLocaleString("en-US");
  const STR = 0, INT = 1, WIS = 2, DEX = 3, CON = 4, CHA = 5;

  // ---------------------------------------------------------------- dice
  const die = (s) => {
    if (window.crypto && crypto.getRandomValues) {
      const a = new Uint32Array(1), lim = Math.floor(4294967296 / s) * s;
      do crypto.getRandomValues(a); while (a[0] >= lim);
      return (a[0] % s) + 1;
    }
    return 1 + Math.floor(Math.random() * s);
  };
  const roll = (n, s) => { let t = 0; for (let i = 0; i < n; i++) t += die(s); return t; };
  const pick = (a) => a[die(a.length) - 1];
  const chance = (p) => Math.random() < p;
  const weighted = (rows) => {                       // [[value, weight], ...]
    const total = rows.reduce((a, r) => a + r[1], 0);
    let x = Math.random() * total;
    for (const r of rows) { x -= r[1]; if (x < 0) return r[0]; }
    return rows[rows.length - 1][0];
  };
  const band = (table, v) => table.find((r) => v >= r[0] && v <= r[1]);
  const g = (s, r) => String(s || "").replace(/\{([^|}]*)\|([^}]*)\}/g, (_, m, f) => (r.sex === "f" ? f : m));

  // Bonuses and Penalties Due to Abilities, p. 9.
  const bonus = (v) => (v <= 3 ? -3 : v <= 5 ? -2 : v <= 8 ? -1 : v <= 12 ? 0 : v <= 15 ? 1 : v <= 17 ? 2 : 3);
  // Extra languages by Intelligence, p. 10.
  const intExtra = (v) => (v >= 18 ? 3 : v >= 16 ? 2 : v >= 13 ? 1 : 0);
  const cls = (r) => D.classes.find((c) => c.key === r.cls);

  // ---------------------------------------------------------------- state
  let st;
  try { st = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { st = {}; }
  if (!Array.isArray(st.saved)) st.saved = [];
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage blocked */ } };
  const msg = (h) => { $("rt-msg").innerHTML = h || ""; };

  // ---------------------------------------------------------------- one generator per part
  const GEN = {
    name(r) { const N = D.names[r.race]; r.first = pick(N[r.sex]); r.family = pick(N.family); },
    abilities(r) {                                   // 3d6 in order (p. 6); below the class minimum: rolled again (ours)
      const c = cls(r);
      r.abil = D.abilities.map((_, i) => { let v; do v = roll(3, 6); while (v < (c.need[i] || 0)); return v; });
      GEN.hp(r);
    },
    hp(r) {                                          // p. 7: a die per level to 9th, Constitution each; then fixed
      const c = cls(r), adj = bonus(r.abil[CON]);
      r.hpRolls = [];
      for (let i = 0; i < Math.min(r.level, 9); i++) r.hpRolls.push(Math.max(1, die(c.hd) + adj));
      r.hp = r.hpRolls.reduce((a, b) => a + b, 0) + Math.max(0, r.level - 9) * c.after9;
    },
    align(r) { r.align = band(D.alignment, die(6))[2]; },              // p. 155
    look(r) {
      const R = D.races[r.race], aw = band(D.ageWeights, r.level)[2];   // by level (ours)
      const a = weighted(D.ages.map((x, i) => [x, aw[i]])), y = a.years[r.race];
      r.ageBand = a.he;
      r.years = y[0] + die(y[1] - y[0] + 1) - 1;
      const maxAge = R.max[0] + roll(R.max[1], R.max[2]);              // p. 143
      if (r.years >= maxAge) r.years = maxAge - die(5);
      const old = a === D.ages[D.ages.length - 1];
      const row = pick(R.heights);                                     // p. 12
      r.height = row[0];
      r.weight = r.sex === "f" ? row[2] : row[1];
      r.build = pick(D.build);
      r.hair = "שיער " + (old && chance(0.8) ? pick(D.hairOld) : pick(D.hairColor)) + ", " + pick(D.hairStyle);
      r.beard = r.sex === "m" && (r.race === "dwarf" || (r.race === "human" && chance(0.45))) ? pick(D.beard) : "";
      r.eyes = "עיניים " + pick(D.eyes);
      r.face = pick(D.face);
      r.mark = pick(D.marks);
    },
    mind(r) { r.trait = pick(D.traits); r.habit = pick(D.habits); r.want = pick(D.wants); r.fear = pick(D.fears); },
    gear(r) {                                        // armor and one or two weapons (p. 132); what exactly is ours
      const c = cls(r);
      r.armor = c.armor === "any" ? weighted(band(D.armor, r.level)[2]) : c.armor === "leather" ? "שריון עור" : "";
      r.weapons = [];
      if (c.main.length) r.weapons.push(weighted(c.main));
      if ((!c.main.length || chance(c.secondChance)) && c.second.length) {
        let w = weighted(c.second);
        if (w === r.weapons[0] && w !== "פגיון רגיל") w = weighted(c.second);
        if (w !== r.weapons[0] || w === "פגיון רגיל") r.weapons.push(w);
      }
      const twoHanded = r.weapons.length && D.twoHanded.includes(r.weapons[0]);
      r.shield = c.armor === "any" && !twoHanded && chance(D.shield);
    },
    spells(r) {
      const c = cls(r);
      r.book = null;
      if (!c.spells || (c.key !== "mu" && c.key !== "elf")) return;
      // p. 43: the teacher gives two 1st-level spells, a third at 2nd level, 2nd-level spells at 3rd and 4th; our
      // reading: at least as many of each spell level as can be memorised.
      const day = c.spells[r.level - 1];
      const teacher = [r.level >= 2 ? 3 : 2, r.level >= 4 ? 2 : r.level >= 3 ? 1 : 0];
      r.book = [];
      const n = Math.max(day.length, teacher[1] ? 2 : 1);
      for (let i = 0; i < n; i++) {
        const want = Math.max(day[i] || 0, teacher[i] || 0), pool = D.muSpells[i + 1].slice(), got = [];
        while (got.length < want && pool.length) got.push(pool.splice(die(pool.length) - 1, 1)[0]);
        r.book.push(got);
      }
    },
    langs(r) {                                       // p. 10
      const c = cls(r), have = new Set(c.langs), pool = D.languages.filter((l) => !have.has(l));
      r.langs = [];
      for (let i = 0; i < intExtra(r.abil[INT]) && pool.length; i++) r.langs.push(pool.splice(die(pool.length) - 1, 1)[0]);
    },
    offer(r) {                                       // Retainer Reaction Table, p. 132: 6-8 roll again
      const adj = r.cha ? band(D.charisma, r.cha)[2] : 0;
      r.offer = [];
      let row;
      do {
        const d = roll(2, 6), t = Math.max(2, Math.min(12, d + adj));
        row = band(D.reaction, t);
        r.offer.push([d, d + adj]);
      } while (row[0] === 6 && r.offer.length < 20);
      r.impressed = row[0] === 12;
      r.insulted = row[0] === 2;
      r.accepts = row[0] >= 9;
    },
    pay(r) { r.wage = band(D.wage, die(6))[2] * r.level; r.share = band(D.share, die(6))[2]; },   // ours
  };
  const ORDER = ["name", "align", "abilities", "look", "mind", "gear", "spells", "langs", "offer", "pay"];

  const opts = () => {
    const cha = parseInt($("rt-cha").value, 10), emp = parseInt($("rt-emp").value, 10);
    return { cha: cha >= 3 && cha <= 18 ? cha : null, emp: emp >= 1 && emp <= 36 ? emp : null };
  };
  const fresh = () => {
    const key = $("rt-class").value || pick(D.classes.filter((c) => c.key !== "mystic")).key;
    const c = D.classes.find((x) => x.key === key);
    let level = parseInt($("rt-level").value, 10) || 1;
    level = Math.max(1, Math.min(c.max, level));
    const r = Object.assign({ id: Date.now().toString(36) + die(1e4).toString(36), cls: key, level, race: c.race,
      sex: $("rt-sex").value || (chance(0.5) ? "m" : "f") }, opts());
    ORDER.forEach((k) => GEN[k](r));
    return r;
  };

  // ---------------------------------------------------------------- what the numbers give
  const xpAdj = (c, s) => {                           // Experience Bonuses and Penalties, p. 12
    if (c.xp === "elf") return s[STR] >= 13 ? (s[INT] >= 16 ? 10 : s[INT] >= 13 ? 5 : 0) : 0;
    if (c.xp === "halfling") return [s[STR] >= 13, s[DEX] >= 13].filter(Boolean).length * 5;
    const v = s[c.prime[0]];
    if (c.xp === "mystic") return v <= 5 ? -10 : v <= 8 ? -5 : v <= 12 ? 0 : v <= 15 ? 5 : 10;
    return v <= 5 ? -20 : v <= 8 ? -10 : v <= 12 ? 0 : v <= 15 ? 5 : 10;
  };
  const ac = (r, c) => {                              // p. 8: armor, −1 for a shield, then Dexterity
    let base = 9, what = "ללא שריון";
    if (c.key === "mystic") { base = D.mystic[r.level - 1][0]; what = "טבלת המיסטיקן"; }
    else if (r.armor) { base = D.acOf[r.armor]; what = r.armor; }
    return { ac: base - (r.shield ? 1 : 0) - bonus(r.abil[DEX]), what: what + (r.shield ? " ומגן" : "") };
  };
  const items = (r) => [r.armor, ...r.weapons, r.shield ? "מגן" : ""].filter(Boolean);
  const load = (r) => items(r).reduce((a, n) => a + (D.shop[n] ? D.shop[n][1] : 0), 0);
  const moveBand = (cn) => D.bands.find((b) => b[0] == null || cn <= b[0]);
  const reactionText = (r) => {
    const last = r.offer[r.offer.length - 1];
    const row = band(D.reaction, Math.max(2, Math.min(12, last[1])));
    return g(row[2].replace(/\*/g, "").replace("מסרב", "{מסרב|מסרבת}").replace("נעלב", "{נעלב|נעלבת}")
      .replace("מקבל", "{מקבל|מקבלת}").replace("מורשם", "{מורשם|מורשמת}"), r);
  };
  const morale = (r) => (r.cha ? band(D.charisma, r.cha)[4] + (r.impressed ? 1 : 0) : null);
  const turnRow = (level) => D.turnCols.findIndex(([a, b]) => level >= a && level <= b);
  const TURN = { T: "גירוש", D: "השמדה", "D+": "השמדה, 3ק6 ק״פ", "D#": "השמדה, 4ק6 ק״פ" };
  const fullName = (r) => g(r.first + " " + r.family, r);
  const re = (part) => `<button type="button" class="rt-re screen-only" data-re="${part}" title="גלגול מחדש" aria-label="גלגול מחדש">↻</button>`;

  // ---------------------------------------------------------------- the offer (screen) and the card
  const renderOffer = (r) => {
    if (!r) { $("rt-offer").innerHTML = ""; return; }
    const c = cls(r), out = [];
    const rolls = r.offer.map(([d, t]) => (t !== d ? ltr(`${d} ${t > d ? "+" : "−"} ${Math.abs(t - d)} = ${t}`) : String(d)))
      .join(", אחר כך ");
    out.push(`<p><b>התגובה להצעה</b> ${re("offer")}: ${dice("2ק6")} – ${rolls}. `
      + `<b>${reactionText(r)}</b>.${r.insulted ? " התגובות של מלווים אחרים באזור – " + ltr("−1") + "." : ""}`
      + `${r.impressed ? " המוראל " + ltr("+1") + "." : ""}${r.cha ? "" : " (בלי כריזמת המעסיק – בלי התאמה.)"}</p>`);
    if (r.cha) {
      const ch = band(D.charisma, r.cha);
      out.push(`<p class="muted">כריזמה ${r.cha}: עד ${ch[3]} מלווים, מוראל ${ch[4]}, התאמת תגובה ${ltr(sign(ch[2]))} (עמ׳ 10).</p>`);
    }
    if (r.emp) {
      const top = r.emp === 1 ? 1 : Math.floor(r.emp / 2);
      if (r.level > top) out.push(`<p class="wz-warn">לפי הספר מלווה של מעסיק בדרגה ${r.emp} הוא לכל היותר בדרגה ${top} (עמ׳ 132).</p>`);
    }
    if (r.level < parseInt($("rt-level").value, 10) && r.level === c.max) out.push(`<p class="muted">ה${c.name} מגיע לכל היותר לדרגה ${c.max}.</p>`);
    $("rt-offer").innerHTML = out.join("");
  };

  const renderCard = (r) => {
    if (!r) { $("rt-card").innerHTML = '<p class="note">בוחרים מקצוע ודרגה ולוחצים "מלווה חדש".</p>'; return; }
    const c = cls(r), s = r.abil, L = r.level, a = ac(r, c), cn = load(r), bd = moveBand(cn), x = xpAdj(c, s);
    const R = D.races[r.race], who = r.race === "human" ? g(R.he, r) : r.sex === "f" ? "נקבה" : "זכר";
    const abil = D.abilities.map((n, i) => `<tr><td>${n}</td><td><b>${s[i]}</b></td><td>${ltr(sign(bonus(s[i])))}</td></tr>`).join("");
    const saves = D.saveNames.map((n, i) => `<tr><td>${n}</td><td><b>${c.saves[L - 1][i]}</b></td></tr>`).join("");
    const thac0 = c.thac0[L - 1], hb = bonus(s[STR]), mb = bonus(s[DEX]);
    const hpDice = L <= 9 ? `${L}ק${c.hd}` : `9ק${c.hd}+${c.after9 * (L - 9)}`;
    const xpNow = c.xpTable[L - 1], xpNext = c.xpTable[L];
    const m = morale(r);
    const facts = [
      ["נקודות פגיעה", `<b>${r.hp}</b> <span class="muted">(${dice(hpDice)}${bonus(s[CON]) ? `, כושר ${ltr(sign(bonus(s[CON])))} לקוביה` : ""})</span>`],
      ["דירוג שריון", `<b>${ltr(sign(a.ac).replace("+", ""))}</b> <span class="muted">${esc(a.what)}</span>`
        + (c.key === "halfling" ? ` <span class="muted">(${ltr("−2")} נוסף מול גדולים מאדם)</span>` : "")],
      ["THAC0", `<b>${thac0}</b> <span class="muted">· בדרג״ש עולה: תוסף התקפה ${ltr(sign(19 - thac0))}</span>`],
      ["להתקפה", `קרב מגע ${ltr(sign(hb))} (וגם לנזק), ירי והטלה ${ltr(sign(mb))}${c.key === "halfling" ? `, ועוד ${ltr("+1")} לכלי קליעים` : ""}`],
      ["נק״נ", `${num(xpNow)}${xpNext ? ` · לדרגה ${L + 1}: ${num(xpNext)}` : " · הדרגה האחרונה"} · התאמה ${x ? ltr(sign(x) + "%") : "אין"}`],
      ["מוראל", m != null ? `<b>${m}</b> <span class="muted">(כריזמת המעסיק ${r.cha}${r.impressed ? ", ומורשם" : ""})</span>` : '<span class="muted">לפי כריזמת המעסיק (עמ׳ 10)</span>'],
      ["שכר מבוקש", `${num(r.wage)} פ״ז לחודש ${re("pay")}<br><span class="muted">${esc(r.share)}</span>`],
    ];
    if (c.key === "mystic") {
      const t = D.mystic[L - 1];
      facts.push(["אמנויות לחימה", `${t[2]} ${t[2] > 1 ? "התקפות" : "התקפה"} בסיבוב, נזק ${dice(t[3])} בלי נשק · תנועה ${t[1]} מ׳ לתור`]);
    } else if (bd) facts.push(["תנועה", `${num(cn)} מט׳ שריון ונשק · ${bd[1]} מ׳ לתור, ${bd[2]} מ׳ לסיבוב`]);
    const out = [];
    out.push(`<header><h3>${esc(fullName(r))} ${re("name")}</h3><p>${g(c.he, r)}, דרגה ${L} · ${who} · ${r.align}</p></header>`);
    out.push(`<div class="wz-cols"><div><table class="rolltbl narrow"><thead><tr><th>תכונה</th><th>ערך</th><th>בונוס</th></tr></thead><tbody>${abil}</tbody></table>`
      + `<table class="rolltbl narrow"><thead><tr><th>גלגול הצלה</th><th>דרגה ${L}</th></tr></thead><tbody>${saves}</tbody></table>`
      + `<p class="muted">התאמת החוכמה (${ltr(sign(bonus(s[WIS])))}) חלה על ההצלה כנגד לחשים.</p></div>`
      + `<div><dl class="facts">${facts.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("")}</dl>`);
    if (c.key === "thief" || c.key === "mystic") {
      const idx = c.key === "thief" ? [0, 1, 2, 3, 4, 5, 6, 7] : [1, 2, 3, 4, 5];   // mystic: as a thief of his level (p. 30)
      out.push(`<p><b>יכולות גנב:</b> ${idx.map((i) => `${D.thiefNames[i]} ${ltr(D.thief[L - 1][i] + "%")}`).join(" · ")}</p>`);
    }
    if (c.key === "mystic") {
      const gained = D.mystic.slice(0, L).map((t) => t[4]).filter(Boolean);
      if (gained.length) out.push(`<p><b>יכולות מיסטיקן:</b> ${gained.join(", ")} (עמ׳ 30)</p>`);
    }
    if (c.key === "cleric") {
      const col = turnRow(L), list = D.turnUndead.map((u, i) => [u, D.turn[i][col]]).filter(([, v]) => v !== "–")
        .map(([u, v]) => `${u} ${/^\d+$/.test(v) ? v + " ומעלה" : fix(TURN[v])}`);
      out.push(`<p><b>גירוש אל־מתים</b> (${dice("2ק6")}, עמ׳ 15): ${list.join(" · ")}</p>`);
    }
    const notes = c.levelNotes.filter(([lo, hi]) => L >= lo && L <= hi).map((n) => n[2]);
    if (c.note) notes.unshift(c.note);
    if (notes.length) out.push(`<ul class="rt-notes">${notes.map((n) => `<li>${n}</li>`).join("")}</ul>`);
    out.push("</div></div>");
    // Equipment: the hiring bonus (p. 132).
    const gear = items(r).map((n) => { const it = D.shop[n]; return `<li>${esc(n)}${it && it[2] ? ` <span class="muted">${fix(esc(it[2]))}</span>` : ""}</li>`; });
    out.push(`<h4>שריון ונשק ${re("gear")}</h4>`
      + (gear.length ? `<ul class="wz-gear">${gear.join("")}</ul>` : '<p class="muted">אין – נלחם בידיים ריקות.</p>')
      + '<p class="muted">בונוס השכירה: נשארים של המלווה. את שאר הציוד קונה המעסיק (עמ׳ 132).</p>');
    if (c.spells) {
      const day = c.spells[L - 1];
      const perDay = day.length ? day.map((n, i) => `עוצמה ${i + 1}: ${n}`).join(" · ") : "עוד אין (מדרגה 2)";
      out.push(`<p><b>לחשים ליום:</b> ${perDay}</p>`);
      if (r.book) {
        const file = "spells-magic-user.html";
        out.push(`<p><b>ספר הלחשים</b> ${re("spells")}: ` + r.book.map((list, i) => `<span class="muted">עוצמה ${i + 1}:</span> `
          + list.map(([he, id]) => `<a href="${file}#${id}">${esc(he)}</a>`).join(", ")).join(" · ") + "</p>");
      }
    }
    const langs = ["השפה המדוברת", `שפת הנטייה (${r.align})`].concat(c.langs, r.langs);
    const lit = band(D.literacy, s[INT]);
    out.push(`<p><b>שפות:</b> ${langs.map(esc).join(", ")}${s[INT] <= 8 && lit ? ` <span class="muted">(${esc(lit[2])})</span>` : ""}</p>`);
    out.push(`<p><b>מראה</b> ${re("look")}: ${esc(g(r.ageBand, r))}, ${r.sex === "f" ? "בת" : "בן"} ${r.years} · `
      + `${esc(r.height)}, ${r.weight} מט׳ · ${esc(g(r.build, r))} · ${esc(r.hair)}${r.beard ? ", " + esc(r.beard) : ""} · `
      + `${esc(r.eyes)} · ${esc(r.face)}</p>`);
    out.push(`<p><b>סימן היכר:</b> ${esc(g(r.mark, r))}</p>`);
    out.push(`<p><b>אופי</b> ${re("mind")}: ${esc(g(r.trait, r))} · ${esc(g(r.habit, r))} · רוצה ${esc(g(r.want, r))} · `
      + `${r.sex === "f" ? "פוחדת" : "פוחד"} מ${esc(g(r.fear, r))}</p>`);
    $("rt-card").innerHTML = `<div class="wz-card">${out.join("")}</div>`;
  };

  const renderSaved = () => {
    $("rt-saved").innerHTML = st.saved.length ? st.saved.map((r, i) => {
      const c = cls(r);
      return `<li><b>${esc(fullName(r))}</b> – ${g(c.he, r)}, דרגה ${r.level}`
        + ` <button type="button" class="link" data-show="${i}">הצגה</button>`
        + ` <button type="button" class="link" data-del="${i}">מחיקה</button></li>`;
    }).join("") : '<li class="muted">עוד לא נשמר מלווה.</li>';
  };
  const render = () => { renderOffer(st.cur); renderCard(st.cur); renderSaved(); };

  // ---------------------------------------------------------------- the class sheet (as the wizard does)
  const fill = () => {
    const r = st.cur, c = cls(r), key = "rc-sheets:" + c.file;
    let old = null;
    try { old = JSON.parse(localStorage.getItem(key)); } catch (e) { old = null; }
    if (old && (old.name || [0, 1, 2, 3, 4, 5].some((i) => old["ab" + i]))
      && !confirm(`בדף ה${c.name} כבר שמורה דמות${old.name ? " – " + old.name : ""}. להחליף אותה? (גם התמונה תימחק.)`)) return;
    const x = xpAdj(c, r.abil), out = {
      name: fullName(r), alignment: r.align, age: String(r.years), hair: r.hair.replace(/^שיער /, ""),
      eyes: r.eyes.replace(/^עיניים /, ""), height: r.height, weight: r.weight + " מט׳", xpadj: x ? sign(x) + "%" : "אין",
    };
    r.abil.forEach((v, i) => { out["ab" + i] = String(v); });
    try { localStorage.setItem(key, JSON.stringify(out)); } catch (e) { msg("הדפדפן לא מאפשר לשמור."); return; }
    msg(`דף הדמות מולא. <a href="../sheets/${c.file}">פתיחת דף ה${c.name}</a> · <a href="../sheets/${c.aac}">בנוסח דרג״ש עולה</a>`);
  };

  // ---------------------------------------------------------------- events
  const syncMax = () => {
    const c = D.classes.find((x) => x.key === $("rt-class").value);
    $("rt-level").max = c ? c.max : 36;
  };
  document.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b || !b.closest("main")) return;
    const d = b.dataset;
    if (b.id === "rt-new") {
      st.ctl = { cls: $("rt-class").value, level: $("rt-level").value, sex: $("rt-sex").value, cha: $("rt-cha").value,
                 emp: $("rt-emp").value };
      st.cur = fresh(); msg(""); save(); render();
    }
    else if (d.re && st.cur) {
      const r = st.cur;
      if (d.re === "offer") Object.assign(r, opts());
      if (d.re === "gear") GEN.gear(r);
      else if (d.re === "spells") GEN.spells(r);
      else GEN[d.re](r);
      save(); render();
    } else if (b.id === "rt-save") {
      if (!st.cur) { msg("עוד אין מלווה."); return; }
      const at = st.saved.findIndex((x) => x.id === st.cur.id);
      if (at >= 0) st.saved[at] = JSON.parse(JSON.stringify(st.cur)); else st.saved.push(JSON.parse(JSON.stringify(st.cur)));
      save(); renderSaved(); msg(`${esc(fullName(st.cur))} נשמר ברשימה.`);
    } else if (b.id === "rt-fill") { if (st.cur) fill(); else msg("עוד אין מלווה."); }
    else if (b.id === "rt-print") {
      if (!st.cur) { msg("עוד אין מלווה."); return; }
      document.documentElement.classList.add("rt-printing");
      window.print();
      document.documentElement.classList.remove("rt-printing");
    } else if (d.show != null) {
      st.cur = JSON.parse(JSON.stringify(st.saved[+d.show]));
      save(); render(); msg("");
      $("card").scrollIntoView({ behavior: "smooth", block: "start" });
    } else if (d.del != null) {
      const r = st.saved[+d.del];
      if (!confirm(`למחוק את ${fullName(r)} מהרשימה?`)) return;
      st.saved.splice(+d.del, 1); save(); renderSaved();
    }
  });
  $("rt-class").addEventListener("change", syncMax);
  window.addEventListener("afterprint", () => document.documentElement.classList.remove("rt-printing"));

  if (st.ctl) {                                       // the controls as they were for the last one
    ["class", "level", "sex", "cha", "emp"].forEach((k) => { const v = st.ctl[k === "class" ? "cls" : k]; if (v != null) $("rt-" + k).value = v; });
  }
  syncMax();
  render();
})();
