#!/usr/bin/env python3
"""Run preregistered R87 data-free finite View Application mechanics grid."""
from __future__ import annotations

import hashlib
import itertools
import json
import platform
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r87_view_application.mechanics import (  # noqa: E402
    build_case, run_marker_engine,
)
from scripts.verify_r87_view_application_mechanics import (  # noqa: E402
    oracle_decision, oracle_paths,
)

BUNDLES = {
    "no_view": (),
    "repair": (("repair", "Repair1", ("Good",)),),
    "nonrepair": (("other", "OtherTarget", ("OtherExpected",), "OtherExpected"),),
    "specificity_chain": (
        ("general", "Repair1", ("Good",)),
        ("specific", "Repair2", ("Repair1", "Good")),
    ),
    "incomparable_tie": (
        ("left", "A", ("Good",)),
        ("right", "B", ("Good",)),
    ),
    "same_target_two_edges": (
        ("left", "Shared", ("Good",)),
        ("right", "Shared", ("Good",)),
    ),
}


def canonical_hash(case: dict) -> str:
    value = {
        "facts": sorted(case["facts"]),
        "event": case["event"],
        "filler": case["filler"],
        "disjoint": sorted(case["disjoint"]),
    }
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def runtime_pairs(observed: dict, facts: list) -> list:
    pairs = {
        (row["concept"], src, dst)
        for row in observed["path_pairs"]
        for src, label, dst in facts
        if label == "V" and (src, dst) in zip(row["path_b"], row["path_b"][1:])
    }
    return [list(row) for row in sorted(pairs)]


def main() -> int:
    rows = []
    for (bundle_name, views), violation, depth, wrong_v, d_cycle, deadend in itertools.product(
        BUNDLES.items(), (False, True), range(4), (False, True), (False, True), (False, True)
    ):
        case = build_case(
            views=views,
            violation=violation,
            pre_depth=depth,
            wrong_direction=wrong_v,
            add_d_cycle=d_cycle,
            add_deadend=deadend,
        )
        config = {
            "view_bundle": bundle_name,
            "violation": violation,
            "d_chain_depth": depth,
            "v_direction": "reversed" if wrong_v else "normal",
            "d_cycle": d_cycle,
            "deadend_f_edge": deadend,
        }
        row = {"configuration": config, "input_sha256": canonical_hash(case)}
        try:
            expected_pairs = oracle_paths(case["facts"], case["event"], case["filler"])
            expected_pair_rows = [list(x) for x in sorted(expected_pairs)]
            expected_decision = oracle_decision(case, expected_pairs)
            observed = run_marker_engine(case)
            observed_pair_rows = runtime_pairs(observed, case["facts"])
            observed_decision = observed["decision"]
            row.update({
                "oracle_pairs": expected_pair_rows,
                "runtime_pairs": observed_pair_rows,
                "oracle_decision": expected_decision,
                "runtime_decision": observed_decision,
                "path_match": expected_pair_rows == observed_pair_rows,
                "decision_match": expected_decision == observed_decision,
                "case_status": "PASS" if (
                    expected_pair_rows == observed_pair_rows and
                    expected_decision == observed_decision
                ) else "FAIL",
            })
        except Exception as exc:  # preserve per-case harness/runtime failures
            row.update({"case_status": "ERROR", "error": f"{type(exc).__name__}: {exc}"})
        rows.append(row)

    counts = Counter(row["case_status"] for row in rows)
    status = "PASS_FINITE_MECHANICS_EXTENSION" if len(rows) == 384 and counts == {"PASS": 384} else "FAIL_MECHANICS"
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception as exc:
        commit = f"UNAVAILABLE:{type(exc).__name__}"
    report = {
        "status": status,
        "registered_configuration_count": 384,
        "executed_configuration_count": len(rows),
        "unique_input_graph_count": len({row["input_sha256"] for row in rows}),
        "case_status_counts": dict(counts),
        "source_commit": commit,
        "python": sys.version,
        "platform": platform.platform(),
        "rows": rows,
        "scope": "data-free finite mechanics only; no language, model, H1/H2/H3, or efficiency evidence",
    }
    out = ROOT / "results/r87_view_application_finite_extension_20261210_attempt001"
    out.mkdir(parents=True, exist_ok=False)
    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    (out / "report.json").write_text(payload)
    print(json.dumps({k: report[k] for k in (
        "status", "registered_configuration_count", "executed_configuration_count",
        "unique_input_graph_count", "case_status_counts", "source_commit", "scope"
    )}, indent=2))
    return 0 if status == "PASS_FINITE_MECHANICS_EXTENSION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
