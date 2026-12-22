let picked = HANDS.indexOf("A5s");
$("#ctl").innerHTML = seg("act", "Decision", [["shove", "Small blind shoves"], ["call", "Big blind calls"]], "shove")
  + seg("view", "Colour by", [["range", "How often"], ["edge", "Value of playing"]], "range")
  + `<div class="slider"><label class="label" for="s">Stack in big blinds <output id="so"></output></label><input type="range" id="s" min="1" max="20" value="10"></div>
     <label class="check"><input type="checkbox" id="ref" checked> Outline differences from the chart</label>`;
const paint = handGrid($("#grid"), i => { picked = i; show(); });

/* Diverging scale for value: orange loses, neutral near zero, blue gains; capped at 1 big blind */
const mix = (a, b, t) => "#" + [1, 3, 5].map(k => Math.round(parseInt(a.slice(k, k + 2), 16) * (1 - t) + parseInt(b.slice(k, k + 2), 16) * t).toString(16).padStart(2, "0")).join("");
const edgeColor = e => mix("#3a4a45", e >= 0 ? "#6aabf1" : "#ee8a55", Math.sqrt(Math.min(1, Math.abs(e))));

function show() {
  const s = $("#s").value, a = value("act"), byEdge = value("view") === "edge", mark = $("#ref").checked && s >= 5;
  const at = `pushfold_ranges/stacks/${s}`, d = lookup(at), p = d[a], ref = d[`ref_${a}`], edge = d[`edge_${a}`];
  const differ = i => (p[i] >= 0.5) !== (ref[i] === 1), verb = a === "shove" ? "Shove" : "Call";
  $("#so").textContent = s;
  $("#s").setAttribute("aria-valuetext", `${s} big blinds`);
  paint(i => ({ p: 100 * p[i], picked: i === picked, title: `${HANDS[i]}, ${verb.toLowerCase()} ${Math.round(100 * p[i])}%`,
    cls: [byEdge ? "edge" : p[i] >= 0.5 ? "in" : "", mark && differ(i) ? "differ" : ""].join(" "),
    style: byEdge ? `--c:${edgeColor(edge[i])};--ct:${Math.abs(edge[i]) > 0.25 ? C.cardInk : C.ink}` : "" }));
  $("#key").innerHTML = (byEdge
    ? `<span><i class="chip" style="background:#6aabf1"></i>Playing gains a big blind or more</span><span><i class="chip" style="background:#3a4a45"></i>No difference</span><span><i class="chip" style="background:#ee8a55"></i>Playing loses a big blind or more</span>`
    : `<span><i class="chip" style="background:${C.card}"></i>${verb}</span><span><i class="chip" style="background:linear-gradient(to top,${C.card} 50%,${C.feltDeep} 50%)"></i>Mix</span><span><i class="chip" style="background:${C.feltDeep}"></i>Fold</span>`)
    + (mark ? `<span><i class="chip" style="box-shadow:inset 0 0 0 3px ${C.orange}"></i>Chart disagrees</span>` : "");

  const h = HANDS[picked], kind = h.length === 2 ? "a pair" : h[2] === "s" ? "suited" : "offsuit";
  $("#hname").textContent = `${h} with ${s} big blinds`;
  $("#hdetail").innerHTML = `<p style="margin-top:10px">${h} is ${kind}: <span data-n="pushfold_ranges/combos/${picked}|d">${lookup(`pushfold_ranges/combos/${picked}`)}</span> of the 1,326 possible hands.
    ${verb} it <strong>${num(`${at}/${a}/${picked}`, "x100 .0f")}%</strong> of the time. ${verb === "Shove" ? "Shoving" : "Calling"} is worth
    <strong>${num(`${at}/edge_${a}/${picked}`, "+.3f")}</strong> big blinds compared with folding.</p>
    <p class="soft">The chart says ${ref[picked] ? verb.toLowerCase() : "fold"}. Across all hands: ${num(`${at}/${a}_pct`, ".1f")}% here, ${num(`${at}/ref_${a}_pct`, ".1f")}% in the chart.</p>`;
  if (s < 5) $("#diffs").innerHTML = `<p class="soft">Compared from 5 big blinds up. Move the slider to 5 or more.</p>`;
  else {
    const list = R.pushfold_ranges.disagreements.map((x, i) => ({ ...x, i })).filter(x => String(x.stack) === s && x.action === a);
    if (!list.length) $("#diffs").innerHTML = `<p class="soft">None at this stack.</p>`;
    else table("#diffs", ["Hand", "We play it", "Chart", "Value (BB)"], list.map(x => [x.hand,
      num(`pushfold_ranges/disagreements/${x.i}/ours`, "x100 .0f") + "%", x.chart ? verb.toLowerCase() : "fold",
      num(`pushfold_ranges/disagreements/${x.i}/edge_bb`, "+.4f")]));
  }
}
on("act", show); on("view", show); $("#s").addEventListener("input", show); $("#ref").addEventListener("change", show); show();

