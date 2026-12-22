const paint = handGrid($("#hero"));
function show() {
  const s = $("#hs").value, d = lookup(`pushfold_ranges/stacks/${s}`);
  $("#hso").textContent = s;
  $("#hpct").innerHTML = num(`pushfold_ranges/stacks/${s}/shove_pct`, ".1f");
  paint(i => ({ p: 100 * d.shove[i], cls: d.shove[i] >= 0.5 ? "in" : "" }));
}
$("#hs").addEventListener("input", show);
show();

const row = (name, g) => [name, ...["lp_value|.6f", "cfr_value|.6f", "abs_diff|.1e", "exploitability_repo|.1e"].map(k => {
  const [f, s] = k.split("|"); return num(`ground_truth/games/${g}/${f}`, s); })];
const pf = s => [`Push/fold, ${s} big blinds`, ...["lp_value|.6f", "cfr_value|.6f", "abs_diff|.1e", "exploitability|.1e"].map(k => {
  const [f, p] = k.split("|"); return num(`ground_truth/pushfold/stack=${s}/${f}`, p); })];
table("#truth", ["Game", "Exact value", "Solver's value", "Difference", "Exploitability"],
  [row("Kuhn poker", "kuhn"), row("Leduc poker", "leduc"), row("Market making, one round", "mm_1round"),
    row("Market making, two rounds", "mm_2round"), pf(5), pf(10), pf(20)]);
