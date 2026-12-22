# DECISIONS

Choices made while the owner was away. Each one is the conservative option and is easy to reverse.

| # | Decision | Why |
|---|---|---|
| D1 | The finished phase 1-10 task list moved to `docs/archive/PLAN_phases_1-10.md`; `PLAN.md` is now the plan for this run. | The prompt asks for a new PLAN.md. Nothing is lost. |
| D2 | Skill workflows that stop for approval (brainstorming, plan sign-off) run without the stop. | CLAUDE.md says never to wait for approval. |
| D3 | No third-party skills installed. | Nothing found was relevant and well established, and installs land outside this repo. |
| D4 | SciPy and pytest-xdist added to `.venv` and `requirements.txt`. | SciPy's LP solver gives ground truth that shares nothing with CFR. xdist runs test files in parallel. |
| D5 | Log files (AUDIT, DECISIONS, PROGRESS) may quote numbers as evidence, naming the source. RESULTS, EXPLAIN, INTERVIEW_QA, REPORT and the dashboard are generated from `results/*.json`. | A log records what was seen at the time; a published number must stay in sync with code. |
| D6 | Push/fold reference is the HoldemResources.net heads-up Nash table (no ante), downloaded and parsed by code. | It is a published chart covering all 169 hands up to 20 BB. The site states no reuse terms for the table that I could find, so only the numeric thresholds are stored, with attribution. The repo is already public, so the terms still need checking. |
| D7 | Pushed branch `dashboard` to GitHub on 2026-12-21, without merging it into `main`. | The owner asked for the push, which overrides the no-push rule for this one time. Merging was not mentioned, so `main` is left for the owner. |
| D8 | Merged `dashboard` into `main` by fast-forward and pushed `main` on 2026-12-21. | The owner approved it. `main` had no newer commits, so no history was rewritten. |
