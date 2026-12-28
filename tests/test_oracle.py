"""The oracle must itself be right before it can judge anything. Every expected value here is solved by hand."""
import pytest

from oracle.rules import kuhn_outcomes, leduc_outcomes, market_making_outcomes
from oracle.sequence_form import SequenceGame

PENNIES = [(1.0, (("A", x),), (("B", y),), 1.0 if x == y else -1.0) for x in "HT" for y in "HT"]


def test_matching_pennies_value_and_mix():
    v, s0, s1 = SequenceGame(PENNIES).solve()
    assert v == pytest.approx(0, abs=1e-9)
    assert s0["A"]["H"] == pytest.approx(0.5, abs=1e-9) and s1["B"]["H"] == pytest.approx(0.5, abs=1e-9)


def test_two_by_two_without_saddle_point():
    # [[3, 1], [0, 2]]: row mixes p with 3p = p + 2(1-p) -> p = 1/2, value 3/2
    M = [[3.0, 1.0], [0.0, 2.0]]
    v, s0, s1 = SequenceGame([(1.0, (("A", i),), (("B", j),), M[i][j]) for i in (0, 1) for j in (0, 1)]).solve()
    assert v == pytest.approx(1.5) and s0["A"][0] == pytest.approx(0.5) and s1["B"][0] == pytest.approx(0.25)


def test_best_response_by_hand():
    g = SequenceGame(PENNIES)
    # B plays heads 70%: A answers heads for .7 - .3. A plays heads 70%: B answers tails for the same.
    assert g.best_response_value(0, {"B": {"H": 0.7, "T": 0.3}}) == pytest.approx(0.4)
    assert g.best_response_value(1, {"A": {"H": 0.7, "T": 0.3}}) == pytest.approx(0.4)


def test_best_response_cannot_peek():
    # Nature picks X or Y; player 0 guesses without seeing it. Peeking would score 1; the honest best is 0.6.
    out = [(p, (("guess", a),), (), 1.0 if a == w else 0.0) for w, p in (("X", 0.6), ("Y", 0.4)) for a in "XY"]
    assert SequenceGame(out).best_response_value(0, {}) == pytest.approx(0.6)


def test_kuhn_value_is_minus_one_eighteenth():
    assert SequenceGame(kuhn_outcomes()).solve()[0] == pytest.approx(-1 / 18, abs=1e-9)


@pytest.mark.parametrize("outcomes,n0,n1", [(kuhn_outcomes, 6, 6), (leduc_outcomes, 144, 144)])
def test_infoset_counts(outcomes, n0, n1):
    # Leduc, per player: 3 ranks x 3 round-1 decision points + 9 (rank, board) x 5 round-1 endings x 3 points = 144
    g = SequenceGame(outcomes())
    assert (len(g.infosets[0]), len(g.infosets[1])) == (n0, n1)


def test_market_making_blind_taker_value():
    # One mid at the mean of V (3 cards of 1..3 always sum to 6), spread 2: taker loses 1 on any trade so
    # passes; the noise trader trades 2/3 of the time and pays 1. Value = noise * 2/3.
    out = market_making_outcomes(deck=3, mids=(6,), spreads=(2,), sees=0, noise=0.25, rounds=1)
    assert SequenceGame(out).solve()[0] == pytest.approx(0.25 * 2 / 3)
