#!/usr/bin/env python3
"""Verify exact predictions and recorded metrics against the historical HDC pilot."""
import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_checksums(run, repo_relative=False):
    for line in (run / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        candidate = run / name.strip()
        if repo_relative and not candidate.is_file():
            candidate = run.resolve().parents[1] / name.strip()
        assert sha256(candidate) == digest, f"checksum mismatch: {name}"


def verify(old_dir, run):
    verify_checksums(old_dir, repo_relative=True)
    verify_checksums(run)
    old = json.loads((old_dir / "hdc_revival_results.json").read_text())
    new = json.loads((run / "hdc_revival_results.json").read_text())
    old_env, new_env = old["environment"], new["environment"]
    for key in ("D", "teacher_epochs", "student_epochs", "split_seed", "n_train", "n_test"):
        assert old_env[key] == new_env[key], (key, old_env[key], new_env[key])
    assert old["test_labels"] == new["test_labels"]
    assert old["test_indices"] == new["test_indices"]
    assert old["predictions"] == new["predictions"], "one or more clean predictions differ"
    assert len(old["rows"]) == len(new["rows"]) == 21
    for x, y in zip(old["rows"], new["rows"]):
        assert (x["seed"], x["model"]) == (y["seed"], y["model"])
        for key in ("correct", "n", "acc", "noisy_acc", "shift_acc", "teacher_agreement", "bytes"):
            assert x[key] == y[key], (x["seed"], x["model"], key, x[key], y[key])
    m = json.loads((run / "reproduction_manifest.json").read_text())
    assert m["runner_sha256"] == "24bc8159217db8d497b4de483f58275b0584d00c3dd22d9b244c503a3a8d1315"
    assert m["seed_set"] == [11, 22, 33]
    measurement = json.loads((run / "measurement.json").read_text())
    assert measurement["exit_code"] == 0
    assert math.isfinite(measurement["wall_seconds"]) and measurement["child_peak_rss_kib"] > 0
    print("REPRODUCED: 21 method/seed rows and all 9,450 clean predictions exactly match.")
    print(f"Shared split: {new_env['n_train']} train / {new_env['n_test']} test; Python {old_env['python']} -> {new_env['python']}")
    for model in new["predictions"]["11"]:
        acc = statistics.mean(r["acc"] for r in new["rows"] if r["model"] == model)
        latency = statistics.median(r["b1_us"] for r in new["rows"] if r["model"] == model)
        print(f"{model}: accuracy={100*acc:.2f}%, batch1_median={latency:.2f} us")
    print(f"Wall={measurement['wall_seconds']:.3f}s, child peak RSS={measurement['child_peak_rss_kib']} KiB")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--historical", type=Path, required=True)
    p.add_argument("--run", type=Path, required=True)
    a = p.parse_args()
    verify(a.historical, a.run)
