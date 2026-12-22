## Dashboard and verified results
Open `dashboard/index.html` by double-clicking it. It works offline. Every number on it comes from `results/*.json`.

- **Right answers.** CFR+ matches an independently written linear program on every game: Leduc {{ground_truth/games/leduc/cfr_value|.5f}} against {{ground_truth/games/leduc/lp_value|.5f}} exact.
- **Matches a published chart.** {{pushfold_ranges/summary/agree_pct|.1f}}% of {{pushfold_ranges/summary/decisions|,d}} push/fold decisions from 5 to 20 BB agree with the HoldemResources Nash chart, and the rest are near-ties worth at most {{pushfold_ranges/summary/max_edge_of_disagreement|.3f}} BB.
- **Market making, explained.** The maker always quotes the widest spread because noise traders in this game ignore price. Quoting fair value gives away its card and costs {{mm_structure/signalling/fair_value/loss_vs_game_value|.3f}} per round in the worst case.
- **Exploiting has a price.** The adaptive Leduc agent wins {{leduc_agents/adaptive/1.0/always_call/mbb|pm .0f}} mbb per hand from a calling station, but its policy can then be beaten for {{leduc_agents/adaptive/1.0/always_call/exploitability|pm .0f}}.

Details: [RESULTS.md](RESULTS.md), [EXPLAIN.md](EXPLAIN.md), [INTERVIEW_QA.md](INTERVIEW_QA.md), [AUDIT.md](AUDIT.md). Reproduce everything with `python -m experiments.run_all` (about ten minutes).
