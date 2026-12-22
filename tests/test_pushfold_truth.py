"""Push/fold vs a linear program built from the payoff table, plus shape checks on the saved ranges."""
import csv

import numpy as np
import pytest

from oracle.pushfold import solve_pushfold
from solvers.pushfold import ev_sb, exploitability, solve

D = np.load("analysis/pushfold_equity.npz")
EQ, W, LABELS = D["eq"], D["w"], [str(x) for x in D["labels"]]
RANGES = {}
for _r in csv.DictReader(open("analysis/pushfold_ranges.csv")):
    RANGES[int(_r["stack"]), _r["hand"]] = float(_r["shove"]), float(_r["call"])


def test_lp_on_a_game_solved_by_hand():
    # One class, coin-flip equity, S = 10: a called shove is worth 0, an uncalled one +1, folding -0.5.
    # BB calls (0 beats losing 1), SB shoves (0 beats -0.5): value 0.
    v, shove, call = solve_pushfold(np.array([[0.5]]), np.array([[1.0]]), 10)
    assert v == pytest.approx(0) and shove[0] == pytest.approx(1) and call[0] == pytest.approx(1)


@pytest.mark.parametrize("stack", [5, 10, 20])
def test_cfr_value_matches_lp(stack):
    s, c, _ = solve(EQ, W, stack, iters=1000)
    e = exploitability(EQ, W, stack, s, c)
    v, _, _ = solve_pushfold(EQ, W, stack)
    assert e < 1e-4 and abs(ev_sb(EQ, W, stack, s, c) - v) <= 2 * e + 1e-8


def test_aces_always_shove_and_always_call():
    for stack in range(1, 21):
        assert RANGES[stack, "AA"] == pytest.approx((1, 1), abs=1e-6)


def test_saved_ranges_are_probabilities_for_every_hand_and_stack():
    assert set(RANGES) == {(s, h) for s in range(1, 21) for h in LABELS}
    assert all(0 <= p <= 1 for pair in RANGES.values() for p in pair)
