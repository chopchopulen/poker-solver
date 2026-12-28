# RESULTS

Every number comes from `results/*.json`. Regenerate all of it with `python -m experiments.run_all`.
Random quantities are mean ± standard error across independent seeds. Seeds are listed in each file's `meta`.

## E1. Do the solvers find the right answer?
`python -m experiments.ground_truth` → `results/ground_truth.json`

The exact value comes from a linear program written separately from the solvers. Values are to the first player, the maker, or the small blind.

| Game | Infosets | Exact value (LP) | CFR+ value | Difference | CFR+ iterations | Exploitability |
|---|---|---|---|---|---|---|
| Kuhn | {{ground_truth/games/kuhn/infosets|d}} | {{ground_truth/games/kuhn/lp_value|.6f}} | {{ground_truth/games/kuhn/cfr_value|.6f}} | {{ground_truth/games/kuhn/abs_diff|.1e}} | {{ground_truth/games/kuhn/iters|d}} | {{ground_truth/games/kuhn/exploitability_repo|.1e}} |
| Leduc | {{ground_truth/games/leduc/infosets|d}} | {{ground_truth/games/leduc/lp_value|.6f}} | {{ground_truth/games/leduc/cfr_value|.6f}} | {{ground_truth/games/leduc/abs_diff|.1e}} | {{ground_truth/games/leduc/iters|d}} | {{ground_truth/games/leduc/exploitability_repo|.1e}} |
| Market making, 1 round | {{ground_truth/games/mm_1round/infosets|d}} | {{ground_truth/games/mm_1round/lp_value|.6f}} | {{ground_truth/games/mm_1round/cfr_value|.6f}} | {{ground_truth/games/mm_1round/abs_diff|.1e}} | {{ground_truth/games/mm_1round/iters|d}} | {{ground_truth/games/mm_1round/exploitability_repo|.1e}} |
| Market making, 2 rounds | {{ground_truth/games/mm_2round/infosets|d}} | {{ground_truth/games/mm_2round/lp_value|.6f}} | {{ground_truth/games/mm_2round/cfr_value|.6f}} | {{ground_truth/games/mm_2round/abs_diff|.1e}} | {{ground_truth/games/mm_2round/iters|d}} | {{ground_truth/games/mm_2round/exploitability_repo|.1e}} |

Push/fold, 1 to 20 BB: largest gap between CFR+ and the LP is {{ground_truth/pushfold_max_abs_diff|.1e}} BB; largest exploitability {{ground_truth/pushfold_max_exploitability|.1e}} BB.

## E2. How fast do they converge?
`python -m experiments.convergence` → `results/convergence.json`

| Game | Solver | Iterations | Tree nodes visited | Exploitability at the end | Log-log slope |
|---|---|---|---|---|---|
| Kuhn | CFR | {{convergence/kuhn/cfr/iters/-1|,d}} | {{convergence/kuhn/cfr/nodes/-1|.2e}} | {{convergence/kuhn/cfr/expl/-1|.1e}} | {{convergence/kuhn/cfr/slope|.2f}} |
| Kuhn | CFR+ | {{convergence/kuhn/cfr_plus/iters/-1|,d}} | {{convergence/kuhn/cfr_plus/nodes/-1|.2e}} | {{convergence/kuhn/cfr_plus/expl/-1|.1e}} | {{convergence/kuhn/cfr_plus/slope|.2f}} |
| Kuhn | MCCFR, 10 seeds | {{convergence/kuhn/mccfr/iters/-1|,d}} | {{convergence/kuhn/mccfr/nodes/-1|.2e}} | {{convergence/kuhn/mccfr/expl/-1|.1e}} ± {{convergence/kuhn/mccfr/se/-1|.1e}} | {{convergence/kuhn/mccfr/slope|pm .2f}} |
| Leduc | CFR | {{convergence/leduc/cfr/iters/-1|,d}} | {{convergence/leduc/cfr/nodes/-1|.2e}} | {{convergence/leduc/cfr/expl/-1|.1e}} | {{convergence/leduc/cfr/slope|.2f}} |
| Leduc | CFR+ | {{convergence/leduc/cfr_plus/iters/-1|,d}} | {{convergence/leduc/cfr_plus/nodes/-1|.2e}} | {{convergence/leduc/cfr_plus/expl/-1|.1e}} | {{convergence/leduc/cfr_plus/slope|.2f}} |
| Leduc | MCCFR, 10 seeds | {{convergence/leduc/mccfr/iters/-1|,d}} | {{convergence/leduc/mccfr/nodes/-1|.2e}} | {{convergence/leduc/mccfr/expl/-1|.1e}} ± {{convergence/leduc/mccfr/se/-1|.1e}} | {{convergence/leduc/mccfr/slope|pm .2f}} |
| Market making | CFR | {{convergence/mm/cfr/iters/-1|,d}} | {{convergence/mm/cfr/nodes/-1|.2e}} | {{convergence/mm/cfr/expl/-1|.1e}} | {{convergence/mm/cfr/slope|.2f}} |
| Market making | CFR+ | {{convergence/mm/cfr_plus/iters/-1|,d}} | {{convergence/mm/cfr_plus/nodes/-1|.2e}} | {{convergence/mm/cfr_plus/expl/-1|.1e}} | {{convergence/mm/cfr_plus/slope|.2f}} |
| Push/fold 10 BB | CFR+ | {{convergence/pushfold/10/iters/-1|,d}} | n/a (matrix game) | {{convergence/pushfold/10/expl/-1|.1e}} | {{convergence/pushfold/10/slope|.2f}} |

