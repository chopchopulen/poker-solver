"""E6. Our maker, and a maker who simply quotes fair value, against four kinds of taker. 20 seeds.

Takers (no noise flow here: each match is purely one opponent):
  random    buys, sells or passes with probability 1/3 each
  informed  knows its own card and the maker's quoting policy; plays the exact best response
  insider   also sees the hidden card, which our maker was not solved against; exact best response
  adaptive  knows its own card but nothing about the maker; learns from the revealed V what each quote implies

Every fill's P&L splits exactly into three parts (d = +1 when the taker buys, -1 when it sells;
F = E[V | maker's card]):  pnl = spread/2 + d (mid - F) - d (V - F)
                                 half-spread  quote shading  adverse selection"""
import csv
from itertools import permutations

import numpy as np

from experiments.common import mean_se, parallel, save
from games.market_making import MMConfig

CFG, N = MMConfig(), 10
MAKER_FILE = "analysis/mm_game_strategy.csv"
DEALS = np.array(list(permutations(range(1, N + 1), 3)))
Q = [(m, s) for m in CFG.mids for s in CFG.spreads]
MID, SPREAD = np.array([q[0] for q in Q], float), np.array([q[1] for q in Q], float)
FAIR = np.array([c + 2 * (55 - c) / 9 for c in range(1, N + 1)])  # own card + two draws from the other nine
SEEDS, ROUNDS, BLOCK, PRIOR = list(range(20)), 5000, 250, 10
TAKERS = ("random", "informed", "insider", "adaptive")


def load_maker(path):
    """Quote probabilities [maker card - 1, quote] from the saved CFR+ average strategy."""
    P = np.zeros((N, len(Q)))
    for r in csv.DictReader(open(path)):
        if r["infoset"].startswith("M"):
            P[int(r["infoset"][1:]) - 1, int(r["action"])] = float(r["prob"])
    return P / P.sum(axis=1, keepdims=True)


def fair_value_maker():
    """Grid mid nearest to its own fair value, at the widest spread (the one our maker uses)."""
    P = np.zeros((N, len(Q)))
    for c in range(N):
        P[c, np.argmin(np.abs(MID - FAIR[c]) + 100 * (SPREAD != SPREAD.max()))] = 1
    return P


def best_response(P, see_hidden):
    """Taker's best side (+1 buy, -1 sell, 0 pass) for [quote, own card, hidden card]."""
    ev, wt = np.zeros((len(Q), N + 1, N + 1)), np.zeros((len(Q), N + 1, N + 1))
    for m, t, h in DEALS:
        k = h if see_hidden else 0
        wt[:, t, k] += P[m - 1]
        ev[:, t, k] += P[m - 1] * (m + t + h)
    ev = np.divide(ev, wt, out=np.tile(MID[:, None, None], (1, N + 1, N + 1)), where=wt > 0)
    half = SPREAD[:, None, None] / 2
    side = np.where(ev - MID[:, None, None] > half, 1, np.where(MID[:, None, None] - ev > half, -1, 0))
    return side if see_hidden else np.repeat(side[:, :, :1], N + 1, axis=2)


def exact_ev(P, side):
    """Maker's expected P&L per round, summing over all deals and quotes."""
    m, t, h = DEALS.T
    total = 0.0
    for q in range(len(Q)):
        d = side[q, t, h]
        total += (P[m - 1, q] * (np.abs(d) * SPREAD[q] / 2 - d * (m + t + h - MID[q]))).sum()
    return total / len(DEALS)


def decompose(d, mid, spread, v, fair):
    parts = {"half_spread": np.abs(d) * spread / 2, "shading": d * (mid - fair), "adverse": d * (v - fair)}
    return {**parts, "pnl": np.where(d > 0, mid + spread / 2 - v, np.where(d < 0, v - mid + spread / 2, 0.0))}


def adaptive_sides(q, t, v):
    """For each quote, a running estimate of how far V lands from what the taker's own card predicts."""
    miss, seen, d = np.zeros(len(Q)), np.zeros(len(Q)), np.zeros(len(q), int)
    guess = t + 2 * (55 - t) / 9
    for i in range(len(q)):
        k = q[i]
        edge = guess[i] + miss[k] / (seen[k] + PRIOR) - MID[k]
        d[i] = int(edge > SPREAD[k] / 2) - int(-edge > SPREAD[k] / 2)
        miss[k] += v[i] - guess[i]
        seen[k] += 1
    return d


