"""E7. Why the maker quotes the way it does. Exact answers from linear programs, no sampling.

spread_grid: allow ever wider spreads. Is anything gained by having the narrower ones available?
signalling:  what each quoting rule is worth when the taker knows the rule and best-responds.
second_quote: two rounds. What is it worth to the maker to see the first fill before quoting again?"""
import csv

import numpy as np

from experiments.common import parallel, save
from experiments.mm_matches import CFG, MAKER_FILE, MID, Q, SPREAD, fair_value_maker, load_maker
from oracle.rules import market_making_outcomes
from oracle.sequence_form import SequenceGame

WIDEST = (1, 2, 4, 8, 12, 16)
# Two-round settings. The first is the repo's original (scripts/mm_2round.py). The others tighten the spread cap, or use
# the ten-card deck of the one-round game, so that informed takers have a reason to trade. All are reported.
TWO = [dict(deck=6, mids=(8, 11, 14), spreads=(2, 4)), dict(deck=6, mids=(8, 11, 14), spreads=(1, 2)),
       dict(deck=6, mids=(8, 11, 14), spreads=(1,)), dict(deck=10, mids=CFG.mids, spreads=(4,)),
       dict(deck=10, mids=CFG.mids, spreads=(2,))]


def value(kw):
    return SequenceGame(market_making_outcomes(**kw)).solve()[0]


def main():
    base = dict(deck=CFG.deck_size, mids=CFG.mids, noise=CFG.noise_prob, rounds=1)
    grids = [(sees, w) for sees in (0, 1, 2) for w in WIDEST]
    two = [(kw, f) for kw in TWO for f in (True, False)]
    jobs = ([({**base, "sees": s, "spreads": tuple(x for x in WIDEST if x <= w)},) for s, w in grids]
            + [({**base, "sees": s, "spreads": (w,)},) for s, w in grids]
            + [({**kw, "sees": 1, "rounds": 2, "noise": CFG.noise_prob, "second_quote_sees_fill": f},) for kw, f in two])
    v = parallel(value, jobs)
    k = len(grids)
    spread = [{"taker_sees": s, "widest": w, "value_full_grid": v[i], "value_widest_only": v[k + i],
               "gain_from_narrower": round(v[i] - v[k + i], 12) + 0.0} for i, (s, w) in enumerate(grids)]
    second = []
    for i in range(0, len(two), 2):
        kw, on, off = two[i][0], v[2 * k + i], v[2 * k + i + 1]
        # What two rounds of noise flow alone would pay at the widest spread. Equal to the value: informed never profits.
        noise_only = 2 * CFG.noise_prob * (2 / 3) * max(kw["spreads"]) / 2
        second.append({**kw, "value_with_update": on, "value_without_update": off, "gain": round(on - off, 12) + 0.0,  # LP rounding error is not a gain
                      
                       "noise_revenue": noise_only, "informed_take": noise_only - on})

    game = SequenceGame(market_making_outcomes(**base, sees=CFG.taker_sees, spreads=CFG.spreads))
    middle = np.zeros((10, len(Q)))
    middle[:, np.argmin(np.abs(MID - 16.5) + 100 * (SPREAD != SPREAD.max()))] = 1  # 16.5 = E[V] knowing nothing
    best = game.solve()[0]
    signalling = {"game_value": best}
    for name, P in (("equilibrium", load_maker(MAKER_FILE)), ("fair_value", fair_value_maker()), ("same_quote", middle)):
        worst = -game.best_response_value(1, {f"M{c + 1}": dict(enumerate(P[c])) for c in range(10)})
        signalling[name] = {"worst_case_ev": worst, "loss_vs_game_value": best - worst}

    with open("analysis/mm_game_2round.csv") as f:
        rows = [{k_: float(x) for k_, x in r.items()} for r in csv.DictReader(f)]
    skew = [{"card": int(r["mm_card"]), "first_mid": r["r1_mid"], "mid_after_buy": r["r2_mid_buy"],
             "mid_after_sell": r["r2_mid_sell"], "skew": r["r2_mid_buy"] - r["r2_mid_sell"]} for r in rows]
    save("mm_structure", [], "Deterministic. Exact LP values, except second_quote.skew, which describes the CFR+ "
         "strategy in analysis/mm_game_2round.csv (python scripts/mm_2round.py).",
         {"noise": CFG.noise_prob, "spread_grid": spread, "spread_cases": len(spread), "max_gain_from_narrower": max(r["gain_from_narrower"] for r in spread),
          "signalling": signalling, "second_quote": {"values": second, "skew": skew,
                                                     "mean_skew": float(np.mean([s["skew"] for s in skew]))}}, digits=8)


if __name__ == "__main__":
    main()
