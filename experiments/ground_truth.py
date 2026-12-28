"""E1. CFR+ against the exact linear-programming value, for every game."""
import numpy as np

from eval.exploitability import exploitability
from eval.game_value import game_value
from experiments.common import parallel, save
from games.kuhn import KuhnPoker
from games.leduc import LeducPoker
from games.market_making import MarketMakingGame, MMConfig
from oracle.pushfold import solve_pushfold
from oracle.rules import kuhn_outcomes, leduc_outcomes, market_making_outcomes
from oracle.sequence_form import SequenceGame
from solvers import pushfold
from solvers.cfr_plus import CFRPlus

ONE, TWO = MMConfig(), MMConfig(deck_size=6, mids=(8, 11, 14), spreads=(2, 4), rounds=2)


def mm(c):
    return market_making_outcomes(c.deck_size, c.mids, c.spreads, c.taker_sees, c.noise_prob, c.rounds)


GAMES = {
    "kuhn": ("Kuhn poker", KuhnPoker, kuhn_outcomes, 10000),
    "leduc": ("Leduc poker", LeducPoker, leduc_outcomes, 1500),
    "mm_1round": ("Market making, 1 round", lambda: MarketMakingGame(ONE), lambda: mm(ONE), 400),
    "mm_2round": ("Market making, 2 rounds", lambda: MarketMakingGame(TWO), lambda: mm(TWO), 250),
}


def tree_job(key):
    name, make, outcomes, iters = GAMES[key]
    g, oracle = make(), SequenceGame(outcomes())
    s = CFRPlus(g)
    s.train(iters)
    prof = [s.average_strategy()] * 2
    lp, cfr = oracle.solve()[0], game_value(g, prof)
    br = [oracle.best_response_value(p, prof[0]) for p in (0, 1)]
    return key, {"name": name, "iters": iters, "infosets": sum(len(i) for i in oracle.infosets), "lp_value": lp,
                 "cfr_value": cfr, "abs_diff": abs(lp - cfr), "exploitability_repo": exploitability(g, prof),
                 "exploitability_oracle": (br[0] + br[1]) / 2}


def pushfold_job(stack):
    d = np.load("analysis/pushfold_equity.npz")
    s, c, _ = pushfold.solve(d["eq"], d["w"], stack, iters=2000)
    lp, cfr = solve_pushfold(d["eq"], d["w"], stack)[0], pushfold.ev_sb(d["eq"], d["w"], stack, s, c)
    return {"stack": stack, "lp_value": lp, "cfr_value": cfr, "abs_diff": abs(lp - cfr),
            "exploitability": pushfold.exploitability(d["eq"], d["w"], stack, s, c)}


def main():
    trees, pf = dict(parallel(tree_job, [(k,) for k in GAMES])), parallel(pushfold_job, [(s,) for s in range(1, 21)])
    save("ground_truth", [], "Deterministic. Values are to player 0 (first player, maker, or small blind).",
         {"kuhn_exact": -1 / 18, "games": trees, "pushfold": pf,
          "pushfold_max_abs_diff": max(r["abs_diff"] for r in pf),
          "pushfold_max_exploitability": max(r["exploitability"] for r in pf)})


if __name__ == "__main__":
    main()
