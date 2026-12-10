"""Run each frozen synthetic resource arm in a fresh subprocess."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "experiments/natlog_h1/run_synthetic_resource_preflight.py"
SEEDS = (7301, 7302, 7303, 7304, 7305)


def launch(mode, seed=None):
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "5"
    env["OPENBLAS_NUM_THREADS"] = "5"
    env["MKL_NUM_THREADS"] = "5"
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + "/tmp/legacy-natlog-spacy38/lib/python3.12/site-packages"
    cmd = [sys.executable, str(RUNNER), mode]
    if seed is not None:
        cmd.append(str(seed))
    start = time.perf_counter()
    p = subprocess.run(cmd, cwd=ROOT, env=env, text=True, capture_output=True)
    elapsed = time.perf_counter() - start
    if p.returncode:
        return {"status": "FAIL", "mode": mode, "seed": seed, "seconds": elapsed,
                "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    row = json.loads(p.stdout)
    row["worker_wall_seconds_including_startup"] = elapsed
    row["mode"] = mode
    return row


def main():
    result = {"status": "PASS_ISOLATED_SYNTHETIC_RESOURCE_PREFLIGHT_ONLY",
              "dense_fits": [launch("dense-fit", s) for s in SEEDS],
              "sparse_fits": [launch("sparse-fit", s) for s in SEEDS],
              "parser_profile": launch("parser-worker"),
              "lookup_profile": launch("lookup")}
    failures = [x for k in ("dense_fits", "sparse_fits") for x in result[k] if x.get("status") == "FAIL"]
    failures += [result[k] for k in ("parser_profile", "lookup_profile") if result[k].get("status") == "FAIL"]
    if failures:
        result["status"] = "FAIL_ISOLATED_RESOURCE_WORKER"
        result["failures"] = failures
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
