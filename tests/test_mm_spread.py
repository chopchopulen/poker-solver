"""Why the maker always quotes the widest spread (AUDIT A7).

At a fixed mid, widen the spread by d. A noise trader pays d/2 more per trade. An informed taker's best
option max(E[V] - ask, bid - E[V], 0) can only fall. So whatever the taker knows about the maker's card, the
maker's payoff against a best-responding taker can only rise. This checks the claim quote by quote."""
from itertools import permutations

import numpy as np
import pytest


@pytest.mark.parametrize("sees", [0, 1, 2])
def test_wider_spread_never_hurts_against_best_responding_taker(sees):
    rng = np.random.default_rng(3)
    deals = list(permutations(range(1, 8), 3))
    for _ in range(25):
        belief = rng.dirichlet(np.ones(7))  # P(maker card | quote): any signalling pattern
        mid, noise = rng.uniform(6, 18), rng.uniform(0, 1)
        prev = -np.inf
        for spread in (0.5, 1, 2, 4, 8, 16):
            groups = {}
            for m, t, h in deals:
                key = (t, h)[:sees]
                groups.setdefault(key, []).append((belief[m - 1], m + t + h))
            total = sum(w for g in groups.values() for w, _ in g)
            informed = 0.0
            for g in groups.values():
                buy = sum(w * (v - mid - spread / 2) for w, v in g)
                sell = sum(w * (mid - spread / 2 - v) for w, v in g)
                informed -= max(buy, sell, 0) / total
            maker = (1 - noise) * informed + noise * (2 / 3) * spread / 2
            assert maker >= prev - 1e-12
            prev = maker
