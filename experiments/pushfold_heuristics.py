"""E5. What simple rules cost, in BB per hand, compared with equilibrium play.

vs_nash: loss against an opponent who plays equilibrium. vs_best: loss against one who knows the rule and punishes it.
Hands are ranked by equity against a random hand. Loss is always measured from the game value."""
import numpy as np

from experiments.common import save
from experiments.pushfold_ranges import table
from solvers import pushfold as pf

STACKS = range(2, 21)


def top(rank, pw, pct):
    """Play the best hands until pct% of deals are covered; the last class is played part of the time."""
    out, left = np.zeros(len(rank)), pct / 100
    for i in np.argsort(-rank):
        out[i] = min(1.0, max(0.0, left / pw[i]))
        left -= pw[i]
    return out


def main():
    eq, w, _ = table()
    pw = w.sum(axis=1) / w.sum()
    rank = (w * eq).sum(axis=1) / w.sum(axis=1)
    shove_rules = {"always_shove": lambda S: top(rank, pw, 100), "top_60": lambda S: top(rank, pw, 60),
                   "top_40": lambda S: top(rank, pw, 40), "top_20": lambda S: top(rank, pw, 20)}
    # Calling S to win S+1 after posting 1: break-even equity is (S - 1) / 2S, right only if villain shoves anything
    call_rules = {"pot_odds_vs_any_two": lambda S: (rank >= (S - 1) / (2 * S)).astype(float),
                  "top_30": lambda S: top(rank, pw, 30)}
    rows = []
    for S in STACKS:
        s, c, _ = pf.solve(eq, w, S, iters=2000)
        v = pf.ev_sb(eq, w, S, s, c)

        def shove_loss(x):
            worst = -0.5 * (1 - x) @ pw + np.minimum(*(-u for u in pf.bb_values(eq, w, S, x))).sum()
            return {"vs_nash": v - pf.ev_sb(eq, w, S, x, c), "vs_best": v - worst}

        def call_loss(y):
            return {"vs_nash": pf.ev_sb(eq, w, S, s, y) - v, "vs_best": np.maximum(*pf.sb_values(eq, w, S, y)).sum() - v}

        sweep = [(x, shove_loss(top(rank, pw, x))["vs_best"]) for x in range(5, 101)]
        x, loss = min(sweep, key=lambda t: t[1])
        rows.append({"stack": S, "value": v, "nash_shove_pct": 100 * pw @ s,
                     "shove": {k: shove_loss(f(S)) for k, f in shove_rules.items()},
                     "call": {k: call_loss(f(S)) for k, f in call_rules.items()},
                     "best_top_x": {"pct": x, "vs_best": loss, "vs_nash": shove_loss(top(rank, pw, x))["vs_nash"]}})
    save("pushfold_heuristics", [], "Deterministic given the equity table. Units: BB per hand.", {"rows": rows}, digits=6)


if __name__ == "__main__":
    main()