Kuhn, first time exploitability drops below 0.001: CFR takes {{convergence/kuhn_targets/0.001/cfr/iters|,d}} iterations and CFR+ takes {{convergence/kuhn_targets/0.001/cfr_plus/iters|,d}}. That is {{convergence/kuhn_targets/0.001/iter_ratio|.0f}} times fewer iterations but {{convergence/kuhn_targets/0.001/node_ratio|.0f}} times less work, because one CFR+ iteration walks the tree twice. The ratio depends heavily on the target: at 0.01 it is {{convergence/kuhn_targets/0.01/node_ratio|.0f}} times less work.

The slope is fitted over the last factor of 10 in iterations. The curves wobble, so treat it as descriptive.

## E3. Push/fold against a published chart
`python -m experiments.pushfold_ranges` → `results/pushfold_ranges.json`

Reference: HoldemResources.net heads-up Nash chart, no ante, https://www.holdemresources.net/hune. At 5 to 20 BB:

- {{pushfold_ranges/summary/differ|d}} of {{pushfold_ranges/summary/decisions|,d}} decisions differ ({{pushfold_ranges/summary/agree_pct|.1f}}% agree).
- The most any differing decision is worth in our model is {{pushfold_ranges/summary/max_edge_of_disagreement|.3f}} BB.
- A perfect opponent gains at most {{pushfold_ranges/summary/max_chart_shove_loss|.4f}} BB per hand against someone shoving by the chart, and {{pushfold_ranges/summary/max_chart_call_loss|.4f}} against someone calling by it.

**Where the range tightens as stacks get shorter.** On a 0.1 BB grid, some hands drop out of the shoving range and come back when the stack gets shorter still. Real ones, worth more than {{pushfold_ranges/real_gap_bb|.2f}} BB somewhere in the gap: {{pushfold_ranges/gap_hands/0/hand|s}}, {{pushfold_ranges/gap_hands/1/hand|s}}, {{pushfold_ranges/gap_hands/2/hand|s}} and {{pushfold_ranges/gap_hands/3/hand|s}}. The chart's own footnotes list the first three. The fourth has no second stretch in the chart, and ours is worth almost nothing (AUDIT A15). Every other flagged gap is worth at most {{pushfold_ranges/largest_other_gap_bb|.3f}} BB, so it is a near-tie rather than a feature. The full list is `tightening_hands` in the results file. Calling ranges show none.

## E4. Is the equity table accurate enough?
`python -m experiments.pushfold_noise` → `results/pushfold_noise.json`

Ten fresh tables of {{pushfold_noise/boards_per_seed|,d}} boards each. Pooled, they are an independent copy of the main table at the same size. That copy disagrees with the main table on {{pushfold_noise/replicate_flip_count|d}} decisions, against {{pushfold_noise/chart_disagreements|d}} for the published chart. So the chart is as close to us as we are to ourselves, and simulation error is enough to account for the differences. All {{pushfold_noise/chart_disagreements_flipped_by_any_seed|d}} chart disagreements are decisions that flip under at least one of the ten tables; {{pushfold_noise/decisions_flipped_by_any_seed|d}} of {{pushfold_noise/decisions|,d}} decisions do.

At 10 BB the shove range is {{pushfold_noise/rows/stack=10/shove_pct|pm .2f}}% of hands across the ten tables (main table: {{pushfold_noise/rows/stack=10/shove_pct_main|.2f}}%).

## E5. What do simple rules cost?
`python -m experiments.pushfold_heuristics` → `results/pushfold_heuristics.json`

BB lost per hand, against an equilibrium opponent / against one who knows the rule.

