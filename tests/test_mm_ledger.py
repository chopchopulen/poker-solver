"""P&L identity: a ledger that sees only fills (side, price) and the final value V must agree with the
game's reported payoff on every possible path, not a sample."""
from itertools import product

import pytest

from games.market_making import MarketMakingGame, MMConfig


@pytest.mark.parametrize("rounds", [1, 2])
def test_cash_plus_inventory_at_fair_value_equals_reported_pnl(rounds):
    mids, spreads = (6, 9), (1, 4)
    g = MarketMakingGame(MMConfig(deck_size=5, mids=mids, spreads=spreads, rounds=rounds))
    prices = [(m - s / 2, m + s / 2) for m in mids for s in spreads]
    n = 0
    for cards, _ in g.chance_outcomes(g.initial_state()):
        fair = cards[0] + cards[1] + cards[2]
        for path in product(range(len(prices)), "bsp", repeat=rounds):
            state = g.next_state(g.next_state(g.initial_state(), cards), False)
            cash = inventory = 0
            for q, a in zip(path[::2], path[1::2]):
                bid, ask = prices[q]
                if a == "b":    # taker buys: maker is paid the ask and is short one more unit
                    cash, inventory = cash + ask, inventory - 1
                elif a == "s":  # taker sells: maker pays the bid and is long one more unit
                    cash, inventory = cash - bid, inventory + 1
                state = g.next_state(g.next_state(state, q), a)
            assert g.is_terminal(state)
            assert cash + inventory * fair == pytest.approx(g.utility(state, 0), abs=1e-12)
            assert g.utility(state, 0) == -g.utility(state, 1)
            n += 1
    assert n == 60 * 12 ** rounds
