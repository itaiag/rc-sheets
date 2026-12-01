// Turn tracker (sheets/turn-tracker.html): tick turn and round boxes, type the fields. Saved in this browser only.
(() => {
  const KEY = "rc-sheets:" + (location.pathname.split("/").pop() || "turn-tracker.html");
  let data = {};
  try { data = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { data = {}; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* storage blocked */ } };

  // Ticked boxes are stored as lists of numbers: data.t (turns 1-144), data.r (rounds 1-60).
  const boxes = [["t", "[data-t]"], ["r", "[data-r]"]];
  const show = () => boxes.forEach(([k, sel]) => {
    const on = new Set(data[k] || []);
    document.querySelectorAll(sel).forEach((b) => b.classList.toggle("on", on.has(+b.dataset[k])));
  });
  boxes.forEach(([k, sel]) => document.querySelectorAll(sel).forEach((b) => b.addEventListener("click", () => {
    const n = +b.dataset[k], on = new Set(data[k] || []);
    if (on.has(n)) on.delete(n); else on.add(n);
    data[k] = [...on].sort((a, c) => a - c);
    save();
    show();
  })));

  const fields = document.querySelectorAll("[data-key]");
  fields.forEach((el) => {
    el.value = data[el.dataset.key] || "";
    el.addEventListener("input", () => {
      if (el.value) data[el.dataset.key] = el.value; else delete data[el.dataset.key];
      save();
    });
  });
  show();

  const all = document.querySelector("[data-clear-all]");
  if (all) all.addEventListener("click", () => {
    if (!confirm("למחוק את כל הסימונים ואת מה שהוקלד בדף?")) return;
    data = {};
    save();
    fields.forEach((el) => { el.value = ""; });
    show();
  });
})();
