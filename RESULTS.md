<!-- Generated from docs/src/RESULTS.md by scripts/build_docs.py. Edit the source, not this file. -->
# RESULTS

Every number comes from `results/*.json`. Regenerate all of it with `python -m experiments.run_all`.
Random quantities are mean ± standard error across independent seeds. Seeds are listed in each file's `meta`.

## E1. Do the solvers find the right answer?
`python -m experiments.ground_truth` → `results/ground_truth.json`

The exact value comes from a linear program written separately from the solvers. Values are to the first player, the maker, or the small blind.

| Game | Infosets | Exact value (LP) | CFR+ value | Difference | CFR+ iterations | Exploitability |
|---|---|---|---|---|---|---|
| Kuhn | 12 | -0.055556 | -0.055556 | 3.6e-09 | 10000 | 9.6e-06 |
| Leduc | 288 | -0.085606 | -0.085600 | 6.4e-06 | 1500 | 1.2e-04 |
| Market making, 1 round | 160 | -0.016117 | -0.017368 | 1.3e-03 | 400 | 1.1e-03 |
| Market making, 2 rounds | 798 | 0.666667 | 0.664174 | 2.5e-03 | 250 | 1.5e-03 |

Push/fold, 1 to 20 BB: largest gap between CFR+ and the LP is 6.1e-07 BB; largest exploitability 9.7e-07 BB.

## E2. How fast do they converge?
`python -m experiments.convergence` → `results/convergence.json`

| Game | Solver | Iterations | Tree nodes visited | Exploitability at the end | Log-log slope |
|---|---|---|---|---|---|
| Kuhn | CFR | 100,000 | 5.50e+06 | 6.8e-04 | -0.52 |
| Kuhn | CFR+ | 30,000 | 3.30e+06 | 9.6e-06 | -0.45 |
| Kuhn | MCCFR, 10 seeds | 100,000 | 1.26e+06 | 2.5e-03 ± 2.5e-04 | -0.52 ± 0.08 |
| Leduc | CFR | 3,000 | 2.84e+07 | 2.2e-02 | -0.59 |
| Leduc | CFR+ | 1,500 | 2.84e+07 | 1.2e-04 | -1.78 |
| Leduc | MCCFR, 10 seeds | 300,000 | 1.28e+07 | 2.4e-02 ± 1.1e-03 | -0.53 ± 0.03 |
| Market making | CFR | 1,000 | 1.12e+08 | 4.1e-03 | -0.97 |
| Market making | CFR+ | 500 | 1.12e+08 | 6.0e-04 | -1.84 |
| Push/fold 10 BB | CFR+ | 3,000 | n/a (matrix game) | 3.1e-07 | -1.62 |

Kuhn, first time exploitability drops below 0.001: CFR takes 43,080 iterations and CFR+ takes 130. That is 331 times fewer iterations but 166 times less work, because one CFR+ iteration walks the tree twice. The ratio depends heavily on the target: at 0.01 it is 9 times less work.

The slope is fitted over the last factor of 10 in iterations. The curves wobble, so treat it as descriptive.

## E3. Push/fold against a published chart
`python -m experiments.pushfold_ranges` → `results/pushfold_ranges.json`

Reference: HoldemResources.net heads-up Nash chart, no ante, https://www.holdemresources.net/hune. At 5 to 20 BB:

- 22 of 5,408 decisions differ (99.6% agree).
- The most any differing decision is worth in our model is 0.017 BB.
- A perfect opponent gains at most 0.0003 BB per hand against someone shoving by the chart, and 0.0003 against someone calling by it.

**Where the range tightens as stacks get shorter.** On a 0.1 BB grid, some hands drop out of the shoving range and come back when the stack gets shorter still. Real ones, worth more than 0.02 BB somewhere in the gap: 43s, 53s, 63s and 65o. The chart's own footnotes list the first three. The fourth has no second stretch in the chart, and ours is worth almost nothing (AUDIT A15). Every other flagged gap is worth at most 0.008 BB, so it is a near-tie rather than a feature. The full list is `tightening_hands` in the results file. Calling ranges show none.

## E4. Is the equity table accurate enough?
`python -m experiments.pushfold_noise` → `results/pushfold_noise.json`

Ten fresh tables of 12,000 boards each. Pooled, they are an independent copy of the main table at the same size. That copy disagrees with the main table on 26 decisions, against 22 for the published chart. So the chart is as close to us as we are to ourselves, and simulation error is enough to account for the differences. All 22 chart disagreements are decisions that flip under at least one of the ten tables; 237 of 5,408 decisions do.

