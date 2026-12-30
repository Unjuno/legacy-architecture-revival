#!/usr/bin/env python3
"""Descriptive bit-accuracy and logical-work analysis of an audited R28 run."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unpack(value: str) -> np.ndarray:
    return np.unpackbits(np.frombuffer(bytes.fromhex(value), dtype=np.uint8), bitorder="little")[:256]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, type=Path)
    args = ap.parse_args()
    run = args.run
    manifest = json.loads((run / "run_manifest.json").read_text())
    audit = json.loads((run / "independent_audit.json").read_text())
    if audit["status"] != "PASS_INDEPENDENT_MECHANICS_AUDIT":
        raise RuntimeError("analysis requires a passing independent audit")
    cells = defaultdict(lambda: {"rows": 0, "sdm_bits": 0, "sdm_n": 0, "nn_bits": 0, "nn_n": 0, "sdm_empty": 0, "sum_active": 0, "sum_write_active": 0})
    with (run / "predictions.jsonl").open() as f:
        for line in f:
            r = json.loads(line)
            gold = unpack(r["gold"])
            nn = unpack(r["nearest"])
            key = (r["load"], r["radius"], r["flips"])
            c = cells[key]
            c["rows"] += 1
            c["nn_bits"] += int(np.count_nonzero(nn == gold)); c["nn_n"] += len(gold)
            c["sum_active"] += r["active_locations"]
            c["sum_write_active"] += r["write_active_locations"]
            if r["sdm"] is None:
                c["sdm_empty"] += 1
            else:
                pred = unpack(r["sdm"])
                c["sdm_bits"] += int(np.count_nonzero(pred == gold)); c["sdm_n"] += len(gold)
    summaries = []
    for (load, radius, flips), c in sorted(cells.items()):
        summaries.append({"load": load, "radius": radius, "flips": flips, "rows": c["rows"],
                          "sdm_bit_accuracy_nonempty_only": c["sdm_bits"] / c["sdm_n"] if c["sdm_n"] else None,
                          "sdm_nonempty_rows": c["sdm_n"] // 256, "sdm_empty_rows": c["sdm_empty"],
                          "nearest_bit_accuracy": c["nn_bits"] / c["nn_n"],
                          "mean_read_active_locations": c["sum_active"] / c["rows"],
                          "mean_write_active_locations": c["sum_write_active"] / c["rows"]})
    # Logical bit-position and counter-addition estimates, not hardware instruction counts.
    logical = []
    for load in manifest["loads"]:
        for radius in manifest["radii"]:
            rows = [r for r in summaries if r["load"] == load and r["radius"] == radius]
            avg_read_active = float(np.mean([r["mean_read_active_locations"] for r in rows]))
            avg_write_active = float(np.mean([r["mean_write_active_locations"] for r in rows]))
            logical.append({"load": load, "radius": radius,
                            "sdm_query_hamming_bit_positions": manifest["M"] * manifest["key_bits"],
                            "sdm_query_counter_additions_approx": avg_read_active * manifest["value_bits"],
                            "sdm_build_hamming_bit_positions_per_episode": load * manifest["M"] * manifest["key_bits"],
                            "sdm_build_counter_additions_approx_per_episode": load * avg_write_active * manifest["value_bits"],
                            "nearest_query_hamming_bit_positions": load * manifest["key_bits"],
                            "nearest_return_value_bits": manifest["value_bits"],
                            "interpretation": "algorithmic workload estimates; not measured machine instructions"})
    out = {"source_predictions_sha256": sha(run / "predictions.jsonl"), "source_audit_sha256": sha(run / "independent_audit.json"),
           "analyzer_sha256": sha(Path(__file__)),
           "descriptive_condition_summaries": summaries, "logical_work_estimates": logical,
           "analysis_limits": ["bit accuracy excludes SDM empty reads; empty-read count is reported separately", "operation counts are logical estimates, not hardware counters"]}
    out_path = run / "analysis.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    (run / "analysis.sha256").write_text(sha(out_path) + "  analysis.json\n")
    print(json.dumps({"status": audit["status"], "analysis": str(out_path), "rows": audit["predictions_replayed"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
