#!/usr/bin/env python3
"""Data-free mechanics for run-directory ownership and failure artifacts."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_controlled_property_inheritance import (  # noqa: E402
    create_owned_output_dir,
    persist_failure_if_owned,
)


def inventory(path: Path) -> dict[str, str]:
    return {item.relative_to(path).as_posix(): hashlib.sha256(item.read_bytes()).hexdigest()
            for item in sorted(path.rglob("*")) if item.is_file()}


def run() -> dict:
    cases = {}
    with tempfile.TemporaryDirectory(prefix="controlled_property_output_owner_", dir=ROOT) as temp:
        base = Path(temp)

        empty = base / "preexisting_empty"
        empty.mkdir()
        empty_before = inventory(empty)
        try:
            create_owned_output_dir(empty)
        except ValueError:
            rejected_empty = True
        else:
            rejected_empty = False
        cases["preexisting_empty_directory_rejected_without_mutation"] = (
            rejected_empty and inventory(empty) == empty_before and not (empty / "failure.json").exists()
        )
        cases["unowned_empty_directory_not_given_failure_record"] = (
            not persist_failure_if_owned(empty, False, {"status": "FAIL"})
            and inventory(empty) == empty_before
        )

        populated = base / "preexisting_populated"
        populated.mkdir()
        (populated / "prior_result.json").write_text('{"status":"PASS"}\n', encoding="utf-8")
        populated_before = inventory(populated)
        try:
            create_owned_output_dir(populated)
        except ValueError:
            rejected_populated = True
        else:
            rejected_populated = False
        cases["preexisting_populated_directory_rejected_without_mutation"] = (
            rejected_populated and inventory(populated) == populated_before
            and not (populated / "failure.json").exists()
        )

        fresh = create_owned_output_dir(base / "new_run")
        failure = {"status": "RUN_FAILED_PRESERVED_PARTIAL", "error": "synthetic fixture"}
        first_write = persist_failure_if_owned(fresh, True, failure)
        first_bytes = (fresh / "failure.json").read_bytes()
        second_write = persist_failure_if_owned(fresh, True, {"status": "DIFFERENT"})
        cases["owned_new_directory_receives_failure_record"] = (
            first_write and json.loads(first_bytes) == failure
        )
        cases["existing_failure_record_never_overwritten"] = (
            not second_write and (fresh / "failure.json").read_bytes() == first_bytes
        )

    return {
        "status": "PASS_MECHANICS_ONLY" if all(cases.values()) else "FAIL_MECHANICS",
        "cases": cases,
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "scope": "temporary synthetic directories only; no run, task data or model route invoked",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
