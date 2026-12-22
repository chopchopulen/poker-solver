"""E8. Vanilla CFR on Kuhn, one iteration at a time: what the "How CFR works" page steps through."""
import numpy as np

from eval.exploitability import exploitability
from eval.game_value import game_value
from experiments.common import save
from games.kuhn import KuhnPoker
from solvers.cfr import CFR


def main():
    g, s = KuhnPoker(), CFR(KuhnPoker())
    steps = sorted(set(range(1, 61)) | set(np.logspace(np.log10(60), 4, 40).round().astype(int).tolist()))
    keys, frames, done = None, [], 0
    for t in steps:
        s.train(t - done)
        done = t
        avg = s.average_strategy()
        keys = keys or sorted(avg, key=lambda k: (len(k) % 2 == 0, len(k), k))
        assert all(s.actions[k] == ["p", "b"] for k in keys)
        frames.append({"t": t, "regret": [s.regret[k].copy() for k in keys], "next_bet": [s._strategy(k, 2)[1] for k in keys],
                       "avg_bet": [avg[k]["b"] for k in keys], "value": game_value(g, [avg, avg]),
                       "expl": exploitability(g, [avg, avg])})
    save("kuhn_trace", [], "Deterministic. regret = cumulative counterfactual regret [pass, bet] after iteration t; "
         "next_bet = bet/call probability the next iteration will use; avg_bet = average strategy so far.",
         {"exact_value": -1 / 18, "infosets": keys, "frames": frames}, digits=6)


if __name__ == "__main__":
    main()
