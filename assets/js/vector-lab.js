/* Vector Recovery Lab: shows round2_results.csv as the study wrote it. */
fetch("docs/research/vector_lab/round2_results.csv").then(r => r.ok ? r.text() : Promise.reject()).then(text => {
  const [head, ...lines] = text.trim().split("\n").map(l => l.split(","));
  const data = lines.map(l => Object.fromEntries(head.map((h, i) => [h, l[i]])));
  const $ = id => document.getElementById(id);
  const counts = {};
  data.forEach(d => counts[d.verdict] = (counts[d.verdict] || 0) + 1);
  $("summary").textContent = data.length + " tests: " + Object.entries(counts).map(([k, v]) => v + " " + k.toLowerCase()).join(", ") + ".";
  const fill = (id, key) => ["all", ...new Set(data.map(d => d[key]))].forEach(v => $(id).add(new Option(v, v)));
  fill("tf", "tf"); fill("test", "test");
  const num = (x, digits) => x === "" || x === undefined ? "–" : (+x >= 0 ? "+" : "") + (+x).toFixed(digits);
  function draw() {
    $("rows").replaceChildren(...data.filter(d => ["tf", "test"].every(k => $(k).value === "all" || d[k] === $(k).value)).map(d => {
      const tr = document.createElement("tr"), speed = d.test.startsWith("V08");
      const scale = v => Math.max(0, Math.min(100, 50 + v / 0.1 * 50));
      const show = v => v === "" ? "–" : speed ? (v * 100).toFixed(1) + "%" : num(v, 3);
      const name = tr.insertCell();
      name.textContent = d.test;
      const what = document.createElement("small");
      what.textContent = d.case + " vs " + d.compared_with;
      name.append(what);
      [d.tf, (+d.n).toLocaleString(), d.measure, show(d.vector), show(d.control)].forEach(t => tr.insertCell().textContent = t);
      const cell = tr.insertCell();
      if (d.diff !== "") {
        cell.innerHTML = '<span class="bar"><s></s><i></i><b></b></span> ';
        const [i, b] = [cell.querySelector("i"), cell.querySelector("b")];
        i.style.left = scale(+d.lo) + "%"; i.style.width = Math.max(1, scale(+d.hi) - scale(+d.lo)) + "%";
        b.style.left = scale(+d.diff) + "%";
        cell.append(num(d.diff, 3));
        cell.title = num(d.lo, 3) + " to " + num(d.hi, 3);
      }
      tr.insertCell().textContent = num(d.net, 3);
      tr.insertCell().textContent = d.verdict;
      return tr;
    }));
  }
  $("tf").onchange = $("test").onchange = draw;
  draw();
}).catch(() => { document.getElementById("summary").textContent = "The results file could not be loaded."; });