def simulate(P, taker, seed, rounds=ROUNDS):
    deal_rng, taker_rng = np.random.default_rng([seed, 0]), np.random.default_rng([seed, 1])
    m, t, h = DEALS[deal_rng.integers(len(DEALS), size=rounds)].T
    q = (deal_rng.random(rounds)[:, None] > P.cumsum(axis=1)[m - 1]).sum(axis=1).clip(max=len(Q) - 1)
    v, exact = m + t + h, None
    if taker == "random":
        d, exact = taker_rng.integers(-1, 2, size=rounds), float((P @ SPREAD).mean() / 2 * 2 / 3)
    elif taker == "adaptive":
        d = adaptive_sides(q, t, v)
    else:
        side = best_response(P, taker == "insider")
        d, exact = side[q, t, h], exact_ev(P, side)
    return {"m": m, "t": t, "h": h, "q": q, "d": d, "v": v, "exact_ev": exact,
            **decompose(d, MID[q], SPREAD[q], v, FAIR[m - 1])}


def job(maker, taker, seed):
    r = simulate(load_maker(MAKER_FILE) if maker == "equilibrium" else fair_value_maker(), taker, seed)
    fills = np.abs(r["d"]).sum()
    out = {"pnl": r["pnl"].sum(), "pnl_per_round": r["pnl"].mean(), "fill_rate": fills / ROUNDS,
           "edge_per_trade": r["pnl"].sum() / fills}
    for k in ("half_spread", "shading", "adverse"):
        out[f"{k}_per_trade"] = r[k].sum() / fills
    path = np.concatenate([[0], r["pnl"].cumsum()[ROUNDS // 100 - 1::ROUNDS // 100]])
    return out, path, r["pnl"].reshape(-1, BLOCK).mean(axis=1), r["exact_ev"]


def replay(P, taker, n=60):
    r = simulate(P, taker, 0)
    cash = np.where(r["d"] > 0, MID[r["q"]] + SPREAD[r["q"]] / 2, np.where(r["d"] < 0, SPREAD[r["q"]] / 2 - MID[r["q"]], 0))
    return [{"maker_card": r["m"][i], "taker_card": r["t"][i], "hidden_card": r["h"][i], "fair": FAIR[r["m"][i] - 1],
             "bid": MID[r["q"][i]] - SPREAD[r["q"][i]] / 2, "ask": MID[r["q"][i]] + SPREAD[r["q"][i]] / 2,
             "side": r["d"][i], "v": r["v"][i], "cash": cash[i], "inventory": -r["d"][i], "pnl": r["pnl"][i]}
            for i in range(n)]


def main():
    makers = ("equilibrium", "fair_value")
    jobs = [(m, t, s) for m in makers for t in TAKERS for s in SEEDS]
    res, out, i = parallel(job, jobs), {}, 0
    for m in makers:
        out[m] = {}
        for t in TAKERS:
            block = res[i:i + len(SEEDS)]
            i += len(SEEDS)
            stats = {k: mean_se([b[0][k] for b in block]) for k in block[0][0]}
            exact = block[0][3]
            if exact is not None:
                stats["exact_ev_per_round"] = exact
                stats["z_vs_exact"] = (stats["pnl_per_round"]["mean"] - exact) / stats["pnl_per_round"]["se"]
            curve = [mean_se([b[2][j] for b in block]) for j in range(ROUNDS // BLOCK)]
            out[m][t] = {"stats": stats, "paths": [b[1] for b in block],
                         "curve": {"mean": [c["mean"] for c in curve], "se": [c["se"] for c in curve]}}
    eq = load_maker(MAKER_FILE)
    save("mm_matches", SEEDS, f"{ROUNDS} rounds per seed; the same deals are used for every taker at a given seed. "
         f"Units: points of V. Adaptive taker shrinks its estimate by {PRIOR} pseudo-observations.",
         {"rounds": ROUNDS, "block": BLOCK, "path_round": list(range(0, ROUNDS + 1, ROUNDS // 100)), "makers": out,
          "quotes": {"card": list(range(1, N + 1)), "fair": FAIR, "equilibrium_mid": eq @ MID,
                     "equilibrium_spread": eq @ SPREAD, "fair_value_mid": fair_value_maker() @ MID},
          "replay": {t: replay(eq, t) for t in TAKERS}}, digits=6)


if __name__ == "__main__":
    main()
