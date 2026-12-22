"""E4. Is the equity table accurate enough? Rebuild it ten times from fresh random boards and re-solve.

Each rebuild uses 12,000 boards, a tenth of the main table, so its error is about sqrt(10) times larger. The ten
together are one independent replicate of the main table at the same size."""
import numpy as np

from experiments.common import mean_se, parallel, save
from experiments.pushfold_ranges import COMPARE, edges, table
from scripts.pushfold_equity import compute
from solvers import pushfold as pf

SEEDS, BOARDS = list(range(101, 111)), 12_000


def solve_all(eq, w):
    return {S: pf.solve(eq, w, S, iters=1000)[:2] for S in COMPARE}


def main():
    eq0, w, labels = table()
    pw = w.sum(axis=1) / w.sum()
    eqs = [compute(BOARDS, seed, 8)[0] for seed in SEEDS]
    main_sol, pooled, *sols = parallel(solve_all, [(e, w) for e in [eq0, np.mean(eqs, axis=0), *eqs]])
    rows, flips, ever = [], [], set()
    for S in COMPARE:
        row = {"stack": S}
        for k, a in enumerate(("shove", "call")):
            row[f"{a}_pct"] = mean_se([100 * pw @ s[S][k] for s in sols])
            row[f"{a}_pct_main"] = 100 * pw @ main_sol[S][k]
            base = main_sol[S][k] >= 0.5
            for i in np.flatnonzero(np.any([(s[S][k] >= 0.5) != base for s in sols], axis=0)):
                ever.add((S, a, labels[i]))
            e = edges(eq0, w, S, *main_sol[S])[k]
            flips += [{"stack": S, "action": a, "hand": labels[i], "edge_bb": e[i]}
                      for i in np.flatnonzero((pooled[S][k] >= 0.5) != base)]
        row["value"] = mean_se([pf.ev_sb(q, w, S, *s[S]) for q, s in zip(eqs, sols)])
        row["value_main"] = pf.ev_sb(eq0, w, S, *main_sol[S])
        # Cost, judged by the main table, of using a strategy solved on a noisier one
        row["exploitability_in_main"] = mean_se([pf.exploitability(eq0, w, S, *s[S]) for s in sols])
        rows.append(row)
    import json
    diff = {(d["stack"], d["action"], d["hand"]) for d in json.load(open("results/pushfold_ranges.json"))["disagreements"]}
    n = 2 * 169 * len(COMPARE)
    save("pushfold_noise", SEEDS, f"Each seed: a fresh equity table from {BOARDS} boards.",
         {"boards_per_seed": BOARDS, "rows": rows, "replicate_flips": flips, "decisions": n,
          "replicate_flip_count": len(flips), "replicate_agree_pct": 100 * (1 - len(flips) / n),
          "replicate_max_edge": max((abs(f["edge_bb"]) for f in flips), default=0.0),
          "decisions_flipped_by_any_seed": len(ever), "chart_disagreements": len(diff),
          "chart_disagreements_flipped_by_any_seed": len(diff & ever)}, digits=6)


if __name__ == "__main__":
    main()
