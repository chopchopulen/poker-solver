# Poker Solver

## Overview
Counterfactual Regret Minimization (CFR) solvers for small poker games, built from scratch in Python.
The project computes approximate Nash equilibria for Kuhn and Leduc poker, measures how close they are
to equilibrium (exploitability), and uses them to build bots, an exploiting agent, and an adaptive agent
that shifts from equilibrium play toward exploiting a weak opponent.

All results are verified against known values (e.g. Kuhn poker game value = -1/18 for player 1).

**Status:** Complete. All phases (1–10) done (solvers, evaluation, bots, adaptive agent, terminal play, writeup: [analysis/writeup.md](analysis/writeup.md); market-making game; HU push/fold). See [PROGRESS.md](PROGRESS.md).

<!-- RUN2_START -->
## Dashboard and verified results
Open `dashboard/index.html` by double-clicking it. It works offline. Every number on it comes from `results/*.json`.

- **Right answers.** CFR+ matches an independently written linear program on every game: Leduc -0.08560 against -0.08561 exact.
- **Matches a published chart.** 99.6% of 5,408 push/fold decisions from 5 to 20 BB agree with the HoldemResources Nash chart, and the rest are near-ties worth at most 0.017 BB.
- **Market making, explained.** The maker always quotes the widest spread because noise traders in this game ignore price. Quoting fair value gives away its card and costs 0.107 per round in the worst case.
- **Exploiting has a price.** The adaptive Leduc agent wins 1278 ± 11 mbb per hand from a calling station, but its policy can then be beaten for 2782 ± 8.

Details: [RESULTS.md](RESULTS.md), [EXPLAIN.md](EXPLAIN.md), [INTERVIEW_QA.md](INTERVIEW_QA.md), [AUDIT.md](AUDIT.md). Reproduce everything with `python -m experiments.run_all` (about ten minutes).
<!-- RUN2_END -->

