"""Solvers and best response vs an LP oracle that shares no code with games/, solvers/ or eval/."""
import numpy as np
import pytest

from eval.best_response import best_response_value
from eval.exploitability import exploitability
from eval.game_value import game_value
from games.kuhn import KuhnPoker
from games.leduc import LeducPoker
from games.market_making import MarketMakingGame, MMConfig
from oracle.rules import kuhn_outcomes, leduc_outcomes, market_making_outcomes
from oracle.sequence_form import SequenceGame
from solvers.cfr import CFR
from solvers.cfr_plus import CFRPlus
from solvers.mccfr import MCCFR
from tests.test_equilibrium_agent import decision_states

MM1 = dict(deck_size=6, mids=(8, 11, 14), spreads=(2, 4), taker_sees=1, noise_prob=0.25, rounds=1)
MM2 = dict(deck_size=4, mids=(6, 9), spreads=(2, 4), taker_sees=1, noise_prob=0.25, rounds=2)


def mm_outcomes(c):
    return market_making_outcomes(c["deck_size"], c["mids"], c["spreads"], c["taker_sees"], c["noise_prob"], c["rounds"])


CASES = {
    "kuhn": (KuhnPoker, kuhn_outcomes, 1000),
    "leduc": (LeducPoker, leduc_outcomes, 150),
    "mm_1round": (lambda: MarketMakingGame(MMConfig(**MM1)), lambda: mm_outcomes(MM1), 150),
    "mm_2round": (lambda: MarketMakingGame(MMConfig(**MM2)), lambda: mm_outcomes(MM2), 100),
}


@pytest.fixture(scope="module", params=CASES)
def case(request):
    make, outcomes, iters = CASES[request.param]
    g = make()
    s = CFRPlus(g)
    s.train(iters)
    return g, SequenceGame(outcomes()), s.average_strategy()


def legal_by_key(g):
    return {g.infoset_key(s, g.current_player(s)): (g.current_player(s), list(g.legal_actions(s)))
            for s in decision_states(g)}


def test_same_infosets_and_actions_as_oracle(case):
    g, oracle, _ = case
    ours = [{}, {}]
    for k, (p, acts) in legal_by_key(g).items():
        ours[p][k] = set(acts)
    assert ours == [{k: set(a) for k, a in oracle.infosets[p].items()} for p in (0, 1)]


def test_cfr_plus_value_matches_lp(case):
    g, oracle, avg = case
    v_star = oracle.solve()[0]
    e = exploitability(g, [avg, avg])
    # |v - v*| can be at most the sum of both players' best-response gains = 2 * exploitability
    assert abs(game_value(g, [avg, avg]) - v_star) <= 2 * e + 1e-8
    assert e < 0.02


def test_best_response_matches_lp_on_equilibrium_uniform_and_random(case):
    g, oracle, avg = case
    legal, rng = legal_by_key(g), np.random.default_rng(11)
    uniform = {k: {a: 1 / len(acts) for a in acts} for k, (_, acts) in legal.items()}
    rand = {k: dict(zip(acts, rng.dirichlet(np.ones(len(acts))))) for k, (_, acts) in legal.items()}
    for prof in (avg, uniform, rand):
        for p in (0, 1):
            assert best_response_value(g, [prof, prof], p) == pytest.approx(
                oracle.best_response_value(p, prof), abs=1e-7)


@pytest.mark.parametrize("solver,iters", [(CFR, 15), (CFRPlus, 15), (MCCFR, 200)])
@pytest.mark.parametrize("name", CASES)
def test_every_infoset_holds_a_distribution(name, solver, iters):
    g = CASES[name][0]()
    s = solver(g)
    s.train(iters)
    avg, legal = s.average_strategy(), legal_by_key(g)
    assert set(avg) == set(legal)
    for k, d in avg.items():
        assert set(d) == set(legal[k][1])
        assert all(0 <= p <= 1 for p in d.values()) and sum(d.values()) == pytest.approx(1, abs=1e-12)
