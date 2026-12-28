"""Helpers used by the experiments, checked on inputs small enough to solve by hand."""
import numpy as np
import pytest

from experiments.common import clean, mean_se
from experiments.mm_matches import MAKER_FILE, adaptive_sides, decompose, fair_value_maker, load_maker, simulate
from experiments.pushfold_ranges import gaps, in_range, parse_intervals, top_of


def test_mean_se_by_hand():
    r = mean_se([1, 2, 3, 4])  # sample sd = sqrt(5/3)
    assert r["mean"] == 2.5 and r["se"] == pytest.approx((5 / 3) ** 0.5 / 2) and r["n"] == 4


def test_results_refuse_nan():
    with pytest.raises(ValueError):
        clean({"x": float("nan")})


def test_intervals_and_membership():
    iv = parse_intervals("0-2.4;3.8-12.9")
    assert iv == [(0, 2.4), (3.8, 12.9)]
    assert [in_range(iv, s) for s in (2, 3, 3.8, 12.9, 13)] == [True, False, True, True, False]
    assert in_range(parse_intervals("0-20+"), 20) and top_of(iv) == 12.9 and top_of(parse_intervals("0-20+")) == 20


def test_gaps_finds_stacks_where_range_tightens_as_stack_shrinks():
    grid = [1, 2, 3, 4, 5, 6]
    assert gaps(grid, [1, 1, 1, 1, 0, 0]) == []             # normal: played when short, dropped when deep
    assert gaps(grid, [1, 1, 0, 0, 1, 0]) == [(3, 4)]       # dropped at 3-4 although played at 5
    assert gaps(grid, [0, 0, 1, 0, 1, 1]) == [(1, 2), (4, 4)]


def test_pnl_parts_add_up_by_hand():
    # maker card 5 of 1..10: fair = 5 + 2 * 50/9 (mean of two other cards). Quote mid 17, spread 4, V = 20.
    fair = 5 + 2 * 50 / 9
    d = decompose(np.array([1, -1, 0]), 17.0, 4.0, 20.0, fair)
    assert d["pnl"] == pytest.approx([19 - 20, 20 - 15, 0])
    assert d["half_spread"] == pytest.approx([2, 2, 0])
    assert d["adverse"] == pytest.approx([20 - fair, -(20 - fair), 0])
    assert d["half_spread"] + d["shading"] - d["adverse"] == pytest.approx(d["pnl"])


@pytest.mark.parametrize("maker", [load_maker(MAKER_FILE), fair_value_maker()])
@pytest.mark.parametrize("taker", ["random", "informed", "insider"])
def test_simulated_edge_matches_exact_ev(maker, taker):
    r = simulate(maker, taker, seed=123, rounds=200_000)
    se = r["pnl"].std(ddof=1) / 200_000 ** 0.5
    assert abs(r["pnl"].mean() - r["exact_ev"]) < 4 * se


def test_random_taker_pays_exactly_two_thirds_of_half_spread():
    # Fair-value maker always quotes spread 4: a coin-flipping taker trades 2/3 of the time and pays 2.
    assert simulate(fair_value_maker(), "random", seed=1, rounds=10)["exact_ev"] == pytest.approx(4 / 3)


def test_adaptive_taker_learns_what_a_quote_reveals():
    # Quote 11 (mid 17, spread 4) always comes with V = 25, far above what a taker holding a 5 expects (16.1).
    # It must start by passing (no evidence, edge under the half-spread) and end by buying.
    n = 200
    d = adaptive_sides(np.full(n, 11), np.full(n, 5), np.full(n, 25))
    assert d[0] == 0 and (d[-50:] == 1).all()


def test_played_stretches():
    from experiments.pushfold_ranges import stretches
    assert stretches([1, 2, 3, 4, 5], [1, 1, 0, 1, 0]) == [(1, 2), (4, 4)]
    assert stretches([1, 2], [0, 0]) == []
