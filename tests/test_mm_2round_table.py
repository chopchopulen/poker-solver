"""AUDIT A1: the round-2 table must weight round-1 quotes by how often they are actually followed by that fill."""
import pytest

from games.market_making import MMConfig
from scripts.mm_2round import round2_after

CFG = MMConfig(deck_size=3, mids=(6, 9), spreads=(2,), taker_sees=1, noise_prob=0.5, rounds=2)


def strategy(r1, taker):
    avg = {"M1": r1}
    for q, mid_probs in ((0, {0: 1.0, 1: 0.0}), (1, {0: 0.0, 1: 1.0})):  # after quote q, repeat quote q
        for a in "bsp":
            avg[f"M1|q{q}|{a}"] = mid_probs
        for t in (2, 3):
            avg[f"T{t}|?|q{q}"] = taker[q]
    return avg


PASSIVE = {"b": 0.0, "s": 0.0, "p": 1.0}
BUYER = {"b": 1.0, "s": 0.0, "p": 0.0}


def test_never_made_quote_is_ignored():
    mid, spread = round2_after(strategy({0: 1.0, 1: 0.0}, [PASSIVE, PASSIVE]), CFG, 1, "b")
    assert (mid, spread) == (pytest.approx(6), pytest.approx(2))


def test_quotes_weighted_by_probability_of_the_fill():
    # Quote 0 is bought by noise only: .5/3 = 1/6. Quote 1 also by the informed taker: 1/6 + 1/2 = 2/3.
    # Both quoted half the time, so P(quote 1 | buy) = (2/3) / (5/6) = 4/5 and E[mid] = 6 + 3 * 4/5.
    mid, _ = round2_after(strategy({0: 0.5, 1: 0.5}, [PASSIVE, BUYER]), CFG, 1, "b")
    assert mid == pytest.approx(8.4)
