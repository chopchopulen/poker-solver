/* Shared by every page. Numbers reach the page only through num() and pull(), which record where each one came
   from; tests/check_dashboard.py re-reads results/*.json and compares every one of them. */
"use strict";
const R = window.RESULTS;
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const C = Object.fromEntries(["felt", "felt-deep", "felt-raised", "line", "ink", "ink-soft", "card", "card-ink",
  "blue", "orange", "green", "amber"].map(k => [k.replace(/-(.)/g, (_, c) => c.toUpperCase()), css("--" + k)]));
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];

/* "file/key/3/field": keys and list positions; "field=value" picks the matching row; -1 is the last item */
function lookup(path) {
  return path.split("/").reduce((x, part) => {
    let y;
    if (Array.isArray(x)) {
      if (part.includes("=")) { const [k, v] = part.split("="); y = x.find(r => String(r[k]) === v); }
      else y = x.at(Number(part));
    } else y = x[part];
    if (y === undefined) throw new Error(`No result at ${path} (${part})`);
    return y;
  }, R);
}

/* toFixed, but exact ties go to the even digit, as Python does: otherwise 12.5 reads 13 here and 12 in RESULTS.md */
function fixed(x, digits) {
  const up = x.toFixed(digits), cut = x.toFixed(60).split(".");  // enough decimals to tell a true tie from 2.665
  if (!/^50*$/.test(cut[1].slice(digits))) return up;
  const low = digits ? `${cut[0]}.${cut[1].slice(0, digits)}` : cut[0];
  return Number(low.at(-1)) % 2 === 0 ? low : up;
}

/* Python-style formats: .2f .1e d ,d with optional +; prefixes "x100 " (scale) and "pm " (mean ± standard error) */
function fmt(x, spec) {
  let scale = 1, m = spec.match(/^x(-?[\d.]+) /);
  if (m) { scale = Number(m[1]); spec = spec.slice(m[0].length); }
  if (spec.startsWith("pm ")) {
    spec = spec.slice(3);
    return `${fmt(x.mean * scale, spec)} ± ${fmt(x.se * Math.abs(scale), spec.replace("+", ""))}`;
  }
  x *= scale;
  const plus = spec.startsWith("+");
  if (plus) spec = spec.slice(1);
  let s;
  if (spec === "d") s = String(Math.abs(x));
  else if (spec === ",d") s = Math.abs(x).toLocaleString("en-US");
  else {
    const [, digits, kind] = spec.match(/^\.(\d+)([fe])$/);
    s = kind === "f" ? fixed(Math.abs(x), Number(digits))
      : Math.abs(x).toExponential(digits).replace(/e([+-])(\d)$/, "e$10$2");
  }
  return (x < 0 ? "−" : plus ? "+" : "") + s;
}
const num = (path, spec) => `<span data-n="${path}|${spec}">${fmt(lookup(path), spec)}</span>`;

/* A list of values. "{a,b}" tries each key; "*" takes every item of a list. */
function expand(path) {
  const m = path.match(/\{([^}]+)\}/);
  if (m) return m[1].split(",").flatMap(k => expand(path.replace(m[0], k)));
  const i = path.split("/").indexOf("*");
  if (i < 0) return [path];
  const head = path.split("/").slice(0, i).join("/"), tail = path.split("/").slice(i + 1).join("/");
  return lookup(head).flatMap((_, j) => expand(`${head}/${j}/${tail}`));
}
function pull(path) {
  const v = expand(path).map(lookup);
  return v.length === 1 && Array.isArray(v[0]) ? v[0] : v;
}

/* A Plotly trace whose numbers are named, not passed: src = {x: path, y: path, err: path} */
function trace(src, style = {}) {
  const t = { ...style, meta: src };
  if (src.x) t.x = pull(src.x);
  if (src.y) t.y = pull(src.y);
  if (src.err) {
    const e = { type: "data", array: pull(src.err), color: C.ink, thickness: 1.5, width: 5 };
    if (style.orientation === "h" || src.errOn === "x") t.error_x = e; else t.error_y = e;
  }
  return t;
}
const line = (color, extra = {}) => ({ mode: "lines", line: { color, width: 2 }, ...extra });

