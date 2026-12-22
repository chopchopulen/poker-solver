# Rules for this repo
- Audit before features. Never change code or parameters to make a number look better.
- Every number in a doc or dashboard comes from results/*.json written by code. Never type one by hand.
- Use fixed, listed seeds. Report mean ± SE across seeds, never one good run.
- If something looks wrong, log it in AUDIT.md. Don't quietly fix or hide it.
- Tests check against independent ground truth, never against the code's own definitions.
- I'm away. Never ask me questions or wait for approval. When a choice is mine,
  pick the conservative option, log it in DECISIONS.md, and keep going.
- Keep PROGRESS.md current (done, next, open issues). If your context resets, read it first and resume.
- Commit on this branch after every phase. Never push, force-push, rebase, or reset --hard.
- Stay inside this repo. Install packages only into .venv or node_modules. Touch nothing else on my computer.
- Explain things as if to a strong math student who didn't write this code.
