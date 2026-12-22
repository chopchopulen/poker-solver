<!-- Generated from docs/src/REPORT.md by scripts/build_docs.py. Edit the source, not this file. -->
# Report on the unattended run

Numbers are filled in from `results/*.json` by `python -m scripts.build_docs`. Work is on branch `dashboard`; nothing was pushed during the run. The owner asked for the push to GitHub afterwards.

## Open the dashboard
Double-click `dashboard/index.html`. It needs no server and no network. To serve it instead, run `python -m http.server 8791 --bind 127.0.0.1 --directory dashboard` and open http://127.0.0.1:8791/. For GitHub Pages, serve the `dashboard/` folder.

## What changed
| Phase | Result |
|---|---|
| 0. Inventory | `AUDIT.md`: every game, solver and test, plus 15 findings (19 by the end). No code changed. |
| 1. Plan | `PLAN.md`, with weak spots. The finished old plan moved to `docs/archive/`. |
| 2. Correctness | `oracle/`: exact answers by linear program, with its own copy of the rules. New tests for values, exploitability, valid probabilities, the profit identity, push/fold and the widest-spread result. Six bugs planted on purpose were each caught. |
| 3. Experiments | Nine scripts in `experiments/` write `results/*.json`; `RESULTS.md` is generated from them. |
| 4. Dashboard | Six pages, one reusable stylesheet (`dashboard/style.css`), Plotly and the font stored locally. The sixth page, on exploiting opponents, is my addition. |
| 5. Verify and explain | `tests/check_dashboard.py` drives every page in headless Chrome at desktop and phone width, and compares every number and chart with `results/`. `EXPLAIN.md`, `INTERVIEW_QA.md` and this report. |

## Headline numbers
Each command rewrites its file. `python -m experiments.run_all` runs everything, about ten minutes.

| Result | Number | Source | Command |
|---|---|---|---|
| Kuhn value, CFR+ (exact −1/18) | -0.055556 | `ground_truth.json` | `python -m experiments.ground_truth` |
| Leduc value, CFR+ against exact | -0.085600 against -0.085606 | `ground_truth.json` | same |
| Push/fold, largest gap to exact, 1 to 20 BB | 6.1e-07 BB | `ground_truth.json` | same |
| CFR+ saving on Kuhn, work to reach 0.001 | 166× (331× in iterations) | `convergence.json` | `python -m experiments.convergence` |
| Same, to reach 0.01 | 9× | `convergence.json` | same |
| Agreement with the published push/fold chart | 99.6% of 5,408 | `pushfold_ranges.json` | `python -m experiments.pushfold_ranges` |
| Most any differing decision is worth | 0.017 BB | `pushfold_ranges.json` | same |
| Decisions that move with a fresh equity table | 26, against 22 for the chart | `pushfold_noise.json` | `python -m experiments.pushfold_noise` |
| Always shoving at 10 BB, against a perfect opponent | loses 0.330 BB per hand | `pushfold_heuristics.json` | `python -m experiments.pushfold_heuristics` |
| Maker's profit per round, random taker | +1.322 ± 0.010 | `mm_matches.json` | `python -m experiments.mm_matches` |
| Informed taker | -0.461 ± 0.007 | `mm_matches.json` | same |
| Adaptive taker | -0.459 ± 0.007 | `mm_matches.json` | same |
| Cost of quoting fair value, worst case per round | 0.107 | `mm_structure.json` | `python -m experiments.mm_structure` |
| Value of reacting to the first trade, ten cards | 0.349 per game | `mm_structure.json` | same |
| Adaptive Leduc agent against always-call | 1278 ± 11 mbb per hand; equilibrium wins 633 | `leduc_agents.json` | `python -m experiments.leduc_agents` |
| What that agent can then be beaten for | 2782 ± 8 mbb per hand | `leduc_agents.json` | same |

± is one standard error across seeds. The seeds are in each file's `meta`.

To check: `pytest -q -n 6` for the tests. `python -m tests.check_dashboard` for the dashboard, which needs Chrome and `npm install` in `tests/browser`.

## Bugs found
- **A1, in the existing code.** The two-round market-making table averaged over first quotes the maker never makes, which hid most of its reaction to a trade. Fixed; `analysis/mm_game_2round.csv` and the text citing it are updated.
- **A16, mine.** The Kuhn trace showed final regrets at every step. Found by a hand calculation, fixed, and now tested.
- **A17, mine.** Rounding error was displayed as a gain of "−0.000". Fixed.
- **A18, mine.** Tree-node counts for the market-making game were about a quarter too high. Found in code review; fixed and rerun. No headline number used them.
- **A19, mine.** The dashboard could round differently from Python on some values. None was displayed. Fixed.
- **Claims corrected, not code.** `LEARNING.md` called the adaptive agent safe (A6) and said a wider grid would show the spread growing (A7). Neither is true.

The full list, including things left alone on purpose, is in `AUDIT.md`.

## Decisions made for you
All are in `DECISIONS.md`. The ones worth a look:
- **The published chart.** I store only the cutoff numbers from HoldemResources.net, with attribution. I found no reuse terms for the table. The GitHub repo is already public, so pushing publishes these cutoffs; check the terms, and remove the table if they do not allow it.
- SciPy and pytest-xdist were added to `.venv` and `requirements.txt`.
- The old hand-written notes in `analysis/` stay as history. Their numbers mostly come from single seeds.

## What you should not claim
- **"I solved poker."** These are small games, and push/fold ignores every action except all-in and fold.
- **"The solver beats the published chart."** The differences are the size of our own simulation error.
- **"CFR+ is 331 times faster."** That counts iterations at one target on one small game.
- **"The market maker sets realistic spreads" or "manages inventory".** Noise traders here ignore price, and nobody minds risk.
- **"The adaptive agent is safe."** It breaks even against one opponent and is very exploitable by another.
- **"The equity table was checked independently of simulation."** It was checked against a second simulation and a published chart, not computed exactly.

## Follow-ups
1. Noise traders who leave when the price is bad, then measure whether the spread becomes finite and grows with the taker's information.
2. Limit the adaptive agent by its exact exploitability instead of a fixed cap.
3. Exact push/fold equities by going through all boards.
4. A maker who minds risk, to separate inventory shading from learning.
5. Move the remaining `analysis/*.csv` results into `results/` (A10).
