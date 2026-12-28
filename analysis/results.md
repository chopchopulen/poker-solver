# Results

## Kuhn poker: vanilla CFR convergence (P2.4)

Plot: `analysis/kuhn_convergence.png` (log-log, exploitability vs iterations, with T^-1/2 reference).

- Data: `analysis/kuhn_convergence.csv` (38 log-spaced points, T = 1 to 100,000).
- Exploitability at T=1: 0.4583; at T=100,000: 6.76e-4.
- Log-log slope fit over T >= 10,000: -0.544 (about -1/2, as the O(1/sqrt(T)) bound predicts).

Reproduce:

```
python scripts/kuhn_convergence.py
python analysis/plot_convergence.py
```

Expected summary line from the second command: `plot_convergence: 38 pts, slope(T>=10000)=-0.544, wrote analysis/kuhn_convergence.png`

## Kuhn: CFR+ vs vanilla CFR speedup

Target: exploitability < 1e-3. First iteration reaching it, from `analysis/kuhn_speedup.csv`:

| solver | iters to expl < 1e-3 |
|---|---|
| vanilla CFR | 43,080 |
| CFR+ | 130 |

Speedup: 331x (43080 / 130 = 331.38).

Plot with both solvers: `analysis/kuhn_convergence.png` (log-log, exploitability vs iterations, T^-1/2 reference).

Reproduce:

```
python scripts/kuhn_convergence.py --solver cfr
python scripts/kuhn_convergence.py --solver cfr_plus
python analysis/plot_convergence.py
```

Expected summary line from the last command: `plot_convergence: 76 pts, cfr slope=-0.544, cfr_plus slope=-0.849, wrote analysis/kuhn_convergence.png`

## Leduc: exploitability vs time, all solvers

Source: `analysis/leduc_benchmark.csv` (140 s training budget per solver; checkpoints are log-spaced, so the run overshoots the budget). README/writeup use the last checkpoint at or before 140 s; `plot_leduc.py` prints the last logged point.

| solver | last checkpoint <= 140 s: s / mbb/hand / iters | last logged point: s / mbb/hand / iters |
|---|---|---|
| vanilla CFR | 110.5 / 12.26 / 6,157 | 143.3 / 12.25 / 7,999 |
| CFR+ | 109.9 / 0.0254 / 3,650 | 143.1 / 0.0154 / 4,740 |
| MCCFR (external sampling) | 138.2 / 12.61 / 901,649 | 180.3 / 10.51 / 1,172,635 |

Plot: `analysis/leduc_benchmark.png` (log-scale y, exploitability in mbb/hand vs training seconds).

Reproduce:

```
python scripts/leduc_benchmark.py
python analysis/plot_leduc.py
```

Expected summary line from the last command: `plot_leduc: 73 pts, cfr final=12.25, cfr_plus final=0.01541, mccfr final=10.51, wrote analysis/leduc_benchmark.png`

Wall-clock caveat (rerun 2026-11-20, same machine): CFR and CFR+ hit the same iteration checkpoints with the same exploitability (12.26 / 0.0254 mbb/hand at 6,157 / 3,650 iters), but MCCFR completed only 693,198 iterations by 140 s (14.39 mbb/hand) vs 901,649 (12.61) in the committed csv. The time-budget numbers depend on machine speed and load; the committed csv is the reported run.

## Leduc game value (P4.7 verification)

CFR+ 3000 iterations: P1 value of average strategy = -0.085605 chips/hand. Certified bounds on the true game value from exact best responses, $-BR_1(\sigma_0) \le v^* \le BR_0(\sigma_1)$: v* in [-0.085655, -0.085586] (exploitability 3.45e-05 chips/hand). The interval contains the commonly cited Leduc value of about -0.0856 for P1. That citation was not checked against a source in this run because web access was denied.

Units: Leduc has no blinds, so 1 big blind = 1 chip = the ante, and mbb/hand = 1000 * chips/hand.

```
python scripts/leduc_value.py --iters 3000
```

Expected: `leduc cfr_plus iters=3000 value_p1=-0.085605 bounds=[-0.085655,-0.085586] expl=3.45e-05 chips/hand`

## Leduc: equilibrium and exploiter vs fixed bots (P5.5)

Data: `analysis/bot_matches.csv`. 150,000 mirrored pairs (300,000 hands) per pairing, seed 0; mbb/hand for the agent (1 chip = 1 bb), 95% CI over pair means; `exact_mbb` = exact EV from the game tree for comparison. Equilibrium = CFR+ 2000-iter average strategy.

Reproduce: `python scripts/bot_matches.py --pairs 150000 --seed 0` (about 60 s)

Per-pairing mbb/hand and CI are in the csv (all 8 pairings: 2 agents x 4 bots).

## Phase 5 verification (P5.7)

Reproduce: `python scripts/verify_phase5.py` (about 5 s)

Expected: `phase5 verify: br_gap=0.0e+00 csv_rows=8 outside_ci=0 ci_coverage=0.96 (100x1000 pairs) -> PASS`

Checks: exploiter exact EV equals game_value of its pure policy; all 8 exact EVs inside simulated 95% CIs; chance cards identical across seatings for a fixed seed; empirical CI coverage over 100 independent matches. `python scripts/bot_matches.py --pairs 150000 --seed 0` reproduces `analysis/bot_matches.csv` byte-identically.

## Adaptive agent matches (P6.3)

Reproduce: `python scripts/adaptive_matches.py --pairs 20000 --seed 0` (about 5.5 min)

