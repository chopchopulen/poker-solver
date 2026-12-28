# AUDIT

What exists, how it runs, what is tested, what looks wrong. Entries are never deleted; a fix is appended to its entry.
Numbers quoted here are evidence for an entry and name their source. Published docs and the dashboard take numbers only from `results/*.json`.

## 1. Inventory

### Games
| Game | File | Shape |
|---|---|---|
| Kuhn poker | `games/kuhn.py` | 3 cards, ante 1, one bet of 1. 12 infosets. Closed-form equilibrium family, value -1/18 to player 1. |
| Leduc poker | `games/leduc.py` | 6 cards, 2 rounds, bets 2 then 4, at most 2 raises per round. |
| Market-making game | `games/market_making.py` | 3 cards dealt from 1..N, value V = their sum. Maker sees one card and quotes (mid, spread) from a grid. Taker buys, sells or passes; with probability `noise_prob` the taker is a uniform noise trader. 1 or 2 rounds. Zero-sum. |
| Push/fold | `solvers/pushfold.py`, `games/holdem_*.py` | Heads-up no-limit, blinds 0.5/1, small blind shoves or folds, big blind calls or folds. 169 hand classes. Not a `Game` subclass: it is a matrix-style game with its own vectorized solver. |

### Solvers
| Solver | File | Notes |
|---|---|---|
| Vanilla CFR | `solvers/cfr.py` | Full traversal, simultaneous updates, uniform averaging, strategy frozen within an iteration. |
| CFR+ | `solvers/cfr_plus.py` | Regrets floored at 0 after each pass, alternating updates, linear averaging. One "iteration" is two tree walks, so it costs about twice a vanilla iteration. |
| External-sampling MCCFR | `solvers/mccfr.py` | Seeded. Chance and opponent sampled, traverser enumerated. |
| Push/fold CFR+ | `solvers/pushfold.py` | Same algorithm, vectorized over 169 classes. |

### Evaluation, agents, play
`eval/best_response.py` (exact, infoset-level), `eval/exploitability.py`, `eval/game_value.py`, `eval/match.py` (mirrored deals).
`agents/`: equilibrium sampler, 4 fixed Leduc bots, exact exploiter, adaptive modeller. `play/`: terminal play and a push/fold lookup.

### How each runs
`python scripts/<name>.py`; outputs go to `analysis/*.csv` and `*.png`. Commands per result are listed in `analysis/results.md`.

## 2. What is tested
Baseline before any change: 124 tests, all pass. `verify_phase5/6/7/10.py` all pass.
Covered: payoffs of all games by hand, infoset keys hide cards, Kuhn equilibrium family, exploitability decreasing, match mirroring, no card leakage, evaluator ordering vs the `treys` library, equity spot checks by enumeration.

Not covered before this run:
- Exploitability was only ever checked with the repo's own best-response code (except push/fold in `verify_phase10.py`, which is independent, and one analytic Kuhn profile).
- No independent value for Leduc or for the market-making game.
- No P&L accounting test for the market-making game.
- No per-hand check that shove ranges widen as stacks shorten (only the total percentage).
- `test_only_legal_actions` and similar never check that every infoset holds a valid distribution for every game.

## 3. What fails
Nothing in the existing suite. One analysis script is wrong (A1).

## 4. Findings
Status: OPEN, FIXED, or NOTED (true, no code change needed).

**A1. Two-round market-making table averages over quotes the maker never makes. FIXED. Real bug.**
`scripts/mm_2round.py` reports the round-2 mid after a buy or a sell as an *unweighted* mean over all round-1 quotes. In equilibrium the maker plays only one or two of them. Strategies after a never-played quote are not pinned down by equilibrium, so they add noise to the table. Weighting by the maker's own round-1 probabilities (150-iteration solve, MM card 5) moves the buy/sell gap in the round-2 mid from about 1.0 to about 2.8. The `analysis/results.md` figure for card 5 came from the unweighted version.
Fix: `scripts/mm_2round.py` now weights each first quote by how often it is made and then followed by that fill, tested against hand-worked cases in `tests/test_mm_2round_table.py`. Card 5 after a 1000-iteration rerun: 12.72 after a buy, 9.93 after a sell (was 11.67 and 10.67). See A13 for what the gap means.

**A2. Doc error: which card has the largest quote deviation. NOTED.**
An earlier working note attributed the 3.22 maximum gap between quoted mid and E[V | card] to card 10. The csv shows it is card 2, as the README says.

**A3. Results rest on single seeds. FIXED for all new results** (MCCFR and Leduc agents 10 seeds, market-making matches 20). The old `analysis/*.csv` remain single-seed.
MCCFR on Leduc, all bot matches and all adaptive matches use one seed. Their confidence intervals come from hands within one run.

**A4. Adaptive-agent confidence intervals assume independent hands. FIXED** in `experiments/leduc_agents.py`, which uses the spread across seeds.
The agent learns during a match, so its results are correlated over time and the "iid pair means" interval in `eval/match.py` is not justified for it. Spread across independently seeded matches is the right error bar.

