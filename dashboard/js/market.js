const TAKERS = [["random", "Random", C.blue], ["informed", "Informed", C.orange], ["insider", "Insider", C.green], ["adaptive", "Adaptive", C.amber]];
const M = "mm_matches/makers/equilibrium", keys = `{${TAKERS.map(t => t[0]).join(",")}}`;
$("#ctl").innerHTML = seg("who", "Taker", TAKERS.map(t => [t[0], t[1]]), "informed");
$("#rd").max = R.mm_matches.replay.informed.length - 1;
$("#rd").value = 11;  // far enough in for the running total to mean something

function show() {
  const who = value("who"), i = Number($("#rd").value), at = `mm_matches/replay/${who}`, r = lookup(`${at}/${i}`), n = (k, f) => num(`${at}/${i}/${k}`, f);
  $("#rdo").textContent = i + 1;
  $("#prev").disabled = i === 0; $("#next").disabled = i === Number($("#rd").max);
  $("#deal").innerHTML = [["maker_card", "Maker sees", ""], ["taker_card", "Taker sees", ""], ["hidden_card", who === "insider" ? "Taker sees this too" : "Nobody sees", "down"]]
    .map(([k, t, c]) => `<div><span class="pcard ${c}">${n(k, "d")}</span>${t}</div>`).join("");
  const lo = 4, hi = 29, x = v => `${100 * (v - lo) / (hi - lo)}%`;
  $("#ladder").setAttribute("aria-label", `Bid ${r.bid}, ask ${r.ask}, true value ${r.v}`);
  $("#ladder").innerHTML = `<div class="band" style="left:${x(r.bid)};width:${100 * (r.ask - r.bid) / (hi - lo)}%"></div><div class="axis"></div>
    ${[5, 10, 15, 20, 25].filter(v => Math.abs(v - r.v) > 1).map(v => `<span class="tick" style="left:${x(v)}">${v}</span>`).join("")}
    <div class="mark above" style="left:${x(r.bid)}">Bid<br>${n("bid", ".0f")}</div><div class="mark above" style="left:${x(r.ask)}">Ask<br>${n("ask", ".0f")}</div>
    <div class="mark below" style="left:${x(r.v)};color:var(--focus)">True value<br>${n("v", "d")}</div>`;
  const did = r.side > 0 ? `The taker buys at ${n("ask", ".0f")}, leaving the maker one unit short.` : r.side < 0 ? `The taker sells at ${n("bid", ".0f")}, leaving the maker one unit long.` : "The taker passes. No trade.";
  $("#story").innerHTML = `Knowing only its own card, the maker thinks the asset is worth ${n("fair", ".1f")} on average. ${did} ${r.side ? `It turns out to be worth ${n("v", "d")}, so the maker ${r.pnl >= 0 ? "makes" : "loses"} ${num(`${at}/${i}/pnl`, r.pnl >= 0 ? ".0f" : "x-1 .0f")}.` : ""}`;
  const pnl = lookup(at).slice(0, i + 1).map(q => q.pnl);
  let sum = 0;
  const cum = pnl.map(p => (sum += p));
  draw("run", [{ x: cum.map((_, j) => j + 1), y: cum, meta: { cumulative: `${at}/*/pnl` }, ...line(TAKERS.find(t => t[0] === who)[2]), mode: "lines+markers", marker: { size: 8, line: { color: C.felt, width: 2 } }, hovertemplate: "After round %{x}: %{y}<extra></extra>" }],
    { showlegend: false, margin: { l: 56, r: 18, t: 12, b: 48 }, xaxis: { title: "Round", range: [0, Number($("#rd").max) + 2] }, yaxis: { title: "Running profit" } });
}
on("who", show); $("#rd").addEventListener("input", show);
$("#prev").addEventListener("click", () => { $("#rd").value--; show(); });
$("#next").addEventListener("click", () => { $("#rd").value++; show(); });
show();

const X = "mm_matches/path_round";
draw("paths", TAKERS.flatMap(([k, n, c]) => {
  const all = R.mm_matches.makers.equilibrium[k].paths, seeds = all.map((_, i) => trace({ x: X, y: `${M}/${k}/paths/${i}` },
    { mode: "lines", line: { color: c, width: 1 }, opacity: 0.3, showlegend: false, hoverinfo: "skip" }));
  const mean = { x: pull(X), y: all[0].map((_, j) => all.reduce((s, p) => s + p[j], 0) / all.length), meta: { x: X, meanOf: `${M}/${k}/paths` },
    ...line(c, { line: { color: c, width: 3 } }), name: n, hovertemplate: `${n}, average<br>Round %{x}: %{y:,.0f}<extra></extra>` };
  return [...seeds, mean];
}), { xaxis: { title: "Round", tickformat: ",d" }, yaxis: { title: "Total profit, in points of value", tickformat: ",d" } });