Adaptive (cap 1.0 and safe cap 0.2) vs 4 bots + equilibrium, 40k mirrored hands each, mbb/hand with 95% CI, in `analysis/adaptive_matches.csv` alongside equilibrium and exploiter rows (300k hands, copied from bot_matches.csv). Rerun in P6.5 after the card-removal model fix. Cap 1.0: always_call 1315, always_raise 2194, tight 638, random 1715, vs equilibrium -0.8 +/- 27.2. Cap 0.2: 810 / 632 / 152 / 881, vs equilibrium +6.8 +/- 24.4.

## Phase 6 verification (P6.5)

Reproduce: `python scripts/verify_phase6.py` (reads the csv above) and `pytest -q tests/test_adaptive.py`

PASS: both caps beat equilibrium vs every bot (adaptive CI lower bound > equilibrium CI upper bound) and both have CI lower bound > -50 mbb/hand vs equilibrium (cap 1.0: -28.0, cap 0.2: -17.6). Leakage test: decisions identical when the opponent's card in the state is scrambled.

## Market-making game (Phase 9)

Game: deck 10, mids (8,11,14,17,20), spreads (1,2,4), taker_sees 1, noise_prob 0.25. Noise traders are required (informed-only zero-sum taker => MM EV <= 0, quotes widest spread; no trade only if spread is unbounded).

| Result | Value | Source | Command |
|---|---|---|---|
| CFR+ exploitability, 2000 iters (232 s) | 3.85e-05 | analysis/mm_game_convergence.csv (last row) | `python scripts/mm_solve.py --iters 2000` |
| max abs(avg mid - E[V given MM card]) | 3.22 (card 2: avg mid 17.00 vs E[V] 13.78); MM spread 4 for every card | analysis/mm_game_quotes.csv | `python scripts/mm_quotes.py` |
| Avg spread, taker_sees 0/1/2 (noise 0.25) | 3.9988 / 3.9999 / 3.9999 (flat at grid max; no widening observed) | analysis/mm_game_info.csv | `python scripts/mm_info.py --iters 1000` |
| Trade rate, taker_sees 0/1/2 (noise 0.25) | 0.177 / 0.508 / 0.633 | analysis/mm_game_info.csv | `python scripts/mm_info.py --iters 1000` |
| MM EV vs informed flow, taker_sees 0/1/2 | -0.000 / -0.466 / -1.211 | analysis/mm_game_info.csv | `python scripts/mm_info.py --iters 1000` |
| MM EV vs noise flow (all configs) | +1.333 | analysis/mm_game_info.csv | `python scripts/mm_info.py --iters 1000` |
| Max exploitability over the 6 info configs | 1.67e-04 | analysis/mm_game_info.csv | `python scripts/mm_info.py --iters 1000` |
| 2-round (deck 6): round-2 mid after buy vs sell, MM card 5 | 12.72 vs 9.93 (corrected 2026-12-21, AUDIT A1; the gap is not evidence of learning, A13) | analysis/mm_game_2round.csv | `python scripts/mm_2round.py` |
| 2-round exploitability, 1000 iters | 9.61e-05 | `python scripts/mm_2round.py` output (P9.6 log) | `python scripts/mm_2round.py` |

## HU push/fold (Phase 10)
Equity: 169x169, 120000 boards/pair, max SE 0.0016; spot checks vs exact enumeration within ~1.2 SE (`analysis/pushfold_equity_validation.csv`). Blinds 0.5/1, stacks 1-20 BB, 2000 CFR+ iters each.

| Metric | Value | Source | Command |
|---|---|---|---|
| Max exploitability over stacks 1-20 | 9.71e-07 BB/hand (S=15) | analysis/pushfold_summary.csv | `python scripts/pushfold_solve.py` |
| Shove% (combo-weighted) S=1 / 2 / 10 / 20 | 100.0 / 90.3 / 58.1 / 40.3 | analysis/pushfold_summary.csv | `python scripts/pushfold_solve.py` |
| Call% (combo-weighted) S=1 / 2 / 10 / 20 | 100.0 / 100.0 / 37.4 / 21.7 | analysis/pushfold_summary.csv | `python scripts/pushfold_solve.py` |
| Equity table max SE | 0.00160 | analysis/pushfold_equity.npz | `python scripts/pushfold_equity.py --boards 120000 --validate` |
| S=10, AJo: SB shove / BB call | 1.0000 / 1.0000 | analysis/pushfold_ranges.csv | `python -m play.pushfold --stack 10 --hand AJo` |
| S=10, 72o: SB shove / BB call | 0.0000 / 0.0000 | analysis/pushfold_ranges.csv | `python -m play.pushfold --stack 10 --hand 72o` |
| Agreement with PokerStrategy HU Nash chart (no ante), S=9–11 | 98.1% of decisions; shove 7/507 differ, call 12/507 differ; max abs(EV edge) of disagreements 0.117 BB | analysis/pushfold_chart_compare.csv | `python scripts/pushfold_compare_chart.py` |

Shove% decreases monotonically with stack over 1-20 in the csv. Our 9–11 BB equilibrium matches PokerStrategy's HU Nash push/fold chart (no ante; "Nash Ranges for the Push-or-Fold Play", Table 1, https://www.pokerstrategy.com/strategy/sit-and-go/1779/, accessed 2026-11-20) on 98.1% of hand decisions at 9–11 BB (shove: 7/507 differ; call: 12/507 differ). Every disagreement is a marginal hand (|EV edge| ≤ 0.12 BB, vs +4.3 BB for AA calling at 10 BB); cause not established (Monte Carlo equity error and chart precision are candidates). Reproduce: `python scripts/pushfold_compare_chart.py` (per-hand detail: `analysis/pushfold_chart_compare.csv`).
