Read CLAUDE.md first. I'm away for this whole run, so work start to finish
without me. Be thorough: inventory, plan, test, build, verify.

PHASE 0 - Inventory (no code changes)
Read every file and run the existing tests. Write AUDIT.md: which games and
solvers exist (CFR variant, push/fold, market-making game), how each runs,
what's tested, what fails, anything suspicious.

PHASE 1 - Plan
Write PLAN.md starting from the BRIEF below, and improve it: cut what doesn't
fit what exists, and add analyses or pages that would make this stronger for
a quant trading interview. Every addition must produce a measured result I
can explain. No new games and no big rewrites; list those as follow-ups.
Add a section "Weak spots in this plan and how I'll handle them", revise,
then start.

PHASE 2 - Correctness tests from your plan. Fix only real bugs; log each in AUDIT.md.
PHASE 3 - Experiments from your plan -> results/*.json + RESULTS.md.
PHASE 4 - Dashboard from your plan.
PHASE 5 - Verify and explain (see FINISH).

After every phase: run all tests, update PROGRESS.md, commit.

BRIEF
Tests:
- Kuhn poker: player 1's game value converges to -1/18; exploitability -> 0.
- Exploitability from an independent best-response computation.
- Every strategy is a valid probability distribution at every info set.
- Push/fold: AA always shoves; flag any stack depth where the shove range
  tightens as stacks get shorter.
- Market-making game: P&L identity closes (cash + inventory at fair value = reported P&L).
Experiments:
- Exploitability vs iterations for each game (log-log).
- Push/fold ranges at 5-20bb vs a published Nash push/fold chart. If you
  can't get a real reference chart, say so. Never reconstruct one from memory.
- Market-making game: our strategy vs random, informed and adaptive opponents,
  20 seeds: edge per trade, fill rate, adverse selection, P&L as mean ± SE.
Optional, if they fit:
- Vanilla CFR vs CFR+ (or Linear CFR) convergence speed.
- Push/fold: EV lost by simple heuristics (e.g. shove top X%) vs Nash.
- Market-making game: quoting with vs without inventory skew.
Dashboard (dashboard/):
- Static HTML + Plotly.js saved locally, so it works offline and on GitHub Pages.
- A build script turns results/*.json into dashboard/data.js, so the page
  opens by double-click (browsers block reading JSON files from disk).
- Dark, clean style in one shared CSS file I can reuse for other projects.
- Pages: Overview (headline numbers from data, links); Convergence curves;
  Range explorer (13x13 heatmap, stack slider, reference overlay with
  disagreements highlighted); How CFR works (step through Kuhn poker one
  iteration at a time: regrets, current and average strategy per info set);
  Market-making game (P&L paths across seeds, edge by opponent with error
  bars, replay of one game's quotes and fills).

FINISH
- Open each page in a headless browser and screenshot it; fix anything blank
  or broken. If a headless browser can't be installed, log it and skip.
- Check every number on every page matches results/.
- Write EXPLAIN.md (each method and result in plain language) and
  INTERVIEW_QA.md (25 questions an interviewer would ask, with answers).
- Write REPORT.md and print it at the end: what you changed per phase,
  every headline number with its source file and how to reproduce it, bugs
  found, decisions you made for me, what isn't claimable and why, how to
  open the dashboard, and follow-ups.