const names = TAKERS.map(t => t[1]);
draw("edge", [["half_spread", "Half the spread", C.green, 1], ["shading", "Quote off own fair value", C.amber, 1], ["adverse", "Adverse selection", C.orange, -1]].map(([k, n, c, sy]) => {
  const t = trace({ y: `${M}/${keys}/stats/${k}_per_trade/mean`, sy }, { type: "bar", x: names, name: n, width: 0.34, marker: { color: c, line: { color: C.felt, width: 2 } }, hovertemplate: `${n}<br>%{x}: %{y:+.2f}<extra></extra>` });
  t.y = t.y.map(v => v * sy);
  return t;
}).concat([trace({ y: `${M}/${keys}/stats/edge_per_trade/mean`, err: `${M}/${keys}/stats/edge_per_trade/se` }, { x: names, mode: "markers", name: "Edge per trade",
  marker: { size: 13, color: C.card, line: { color: C.felt, width: 2 } }, hovertemplate: "Edge per trade<br>%{x}: %{y:+.2f}<extra></extra>" })]),
{ barmode: "relative", xaxis: { showgrid: false }, yaxis: { title: "Points per trade" } });
table("#edgetab", ["Taker", "Share of quotes traded", "Edge per trade", "Adverse selection", "Profit per round", "Exact answer"], TAKERS.map(([k, n]) => { const s = f => `${M}/${k}/stats/${f}`; return [n,
  num(s("fill_rate"), "x100 pm .1f") + "%", num(s("edge_per_trade"), "pm +.2f"), num(s("adverse_per_trade"), "pm .2f"), num(s("pnl_per_round"), "pm +.3f"),
  k === "adaptive" ? "none" : num(s("exact_ev_per_round"), "+.3f")]; }));

table("#signal", ["Quoting rule", "Value"], [["Best possible", "game_value"], ["Our maker", "equilibrium/worst_case_ev"], ["Same quote for every card", "same_quote/worst_case_ev"], ["Around own fair value", "fair_value/worst_case_ev"]]
  .map(([n, k]) => [n, num(`mm_structure/signalling/${k}`, "+.4f")]));
draw("quotes", [["equilibrium_mid", "Our maker's average quote", C.blue], ["fair_value_mid", "Quoting nearest to fair value", C.orange], ["fair", "Its own fair value", C.green]].map(([k, n, c]) =>
  trace({ x: "mm_matches/quotes/card", y: `mm_matches/quotes/${k}` }, { ...line(c, { mode: "lines+markers", marker: { size: 9, color: c, line: { color: C.felt, width: 2 } } }), name: n, hovertemplate: `${n}<br>Card %{x}: %{y:.1f}<extra></extra>` })),
{ xaxis: { title: "Maker's card", dtick: 1 }, yaxis: { title: "Middle of the quote" }, margin: { l: 56, r: 18, t: 84, b: 48 } });

const g = R.mm_structure.spread_grid, idx = s => g.map((r, i) => [r, i]).filter(([r]) => r.taker_sees === s).map(([, i]) => i).join(",");
draw("spread", [[0, "Taker sees nothing", C.blue], [1, "Sees one card", C.orange], [2, "Sees two cards", C.green]].map(([s, n, c]) =>
  trace({ x: `mm_structure/spread_grid/{${idx(s)}}/widest`, y: `mm_structure/spread_grid/{${idx(s)}}/value_full_grid` }, { ...line(c, { mode: "lines+markers", marker: { size: 9, color: c, line: { color: C.felt, width: 2 } } }), name: n,
    hovertemplate: `${n}<br>Widest spread %{x}: %{y:+.3f}<extra></extra>` })), { xaxis: { title: "Widest spread allowed" }, yaxis: { title: "Value per round" }, margin: { l: 56, r: 18, t: 64, b: 48 } });

const V = "mm_structure/second_quote/values";
table("#second", ["Setting", "Maker ignores the first trade", "Maker reacts to it", "Gain"], lookup(V).map((r, i) => [`${r.deck} cards, widest spread ${Math.max(...r.spreads)}`,
  num(`${V}/${i}/value_without_update`, "+.3f"), num(`${V}/${i}/value_with_update`, "+.3f"), num(`${V}/${i}/gain`, ".3f")]));
