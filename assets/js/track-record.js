/* Track record (its page and the home page): reads the bot's published numbers from /track-record. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var el = function (tag, text, cls) {
    var e = document.createElement(tag);
    if (text != null) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };
  var r = function (v, digits) { return v == null ? "–" : (v > 0 ? "+" : "") + v.toFixed(digits == null ? 1 : digits) + "R"; };
  var when = function (s) { return s ? s.slice(0, 16).replace("T", " ") : "–"; };

  function get(url) {
    return fetch(url, { cache: "no-cache" }).then(function (res) {
      if (!res.ok) throw new Error(res.status);
      return res.json();
    });
  }

  function table(id, heads, rows, empty) {
    var t = $(id), head = el("tr");
    if (!t) return;   // the home page shows only the totals and the chart
    heads.forEach(function (h) { head.appendChild(el("th", h[0], h[1])); });
    t.appendChild(head);
    rows.forEach(function (row) {
      var tr = el("tr");
      row.forEach(function (cell, i) { tr.appendChild(el("td", cell, heads[i][1])); });
      t.appendChild(tr);
    });
    if (!rows.length) {
      var tr = el("tr"), td = el("td", empty);
      td.colSpan = heads.length;
      tr.appendChild(td);
      t.appendChild(tr);
    }
  }

  function svg(tag, attrs, text) {
    var e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (text != null) e.textContent = text;
    return e;
  }

  function chart(points) {
    var host = $("chart");
    host.textContent = "";
    if (points.length < 2) { host.appendChild(el("p", "Not enough closed trades to draw a line yet.", "card__note")); return; }
    var W = host.clientWidth, H = 260, L = 52, R = 10, T = 10, B = 24;
    var values = points.map(function (p) { return p.total_r; });
    var lo = Math.min.apply(null, values.concat(0)), hi = Math.max.apply(null, values.concat(0));
    var span = hi - lo || 1;
    var times = points.map(function (p) { return Date.parse(p.day); });
    var first = times[0], length = times[times.length - 1] - first || 1;
    var x = function (i) { return L + (W - L - R) * (times[i] - first) / length; };
    var y = function (v) { return T + (H - T - B) * (hi - v) / span; };
    var root = svg("svg", { viewBox: "0 0 " + W + " " + H, role: "img",
      "aria-label": "Running total after fees, ending at " + r(values[values.length - 1]) });
    var ticks = [hi, 0, lo].filter(function (v, i, all) {
      return all.indexOf(v) === i && (v === 0 || Math.abs(y(v) - y(0)) > 14);
    });
    ticks.forEach(function (v) {
      root.appendChild(svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: v ? "rgba(255,255,255,.07)" : "rgba(255,255,255,.28)" }));
      root.appendChild(svg("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end" }, r(v, 0)));
    });
    root.appendChild(svg("text", { x: L, y: H - 6 }, points[0].day));
    root.appendChild(svg("text", { x: W - R, y: H - 6, "text-anchor": "end" }, points[points.length - 1].day));
    root.appendChild(svg("path", { fill: "none", stroke: "#E8842C", "stroke-width": 2, "stroke-linejoin": "round",
      d: values.map(function (v, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); }).join("") }));
    var cross = svg("line", { y1: T, y2: H - B, stroke: "rgba(255,255,255,.35)", visibility: "hidden" });
    var dot = svg("circle", { r: 4, fill: "#E8842C", stroke: "#141109", "stroke-width": 2, visibility: "hidden" });
    root.appendChild(cross);
    root.appendChild(dot);
    var tip = el("div", null, "chart__tip");
    tip.hidden = true;
    host.appendChild(root);
    host.appendChild(tip);
    root.addEventListener("pointermove", function (ev) {
      var box = root.getBoundingClientRect();
      var at = (ev.clientX - box.left) * W / box.width, i = 0;
      times.forEach(function (_, k) { if (Math.abs(x(k) - at) < Math.abs(x(i) - at)) i = k; });
      cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i));
      dot.setAttribute("cx", x(i)); dot.setAttribute("cy", y(values[i]));
      cross.setAttribute("visibility", "visible"); dot.setAttribute("visibility", "visible");
      tip.textContent = points[i].day + " · " + r(values[i]);
      tip.hidden = false;
      tip.style.left = Math.max(0, Math.min(x(i) + 10, W - tip.offsetWidth)) + "px";
    });
    root.addEventListener("pointerleave", function () {
      tip.hidden = true;
      cross.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden");
    });
  }

  function render(d) {
    var t = d.totals;
    var age = (Date.now() - Date.parse(d.generated_utc)) / 36e5;
    var status = $("status");
    status.textContent = "Updated " + when(d.generated_utc) + " UTC · current rules since " + d.since +
      (age > 3 ? " · these numbers are " + Math.round(age) + " hours old" : "");
    status.classList.toggle("is-stale", age > 3);
    [["Total after fees", r(t.total_r_after_fees), "Before fees " + r(t.total_r_before_fees)],
     ["Average per trade", r(t.avg_r_after_fees, 3), "After fees"],
     ["Deepest fall", t.max_drawdown_r ? "-" + t.max_drawdown_r.toFixed(1) + "R" : "0R", "From a high point to a later low"],
     ["Closed trades", String(t.closed), (t.win_rate == null ? "–" : Math.round(t.win_rate * 100) + "% won") +
       " · " + t.unique_signals + " separate signals"]
    ].forEach(function (s) {
      var box = el("div");
      box.appendChild(el("dt", s[0]));
      box.appendChild(el("dd", s[1]));
      box.appendChild(el("small", s[2]));
      $("stats").appendChild(box);
    });
    table("months", [["Month"], ["Trades", "num"], ["Won", "num"], ["After fees", "num"]],
      Object.keys(d.months).sort().reverse().map(function (m) {
        var v = d.months[m];
        return [m, String(v.closed), Math.round(v.win_rate * 100) + "%", r(v.total_r_after_fees)];
      }), "No closed trades yet.");
    table("active", [["Coin"], ["Side"], ["State"], ["Opened (UTC)"]],
      d.active.map(function (a) { return [a.coin, a.side, a.state, when(a.opened_utc)]; }),
      "Nothing open right now.");
    table("recent", [["Closed (UTC)"], ["Coin"], ["Side"], ["After fees", "num"]],
      d.recent.map(function (c) { return [when(c.closed_utc), c.coin, c.side, r(c.result_r_after_fees, 2)]; }),
      "No closed trades yet.");
    // Say so when the bot recorded nothing for a while; a straight line would hide it.
    d.curve.forEach(function (point, i) {
      var before = d.curve[i - 1];
      if (before && Date.parse(point.day) - Date.parse(before.day) > 10 * 864e5) {
        $("chart").parentNode.appendChild(el("p", "No trades closed between " + before.day + " and " +
          point.day + ". The line across that stretch is not a result.", "card__note"));
      }
    });
    $("record").hidden = false;
    chart(d.curve);
    var width = window.innerWidth;
    window.addEventListener("resize", function () {
      if (window.innerWidth !== width) { width = window.innerWidth; chart(d.curve); }
    });
  }

  // /track-record is the live copy; the file in assets is what this deploy shipped with.
  get("/track-record")
    .catch(function () { return get("assets/data/track-record.json"); })
    .then(render)
    .catch(function () { $("status").textContent = "The record could not be loaded. Please try again later."; });
})();
