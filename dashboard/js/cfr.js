const K = R.kuhn_trace, F = K.frames, CARD = ["J", "Q", "K"], NAME = ["jack", "queen", "king"];
const SPOTS = [["", "Player 1 acts first", "Bet"], ["p", "Player 2, after a check", "Bet"], ["b", "Player 2, facing a bet", "Call"], ["pb", "Player 1, checked and now facing a bet", "Call"]];
let picked = "0", timer = null;
$("#t").max = F.length - 1;
$("#spots").innerHTML = SPOTS.map(([h, title, act]) => `<div><h3>${title}</h3>${[0, 1, 2].map(c => `<button type="button" class="spot-row" data-k="${c}${h}" aria-pressed="false">
  <span class="pcard">${CARD[c]}</span><span><span class="meter"><span>${act} next</span><span class="track"><i data-b="next" style="background:${C.amber}"></i></span><b data-v="next"></b></span>
  <span class="meter"><span>${act} on average</span><span class="track"><i data-b="avg" style="background:${C.blue}"></i></span><b data-v="avg"></b></span></span></button>`).join("")}</div>`).join("");
$$(".spot-row").forEach(b => b.addEventListener("click", () => { picked = b.dataset.k; show(); }));

draw("prog", [trace({ x: "kuhn_trace/frames/*/t", y: "kuhn_trace/frames/*/expl" }, { ...line(C.blue), showlegend: false, hovertemplate: "Iteration %{x}: %{y:.4f}<extra></extra>" }),
  { x: [1], y: [1], mode: "markers", marker: { size: 13, color: C.card, line: { color: C.felt, width: 2 } }, showlegend: false, hoverinfo: "skip", meta: {} }],
{ xaxis: { type: "log", title: "Iteration", dtick: 1 }, yaxis: { type: "log", title: "Exploitability", dtick: 1 }, margin: { l: 56, r: 18, t: 12, b: 48 } })
  .then(p => p.on("plotly_click", e => { $("#t").value = e.points[0].pointIndex; show(); }));

function show() {
  const i = Number($("#t").value), at = `kuhn_trace/frames/${i}`, f = F[i];
  $("#to").innerHTML = num(`${at}/t`, ",d");
  $("#t").setAttribute("aria-valuetext", `Iteration ${f.t}`);
  $$(".spot-row").forEach(b => {
    const k = K.infosets.indexOf(b.dataset.k);
    b.setAttribute("aria-pressed", String(b.dataset.k === picked));
    for (const [n, field] of [["next", "next_bet"], ["avg", "avg_bet"]]) {
      $(`[data-b="${n}"]`, b).style.width = 100 * f[field][k] + "%";
      $(`[data-v="${n}"]`, b).innerHTML = num(`${at}/${field}/${k}`, "x100 .0f") + "%";
    }
  });
  const k = K.infosets.indexOf(picked), hist = picked.slice(1), spot = SPOTS.find(s => s[0] === hist), act = spot[2].toLowerCase();
  const pass = act === "call" ? "fold" : "check", [rp, rb] = f.regret[k], r = j => num(`${at}/regret/${k}/${j}`, "+.3f");
  $("#wtitle").textContent = `${spot[1]}, holding the ${NAME[picked[0]]}`;
  const pos = Math.max(rp, 0) + Math.max(rb, 0);
  $("#work").innerHTML = `<li>After iteration ${num(`${at}/t`, ",d")}, the regret for not always choosing <em>${pass}</em> here adds up to ${r(0)}, and for <em>${act}</em>, ${r(1)}. Positive means "I should have done that more".</li>
    <li>Negative regrets count as zero. ${pos === 0 ? "Both are zero or below, so the next iteration picks evenly." : rp > 0 && rb > 0 ? `Both are positive, so the next iteration mixes them in proportion: ${r(1)} out of the total is ${num(`${at}/next_bet/${k}`, "x100 .1f")}% ${act}.` : `Only <em>${rb > 0 ? act : pass}</em> is positive, so the next iteration always chooses it.`}</li>
    <li>Averaged over every iteration so far, weighted by how often the player gets here, the strategy is to ${act} ${num(`${at}/avg_bet/${k}`, "x100 .1f")}% of the time.</li>`;
  $("#status").innerHTML = `If both sides play their average strategy, player 1 makes ${num(`${at}/value`, "+.4f")} chips per hand. The true value is ${num("kuhn_trace/exact_value", "+.4f")}. A perfect opponent could still win ${num(`${at}/expl`, ".4f")}.`;
  Plotly.restyle("prog", { x: [[f.t]], y: [[f.expl]] }, [1]);
  $("#prev").disabled = $("#reset").disabled = i === 0;
  $("#next").disabled = i === F.length - 1;
}
const go = d => { $("#t").value = Number($("#t").value) + d; show(); };
function stop() { clearInterval(timer); timer = null; $("#play").textContent = "Play"; }
$("#t").addEventListener("input", () => { stop(); show(); });
$("#prev").addEventListener("click", () => { stop(); go(-1); });
$("#next").addEventListener("click", () => { stop(); go(1); });
$("#reset").addEventListener("click", () => { stop(); $("#t").value = 0; show(); });
$("#play").addEventListener("click", () => {
  if (timer) return stop();
  if (Number($("#t").value) === F.length - 1) $("#t").value = 0;
  $("#play").textContent = "Pause";
  timer = setInterval(() => { go(1); if (Number($("#t").value) === F.length - 1) stop(); }, 350);
});
show();