const stacks5 = Array.from({ length: 16 }, (_, i) => i + 5).join(",");
const hover = n => `${n}<br>%{x} big blinds: %{y:.1f}%<extra></extra>`;
draw("width", [["shove", "Small blind shoves", C.blue], ["call", "Big blind calls", C.orange]].flatMap(([a, n, c]) => [
  trace({ x: "pushfold_ranges/curve/stack", y: `pushfold_ranges/curve/${a}` }, { ...line(c), name: n, hovertemplate: hover(n) }),
  trace({ x: "pushfold_ranges/compare/*/stack", y: `pushfold_ranges/stacks/{${stacks5}}/ref_${a}_pct` }, { mode: "markers", name: `${n}, chart`,
    marker: { size: 9, color: c, line: { color: C.felt, width: 2 } }, hovertemplate: hover("Chart") })]),
{ xaxis: { title: "Stack in big blinds", range: [0.8, 20.4] }, yaxis: { title: "Share of hands", range: [0, 104], ticksuffix: "%" } });

/* Stretches of stacks as thick horizontal lines: ours above, chart below */
const G = R.pushfold_ranges.gap_hands, bars = [];
G.forEach((g, i) => [["ours", 0.16, C.blue, "Solver"], ["chart", -0.16, C.amber, "Published chart"]].forEach(([k, dy, c, n]) => g[k].forEach((_, j) =>
  bars.push({ ...trace({ x: `pushfold_ranges/gap_hands/${i}/${k}/${j}` }), y: [i + dy, i + dy], mode: "lines+markers", line: { color: c, width: 12 },
    marker: { color: c, size: 11, symbol: "line-ns", line: { color: c, width: 3 } }, name: n, legendgroup: k, showlegend: i === 0 && j === 0, hovertemplate: `${g.hand}, ${n.toLowerCase()}: %{x} BB<extra></extra>` }))));
draw("gaps", bars, { xaxis: { title: "Stack in big blinds", range: [0.6, 14] },
  yaxis: { tickvals: G.map((_, i) => i), ticktext: G.map(g => g.hand), showgrid: false, zeroline: false, range: [-0.6, G.length - 0.4] } });

$("#ctl2").innerHTML = seg("vs", "Opponent", [["vs_nash", "Plays equilibrium"], ["vs_best", "Knows your rule"]], "vs_best");
const RULES = [["shove/always_shove", "Shove everything", C.blue], ["shove/top_40", "Shove top 40%", C.orange], ["shove/top_20", "Shove top 20%", C.green], ["best_top_x", "Best top share", C.amber]];
function rules() {
  const v = value("vs");
  draw("rules", RULES.map(([k, n, c]) => trace({ x: "pushfold_heuristics/rows/*/stack", y: `pushfold_heuristics/rows/*/${k}/${v}` },
    { ...line(c), name: n, hovertemplate: `${n}<br>%{x} big blinds: loses %{y:.3f}<extra></extra>` })),
  { xaxis: { title: "Stack in big blinds" }, yaxis: { title: "Big blinds lost per hand", rangemode: "tozero" } });
  table("#rulestab", ["Stack", ...RULES.map(r => r[1]), "Best share"], [2, 5, 10, 15, 20].map(s => [`${s} BB`,
    ...RULES.map(([k]) => num(`pushfold_heuristics/rows/stack=${s}/${k}/${v}`, ".3f")), num(`pushfold_heuristics/rows/stack=${s}/best_top_x/pct`, "d") + "%"]));
}
on("vs", rules); rules();
