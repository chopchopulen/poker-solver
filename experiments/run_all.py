"""Run every experiment in dependency order (about ten minutes), then rebuild the docs and the dashboard data."""
import subprocess
import sys

STEPS = ["experiments.ground_truth", "experiments.convergence", "experiments.kuhn_trace", "experiments.pushfold_ranges",
         "experiments.pushfold_noise", "experiments.pushfold_heuristics", "experiments.mm_matches",
         "experiments.mm_structure", "experiments.leduc_agents", "scripts.build_docs", "dashboard.build"]

if __name__ == "__main__":
    for step in STEPS:
        print("==", step, flush=True)
        subprocess.run([sys.executable, "-m", step], check=True)
