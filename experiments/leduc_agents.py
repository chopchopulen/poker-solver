"""E9. Exploiting weak opponents, and what it costs in exposure. Leduc poker, 10 seeds.

Each seed is a fresh agent learning from scratch over 2,000 mirrored pairs (4,000 hands). Error bars are across seeds,
because hands within one learning run are not independent (AUDIT A4). Units: mbb per hand, 1 bb = 1 chip = the ante."""
import json

import numpy as np

from agents.adaptive import AdaptiveAgent
from agents.bots import BOTS
from agents.equilibrium import EquilibriumAgent
from agents.exploiter import bot_strategy
from eval.best_response import best_response_value
from eval.exploitability import exploitability
from eval.game_value import game_value
from eval.match import _play
from experiments.common import mean_se, parallel, save
from games.leduc import LeducPoker

SEEDS, PAIRS, BLOCK, CAPS = list(range(10)), 2000, 200, (1.0, 0.2)
OPPONENTS = [*BOTS, "equilibrium"]
G = LeducPoker()


def states():
    out, stack = [], [G.initial_state()]
    while stack:
        s = stack.pop()
        if G.is_terminal(s):
            continue
        acts = [a for a, _ in G.chance_outcomes(s)] if G.is_chance(s) else G.legal_actions(s)
        if not G.is_chance(s):
            out.append(s)
        stack += [G.next_state(s, a) for a in acts]
    return out


def equilibrium():
    return json.load(open("analysis/strategies/leduc.json"))


def job(cap, opponent, seed):
    eq = equilibrium()
    agent = AdaptiveAgent(G, eq, seed=seed, cap=cap)
    opp = EquilibriumAgent(eq, seed + 1000) if opponent == "equilibrium" else (
        BOTS[opponent](seed + 1000) if opponent == "random" else BOTS[opponent]())
    rng, pairs = np.random.default_rng([seed, 7]), np.empty(PAIRS)
    for i in range(PAIRS):
        deal = int(rng.integers(2 ** 31))
        pairs[i] = 500 * (_play(G, (agent, opp), deal)[0] + _play(G, (opp, agent), deal)[1])
    # The policy it would play next, as a plain strategy, so its worst case can be computed exactly
    final = {}
    for s in states():
        seat, key = G.current_player(s), G.infoset_key(s, G.current_player(s))
        if key not in final:
            legal = list(G.legal_actions(s))
            final[key] = dict(zip(legal, agent.policy(seat, key, legal)))
    return {"mbb": pairs.mean(), "blocks": pairs.reshape(-1, BLOCK).mean(axis=1),
            "exploitability": 1000 * exploitability(G, [final, final])}


def main():
    eq, all_states = equilibrium(), states()
    exact = {}
    for name in BOTS:
        bot = bot_strategy(G, BOTS[name](), all_states)
        exact[name] = {"best_response": 500 * sum(best_response_value(G, [bot, bot], p) for p in (0, 1)),
                       "equilibrium": 500 * (game_value(G, [eq, bot], 0) + game_value(G, [bot, eq], 1))}
    jobs = [(c, o, s) for c in CAPS for o in OPPONENTS for s in SEEDS]
    res, out, i = parallel(job, jobs), {}, 0
    for c in CAPS:
        out[str(c)] = {}
        for o in OPPONENTS:
            rs = res[i:i + len(SEEDS)]
            i += len(SEEDS)
            curve = [mean_se([r["blocks"][j] for r in rs]) for j in range(PAIRS // BLOCK)]
            out[str(c)][o] = {"mbb": mean_se([r["mbb"] for r in rs]),
                              "exploitability": mean_se([r["exploitability"] for r in rs]),
                              "curve": {"mean": [x["mean"] for x in curve], "se": [x["se"] for x in curve]}}
    save("leduc_agents", SEEDS, f"{2 * PAIRS} hands per seed per opponent.",
         {"hands": 2 * PAIRS, "block_hands": 2 * BLOCK, "exact": exact, "adaptive": out,
          "equilibrium_exploitability": 1000 * exploitability(G, [eq, eq])}, digits=6)


if __name__ == "__main__":
    main()