| Rule | 5 BB | 10 BB | 20 BB |
|---|---|---|---|
| Always shove | {{pushfold_heuristics/rows/stack=5/shove/always_shove/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/shove/always_shove/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=10/shove/always_shove/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/shove/always_shove/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=20/shove/always_shove/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/shove/always_shove/vs_best|.3f}} |
| Shove top 60% | {{pushfold_heuristics/rows/stack=5/shove/top_60/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/shove/top_60/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=10/shove/top_60/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/shove/top_60/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=20/shove/top_60/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/shove/top_60/vs_best|.3f}} |
| Shove top 40% | {{pushfold_heuristics/rows/stack=5/shove/top_40/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/shove/top_40/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=10/shove/top_40/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/shove/top_40/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=20/shove/top_40/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/shove/top_40/vs_best|.3f}} |
| Shove top 20% | {{pushfold_heuristics/rows/stack=5/shove/top_20/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/shove/top_20/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=10/shove/top_20/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/shove/top_20/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=20/shove/top_20/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/shove/top_20/vs_best|.3f}} |
| Best top-X% for that stack | {{pushfold_heuristics/rows/stack=5/best_top_x/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/best_top_x/vs_best|.3f}} (X={{pushfold_heuristics/rows/stack=5/best_top_x/pct|d}}) | {{pushfold_heuristics/rows/stack=10/best_top_x/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/best_top_x/vs_best|.3f}} (X={{pushfold_heuristics/rows/stack=10/best_top_x/pct|d}}) | {{pushfold_heuristics/rows/stack=20/best_top_x/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/best_top_x/vs_best|.3f}} (X={{pushfold_heuristics/rows/stack=20/best_top_x/pct|d}}) |
| Call on pot odds vs any two | {{pushfold_heuristics/rows/stack=5/call/pot_odds_vs_any_two/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=5/call/pot_odds_vs_any_two/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=10/call/pot_odds_vs_any_two/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=10/call/pot_odds_vs_any_two/vs_best|.3f}} | {{pushfold_heuristics/rows/stack=20/call/pot_odds_vs_any_two/vs_nash|.3f}} / {{pushfold_heuristics/rows/stack=20/call/pot_odds_vs_any_two/vs_best|.3f}} |

## E6. The maker against four takers
`python -m experiments.mm_matches` → `results/mm_matches.json`. {{mm_matches/rounds|,d}} rounds per seed, 20 seeds, no noise flow. Units: points of V.

| Taker | P&L per round | Exact | Fill rate | Edge per trade | Half-spread | Quote shading | Adverse selection |
|---|---|---|---|---|---|---|---|
| Random | {{mm_matches/makers/equilibrium/random/stats/pnl_per_round|pm +.3f}} | {{mm_matches/makers/equilibrium/random/stats/exact_ev_per_round|+.3f}} | {{mm_matches/makers/equilibrium/random/stats/fill_rate|pm .3f}} | {{mm_matches/makers/equilibrium/random/stats/edge_per_trade|pm +.3f}} | {{mm_matches/makers/equilibrium/random/stats/half_spread_per_trade/mean|.2f}} | {{mm_matches/makers/equilibrium/random/stats/shading_per_trade/mean|+.2f}} | {{mm_matches/makers/equilibrium/random/stats/adverse_per_trade|pm .2f}} |
| Informed | {{mm_matches/makers/equilibrium/informed/stats/pnl_per_round|pm +.3f}} | {{mm_matches/makers/equilibrium/informed/stats/exact_ev_per_round|+.3f}} | {{mm_matches/makers/equilibrium/informed/stats/fill_rate|pm .3f}} | {{mm_matches/makers/equilibrium/informed/stats/edge_per_trade|pm +.3f}} | {{mm_matches/makers/equilibrium/informed/stats/half_spread_per_trade/mean|.2f}} | {{mm_matches/makers/equilibrium/informed/stats/shading_per_trade/mean|+.2f}} | {{mm_matches/makers/equilibrium/informed/stats/adverse_per_trade|pm .2f}} |
| Insider | {{mm_matches/makers/equilibrium/insider/stats/pnl_per_round|pm +.3f}} | {{mm_matches/makers/equilibrium/insider/stats/exact_ev_per_round|+.3f}} | {{mm_matches/makers/equilibrium/insider/stats/fill_rate|pm .3f}} | {{mm_matches/makers/equilibrium/insider/stats/edge_per_trade|pm +.3f}} | {{mm_matches/makers/equilibrium/insider/stats/half_spread_per_trade/mean|.2f}} | {{mm_matches/makers/equilibrium/insider/stats/shading_per_trade/mean|+.2f}} | {{mm_matches/makers/equilibrium/insider/stats/adverse_per_trade|pm .2f}} |
| Adaptive | {{mm_matches/makers/equilibrium/adaptive/stats/pnl_per_round|pm +.3f}} | none | {{mm_matches/makers/equilibrium/adaptive/stats/fill_rate|pm .3f}} | {{mm_matches/makers/equilibrium/adaptive/stats/edge_per_trade|pm +.3f}} | {{mm_matches/makers/equilibrium/adaptive/stats/half_spread_per_trade/mean|.2f}} | {{mm_matches/makers/equilibrium/adaptive/stats/shading_per_trade/mean|+.2f}} | {{mm_matches/makers/equilibrium/adaptive/stats/adverse_per_trade|pm .2f}} |