const AXIS = () => ({ gridcolor: C.line, linecolor: C.line, zerolinecolor: C.line, tickfont: { color: C.inkSoft, size: 13 },
  title: { font: { color: C.inkSoft, size: 14 }, standoff: 12 }, automargin: true, ticks: "", exponentformat: "power",
  showexponent: "all" });
function draw(id, traces, { xaxis = {}, yaxis = {}, ...layout } = {}) {
  const axis = a => { const b = AXIS(); return { ...b, ...a, title: { ...b.title, text: a.title || "" } }; };
  return Plotly.react(id, traces, {
    paper_bgcolor: C.felt, plot_bgcolor: C.felt, font: { family: "Archivo, sans-serif", color: C.ink, size: 14 },
    margin: { l: 56, r: 18, t: 40, b: 48 }, hovermode: "closest", bargap: 0.45,
    legend: { orientation: "h", x: 0, y: 1.02, yanchor: "bottom", font: { color: C.ink, size: 14 } },
    hoverlabel: { bgcolor: C.card, bordercolor: C.card, font: { color: C.cardInk, family: "Archivo, sans-serif", size: 14 } },
    xaxis: axis(xaxis), yaxis: axis(yaxis), ...layout,
  }, { displayModeBar: false, responsive: true });
}

function table(el, head, rows) {
  $(el).innerHTML = `<div class="scroll" tabindex="0"><table><thead><tr>${head.map(h => `<th scope="col">${h}</th>`).join("")}</tr></thead>
    <tbody>${rows.map(r => `<tr>${r.map((c, i) => i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

/* Radio group: value(name), and on(name, fn) */
const value = name => $(`input[name="${name}"]:checked`).value;
const on = (name, fn) => $$(`input[name="${name}"]`).forEach(i => i.addEventListener("change", fn));
const seg = (name, legend, options, chosen) => `<fieldset><legend>${legend}</legend><div class="seg">${options.map(([v, text]) =>
  `<label><input type="radio" name="${name}" value="${v}"${v === chosen ? " checked" : ""}><span>${text}</span></label>`).join("")}</div></fieldset>`;

/* 13 x 13 hand grid. paint(i) returns {p: % filled, cls, style, title} for hand i */
const HANDS = R.pushfold_ranges.labels;
function handGrid(el, onPick) {
  const at = HANDS.map((h, i) => ({ h, i, r: R.pushfold_ranges.row[i], c: R.pushfold_ranges.col[i] }))
    .sort((a, b) => a.r - b.r || a.c - b.c);
  el.innerHTML = at.map(x => onPick ? `<button type="button" class="hand" data-i="${x.i}" aria-pressed="false">${x.h}</button>`
    : `<div class="hand" data-i="${x.i}">${x.h}</div>`).join("");
  const cells = $$(".hand", el);
  if (onPick) cells.forEach(c => c.addEventListener("click", () => onPick(Number(c.dataset.i))));
  return paint => cells.forEach(c => {
    const s = paint(Number(c.dataset.i));
    c.className = "hand " + (s.cls || "");
    c.style.cssText = s.style || `--p:${s.p}%`;
    if (s.title) c.setAttribute("aria-label", s.title);
    if (onPick) c.setAttribute("aria-pressed", String(!!s.picked));
  });
}

const PAGES = [["index.html", "Overview"], ["convergence.html", "Convergence"], ["ranges.html", "Range explorer"],
  ["cfr.html", "How CFR works"], ["market.html", "Market making"], ["exploit.html", "Exploiting opponents"]];
(function chrome() {
  const here = location.pathname.split("/").pop() || "index.html";
  document.body.insertAdjacentHTML("afterbegin", `<nav class="nav" aria-label="Pages"><div class="wrap"><ul>${PAGES.map(([f, t]) =>
    `<li><a href="${f}"${f === here ? ' aria-current="page"' : ""}>${t}</a></li>`).join("")}</ul></div></nav>`);
  document.body.insertAdjacentHTML("beforeend", `<footer><div class="wrap">Every number on this page is read from
    <code>results/*.json</code>, which the code in <code>experiments/</code> writes. Rebuild with <code>python -m experiments.run_all</code>.</div></footer>`);
  $$("[data-num]").forEach(e => { const [p, f] = e.dataset.num.split("|"); e.outerHTML = num(p, f); });
})();
