"""E3. Push/fold equilibrium at 1-20 BB, against the published HoldemResources chart.

In range = probability at least 1/2 (the chart is yes/no). EV edge = value of shoving (calling) minus folding, in
BB, when holding that hand, against the opponent's equilibrium strategy."""
import csv

import numpy as np

from experiments.common import parallel, save
from games.holdem_classes import class_combos, class_grid_position
from solvers import pushfold as pf

GRID = [round(1 + 0.1 * i, 1) for i in range(191)]  # 1.0 .. 20.0, the chart's own resolution
COMPARE = range(5, 21)
TOP = 20.0
REAL_GAP = 0.02  # BB. Smaller than this is a near-tie that equity-table noise can flip


def table():
    d = np.load("analysis/pushfold_equity.npz")
    return d["eq"], d["w"], [str(x) for x in d["labels"]]


def parse_intervals(text):
    return [(float(a), np.inf if b.endswith("+") else float(b)) for a, b in (p.split("-") for p in text.split(";"))]


def in_range(intervals, stack):
    return any(lo <= stack <= hi for lo, hi in intervals)


def top_of(intervals):
    return min(TOP, max(hi for _, hi in intervals))


def gaps(grid, flags):
    """Stretches of stacks where a hand is out although it is in at some deeper stack: the range tightens as the
    stack gets shorter."""
    out, start = [], None
    last = max((i for i, f in enumerate(flags) if f), default=-1)
    for i in range(last + 1):
        if not flags[i] and start is None:
            start = i
        if flags[i] and start is not None:
            out.append((grid[start], grid[i - 1]))
            start = None
    return out


def stretches(grid, flags):
    """Runs of stacks at which a hand is played."""
    out = []
    for i, f in enumerate(flags):
        if f and (i == 0 or not flags[i - 1]):
            out.append([grid[i], grid[i]])
        elif f:
            out[-1][1] = grid[i]
    return [tuple(r) for r in out]


def reference():
    rows = csv.DictReader(line for line in open("data/reference/hrc_hu_nash.csv") if not line.startswith("#"))
    return {(r["action"], r["hand"]): parse_intervals(r["intervals_bb"]) for r in rows}


def solve(stack):
    eq, w, _ = table()
    s, c, _ = pf.solve(eq, w, stack, iters=2000)
    return s, c, pf.exploitability(eq, w, stack, s, c)


def edges(eq, w, stack, s, c):
    sv, sf = pf.sb_values(eq, w, stack, c)
    cv, cf = pf.bb_values(eq, w, stack, s)
    facing = (w * s[:, None]).sum(axis=0) / w.sum()   # chance BB holds the class and faces a shove
    return (sv - sf) / (w.sum(axis=1) / w.sum()), (cv - cf) / np.maximum(facing, 1e-300)


