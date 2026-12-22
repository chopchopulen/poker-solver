"""Does the dashboard show what results/ says? Run: python -m tests.check_dashboard [--shots DIR]

Drives every page in headless Chrome (tests/browser/crawl.mjs), then re-reads results/*.json with separate Python code
and checks each number and each chart trace. Needs Chrome, and `npm install` in tests/browser."""
import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from scripts.build_docs import load, lookup, show

ROOT = Path(__file__).resolve().parent.parent


def expand(data, path):
    if m := re.search(r"\{([^}]+)\}", path):
        return [p for k in m.group(1).split(",") for p in expand(data, path.replace(m.group(0), k, 1))]
    parts = path.split("/")
    if "*" not in parts:
        return [path]
    i = parts.index("*")
    n = len(lookup(data, "/".join(parts[:i])))
    return [q for j in range(n) for q in expand(data, "/".join([*parts[:i], str(j), *parts[i + 1:]]))]


def pull(data, path):
    v = [lookup(data, p) for p in expand(data, path)]
    return v[0] if len(v) == 1 and isinstance(v[0], list) else v


def same(a, b):
    return len(a) == len(b) and all(math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-9) for x, y in zip(a, b))


def check_trace(data, t):
    """None if the trace matches results/, else what is wrong. An unlabelled trace is itself an error."""
    m = t.get("meta") or {}
    if "cumulative" in m:
        total, want = 0, []
        for v in pull(data, m["cumulative"])[:len(t["y"])]:
            want.append(total := total + v)
        return None if same(t["y"], want) else "running total wrong"
    if "meanOf" in m:
        paths = lookup(data, m["meanOf"])
        return None if same(t["y"], [math.fsum(c) / len(paths) for c in zip(*paths)]) else "mean path wrong"
    if "band" in m:
        d = lookup(data, m["band"])
        want = [a + s for a, s in zip(d["mean"], d["se"])] + [a - s for a, s in zip(d["mean"], d["se"])][::-1]
        return None if same(t["y"], want) else "band wrong"
    if not m:
        return None if len(t["x"]) == 1 else "trace has no source"  # the CFR page's position marker
    for axis in ("x", "y", "err"):
        if axis in m:
            want = [v * m.get("sy", 1) if axis == "y" else v for v in pull(data, m[axis])]
            if not same(t[axis], want):
                return f"{axis} does not match {m[axis]}"
    return None


def static_digits():
    """Numbers typed into the HTML by hand. Allowed ones are rules of the games or settings, not results."""
    out = []
    for f in sorted((ROOT / "dashboard").glob("*.html")):
        body = re.sub(r"<script.*?</script>|<[^>]+>", " ", f.read_text().split("<body>")[1], flags=re.S)
        out += [f"{f.stem}: {m.group(0).strip()}" for m in re.finditer(r"\S*\s?\S*\d[\d.,]*\S*\s\S*", body)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default=None)
    a = ap.parse_args()
    out = Path(a.shots or tempfile.mkdtemp())
    subprocess.run(["node", str(ROOT / "tests/browser/crawl.mjs"), str(out)], check=True, timeout=300)
    seen, data = json.loads((out / "seen.json").read_text()), load()
    bad = list(seen["problems"])

    packed = (ROOT / "dashboard/data.js").read_text()
    if json.loads(packed[packed.index("=") + 1:].rstrip().rstrip(";")) != data:
        bad.append("data.js is out of date: run python -m dashboard.build")
    n_num = n_tr = 0
    for page, items in seen["numbers"].items():
        for spec, text in items:
            n_num += 1
            path, f = spec.split("|", 1)
            want = show(lookup(data, path), f)
            if text.replace("−", "-") != want:
                bad.append(f"{page}: {path} shows {text!r}, results say {want!r}")
    for page, traces in seen["traces"].items():
        for t in traces:
            n_tr += 1
            if err := check_trace(data, t):
                bad.append(f"{page} #{t['plot']} {t.get('name')}: {err}")
    # The hand grids are painted, not labelled: count the painted cells against the results
    pf = data["pushfold_ranges"]
    n_grid = 0
    for page, box in (("index", "hs"), ("ranges", "s")):
        for st in seen["states"][page]:
            c = st["controls"]
            if c.get("view") == "edge":
                continue
            d, act = pf["stacks"][c[box]], c.get("act", "shove")
            g = st["grids"][0]
            differ = sum((p >= 0.5) != (r == 1) for p, r in zip(d[act], d[f"ref_{act}"]))
            want = {"n": 169, "in": sum(p >= 0.5 for p in d[act]),
                    "differ": differ if page == "ranges" and int(c[box]) >= 5 else 0}
            n_grid += 1
            if {k: g[k] for k in want} != want:
                bad.append(f"{page}: grid at {c} shows {g}, results say {want}")
    print("Numbers typed into HTML (should be rules or settings only):", *static_digits(), sep="\n  ")
    print(f"{n_num} numbers, {n_tr} chart traces, {n_grid} hand grids checked over "
          f"{sum(map(len, seen['states'].values()))} page states; {len(bad)} problems")
    print(*bad[:40], sep="\n")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