## Quickstart
Tested on Python 3.14.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                          # full test suite; add -n 6 to run files in parallel
python scripts/run_kuhn_cfr.py     # vanilla CFR on Kuhn, 100k iters -> analysis/kuhn_cfr.csv
python -m play.cli --game kuhn --seed 1 --hands 5   # play the bot in the terminal
```

Every result in the table below has its reproduce command next to it. Full command list and per-result notes: [analysis/results.md](analysis/results.md). Math notes and Q&As per phase: [LEARNING.md](LEARNING.md).

## Kuhn + CFR
Kuhn poker: 3 cards, ante 1, one bet of 1. Vanilla CFR keeps cumulative regret per information set, plays by regret matching, and the reach-weighted *average* strategy converges to Nash. The result lies in the known equilibrium family (P1 bets J with $\alpha\in[0,1/3]$, K with $3\alpha$; our run gives $\alpha\approx0.21$, the `p_bet` of infoset `0` in [analysis/kuhn_cfr.csv](analysis/kuhn_cfr.csv)). Math in [LEARNING.md](LEARNING.md).

## Games
| Game  | Deck | Rounds | Notes |
|-------|------|--------|-------|
| Kuhn  | 3 cards (J, Q, K) | 1 | Known closed-form equilibrium family; game value -1/18 |
| Leduc | 6 cards (2 suits × J, Q, K) | 2 (one private card, one public card) | Standard CFR benchmark |

## Solvers
| Solver | Description |
|--------|-------------|
| Vanilla CFR | Full-tree traversal; regret matching; average strategy converges to Nash at $O(1/\sqrt{T})$ |
| CFR+ | Regrets floored at zero, linearly weighted averaging; typically much faster in practice |
| MCCFR (external sampling) | Samples chance and opponent actions; cheaper iterations for larger games |

Evaluation: exact best response and exploitability (reported in mbb/hand for Leduc).

## Play against the bot

```bash
python -m play.cli --game kuhn --seed 1 --hands 5
python -m play.cli --game leduc --seed 1 --hands 5
```

You face the CFR+ equilibrium bot (average strategy from `analysis/strategies/`). Seats alternate each hand. Kuhn moves: `p` pass/check/fold, `b` bet/call. Leduc moves: `c` check/call, `r` raise. After each bot move the CLI prints the bot's action probabilities at that infoset, plus a running chip total.

## Results
Each row lists the command that reproduces it; the source csv is in `analysis/`. Details in [analysis/results.md](analysis/results.md).

<!-- RESULTS_TABLE_START -->
| Metric | Value | Command |
|--------|-------|---------|
| Kuhn game value (vanilla CFR, 100k iters) | -0.055555 (target -1/18 = -0.055556) | `python scripts/run_kuhn_cfr.py` |
| Kuhn exploitability after 100000 iters (vanilla CFR) | 6.76e-04 (log-log slope -0.544, T>=10k) | `python scripts/kuhn_convergence.py --solver cfr && python analysis/plot_convergence.py` |
| Kuhn exploitability after 100000 iters (CFR+) | 2.14e-06 (log-log slope -0.849, T>=10k) | `python scripts/kuhn_convergence.py --solver cfr_plus && python analysis/plot_convergence.py` |
| CFR+ speedup vs vanilla (iters to expl < 0.001) | 331x (43080 vs 130 iters) | `python scripts/kuhn_convergence.py --solver cfr && python scripts/kuhn_convergence.py --solver cfr_plus` |
| Leduc exploitability (mbb/hand), last checkpoint within 140 s: CFR / CFR+ / MCCFR | 12.26 / 0.0254 / 12.61 | `python scripts/leduc_benchmark.py && python analysis/plot_leduc.py` |
| Exploiter (exact BR) vs bots, mbb/hand ±95% CI, 300k hands each | call +1470±7, raise +2377±14, tight +697±11, random +2367±18 (equilibrium: +636±7, +327±19, +61±11, +716±13) | `python scripts/bot_matches.py --pairs 150000 --seed 0` |
| Adaptive agent vs bots, mbb/hand ±95% CI, 40k hands each (cap 1.0 / cap 0.2) | call +1315±19 / +810±20, raise +2194±40 / +632±51, tight +638±36 / +152±32, random +1715±40 / +881±36; vs equilibrium -1±27 / +7±24 | `python scripts/adaptive_matches.py --pairs 20000 --seed 0` |
| Market-making game: CFR+ exploitability after 2000 iters (deck 10, noise 0.25) | 3.85e-05 | `python scripts/mm_solve.py --iters 2000` |
| Market-making: MM EV vs informed taker, taker_sees 0/1/2 (vs noise flow) | -0.000 / -0.466 / -1.211 (+1.333) | `python scripts/mm_info.py --iters 1000` |
| Market-making: max abs(avg mid - E[V given MM card]) | 3.22 (card 2); spread at grid max 4 | `python scripts/mm_quotes.py` |
| Push/fold (HU NL, stacks 1-20 BB): max exploitability | 9.71e-07 BB/hand (S=15) | `python scripts/pushfold_solve.py` |
| Push/fold shove% / call% (combo-weighted), S=1 / 10 / 20 | 100.0 / 58.1 / 40.3 ; 100.0 / 37.4 / 21.7 | `python scripts/pushfold_solve.py` |
| Push/fold equity table: max Monte Carlo std err | 0.0016 | `python scripts/pushfold_equity.py --boards 120000 --validate` |
<!-- RESULTS_TABLE_END -->

## Charts
![Kuhn convergence](analysis/kuhn_convergence.png)

Kuhn exploitability vs iterations (log-log), vanilla CFR and CFR+.

![Leduc benchmark](analysis/leduc_benchmark.png)

Leduc exploitability (mbb/hand) vs wall-clock time (log scale): vanilla CFR, CFR+, external-sampling MCCFR.

## Market-making game
Zero-sum card game: MM quotes (mid, spread) knowing one card; taker (informed or, w.p. 0.25, noise) buys/sells/passes; value = sum of 3 cards. Solved with CFR+ (exploitability 3.85e-05 at 2000 iters). Noise traders are needed: against an informed-only zero-sum taker the MM's EV is at most 0, so it would quote as wide as possible. MM always quotes the widest spread (4): noise traders trade at any price, so widening can only help it (shown exactly in [RESULTS.md](RESULTS.md), E7); MM loses more to informed flow as `taker_sees` rises (EV vs informed 0 / -0.466 / -1.211) and earns +1.333 vs noise. Mids only weakly track E[V | card] on this coarse grid (max deviation 3.22). Numbers and commands: [analysis/results.md](analysis/results.md); notes in [LEARNING.md](LEARNING.md).

![MM quotes](analysis/mm_game_quotes.png)

![MM info sweep](analysis/mm_game_info.png)

## Push/fold (heads-up no-limit)
SB shoves or folds, BB calls or folds; blinds 0.5/1, stacks 1-20 BB. 169x169 preflop equity table (Monte Carlo boards, card-removal weighted), vectorized CFR+ per stack. Observed: exploitability <= 9.71e-07 BB/hand at every stack; combo-weighted shove% 100.0 (1 BB), 58.1 (10 BB), 40.3 (20 BB), decreasing with stack. These are equilibria of this model with Monte Carlo equities. At 9–11 BB they match PokerStrategy's HU Nash push/fold chart (no ante; "Nash Ranges for the Push-or-Fold Play", Table 1, https://www.pokerstrategy.com/strategy/sit-and-go/1779/, accessed 2026-11-20) on 98.1% of hand decisions (shove: 7/507 differ; call: 12/507 differ). Every disagreement is a marginal hand (|EV edge| ≤ 0.12 BB, vs +4.3 BB for AA calling at 10 BB); cause not established (Monte Carlo equity error and chart precision are candidates). Reproduce: `python scripts/pushfold_compare_chart.py` (per-hand detail: `analysis/pushfold_chart_compare.csv`). Numbers and commands: [analysis/results.md](analysis/results.md).

Query: `python -m play.pushfold --stack 10 --hand AJo`

![Shove/call vs stack](analysis/pushfold_shove_call.png)

![10 BB chart](analysis/pushfold_chart_10.png)

## Roadmap
- [x] Phases 1–8: Kuhn/Leduc CFR, CFR+, MCCFR, exploitability, bots, adaptive agent, terminal play, writeup
- [x] Phase 9: market-making card game (MM quotes bid/ask, informed + noise taker) solved with CFR+ — quotes vs private card, spread vs taker information, adverse selection
- [x] Phase 10: heads-up no-limit push/fold solver (169x169 equity table, equilibrium for 1–20 BB stacks, range charts, query tool)

## What I learned
Detailed notes per phase in [LEARNING.md](LEARNING.md). Raw results and reproduce commands in [analysis/results.md](analysis/results.md).
