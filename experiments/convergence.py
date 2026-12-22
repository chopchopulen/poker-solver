"""E2. Exploitability against iterations, tree nodes visited, and seconds.

Nodes visited is the cost to compare: it does not depend on the machine or its load. Seconds are context only.
Slope: least squares on log-log axes over the last factor of 10 in iterations (window fixed in PLAN.md)."""
import time

import numpy as np

from eval.exploitability import exploitability
from experiments.common import mean_se, parallel, save
from games.kuhn import KuhnPoker
from games.leduc import LeducPoker
from games.market_making import MarketMakingGame
from solvers import pushfold
from solvers.cfr import CFR
from solvers.cfr_plus import CFRPlus
from solvers.mccfr import MCCFR

SEEDS = list(range(10))
GAMES = {"kuhn": KuhnPoker, "leduc": LeducPoker, "mm": MarketMakingGame}
RUNS = [("kuhn", "cfr", 100_000, 31), ("kuhn", "cfr_plus", 30_000, 28), ("leduc", "cfr", 3000, 22),
        ("leduc", "cfr_plus", 1500, 20), ("mm", "cfr", 1000, 16), ("mm", "cfr_plus", 500, 14)]
SAMPLED = [("kuhn", 100_000, 16), ("leduc", 300_000, 16)]
TARGETS = (1e-2, 1e-3)


def counted(cls):
    class Counted(cls):
        nodes = 0

        def is_terminal(self, state):  # every solver calls this exactly once per node it visits
            self.nodes += 1
            return super().is_terminal(state)

        def is_chance(self, state):  # the market-making game asks is_terminal again in here; that is not a new node
            n = self.nodes
            out = super().is_chance(state)
            self.nodes = n
            return out
    return Counted()


def checkpoints(n, k):
    return sorted(set(np.logspace(0, np.log10(n), k).round().astype(int).tolist()))


def slope(iters, expl):
    x, y = np.array(iters, float), np.array(expl)
    m = x >= x[-1] / 10
    return float(np.polyfit(np.log(x[m]), np.log(y[m]), 1)[0])


def run(game, solver, iters, k, seed=None):
    g, plain = counted(GAMES[game]), GAMES[game]()
    s = {"cfr": CFR, "cfr_plus": CFRPlus}[solver](g) if seed is None else MCCFR(g, seed)
    g.nodes, done, secs, out = 0, 0, 0.0, {"iters": [], "nodes": [], "seconds": [], "expl": []}
    for t in checkpoints(iters, k):
        t0 = time.perf_counter()
        s.train(t - done)
        secs, done = secs + time.perf_counter() - t0, t
        for key, v in (("iters", t), ("nodes", g.nodes), ("seconds", round(secs, 4)),
                       ("expl", exploitability(plain, [s.average_strategy()] * 2))):
            out[key].append(v)
    return {**out, "slope": slope(out["iters"], out["expl"])}


def pushfold_run(stack):
    d = np.load("analysis/pushfold_equity.npz")
    pts = [(t, pushfold.exploitability(d["eq"], d["w"], stack, *pushfold.solve(d["eq"], d["w"], stack, iters=t)[:2]))
           for t in checkpoints(3000, 16)]
    it, ex = [p[0] for p in pts], [p[1] for p in pts]
    return {"iters": it, "expl": ex, "slope": slope(it, ex)}


def first_below(solver):
    """First iteration (in steps of 10) at which Kuhn exploitability is under each target, with nodes used."""
    g, plain, out = counted(KuhnPoker), KuhnPoker(), {}
    s = {"cfr": CFR, "cfr_plus": CFRPlus}[solver](g)
    t = 0
    for target in TARGETS:
        while exploitability(plain, [s.average_strategy()] * 2) >= target if t else True:
            s.train(10)
            t += 10
        out[f"{target:g}"] = {"iters": t, "nodes": g.nodes}
    return out


def main():
    jobs = [r + (None,) for r in RUNS] + [(g, "mccfr", n, k, s) for g, n, k in SAMPLED for s in SEEDS]
    order = sorted(range(len(jobs)), key=lambda i: jobs[i][4] is not None)  # long full-tree runs first
    res = dict(zip(order, parallel(run, [jobs[i] for i in order])))
    data = {g: {} for g in GAMES}
    for i, (g, solver, *_rest) in enumerate(jobs[:len(RUNS)]):
        data[g][solver] = res[i]
    i = len(RUNS)
    for g, _, _ in SAMPLED:
        rs = [res[i + j] for j in range(len(SEEDS))]
        i += len(SEEDS)
        stats = [mean_se([r["expl"][j] for r in rs]) for j in range(len(rs[0]["iters"]))]
        data[g]["mccfr"] = {"iters": rs[0]["iters"], "nodes": np.mean([r["nodes"] for r in rs], axis=0),
                            "seconds": np.mean([r["seconds"] for r in rs], axis=0),
                            "expl": [x["mean"] for x in stats], "se": [x["se"] for x in stats],
                            "per_seed": [r["expl"] for r in rs], "slope": mean_se([r["slope"] for r in rs])}
    data["pushfold"] = dict(zip(("5", "10", "20"), parallel(pushfold_run, [(5,), (10,), (20,)])))
    hit = dict(zip(("cfr", "cfr_plus"), parallel(first_below, [("cfr",), ("cfr_plus",)])))
    data["kuhn_targets"] = {t: {**{s: hit[s][t] for s in hit},
                                "iter_ratio": hit["cfr"][t]["iters"] / hit["cfr_plus"][t]["iters"],
                                "node_ratio": hit["cfr"][t]["nodes"] / hit["cfr_plus"][t]["nodes"]}
                            for t in hit["cfr"]}
    save("convergence", SEEDS, "Seeds apply to MCCFR only; CFR and CFR+ are deterministic. Exploitability in chips "
         "per hand (big blinds for push/fold). Seconds depend on machine load.", data, digits=6)


if __name__ == "__main__":
    main()
