"""Shared plumbing: where results go, how seeds are summarised, how jobs run in parallel."""
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
WORKERS = min(6, max(1, (os.cpu_count() or 2) - 2))


def clean(x, digits=10):
    """Plain JSON types; floats rounded to `digits` significant digits; NaN is an error, not a value."""
    if isinstance(x, dict):
        return {str(k): clean(v, digits) for k, v in x.items()}
    if isinstance(x, (list, tuple)) or type(x).__name__ == "ndarray":
        return [clean(v, digits) for v in x]
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float):
        if not math.isfinite(x):
            raise ValueError("non-finite number in results")
        return float(f"{x:.{digits}g}")
    return x


def save(name, seeds, note, data, digits=10):
    RESULTS.mkdir(exist_ok=True)
    out = {"meta": {"command": f"python -m experiments.{name}", "seeds": list(seeds), "note": note}, **clean(data, digits)}
    (RESULTS / f"{name}.json").write_text(json.dumps(out, separators=(",", ":"), allow_nan=False) + "\n")
    print(f"results/{name}.json written")


def mean_se(values):
    """Mean and standard error over independent seeds (sample sd / sqrt n)."""
    n = len(values)
    if n < 2:
        raise ValueError("need at least two seeds for a standard error")
    m = math.fsum(values) / n
    return {"mean": m, "se": math.sqrt(math.fsum((v - m) ** 2 for v in values) / (n - 1) / n), "n": n}


def parallel(fn, jobs):
    """fn(*job) for each job, in worker processes; results in job order."""
    with ProcessPoolExecutor(WORKERS) as ex:
        return [f.result() for f in [ex.submit(fn, *j) for j in jobs]]
