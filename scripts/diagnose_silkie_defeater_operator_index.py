#!/usr/bin/env python3
"""Test a one-line, temporary Silkie defeater-opponent index correction."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_boardgameqa_silkie_fixtures import CASES, PINNED_COMMIT, run_case

EXPECTED_SOURCE_SHA256 = "3aef6e8520bf31860d051ef52827a6b2c0780128ed2a7a9f3dbfa083e4a0db34"
OLD = "        if DEFEATER == r.operator:\n            opponents[r.consequent].append(r)\n"
NEW = "        if DEFEATER == r.operator:\n            opponents[-r.consequent].append(r)\n"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--silkie-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.silkie_path.resolve()
    commit = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != PINNED_COMMIT:
        raise SystemExit(f"Silkie commit mismatch: expected {PINNED_COMMIT}, got {commit}")
    source = root / "src/silkie/silkie.py"
    if sha256(source) != EXPECTED_SOURCE_SHA256:
        raise SystemExit("Silkie source hash mismatch; refusing to diagnose a different source")
    original = source.read_text(encoding="utf-8")
    if original.count(OLD) != 1:
        raise SystemExit("Expected exactly one defeater opponent-index statement")
    patched = original.replace(OLD, NEW)

    # Import an isolated temporary copy; never alter the pinned checkout.
    with tempfile.TemporaryDirectory(prefix="silkie-opponent-index-diagnostic-") as td:
        package = Path(td) / "silkie"
        package.mkdir()
        shutil.copy2(root / "src/silkie/__init__.py", package / "__init__.py")
        patched_path = package / "silkie.py"
        patched_path.write_text(patched, encoding="utf-8")
        sys.path.insert(0, td)
        engine = importlib.import_module("silkie.silkie")

        rows = [run_case(engine, name, case) for name, case in CASES.items()]
        team = CASES["F5_team_defeat"]
        rows.append(run_case(engine, "F5_individual_defeat_sensitivity", team,
                             {"teamDefeat": False, "ambiguityPropagation": True}, ["UNKNOWN"]))
        block = CASES["F6_ambiguity_propagation"]
        rows.append(run_case(engine, "F6_ambiguity_blocking_sensitivity", block,
                             {"teamDefeat": True, "ambiguityPropagation": False}, ["PROVED"]))
        f8 = CASES["F8_defeater_blocks_only"]
        setting_rows = []
        for team_defeat in (True, False):
            for ambiguity_propagation in (True, False):
                flags = {"teamDefeat": team_defeat, "ambiguityPropagation": ambiguity_propagation}
                setting_rows.append(run_case(engine, f"F8_{flags}", f8, flags))

        all_match = all(
            all(q["match"] for q in row["query_results"].values())
            for row in rows + setting_rows
        )
        output = {
            "status": "PASS_PATCHED_DIAGNOSTIC" if all_match else "FAIL_PATCHED_DIAGNOSTIC",
            "scope": "temporary one-line source variant; authored fixtures only; no benchmark data",
            "hypothesis": "Silkie indexes a defeater under its head instead of under the opposite literal it defeats.",
            "test": "Change only opponents[r.consequent] to opponents[-r.consequent] for defeaters; rerun F1-F8 and the F5/F6 sensitivity controls plus F8's 2x2 settings matrix.",
            "decision_rule": "Diagnostic only. A full fixture pass supports the index-direction explanation for this suite but is not proof of exact Maher conformance or upstream intent.",
            "counterhypotheses": "The behavior could still reflect related-logic differences or another shared fixture/formal interpretation issue.",
            "uncertainty": "Hand-authored finite-ground cases only; the temporary change is not an upstream fix and is not independently reviewed.",
            "upstream_commit": commit,
            "upstream_source_sha256": sha256(source),
            "temporary_patch": "opponents[r.consequent] -> opponents[-r.consequent] only in the defeater branch",
            "patched_source_sha256": sha256(patched_path),
            "python": platform.python_version(),
            "fixture_rows": rows,
            "f8_settings_rows": setting_rows,
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "fixtures": len(rows), "f8_settings": len(setting_rows), "output": str(args.output)}, sort_keys=True))
    if output["status"] != "PASS_PATCHED_DIAGNOSTIC":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
