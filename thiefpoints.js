/* Thief skill points calculator (ref/thief-options.html). Data in window.TP_DATA from reference.tp_data():
   names, base (level 1 start, data/thief_options.py), climb (book Climb Walls by level, p. 22), points per level,
   cap, first, hands (skills the Dexterity bonus applies to). Saved under "rc-sheets:thief-options". */
(function () {
  var D = window.TP_DATA, KEY = "rc-sheets:thief-options", N = D.names.length;
  var root = document.getElementById("tp");
  if (!root) return;
  var state = { level: 1, dex: "", p: {} };
  try { var s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.p) state = s; } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }

  var lvSel = document.getElementById("tp-level"), dexSel = document.getElementById("tp-dex");
  for (var lv = 1; lv <= 36; lv++) lvSel.add(new Option(String(lv), String(lv)));
  lvSel.value = String(state.level); dexSel.value = state.dex || "";

  function budget(lv) { return lv === 1 ? D.first : D.points[lv]; }
  function get(lv, i) { var v = parseInt(state.p[lv + "." + i], 10); return isNaN(v) ? 0 : v; }

  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function build() {
    var head = "<tr><th>דרגה</th>" + D.names.map(function (n) { return "<th>" + esc(n) + "</th>"; }).join("") +
               "<th>נקודות</th><th>נשארו</th></tr>";
    var rows = "";
    for (var lv = 1; lv <= state.level; lv++) {
      rows += '<tr data-lv="' + lv + '"><th>' + lv + "</th>";
      for (var i = 0; i < N; i++) {
        var v = state.p[lv + "." + i];
        rows += '<td><input type="number" inputmode="numeric" min="0" max="' + D.cap + '" step="1" data-i="' + i +
                '" value="' + (v ? esc(v) : "") + '" aria-label="' + esc(D.names[i]) + ", דרגה " + lv + '"></td>';
      }
      rows += '<td class="n">' + budget(lv) + '</td><td class="n left"></td></tr>';
    }
    document.getElementById("tp-alloc").innerHTML = "<thead>" + head + "</thead><tbody>" + rows + "</tbody>";
    calc();
  }

  function calc() {
    var lvl = state.level, adj = parseInt(state.dex, 10) || 0;
    var tot = D.base.slice();
    tot[D.climbIndex] = D.climb[lvl];
    var trs = document.querySelectorAll("#tp-alloc tbody tr");
    for (var r = 0; r < trs.length; r++) {
      var lv = r + 1, used = 0;
      var ins = trs[r].querySelectorAll("input");
      for (var i = 0; i < N; i++) {
        var v = get(lv, i);
        used += v; tot[i] += v;
        ins[i].classList.toggle("bad", v > D.cap || v < 0);
      }
      var left = budget(lv) - used, cell = trs[r].querySelector(".left");
      cell.innerHTML = '<span class="num-ltr">' + (left < 0 ? "−" + (-left) : left) + "</span>";
      cell.classList.toggle("bad", left < 0);
    }
    var out = "";
    for (var k = 0; k < N; k++) {
      var bonus = D.hands.indexOf(k) >= 0 ? 5 * adj : 0, val = tot[k] + bonus;
      out += "<tr><td>" + esc(D.names[k]) + '</td><td class="n"><b>' + val + "%</b></td><td class=\"n muted\">" +
             D.book[lvl][k] + "%</td></tr>";
    }
    document.getElementById("tp-now").querySelector("tbody").innerHTML = out;
    document.getElementById("tp-now-lv").textContent = lvl;
  }

  lvSel.addEventListener("change", function () { state.level = parseInt(lvSel.value, 10) || 1; save(); build(); });
  dexSel.addEventListener("change", function () { state.dex = dexSel.value; save(); calc(); });
  document.getElementById("tp-alloc").addEventListener("input", function (e) {
    var t = e.target;
    if (t.tagName !== "INPUT") return;
    var lv = t.closest("tr").getAttribute("data-lv"), key = lv + "." + t.getAttribute("data-i");
    if (t.value === "") delete state.p[key]; else state.p[key] = t.value;
    save(); calc();
  });
  document.getElementById("tp-clear").addEventListener("click", function () {
    state = { level: 1, dex: "", p: {} };
    try { localStorage.removeItem(KEY); } catch (e) {}
    lvSel.value = "1"; dexSel.value = ""; build();
  });
  build();
})();
