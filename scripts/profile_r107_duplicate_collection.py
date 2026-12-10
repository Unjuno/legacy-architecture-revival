#!/usr/bin/env python3
"""Profile a small temporary duplicate collection; never uses registered data."""
from __future__ import annotations

import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location(
    "check_r107_independent_auditor", ROOT / "scripts/check_r107_independent_auditor.py"
)
mechanics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mechanics)
from experiments.faustus_r107 import auditor


def make_collection() -> list[dict]:
    rows = []
    for i in range(6):
        record, _manifest = mechanics.hand_authored_manifest_fixture()
        record["cluster_root_seed"] = 0
        record["graph_uid"] = f"fit/0/{i}"
        record["graph_index"] = i
        rows.append(record)
    # Six exact copies, each under deterministic bijective relabelings.
    for i, source in enumerate(list(rows)):
        permutation = [(node * 37 + i + 1) % 80 for node in range(80)]
        clone = dict(source)
        clone["split"], clone["cluster_root_seed"] = "dev", 0
        clone["graph_index"] = i
        clone["graph_uid"] = f"dev/0/{i}"
        clone["primitive_facts"] = [[permutation[s], label, permutation[t]] for s, label, t in source["primitive_facts"]]
        clone["marker_origins"] = [[marker, permutation[node]] for marker, node in source["marker_origins"]]
        clone["candidate_targets"] = [permutation[node] for node in source["candidate_targets"]]
        rows.append(clone)
    # Six changed-label controls are structurally different while retaining shape.
    for i, source in enumerate(list(rows[:6])):
        clone = dict(source)
        clone["split"], clone["cluster_root_seed"] = "confirm", 0
        clone["graph_index"] = i
        clone["graph_uid"] = f"confirm/0/{i}"
        facts = [row[:] for row in source["primitive_facts"]]
        first = facts[0]
        first[1] = "V" if first[1] != "V" else "I"
        clone["primitive_facts"] = facts
        rows.append(clone)
    return rows


def run(output: Path) -> dict:
    rows = make_collection()
    hash_runs, duplicate_runs = [], []
    hashes = None
    for _ in range(5):
        start = time.perf_counter()
        hashes = [auditor._role_wl_hash(record) for record in rows]
        hash_runs.append(time.perf_counter() - start)
        start = time.perf_counter()
        pairs = auditor.duplicate_pairs(rows)
        duplicate_runs.append(time.perf_counter() - start)
    assert pairs
    cross_split = [(a, b) for a, b, _method in pairs if rows[a]["split"] != rows[b]["split"]]
    assert cross_split
    report = {
        "status": "TEMPORARY_MECHANICS_COLLECTION_PROFILE_NOT_REGISTERED_DATA",
        "record_count": len(rows),
        "composition": {"base_sparse": 6, "relabelled_sparse_duplicates": 6, "changed_label_controls": 6},
        "registered_records_created": 0,
        "labels_created": 0,
        "models_created": 0,
        "all_wl_bucket_sizes": {key: hashes.count(key) for key in sorted(set(hashes))},
        "wl_hash_seconds_median_of_5": statistics.median(hash_runs),
        "complete_duplicate_scan_seconds_median_of_5": statistics.median(duplicate_runs),
        "exact_duplicate_pair_count": len(pairs),
        "cross_split_duplicate_pair_count": len(cross_split),
        "pairs_unfiltered": len(rows) * (len(rows) - 1) // 2,
        "networkx_version": __import__("networkx").__version__,
        "limitations": [
            "Small deterministic fixture collection, not random or registered graphs.",
            "Changed-label controls may still be WL collisions; exact VF2 is the authority.",
            "No dense records, realistic degrees, full 500-record split, or three-split cost.",
            "Complete scan timing includes WL hashing, bucket formation and VF2 calls.",
            "No semantic labels, task accuracy, model, or full-route inference cost.",
        ],
    }
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    print(json.dumps(run(parser.parse_args().output), sort_keys=True, indent=2))