At 10 BB the shove range is 58.12 ± 0.14% of hands across the ten tables (main table: 58.14%).

## E5. What do simple rules cost?
`python -m experiments.pushfold_heuristics` → `results/pushfold_heuristics.json`

BB lost per hand, against an equilibrium opponent / against one who knows the rule.

| Rule | 5 BB | 10 BB | 20 BB |
|---|---|---|---|
| Always shove | 0.054 / 0.114 | 0.091 / 0.330 | 0.206 / 0.951 |
| Shove top 60% | 0.008 / 0.018 | 0.013 / 0.015 | 0.049 / 0.126 |
| Shove top 40% | 0.076 / 0.114 | 0.026 / 0.053 | 0.018 / 0.019 |
| Shove top 20% | 0.247 / 0.296 | 0.138 / 0.203 | 0.051 / 0.095 |
| Best top-X% for that stack | 0.003 / 0.004 (X=72) | 0.010 / 0.011 (X=56) | 0.014 / 0.015 (X=36) |
| Call on pot odds vs any two | 0.040 / 0.052 | 0.125 / 0.191 | 0.355 / 0.459 |

## E6. The maker against four takers
`python -m experiments.mm_matches` → `results/mm_matches.json`. 5,000 rounds per seed, 20 seeds, no noise flow. Units: points of V.

| Taker | P&L per round | Exact | Fill rate | Edge per trade | Half-spread | Quote shading | Adverse selection |
|---|---|---|---|---|---|---|---|
| Random | +1.322 ± 0.010 | +1.333 | 0.667 ± 0.001 | +1.982 ± 0.014 | 2.00 | +0.00 | 0.02 ± 0.01 |
| Informed | -0.461 ± 0.007 | -0.466 | 0.498 ± 0.002 | -0.926 ± 0.014 | 2.00 | +0.25 | 3.18 ± 0.01 |
| Insider | -1.225 ± 0.010 | -1.235 | 0.560 ± 0.001 | -2.189 ± 0.017 | 2.00 | +0.38 | 4.57 ± 0.01 |
| Adaptive | -0.459 ± 0.007 | none | 0.481 ± 0.006 | -0.957 ± 0.015 | 2.00 | +0.26 | 3.22 ± 0.01 |

Edge per trade = half-spread + shading − adverse selection. The maker loses to every taker with information; in the full game, noise flow pays for that.

A maker who quotes the grid price nearest its own fair value, at the same spread, loses 0.611 ± 0.006 per round to the informed taker, against 0.461 ± 0.007 for ours.

## E7. Why the maker quotes the way it does
`python -m experiments.mm_structure` → `results/mm_structure.json`. Exact, no sampling.

- **Spread.** Across 18 combinations of taker information and spread cap (1 to 16), having narrower spreads available is worth nothing: largest gain 0.000. Noise traders here trade at any price, so a wider spread only helps.
- **Hiding information.** Worst-case value per round with 25% noise flow: optimal -0.0161, ours -0.0162, the same quote for every card -0.0333, fair-value quoting -0.1229. A quote that tracks the maker's card tells the taker what the card is.
- **Reacting to the first fill** (two rounds). In the repo's original setting it is worth 0: informed takers never have an edge there, so a fill carries no information. With the ten-card deck and spread 4 it is worth 0.349 per game, taking the maker from -0.032 to +0.317.

## E9. Exploiting weak opponents, and the exposure it creates
`python -m experiments.leduc_agents` → `results/leduc_agents.json`. Leduc, 10 seeds, 4,000 hands each, mbb per hand.

| Opponent | Equilibrium (exact) | Adaptive, cap 0.2 | Adaptive, cap 1.0 | Best possible (exact) |
|---|---|---|---|---|
| Always call | 633 | 790 ± 10 | 1278 ± 11 | 1467 |
| Always raise | 335 | 511 ± 33 | 1939 ± 20 | 2367 |
| Tight | 66 | 149 ± 18 | 566 ± 16 | 700 |
| Random | 707 | 883 ± 21 | 1563 ± 33 | 2374 |
| Equilibrium | 0 | 1 ± 11 | -3 ± 10 | 0.08 |

Breaking even against equilibrium does not make the agent safe. After playing equilibrium, its own policy can be beaten for 3308 ± 108 mbb per hand at cap 1.0 and 548 ± 14 at cap 0.2, by an opponent who knows it. The equilibrium strategy can be beaten for 0.08.