Edge per trade = half-spread + shading − adverse selection. The maker loses to every taker with information; in the full game, noise flow pays for that.

A maker who quotes the grid price nearest its own fair value, at the same spread, loses {{mm_matches/makers/fair_value/informed/stats/pnl_per_round|x-1 pm .3f}} per round to the informed taker, against {{mm_matches/makers/equilibrium/informed/stats/pnl_per_round|x-1 pm .3f}} for ours.

## E7. Why the maker quotes the way it does
`python -m experiments.mm_structure` → `results/mm_structure.json`. Exact, no sampling.

- **Spread.** Across {{mm_structure/spread_cases|d}} combinations of taker information and spread cap (1 to 16), having narrower spreads available is worth nothing: largest gain {{mm_structure/max_gain_from_narrower|.3f}}. Noise traders here trade at any price, so a wider spread only helps.
- **Hiding information.** Worst-case value per round with 25% noise flow: optimal {{mm_structure/signalling/game_value|.4f}}, ours {{mm_structure/signalling/equilibrium/worst_case_ev|.4f}}, the same quote for every card {{mm_structure/signalling/same_quote/worst_case_ev|.4f}}, fair-value quoting {{mm_structure/signalling/fair_value/worst_case_ev|.4f}}. A quote that tracks the maker's card tells the taker what the card is.
- **Reacting to the first fill** (two rounds). In the repo's original setting it is worth {{mm_structure/second_quote/values/0/gain|.0f}}: informed takers never have an edge there, so a fill carries no information. With the ten-card deck and spread 4 it is worth {{mm_structure/second_quote/values/3/gain|.3f}} per game, taking the maker from {{mm_structure/second_quote/values/3/value_without_update|+.3f}} to {{mm_structure/second_quote/values/3/value_with_update|+.3f}}.

## E9. Exploiting weak opponents, and the exposure it creates
`python -m experiments.leduc_agents` → `results/leduc_agents.json`. Leduc, 10 seeds, {{leduc_agents/hands|,d}} hands each, mbb per hand.

| Opponent | Equilibrium (exact) | Adaptive, cap 0.2 | Adaptive, cap 1.0 | Best possible (exact) |
|---|---|---|---|---|
| Always call | {{leduc_agents/exact/always_call/equilibrium|.0f}} | {{leduc_agents/adaptive/0.2/always_call/mbb|pm .0f}} | {{leduc_agents/adaptive/1.0/always_call/mbb|pm .0f}} | {{leduc_agents/exact/always_call/best_response|.0f}} |
| Always raise | {{leduc_agents/exact/always_raise/equilibrium|.0f}} | {{leduc_agents/adaptive/0.2/always_raise/mbb|pm .0f}} | {{leduc_agents/adaptive/1.0/always_raise/mbb|pm .0f}} | {{leduc_agents/exact/always_raise/best_response|.0f}} |
| Tight | {{leduc_agents/exact/tight/equilibrium|.0f}} | {{leduc_agents/adaptive/0.2/tight/mbb|pm .0f}} | {{leduc_agents/adaptive/1.0/tight/mbb|pm .0f}} | {{leduc_agents/exact/tight/best_response|.0f}} |
| Random | {{leduc_agents/exact/random/equilibrium|.0f}} | {{leduc_agents/adaptive/0.2/random/mbb|pm .0f}} | {{leduc_agents/adaptive/1.0/random/mbb|pm .0f}} | {{leduc_agents/exact/random/best_response|.0f}} |
| Equilibrium | 0 | {{leduc_agents/adaptive/0.2/equilibrium/mbb|pm .0f}} | {{leduc_agents/adaptive/1.0/equilibrium/mbb|pm .0f}} | {{leduc_agents/equilibrium_exploitability|.2f}} |

Breaking even against equilibrium does not make the agent safe. After playing equilibrium, its own policy can be beaten for {{leduc_agents/adaptive/1.0/equilibrium/exploitability|pm .0f}} mbb per hand at cap 1.0 and {{leduc_agents/adaptive/0.2/equilibrium/exploitability|pm .0f}} at cap 0.2, by an opponent who knows it. The equilibrium strategy can be beaten for {{leduc_agents/equilibrium_exploitability|.2f}}.
