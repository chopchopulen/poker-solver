"""Exact solution of a finite two-player zero-sum game with perfect recall, by linear programming.

Input: every way the game can end, as (chance_prob, seq0, seq1, payoff_to_player_0). seq_i is the tuple of
(infoset, action) pairs player i chose on the way there.

Sequence form (von Stengel 1996): instead of a probability per action, use the "realization weight" x[s] =
product of player i's own action probabilities along sequence s. Weights are linear: x[empty] = 1, and the
weights of an infoset's actions sum to the weight of the sequence leading into it (E x = e). The payoff is
x' A y, so for fixed x the opponent's best reply is itself an LP, and LP duality turns max-min into one LP.
No regrets, no iterations, no tree recursion, so nothing in common with CFR.
"""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, vstack


class SequenceGame:
    def __init__(self, outcomes):
        self.index = [{(): 0}, {(): 0}]   # own sequence -> column
        self.infosets = [{}, {}]          # infoset -> {action: column}
        self.parent = [{}, {}]            # infoset -> column of the sequence leading into it
        cells = {}
        for prob, s0, s1, u in outcomes:
            key = self._add(0, tuple(s0)), self._add(1, tuple(s1))
            cells[key] = cells.get(key, 0.0) + prob * u
        r, c = zip(*cells)
        self.A = csr_matrix((list(cells.values()), (r, c)), shape=(len(self.index[0]), len(self.index[1])))
        self.E = [self._constraints(p) for p in (0, 1)]

    def _add(self, p, seq):
        if seq in self.index[p]:
            return self.index[p][seq]
        up = self._add(p, seq[:-1])
        info, action = seq[-1]
        if self.parent[p].setdefault(info, up) != up:
            raise ValueError(f"imperfect recall at infoset {info!r}")
        col = self.index[p][seq] = len(self.index[p])
        self.infosets[p].setdefault(info, {})[action] = col
        return col

    def _constraints(self, p):
        rows, cols, vals = [0], [0], [1.0]
        for i, (info, acts) in enumerate(self.infosets[p].items(), start=1):
            for col, v in [(self.parent[p][info], -1.0)] + [(c, 1.0) for c in acts.values()]:
                rows.append(i), cols.append(col), vals.append(v)
        return csr_matrix((vals, (rows, cols)), shape=(len(self.infosets[p]) + 1, len(self.index[p])))

    def _rhs(self, p):
        e = np.zeros(self.E[p].shape[0])
        e[0] = 1.0
        return e

    def _behavior(self, p, x):
        out = {}
        for info, acts in self.infosets[p].items():
            w = np.maximum([x[c] for c in acts.values()], 0.0)
            w = w / w.sum() if w.sum() > 1e-12 else np.full(len(w), 1 / len(w))
            out[info] = dict(zip(acts, w))
        return out

    def solve(self):
        """(value to player 0, strategy 0, strategy 1). Strategies may be any of several equilibria."""
        n0, m1 = self.A.shape[0], self.E[1].shape[0]
        # variables (x, q): maximise q[0] subject to E1' q <= A' x, E0 x = e, x >= 0
        cost = np.zeros(n0 + m1)
        cost[n0] = -1.0
        r = linprog(cost, A_ub=hstack([-self.A.T, self.E[1].T]).tocsr(), b_ub=np.zeros(self.A.shape[1]),
                    A_eq=hstack([self.E[0], csr_matrix((self.E[0].shape[0], m1))]).tocsr(), b_eq=self._rhs(0),
                    bounds=[(0, None)] * n0 + [(None, None)] * m1, method="highs")
        if r.status != 0:
            raise RuntimeError(r.message)
        return -r.fun, self._behavior(0, r.x[:n0]), self._behavior(1, -r.ineqlin.marginals)

    def weights(self, p, strategy):
        """Realization weights of a behavioural strategy {infoset: {action: prob}}."""
        x = np.empty(len(self.index[p]))
        for seq, col in self.index[p].items():  # a sequence is always added after its parent
            x[col] = 1.0 if not seq else x[self.index[p][seq[:-1]]] * strategy[seq[-1][0]][seq[-1][1]]
        return x

    def best_response_value(self, p, opp_strategy):
        """Most player p can get, on average, against a fixed opponent."""
        y = self.weights(1 - p, opp_strategy)
        gain = self.A @ y if p == 0 else -(self.A.T @ y)
        r = linprog(-gain, A_eq=self.E[p], b_eq=self._rhs(p), bounds=(0, None), method="highs")
        if r.status != 0:
            raise RuntimeError(r.message)
        return -r.fun
