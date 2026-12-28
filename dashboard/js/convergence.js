const SOLVERS = { cfr: ["CFR", C.blue], cfr_plus: ["CFR+", C.orange], mccfr: [`MCCFR, average of ${R.convergence.leduc.mccfr.per_seed.length} seeds`, C.green] };
const STACKS = { 5: C.blue, 10: C.orange, 20: C.green };
const COST = { iters: "Iterations", nodes: "Game-tree nodes visited", seconds: "Seconds of solving" };
const NOTES = {
  kuhn: "Kuhn has only 12 decision points. CFR+ is far ahead of plain CFR throughout, but its curve wobbles.",
  leduc: "Leduc is a bigger game, with two betting rounds and a shared card. MCCFR gets further than plain CFR for the same number of nodes early on, but its random sampling holds it to the slower rate. CFR+ pulls away from both.",
  mm: "The market-making game has few decisions but many card deals. MCCFR was not run on it.",
  pushfold: "Push/fold is solved as one big table rather than a tree, so there is no node count and only CFR+ was run. Exploitability is in big blinds." };
$("#ctl").innerHTML = seg("game", "Game", [["kuhn", "Kuhn"], ["leduc", "Leduc"], ["mm", "Market making"], ["pushfold", "Push/fold"]], "leduc")
  + seg("cost", "Measure work by", [["nodes", "Nodes visited"], ["iters", "Iterations"], ["seconds", "Seconds"]], "nodes");

function show() {
  const g = value("game"), pf = g === "pushfold", cost = pf ? "iters" : value("cost");
  $$('input[name="cost"]').forEach(i => { i.disabled = pf; });
  const traces = [], rows = [];
  for (const [k, v] of Object.entries(pf ? STACKS : SOLVERS)) {
    const at = `convergence/${g}/${k}`, d = R.convergence[g][k];
    if (!d) continue;
    const name = pf ? `CFR+, ${k} big blinds` : v[0], color = pf ? v : v[1];
    if (d.per_seed) d.per_seed.forEach((_, i) => traces.push(trace({ x: `${at}/${cost}`, y: `${at}/per_seed/${i}` },
      line(color, { opacity: 0.28, showlegend: false, hoverinfo: "skip", line: { color, width: 1 } }))));
    traces.push(trace({ x: `${at}/${cost}`, y: `${at}/expl`, ...(d.se ? { err: `${at}/se` } : {}) }, {
      ...line(color, { mode: "lines+markers", marker: { size: 8, color, line: { color: C.felt, width: 2 } } }), name,
      hovertemplate: `${name}<br>${COST[cost]}: %{x:.3s}<br>Exploitability: %{y:.2e}<extra></extra>` }));
    rows.push([name, num(`${at}/iters/-1`, ",d"), pf ? "none" : num(`${at}/nodes/-1`, ".1e"),
      num(`${at}/expl/-1`, ".1e") + (d.se ? " ± " + num(`${at}/se/-1`, ".1e") : ""), num(`${at}/slope`, d.se ? "pm .2f" : ".2f")]);
  }
  draw("curve", traces, { xaxis: { type: "log", title: COST[cost], dtick: 1 }, yaxis: { type: "log", title: "Exploitability", dtick: 1 } });
  $("#note").textContent = NOTES[g];
  table("#tab", ["Solver", "Iterations", "Nodes visited", "Final exploitability", "Slope"], rows);
}
on("game", show); on("cost", show); show();

const t = k => [`Under ${k}`, num(`convergence/kuhn_targets/${k}/cfr/nodes`, ",d"), num(`convergence/kuhn_targets/${k}/cfr_plus/nodes`, ",d"),
  num(`convergence/kuhn_targets/${k}/node_ratio`, ".0f") + "×", num(`convergence/kuhn_targets/${k}/iter_ratio`, ".0f") + "×"];
table("#targets", ["Target", "CFR nodes", "CFR+ nodes", "Less work", "Fewer iterations"], [t("0.01"), t("0.001")]);
