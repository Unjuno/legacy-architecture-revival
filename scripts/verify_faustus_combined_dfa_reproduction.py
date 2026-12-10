#!/usr/bin/env python3
"""Audit a replay of the combined-vs-disjoint DFA synthetic comparison."""
import argparse
import hashlib
import json
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    "seed", "nodes", "base_out_degree", "marker_count", "total_graph_edges",
    "marker_property_counts", "accepted_record_count", "candidate_count",
    "combined_state_expansions", "disjoint_state_expansions",
    "combined_edge_attempts", "disjoint_edge_attempts",
    "accepted_records_match", "candidates_match", "table3_pair_counts",
)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git_head():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def audit(old_path, new_path):
    old = json.loads(old_path.read_text())
    new = json.loads(new_path.read_text())
    mismatches = []
    if len(old) != 24 or len(new) != 24:
        mismatches.append({"kind": "row_count", "old": len(old), "new": len(new), "expected": 24})
    for index, (a, b) in enumerate(zip(old, new)):
        for field in FIELDS:
            if a.get(field) != b.get(field):
                mismatches.append({"row": index, "field": field, "old": a.get(field), "new": b.get(field)})
    lower_states = [r["combined_state_expansions"] < r["disjoint_state_expansions"] for r in new]
    lower_edges = [r["combined_edge_attempts"] < r["disjoint_edge_attempts"] for r in new]
    time_ratios = [r["disjoint_recognition_time_ns"] / r["combined_recognition_time_ns"] for r in new]
    script = Path(__file__).resolve()
    engine = ROOT / "experiments/faustus_minimal/combined_dfa_audit.py"
    dfa = ROOT / "experiments/faustus_minimal/marker_states.py"
    status = "PASS_REPRODUCTION_AND_OPERATION_COUNTS" if not mismatches and all(lower_states) and all(lower_edges) else "FAIL_REPRODUCTION"
    return {
        "status": status,
        "classification": "exploratory reproduction; timing descriptive; H3_NOT_TESTED",
        "old_rows": len(old), "new_rows": len(new), "compared_fields_per_row": len(FIELDS),
        "structural_mismatch_count": len(mismatches), "mismatches": mismatches,
        "combined_fewer_state_expansions": sum(lower_states),
        "combined_fewer_edge_attempts": sum(lower_edges),
        "recognition_timing_faster_cases": sum(x > 1 for x in time_ratios),
        "recognition_ratio_median": statistics.median(time_ratios),
        "recognition_ratio_min": min(time_ratios),
        "recognition_ratio_max": max(time_ratios),
        "recognition_disjoint_over_combined_ratios": time_ratios,
        "replay_environment": {
            "git_head_at_audit": git_head(),
            "audit_script_sha256": sha256(script),
            "experiment_runner_sha256": sha256(engine),
            "dfa_engine_sha256": sha256(dfa),
        },
        "old_sha256": sha256(old_path), "new_sha256": sha256(new_path),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--old", type=Path, required=True)
    p.add_argument("--new", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    args = p.parse_args()
    report = audit(args.old, args.new)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "recognition_disjoint_over_combined_ratios"}, indent=2))
    if report["status"] != "PASS_REPRODUCTION_AND_OPERATION_COUNTS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
