#!/usr/bin/env python3
"""Synthetic checks for external, commit-bound source-audit report handling."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_controlled_property_inheritance import CODE_ROLE_PATHS, ROOT, sha256, validate_source_audit


def run() -> dict:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout.strip()
    paths = sorted(set(CODE_ROLE_PATHS.values()))
    report = {
        "status": "PASS", "commit": commit, "reviewed_paths": paths,
        "code_sha256": {path: sha256(ROOT / path) for path in paths},
        "data_generation_recommendation": "ALLOW_DEVELOPMENT",
        "confirmation_gate_retained": True,
    }
    cases = {}
    with tempfile.TemporaryDirectory(prefix="source_audit_external_") as tmp:
        external = Path(tmp) / "source_audit.json"
        external.write_text(json.dumps(report, sort_keys=True) + "\n")
        accepted = validate_source_audit(external, commit)
        cases["external_commit_bound_report_accepted"] = accepted == report

        stale = dict(report, commit="0" * 40)
        external.write_text(json.dumps(stale, sort_keys=True) + "\n")
        try:
            validate_source_audit(external, commit)
        except ValueError:
            cases["stale_commit_rejected"] = True
        else:
            cases["stale_commit_rejected"] = False

        tampered = json.loads(json.dumps(report))
        first_path = paths[0]
        tampered["code_sha256"][first_path] = "0" * 64
        external.write_text(json.dumps(tampered, sort_keys=True) + "\n")
        try:
            validate_source_audit(external, commit)
        except ValueError:
            cases["code_hash_mismatch_rejected"] = True
        else:
            cases["code_hash_mismatch_rejected"] = False

    return {"status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS",
            "cases": cases,
            "source_report_sha256_example": hashlib.sha256(json.dumps(report, sort_keys=True).encode()).hexdigest(),
            "scope": "temporary synthetic source-audit report only; no task data or model assets"}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