def main():
    eq, w, labels = table()
    pw, ref = w.sum(axis=1) / w.sum(), reference()
    sol = dict(zip(GRID, parallel(solve, [(g,) for g in GRID])))
    stacks, compare, disagreements = {}, [], []
    for S in range(1, 21):
        s, c, ex = sol[float(S)]
        es, ec = edges(eq, w, S, s, c)
        chart = {a: np.array([in_range(ref[a, h], S) for h in labels], float) for a in ("shove", "call")}
        stacks[S] = {"shove": s, "call": c, "edge_shove": es, "edge_call": ec, "ref_shove": chart["shove"].astype(int),
                     "ref_call": chart["call"].astype(int), "shove_pct": 100 * pw @ s, "call_pct": 100 * pw @ c,
                     "ref_shove_pct": 100 * pw @ chart["shove"], "ref_call_pct": 100 * pw @ chart["call"],
                     "value_sb": pf.ev_sb(eq, w, S, s, c), "exploitability": ex}
        if S not in COMPARE:
            continue
        value, row = pf.ev_sb(eq, w, S, s, c), {"stack": S}
        for a, ours, e in (("shove", s, es), ("call", c, ec)):
            differ = np.flatnonzero((ours >= 0.5) != (chart[a] == 1))
            row[f"{a}_differ"] = len(differ)
            disagreements += [{"stack": S, "action": a, "hand": labels[i], "ours": ours[i], "chart": int(chart[a][i]),
                               "edge_bb": e[i]} for i in differ]
        # How much a perfect opponent wins from someone who plays the chart in our model, vs the game value
        row["chart_shove_loss"] = value - (0.5 * -(1 - chart["shove"]) @ pw
                                           + np.minimum(*(-v for v in pf.bb_values(eq, w, S, chart["shove"]))).sum())
        row["chart_call_loss"] = np.maximum(*pf.sb_values(eq, w, S, chart["call"])).sum() - value
        compare.append(row)
    thresholds, tighten = [], []
    for col, a in enumerate(("shove", "call")):
        for i, h in enumerate(labels):
            flags = [sol[g][col][i] >= 0.5 for g in GRID]
            ours = max((g for g, f in zip(GRID, flags) if f), default=0.0)
            thresholds.append({"action": a, "hand": h, "ours": ours, "chart": top_of(ref[a, h])})
            for lo, hi in gaps(GRID, flags):
                worst = max(abs(edges(eq, w, g, *sol[g][:2])[col][i]) for g in GRID if lo <= g <= hi)
                tighten.append({"action": a, "hand": h, "from_bb": lo, "to_bb": hi, "max_edge_bb": worst,
                                "chart_has_gap": len(ref[a, h]) > 1})
    # The hands whose gap is worth more than a rounding error: where each is shoved, by us and by the chart
    gap_hands = []
    for h in sorted({t["hand"] for t in tighten if t["max_edge_bb"] > REAL_GAP}):
        i = labels.index(h)
        gap_hands.append({"hand": h, "ours": stretches(GRID, [sol[g][0][i] >= 0.5 for g in GRID]),
                          "chart": [(max(1.0, lo), min(TOP, hi)) for lo, hi in ref["shove", h]],
                          "max_edge_bb": max(t["max_edge_bb"] for t in tighten if t["hand"] == h)})
    pct = {a: [100 * pw @ sol[g][k] for g in GRID] for k, a in enumerate(("shove", "call"))}
    totals = [{"action": a, "stack": GRID[i], "drop_pct_points": v[i + 1] - v[i]}
              for a, v in pct.items() for i in range(len(GRID) - 1) if v[i] < v[i + 1] - 1e-6]
    below = [t for t in thresholds if min(t["ours"], t["chart"]) < TOP]
    n = 2 * 169 * len(COMPARE)
    pos = [class_grid_position(h) for h in labels]
    save("pushfold_ranges", [1], "Seed 1 is the Monte Carlo seed of the equity table (120,000 boards). "
         "Reference: HoldemResources.net HU push/fold Nash chart, no ante.",
         {"labels": labels, "row": [p[0] for p in pos], "col": [p[1] for p in pos],
          "combos": [len(class_combos(h)) for h in labels], "stacks": stacks,
          "summary": {"decisions": n, "differ": len(disagreements), "agree_pct": 100 * (1 - len(disagreements) / n),
                      "max_edge_of_disagreement": max(abs(d["edge_bb"]) for d in disagreements),
                      "max_chart_shove_loss": max(r["chart_shove_loss"] for r in compare),
                      "max_chart_call_loss": max(r["chart_call_loss"] for r in compare),
                      "threshold_hands": len(below),
                      "threshold_median_gap": np.median([abs(t["ours"] - t["chart"]) for t in below]),
                      "threshold_max_gap": max(abs(t["ours"] - t["chart"]) for t in below),
                      "max_exploitability": max(v[2] for v in sol.values())},
          "compare": compare, "disagreements": disagreements, "thresholds": thresholds,
          "tightening_hands": tighten, "gap_hands": gap_hands, "real_gap_bb": REAL_GAP,
          "largest_other_gap_bb": max(t["max_edge_bb"] for t in tighten if t["max_edge_bb"] <= REAL_GAP
                                      and t["hand"] not in {g["hand"] for g in gap_hands}), "tightening_totals": totals,
          "curve": {"stack": GRID, **pct}}, digits=6)


if __name__ == "__main__":
    main()
