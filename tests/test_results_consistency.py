"""Results files must make sense on their own terms, not only match the page that displays them."""
import json

import pytest


def load(name):
    return json.load(open(f"results/{name}.json"))


def test_kuhn_trace_next_strategy_follows_from_the_regrets_shown_beside_it():
    for f in load("kuhn_trace")["frames"]:
        for (rp, rb), nxt in zip(f["regret"], f["next_bet"]):
            pos = max(rp, 0) + max(rb, 0)
            assert nxt == pytest.approx(max(rb, 0) / pos if pos > 0 else 0.5, abs=1e-4), f["t"]


def test_first_kuhn_iteration_by_hand():
    # Everyone plays 50/50 at first. Player 1 with the jack: betting wins 1 when player 2 folds and loses 2 when
    # called, so -1/2. Checking loses 1 if player 2 checks; if player 2 bets, folding loses 1 and calling loses 2:
    # -1/2 - (1/2)(3/2) = -5/4. The average is -7/8, so regrets are -3/8 and +3/8, times 1/6 for each of 2 deals.
    d = load("kuhn_trace")
    assert d["frames"][0]["t"] == 1
    assert d["frames"][0]["regret"][d["infosets"].index("0")] == pytest.approx([-1 / 8, 1 / 8], abs=1e-6)


def test_pnl_parts_add_up_to_edge_per_trade():
    for maker in load("mm_matches")["makers"].values():
        for t in maker.values():
            s = {k: v["mean"] for k, v in t["stats"].items() if isinstance(v, dict)}
            assert s["half_spread_per_trade"] + s["shading_per_trade"] - s["adverse_per_trade"] == pytest.approx(
                s["edge_per_trade"], abs=1e-4)


def test_simulated_maker_pnl_agrees_with_exact_expectation():
    for maker in load("mm_matches")["makers"].values():
        for name, t in maker.items():
            if name != "adaptive":
                assert abs(t["stats"]["z_vs_exact"]) < 3.5


def test_nobody_beats_the_exact_best_response():
    d = load("leduc_agents")
    for cap in d["adaptive"].values():
        for bot, exact in d["exact"].items():
            assert cap[bot]["mbb"]["mean"] < exact["best_response"] + 3 * cap[bot]["mbb"]["se"]


def test_no_solver_claims_negative_exploitability():
    for game in ("kuhn", "leduc", "mm"):
        for run in load("convergence")[game].values():
            assert min(run["expl"]) > 0


@pytest.mark.parametrize("name", ["kuhn", "leduc", "mm"])
def test_one_cfr_iteration_costs_one_visit_per_tree_node(name):
    from experiments.convergence import GAMES
    g = GAMES[name]()

    def size(s):  # the tree's size, counted by a plain walk with no solver and no counter
        if g.is_terminal(s):
            return 1
        moves = [o for o, _ in g.chance_outcomes(s)] if g.is_chance(s) else g.legal_actions(s)
        return 1 + sum(size(g.next_state(s, m)) for m in moves)
    assert load("convergence")[name]["cfr"]["nodes"][0] == size(g.initial_state())


def test_dashboard_rounds_like_python():
    import re
    import subprocess
    src = open("dashboard/js/common.js").read()
    fixed = re.search(r"function fixed\(.*?\n\}", src, re.S).group(0)
    xs = [(12.5, 0), (13.5, 0), (31.25, 1), (0.125, 2), (0.375, 2), (2.665, 2), (1.005, 2), (0.045, 2), (2.675, 2), (0, 2)]
    js = fixed + f";console.log(JSON.stringify({json.dumps(xs)}.map(([x, d]) => fixed(x, d))))"
    out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    assert out == [f"{x:.{d}f}" for x, d in xs]
