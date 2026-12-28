"""Heads-up push/fold as one linear program, written from the payoff table rather than solvers/pushfold.py."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import bmat, csr_matrix, eye


def solve_pushfold(eq, w, stack):
    """(SB value in BB per hand, shove probs, call probs). eq[i, j]: SB class i's equity vs BB class j."""
    n = len(eq)
    p = w / w.sum()                           # chance of each (SB class, BB class) deal
    called = p * stack * (2 * eq - 1)         # SB's payoff, times deal probability, if BB calls
    stolen = p                                # +1 if BB folds
    p_sb = p.sum(axis=1)
    # Variables: shove s in [0,1]^n, and t[j] = what SB gets from BB class j, at most either BB option.
    # SB total = sum_j t[j] - 0.5 * sum_i p_sb[i] (1 - s[i]).
    cost = np.concatenate([-0.5 * p_sb, -np.ones(n)])
    I = eye(n)
    r = linprog(cost, A_ub=bmat([[csr_matrix(-called.T), I], [csr_matrix(-stolen.T), I]]).tocsr(),
                b_ub=np.zeros(2 * n), bounds=[(0, 1)] * n + [(None, None)] * n, method="highs")
    if r.status != 0:
        raise RuntimeError(r.message)
    call = -r.ineqlin.marginals[:n]           # dual weight on "BB calls" is BB's calling probability
    return -r.fun - 0.5, r.x[:n], call
