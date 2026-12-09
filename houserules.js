// House rules (ref/house-rules.html): which rules are in force. Every rule has a checkbox in the list at the top
// and one at its own section; both stay in step. Saved under rc-sheets:house-rules as the rules turned off (so a
// rule added later starts on). A link with ?on=<ids> sets the choice (the referee sends it to the players).
(function () {
  var KEY = "rc-sheets:house-rules";
  var boxes = [].slice.call(document.querySelectorAll("input[data-rule]"));
  var ids = [];
  boxes.forEach(function (b) { if (ids.indexOf(b.dataset.rule) < 0) ids.push(b.dataset.rule); });
  var only = document.getElementById("hr-only"), status = document.getElementById("hr-status");
  var state = { off: [], only: false };

  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  try {
    var s = JSON.parse(localStorage.getItem(KEY) || "null");
    if (s && Array.isArray(s.off)) state = { off: s.off, only: !!s.only };
  } catch (e) {}

  var m = /[?&]on=([^&#]*)/.exec(location.search);
  if (m) {
    var on = decodeURIComponent(m[1]).split(",");
    state.off = ids.filter(function (id) { return on.indexOf(id) < 0; });
    save();
    try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
    if (status) status.textContent = "הבחירה נטענה מהקישור.";
  }

  function draw() {
    boxes.forEach(function (b) { b.checked = state.off.indexOf(b.dataset.rule) < 0; });
    ids.forEach(function (id) {
      var off = state.off.indexOf(id) >= 0, sec = document.getElementById(id);
      if (sec) sec.classList.toggle("hr-off", off);
      [].forEach.call(document.querySelectorAll('.onpage a[href="#' + id + '"], .menu a[href="#' + id + '"]'),
        function (a) { a.parentNode.classList.toggle("hr-off", off); });
    });
    document.body.classList.toggle("hr-only", state.only);
    if (only) only.checked = state.only;
    var n = ids.length - state.off.length, count = document.getElementById("hr-count");
    if (count) count.textContent = n === ids.length ? "כל " + n + " החוקים בתוקף" :
      n === 0 ? "אף חוק לא בתוקף" : n + " מתוך " + ids.length + " חוקים בתוקף";
  }

  boxes.forEach(function (b) {
    b.addEventListener("change", function () {
      var id = b.dataset.rule, i = state.off.indexOf(id);
      if (b.checked && i >= 0) state.off.splice(i, 1);
      if (!b.checked && i < 0) state.off.push(id);
      save(); draw();
      if (status) status.textContent = "";
    });
  });
  if (only) only.addEventListener("change", function () { state.only = only.checked; save(); draw(); });
  [].forEach.call(document.querySelectorAll("[data-hr-all]"), function (btn) {
    btn.addEventListener("click", function () {
      state.off = btn.dataset.hrAll === "on" ? [] : ids.slice();
      save(); draw();
    });
  });

  var copy = document.getElementById("hr-copy");
  if (copy) copy.addEventListener("click", function () {
    var on = ids.filter(function (id) { return state.off.indexOf(id) < 0; });
    var url = location.href.replace(/[?#].*$/, "") + "?on=" + on.join(",");
    function shown(t) { if (status) status.textContent = t; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { shown("הקישור הועתק: מי שיפתח אותו יראה את אותה בחירה."); },
        function () { shown(url); });
    } else shown(url);
  });

  draw();
})();
