// Printable cards (sheets/spell-cards.html, sheets/monster-cards.html): pick cards, then each card's text is
// fitted by shrinking its font; one that still does not fit at the smallest size goes on to a continuation card.
// Nine cards to a sheet. The picker's data attributes give the storage key and the wording (data-store, data-one,
// data-many, data-empty). The choice is saved in this browser only.
(() => {
  const pick = document.querySelector(".sc-pick");
  const KEY = "rc-sheets:" + pick.dataset.store;
  const NOUN = pick.dataset.many, EMPTY = pick.dataset.empty;
  const FS_MAX = 1.55, FS_MIN = 1.02, FS_SQUEEZE = 0.97;   // body text in cqi of the sheet: about 9.2pt, 6pt, 5.7pt
  const PER_SHEET = 9;

  let chosen = [];
  try { chosen = (JSON.parse(localStorage.getItem(KEY)) || {}).sel || []; } catch (e) { chosen = []; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ sel: chosen })); } catch (e) { /* blocked */ } };

  const tpl = document.getElementById("sc-cards").content;
  const sheets = document.querySelector(".sc-sheets");
  const boxes = [...document.querySelectorAll('.sc-pick input[type="checkbox"]')];
  const order = boxes.map((b) => b.value);   // the order of the picker (book order for spells, alphabet for monsters)
  const status = document.querySelector("[data-status]");

  // --- one sheet of paper with crop marks at the cut lines
  const CUT_X = [5, 35, 65, 95], CUT_Y = [7.857, 49.762, 91.667, 133.571];   // cqi, see spellcards.css
  const newSheet = () => {
    const sec = document.createElement("section");
    sec.className = "sheet";
    const pg = document.createElement("div");
    pg.className = "sc-page";
    const mark = (cls, css) => {
      const m = document.createElement("i");
      m.className = "sc-crop " + cls;
      m.style.cssText = css;
      pg.appendChild(m);
    };
    for (const x of CUT_X) {
      mark("v", `left:calc(${x}cqi - .05cqi);top:${CUT_Y[0] - 4}cqi`);
      mark("v", `left:calc(${x}cqi - .05cqi);top:${CUT_Y[3] + 0.8}cqi`);
    }
    for (const y of CUT_Y) {
      mark("h", `top:calc(${y}cqi - .05cqi);left:${CUT_X[0] - 4}cqi`);
      mark("h", `top:calc(${y}cqi - .05cqi);left:${CUT_X[3] + 0.8}cqi`);
    }
    sec.appendChild(pg);
    return sec;
  };

  // --- fitting, on a hidden full-size (210 mm) sheet so the result is the same on a phone and on paper
  const overflows = (card) => {
    // Where the text ends, not scrollHeight (never less than the box): keep 1.5% spare for print rounding.
    const b = card.querySelector(".c-body"), last = b.lastElementChild;
    if (!last) return false;
    const box = b.getBoundingClientRect();
    return last.getBoundingClientRect().bottom > box.bottom - box.height * 0.015;
  };
  const fit = (card, max = FS_MAX) => {   // the largest font size up to `max` that fits; true if one does
    let lo = FS_MIN, hi = max;
    card.style.setProperty("--fs", hi);
    if (!overflows(card)) return true;
    card.style.setProperty("--fs", lo);
    if (overflows(card)) return false;
    for (let i = 0; i < 7; i++) {
      const mid = (lo + hi) / 2;
      card.style.setProperty("--fs", mid);
      if (overflows(card)) hi = mid; else lo = mid;
    }
    card.style.setProperty("--fs", lo);
    return true;
  };
  // Rather than a continuation card with a line or two on it, a slightly smaller size when that is enough.
  const squeeze = (card) => {
    card.style.setProperty("--fs", FS_SQUEEZE);
    return !overflows(card);
  };
  // Split a paragraph's content into pieces (words of text, whole inline elements) to move one at a time.
  const pieces = (p) => {
    const out = [];
    for (const n of [...p.childNodes]) {
      if (n.nodeType === Node.TEXT_NODE) {
        for (const w of n.textContent.split(/(?<=\s)/)) if (w) out.push(document.createTextNode(w));
      } else out.push(n);
    }
    p.replaceChildren(...out);
  };
  // Move the end of `card`'s description to a continuation card, filling `card` at the smallest size: whole
  // blocks first, then the paragraph at the break is split between the two cards word by word.
  const split = (card) => {
    const cont = card.cloneNode(true);
    cont.classList.add("cont");
    cont.classList.remove("cont-next");
    const body = card.querySelector(".c-body"), rest = cont.querySelector(".c-body");
    rest.replaceChildren();
    card.classList.add("cont-next");
    card.style.setProperty("--fs", FS_MIN);
    while (overflows(card) && body.children.length > 1) rest.prepend(body.lastElementChild);
    if (overflows(card)) {   // the one block left is still too long: move its end
      const last = body.lastElementChild;
      if (last.tagName === "P") {
        pieces(last);
        const tail = last.cloneNode(false);
        tail.classList.remove("reverse");
        while (overflows(card) && last.childNodes.length > 1) tail.prepend(last.lastChild);
        rest.prepend(tail);
      }
    } else {   // there is room left: bring back the start of the first paragraph that moved
      const first = rest.firstElementChild;
      if (first && first.tagName === "P") {
        pieces(first);
        const head = first.cloneNode(false);
        body.appendChild(head);
        while (first.firstChild) {
          head.appendChild(first.firstChild);
          if (overflows(card)) { first.prepend(head.lastChild); break; }
        }
        if (!head.childNodes.length) head.remove(); else first.classList.remove("reverse");
        if (!first.childNodes.length) first.remove();
      }
    }
    if (!rest.children.length) rest.prepend(body.lastElementChild);
    fit(card);   // grows again when a whole block (a table) moved and left room
    return cont;
  };

  const render = () => {
    const sel = order.filter((id) => chosen.includes(id));
    boxes.forEach((b) => { b.checked = chosen.includes(b.value); });
    document.querySelectorAll("[data-group]").forEach((g) => {
      const n = g.querySelectorAll("input:checked").length;
      g.querySelector(".sc-chosen").textContent = n ? `· נבחרו ${n}` : "";
    });

    const measure = newSheet();
    measure.classList.add("sc-measure");
    document.body.appendChild(measure);
    const slot = measure.querySelector(".sc-page");
    const cards = [];
    for (const id of sel) {
      let card = tpl.querySelector(`[data-id="${id}"]`).cloneNode(true);
      slot.appendChild(card);
      let guard = 0, max = FS_MAX;   // a continuation card keeps the size of the card before it
      while (!fit(card, max) && !squeeze(card) && guard++ < 4) {
        const cont = split(card);
        cards.push(card);
        card.remove();
        card = cont;
        max = parseFloat(cards[cards.length - 1].style.getPropertyValue("--fs"));
        slot.appendChild(card);
      }
      cards.push(card);
      card.remove();
    }
    measure.remove();

    sheets.replaceChildren();
    for (let i = 0; i < cards.length; i += PER_SHEET) {
      const sec = newSheet();
      sec.querySelector(".sc-page").append(...cards.slice(i, i + PER_SHEET));
      sheets.appendChild(sec);
    }
    const pages = Math.ceil(cards.length / PER_SHEET);
    status.textContent = sel.length
      ? `נבחרו ${sel.length === 1 ? pick.dataset.one : sel.length + " " + NOUN}: `
        + `${cards.length === 1 ? "קלף אחד" : cards.length + " קלפים"} ב-${pages} ${pages === 1 ? "דף" : "דפים"}.`
      : EMPTY;
  };

  const set = (ids, on) => {
    chosen = chosen.filter((id) => !ids.includes(id));
    if (on) chosen.push(...ids);
    save();
    render();
  };
  boxes.forEach((b) => b.addEventListener("change", () => set([b.value], b.checked)));
  document.querySelectorAll("[data-all]").forEach((btn) => btn.addEventListener("click", () => {
    const ids = [...btn.closest("fieldset").querySelectorAll("input")].map((b) => b.value);
    set(ids, !ids.every((id) => chosen.includes(id)));
  }));
  document.querySelector("[data-clear-all]").addEventListener("click", () => set(order, false));

  // A search box (monster cards) hides the entries whose names do not match; matching opens their lists.
  const FINAL = { "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ" };
  const norm = (s) => String(s).toLowerCase().replace(/[֑-ׇ]/g, "").replace(/[׳״"'`’*]/g, "")
    .replace(/[ךםןףץ]/g, (c) => FINAL[c]).replace(/[\-־–—/,()]/g, " ").replace(/\s+/g, " ").trim();
  const filter = document.querySelector("[data-filter]");
  if (filter) {
    const entries = [...document.querySelectorAll("[data-text]")].map((e) => [e, norm(e.dataset.text)]);
    filter.addEventListener("input", () => {
      const q = norm(filter.value);
      for (const [e, t] of entries) e.hidden = q !== "" && !t.includes(q);
      document.querySelectorAll("[data-group]").forEach((g) => {
        const shown = g.querySelectorAll("[data-text]:not([hidden])").length;
        g.hidden = q !== "" && !shown;
        if (q) g.open = shown > 0;
      });
    });
  }

  // spell-cards.html#m opens the magic-user list, monster-cards.html#m-orc the entry for orcs; otherwise open the
  // lists that have chosen cards.
  const hash = decodeURIComponent(location.hash.slice(1));
  const target = hash && document.getElementById(hash);
  document.querySelectorAll("[data-group]").forEach((g) => {
    if ((target && g.contains(target)) || g.querySelector("input:checked")) g.open = true;
  });
  if (target && target !== pick) {
    target.classList.add("sc-target");
    target.scrollIntoView({ block: "center" });
  }

  render();
  // Refit once the web font has arrived (the first fit may have measured the fallback font).
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(render);
})();