**A5. A test threshold was reached by changing the setup after a failure. NOTED.**
The "vs equilibrium" check failed at cap 0.3 with 6,000 pairs, then passed at cap 0.2 with 16,000 pairs. Raising the sample size was legitimate (the interval was too wide), but the cap changed at the same time. The multi-seed rerun reports both caps.

**A6. "Safe" was overstated in earlier notes. FIXED** (text corrected; exposure measured in `results/leduc_agents.json`). It was badly overstated: after playing equilibrium the cap-1.0 policy is exploitable for thousands of mbb per hand.
They called both caps "safe vs equilibrium". Statistically indistinguishable from zero loss to one opponent is not a bound against all opponents. The exact exploitability of the adaptive agent's policy was never computed.

**A7. "Spread is at its ceiling" was observed, not explained. FIXED** (explained in `tests/test_mm_spread.py`, measured in `results/mm_structure.json`).
In all configurations the maker quotes the widest spread. Earlier notes said a wider grid would be needed to see the spread widen with taker information. That looks wrong: noise traders here trade regardless of price, so widening the spread at a fixed mid can never hurt the maker. To be proved and tested.

**A8. Push/fold reference covers 9 to 11 BB only. FIXED** with a second published chart covering 5 to 20 BB (`data/reference/hrc_hu_nash.csv`).
The source comment describes the range strings as copied verbatim from the page. The target range is 5 to 20 BB.

**A9. Off-path strategies are not equilibrium play. NOTED.**
CFR leaves the taker's response to never-made quotes at whatever regrets it got at zero reach (often uniform). Using the stored taker strategy against a *different* maker would flatter that maker. Experiments must use a best-responding taker for such comparisons.

**A10. Legacy numbers live in `analysis/*.csv` and hand-written Markdown, not `results/*.json`. OPEN, contained.** New documents are generated; the older ones are kept as history.
This predates the current rule.

**A11. Time-budget benchmark depends on machine load. NOTED.**
`analysis/results.md` already says MCCFR reached a different iteration count on a rerun. Comparisons should use a machine-independent cost (tree nodes visited) next to seconds.

**A12. `scripts/bot_matches.py` imports a helper from `tests/`. NOTED.** Harmless, but scripts should not depend on tests.

**A13. The two-round game's "learning from fills" does not exist at the repo's settings. NOTED, docs corrected.**
With deck 6 and spread 4, an informed taker's estimate of V is never more than half a spread from the maker's mid of 11, so it never trades and every fill is noise. The exact value of seeing the first fill is 0. The mid moves after a fill in the CFR+ solution only because many second quotes are equally good. In settings where informed takers do trade, seeing the fill is worth a lot (`results/mm_structure.json`, `second_quote`).

**A14. Shoving ranges are not monotone in stack depth hand by hand. NOTED, expected.**
`verify_phase10.py` checks only that the total percentage falls with depth at whole stacks. On a 0.1 BB grid 43s, 53s, 63s and 65o leave the range and return as the stack shortens. The published chart footnotes the first three, so this is a property of the equilibrium, not a bug.

**A15. The published chart gives 65o a single cutoff near 2.4 BB; we also shove it at roughly 5.6 to 7.1 BB. NOTED.**
The value at stake there is about 0.0001 BB at 7 BB, well inside equity-table noise, so neither answer can be called wrong.

**A16. The Kuhn trace stored the final regrets in every frame. FIXED. Real bug, mine, found before any commit of the dashboard.**
`experiments/kuhn_trace.py` saved a reference to the solver's regret arrays instead of a copy, so iteration 1 showed the regrets of iteration 10,000. The strategies and exploitability were right; the regrets beside them were not. The dashboard check could not see it, because page and file agreed. `tests/test_results_consistency.py` now recomputes the next strategy from the regrets shown and checks iteration 1 against a calculation by hand; both failed before the fix.

**A17. Rounding error from the linear program was reported as a value. FIXED.**
Gains that are exactly zero in `results/mm_structure.json` were stored as numbers like -1e-16 and displayed as "-0.000". `experiments/mm_structure.py` now rounds gains to 12 decimals.

**A18. Market-making node counts were about 27% too high. FIXED. Mine, found in code review.**
`experiments/convergence.py` counts nodes by counting calls to `is_terminal`, and the market-making game calls that a second time inside `is_chance`. Counts for that game in `results/convergence.json` were 112,322 per CFR iteration for a tree of 88,561 nodes. Kuhn and Leduc were right, CFR and CFR+ were inflated equally, and no headline number used the wrong counts. `tests/test_results_consistency.py` now compares the count with a plain walk over each tree.

**A19. The dashboard could round differently from Python. FIXED. Found in code review.**
The tie rule treated 2.665 as an exact tie, which it is not in binary. No displayed number was affected. The same test file now compares the two on true and false ties.
