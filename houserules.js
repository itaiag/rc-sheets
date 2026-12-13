// House rules (ref/house-rules.html): which rules are in force. Every rule has a checkbox in the list at the top
// and one at its own section; both stay in step. Saved under rc-sheets:house-rules as the rules turned off (so a
// rule added later starts on) and, for proposed rules (data-proposed: not yet approved, so they start off), the
// ones turned on. A link with ?on=<ids> sets the choice (the referee sends it to the players).
(function () {
  var KEY = "rc-sheets:house-rules";
  var boxes = [].slice.call(document.querySelectorAll("input[data-rule]"));
  var ids = [], proposed = [];
  boxes.forEach(function (b) {
    if (ids.indexOf(b.dataset.rule) < 0) ids.push(b.dataset.rule);
    if (b.hasAttribute("data-proposed") && proposed.indexOf(b.dataset.rule) < 0) proposed.push(b.dataset.rule);
  });
  var only = document.getElementById("hr-only"), status = document.getElementById("hr-status");
  var state = { off: [], on: [], only: false };

  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  try {
    var s = JSON.parse(localStorage.getItem(KEY) || "null");
    if (s && Array.isArray(s.off)) state = { off: s.off, on: Array.isArray(s.on) ? s.on : [], only: !!s.only };
  } catch (e) {}

  function isProposed(id) { return proposed.indexOf(id) >= 0; }
  function isOn(id) { return isProposed(id) ? state.on.indexOf(id) >= 0 : state.off.indexOf(id) < 0; }
  function setAll(onIds) {
    state.off = ids.filter(function (id) { return !isProposed(id) && onIds.indexOf(id) < 0; });
    state.on = proposed.filter(function (id) { return onIds.indexOf(id) >= 0; });
  }
  function onIds() { return ids.filter(isOn); }

  var m = /[?&]on=([^&#]*)/.exec(location.search);
  if (m) {
    setAll(decodeURIComponent(m[1]).split(","));
    save();
    try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
    if (status) status.textContent = "הבחירה נטענה מהקישור.";
  }

  function draw() {
    boxes.forEach(function (b) { b.checked = isOn(b.dataset.rule); });
    ids.forEach(function (id) {
      var off = !isOn(id), sec = document.getElementById(id);
      if (sec) sec.classList.toggle("hr-off", off);
      [].forEach.call(document.querySelectorAll('.onpage a[href="#' + id + '"], .menu a[href="#' + id + '"]'),
        function (a) { a.parentNode.classList.toggle("hr-off", off); });
    });
    document.body.classList.toggle("hr-only", state.only);
    if (only) only.checked = state.only;
    var n = onIds().length, count = document.getElementById("hr-count");
    if (count) count.textContent = n === ids.length ? "כל " + n + " החוקים בתוקף" :
      n === 0 ? "אף חוק לא בתוקף" : n + " מתוך " + ids.length + " חוקים בתוקף";
  }

  boxes.forEach(function (b) {
    b.addEventListener("change", function () {
      var id = b.dataset.rule, list = onIds(), i = list.indexOf(id);
      if (b.checked && i < 0) list.push(id);
      if (!b.checked && i >= 0) list.splice(i, 1);
      setAll(list);
      save(); draw();
      if (status) status.textContent = "";
    });
  });
  if (only) only.addEventListener("change", function () { state.only = only.checked; save(); draw(); });
  [].forEach.call(document.querySelectorAll("[data-hr-all]"), function (btn) {
    btn.addEventListener("click", function () {
      setAll(btn.dataset.hrAll === "on" ? ids.slice() : []);
      save(); draw();
    });
  });

  var copy = document.getElementById("hr-copy");
  if (copy) copy.addEventListener("click", function () {
    var url = location.href.replace(/[?#].*$/, "") + "?on=" + onIds().join(",");
    function shown(t) { if (status) status.textContent = t; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { shown("הקישור הועתק: מי שיפתח אותו יראה את אותה בחירה."); },
        function () { shown(url); });
    } else shown(url);
  });

  draw();
})();
