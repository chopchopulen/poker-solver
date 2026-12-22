# Audit, experiments and dashboard: plan

**Goal:** prove the solvers right against ground truth that shares no code with them, measure what matters for a trading interview, and show it in an offline dashboard where every number traces to `results/*.json`.

**Architecture:** `oracle/` re-implements each game's rules and solves it by linear programming. `experiments/*.py` write `results/*.json`. `dashboard/build.py` packs those into `dashboard/data.js`; `scripts/build_docs.py` fills numbers into the written docs.

**Spec:** `PROMPT.md`. **Rules:** `CLAUDE.md`. **Execution:** inline, no approval stops (DECISIONS D2).

## Constraints
- Seeds are fixed and listed in each results file. Random quantities are mean ± SE across seeds.
- `oracle/` never imports `games/`, `solvers/` or `eval/`.
- Dashboard opens by double-click, offline, no CDN.
- No new games, no big rewrites, no parameter tuned after seeing its result.

## Phase 2: correctness tests
| File | Proves | Ground truth |
|---|---|---|
| `oracle/sequence_form.py` | Exact game value and best response for any finite two-player zero-sum game, from a list of terminal outcomes | Von Stengel's sequence-form LP, solved by HiGHS |
| `oracle/rules.py` | Kuhn, Leduc and market-making outcomes written from the rules | Written rules, not `games/` |
| `tests/test_oracle.py` | The oracle itself: Kuhn = -1/18, matching pennies, a biased coin game | Hand-solved values |
| `tests/test_ground_truth.py` | CFR value inside the LP value's tolerance; repo best response = LP best response on equilibrium, uniform and random profiles; valid distribution at every infoset, for Kuhn, Leduc and market making (1 and 2 rounds) | `oracle/` |
| `tests/test_pushfold_truth.py` | LP value matches CFR+ at 5, 10, 20 BB; AA always shoves at 1-20 BB; valid probabilities | LP over 169 classes |
| `tests/test_mm_ledger.py` | cash + inventory x V = reported P&L, every round, 1- and 2-round games; P&L parts add up | A separate ledger that only sees fills |
| `tests/test_mm_spread.py` | For any taker strategy, a wider spread at the same mid never costs the maker when the taker best-responds | Direct enumeration |

Push/fold tightening is flagged by the experiment, not asserted: a real equilibrium may contain such gaps.

## Phase 3: experiments
| ID | File | Measures | Why it matters in an interview |
|---|---|---|---|
| E1 | `ground_truth.py` | LP value vs CFR+ value and exploitability, all four games | "How do you know it's right?" |
| E2 | `convergence.py` | Exploitability vs iterations, tree nodes and seconds, log-log slope; MCCFR over 10 seeds | Variance vs cost trade-off |
| E3 | `pushfold_ranges.py` | Ranges and EV edge, 1-20 BB; HoldemResources comparison at 5-20 BB; per-hand threshold on a 0.1 BB grid; every hand and depth where the range tightens; **how exploitable the published chart is in our model** | Turns "98% agree" into chips |
| E4 | `pushfold_noise.py` | Ten independently seeded equity tables: how far ranges and values move | Are disagreements noise? |
| E5 | `pushfold_heuristics.py` | EV lost by shove-top-X%, always-shove and similar, vs the Nash caller and vs a best responder | Cost of a simple rule |
| E6 | `mm_matches.py` | Our maker and a fair-value maker vs random, informed, insider and adaptive takers; 20 seeds; edge per trade, fill rate, adverse selection, P&L; exact EV as a check | Market-making P&L attribution |
| E7 | `mm_structure.py` | (a) wider spread grids: does the maker always take the widest? (b) worst-case cost of quoting fair value, which reveals the maker's card (c) value of updating the second quote after a fill, vs not | Adverse selection, information leakage, inventory skew |
| E8 | `kuhn_trace.py` | Regret, current and average strategy per infoset, by iteration | Feeds the "How CFR works" page |
| E9 | `leduc_agents.py` | Adaptive agent (both caps) vs 4 bots and equilibrium over 10 seeds; exact exploitability of the policy it ends with | Exploiting vs being exploitable |

`RESULTS.md` is generated.

## Phase 4: dashboard (`dashboard/`)
Plain HTML, local Plotly, one shared `style.css`. Pages: Overview, Convergence, Range explorer, How CFR works, Market making, and (added) Exploiting opponents. Every displayed number is written by JavaScript from `data.js`; static HTML contains no result numbers.

## Phase 5: verify and explain
Headless Chrome opens every page at desktop and phone width, drives the controls, fails on console errors and blank charts, and compares every displayed number with `results/`. Then EXPLAIN.md, INTERVIEW_QA.md (25 questions), REPORT.md.

## Cut from the brief, or changed
- **Inventory skew as usually meant** (shading quotes to shed risk) does not exist here: players are risk-neutral and V is paid at the end, so holding inventory costs nothing. What the two-round game does have is an *information* skew: a buy says V is probably high. E7c measures that and calls it that.
- **CFR+ vs vanilla** kept. Linear CFR skipped: a third variant adds a curve, not an insight.

## Weak spots in this plan and how I'll handle them
1. **The oracle could share my misreading of a rule.** Kuhn has a published value, which anchors the method. For the other games the oracle is written from the stated rules in a different form (terminal lists, not a state machine).
2. **LP equilibria are not unique.** Compare values and exploitability, never strategies.
3. **"Informed taker" is ambiguous.** Three are defined: informed (best response knowing its own card), insider (also sees the hidden card, which our maker was not solved against), adaptive (starts ignorant, learns only from revealed outcomes).
4. **The adaptive taker's result depends on match length.** Length is fixed before running and the learning curve is shown, not only the total.
5. **Fair-value maker is a straw man if chosen badly.** It uses the nearest grid mid to its own E[V | card] and the same spread as our maker, so the only difference is what the quote reveals.
6. **CFR+ strategies off the equilibrium path are arbitrary (AUDIT A9).** Any comparison that changes one side uses a best-responding opponent.
7. **Timing is load-dependent.** Node counts are the headline cost; seconds are shown as context.
8. **Slope fits can be cherry-picked by window.** Window fixed now: the last factor of 10 in iterations.
9. **The published chart rounds to 0.1 BB and simplifies three hands.** Compare at whole stacks, use its footnotes for those hands, and report the EV at stake.
10. **Ten 12k-board tables are noisier than the main 120k table.** Report their spread as is, and use their pooled average as one independent replicate of equal size.
11. **Few-seed SEs are themselves noisy.** State n everywhere; claim a difference only when it is large against its SE.

## Follow-ups (not in this run)
Price-sensitive noise traders, risk aversion or inventory penalty, more than two quoting rounds, 6-max or ICM push/fold, abstraction for larger poker, a compiled solver.
