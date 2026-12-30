#!/usr/bin/env python3
"""Synthetic, data-free smoke for the R83 human-review evidence gate."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R83 = ROOT / "experiments/r83_logic_inference"
sys.path.insert(0, str(ROOT))

from experiments.r83_logic_inference.review_gate import REQUIRED_REVIEW_PATHS, validate_review_gate


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_rows() -> list[dict[str, str]]:
    manifest = json.loads((R83 / "cue_families.json").read_text())
    rows = []
    for key, split in (("training", "fit"), ("development_heldout", "development"),
                       ("confirmation_heldout", "confirmation"), ("shared_controls", "shared_control")):
        for cue in manifest[key]:
            positive = cue["label"] == "X_TO_Y"
            rows.append({
                "cue_id": cue["id"], "split": split, "exact_template": cue["template"],
                "author_label": cue["label"],
                "reviewer_interpretation": "X_TO_Y" if positive else "NO_IMPLICATION",
                "exactly_one_x_to_y": "YES" if positive else "NO",
                "reverse_or_extra_implication": "NONE", "fragment_scope_ok": "YES",
                "naturalness": "ACCEPTABLE_CONTROLLED", "disposition": "APPROVE",
                "rationale": "synthetic mechanics fixture; not a human judgment",
            })
    return rows


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    headers = list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def expect_reject(label: str, registration: dict, source_manifest: Path,
                  workbook: Path, attestation: Path) -> str:
    try:
        validate_review_gate(registration, source_manifest, workbook, attestation,
                            R83 / "cue_families.json")
    except SystemExit as error:
        return str(error)
    raise AssertionError(f"negative case unexpectedly passed: {label}")


def check_runner_wiring() -> list[str]:
    checks = []
    conditions = {
        "generator.py": "generate_split(args.split",
        "train_head.py": "load_fit_rows(args.fit_inputs",
        "evaluate.py": "data_rows = read_jsonl(args.inputs)",
    }
    for name, later_marker in conditions.items():
        path = R83 / name
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        calls = [node for node in ast.walk(tree)
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                 and node.func.id == "validate_review_gate"]
        if len(calls) != 1 or text.index("validate_review_gate(registration") >= text.index(later_marker):
            raise AssertionError(f"review gate is absent or late in {name}")
        checks.append(f"{name}: review gate precedes {later_marker}")
    return checks


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="r83-review-gate-smoke-") as tmp:
        temp = Path(tmp)
        source_manifest = temp / "source.sha256"
        source_rows = []
        for relative in sorted(REQUIRED_REVIEW_PATHS):
            source_path = ROOT / relative
            source_rows.append(f"{sha(source_path)}  {relative}")
        source_manifest.write_text("\n".join(source_rows) + "\n")
        workbook = temp / "review.csv"
        rows = build_rows()
        write_csv(workbook, rows)
        attestation = temp / "attestation.json"

        def make_attestation(reviewer_independent=True):
            attestation.write_text(json.dumps({
                "status": "PASS_INDEPENDENT_SEMANTIC_REVIEW",
                "source_manifest_sha256": sha(source_manifest),
                "review_workbook_sha256": sha(workbook),
                "reviewer": {
                    "identity": "SYNTHETIC FIXTURE ONLY", "affiliation_role": "fixture",
                    "date": "2026-12-08", "expertise": "mechanics fixture",
                    "conflict_statement": "synthetic; not a real review",
                    "independent_of_authorship": reviewer_independent,
                    "contributed_to_candidate": False,
                },
                "maintainer_validation": {
                    "status": "PASS", "checked_by": "SYNTHETIC MAINTAINER",
                    "date": "2026-12-08", "identity_verified": True,
                    "role_verified": True, "independence_checked": True,
                    "conflict_checked": True,
                },
            }, sort_keys=True))

        def registration():
            return {
                "review_source_manifest_sha256": sha(source_manifest),
                "review_workbook_sha256": sha(workbook),
                "review_attestation_sha256": sha(attestation),
            }

        make_attestation()
        valid = validate_review_gate(registration(), source_manifest, workbook, attestation,
                                     R83 / "cue_families.json")

        original_rows = [dict(row) for row in rows]
        rows[0]["disposition"] = "REVISE"
        write_csv(workbook, rows)
        make_attestation()
        revise_rejection = expect_reject("non-approving disposition", registration(),
                                         source_manifest, workbook, attestation)
        rows[:] = original_rows
        write_csv(workbook, rows)

        make_attestation(reviewer_independent=False)
        independence_rejection = expect_reject("non-independent declaration", registration(),
                                                source_manifest, workbook, attestation)
        make_attestation()

        stale_manifest = temp / "stale-source.sha256"
        stale_rows = list(source_rows)
        stale_rows[0] = f"{'0' * 64}  {stale_rows[0].split(maxsplit=1)[1]}"
        stale_manifest.write_text("\n".join(stale_rows) + "\n")
        stale_attestation = temp / "stale-attestation.json"
        stale_attestation.write_text(json.dumps({
            "status": "PASS_INDEPENDENT_SEMANTIC_REVIEW",
            "source_manifest_sha256": sha(stale_manifest),
            "review_workbook_sha256": sha(workbook),
            "reviewer": {"identity": "x", "affiliation_role": "x", "date": "x",
                         "expertise": "x", "conflict_statement": "x",
                         "independent_of_authorship": True, "contributed_to_candidate": False},
            "maintainer_validation": {"status": "PASS", "checked_by": "y", "date": "x",
                                      "identity_verified": True, "role_verified": True,
                                      "independence_checked": True, "conflict_checked": True},
        }))
        stale_reg = {
            "review_source_manifest_sha256": sha(stale_manifest),
            "review_workbook_sha256": sha(workbook),
            "review_attestation_sha256": sha(stale_attestation),
        }
        stale_rejection = expect_reject("stale source hash", stale_reg, stale_manifest,
                                        workbook, stale_attestation)

        blank = temp / "blank.csv"
        blank.write_text((ROOT / "research/R83_CUE_SEMANTIC_REVIEW_WORKSHEET_001.csv").read_text())
        blank_attestation = temp / "blank-attestation.json"
        blank_attestation.write_text(attestation.read_text())
        blank_reg = {
            "review_source_manifest_sha256": sha(source_manifest),
            "review_workbook_sha256": sha(blank),
            "review_attestation_sha256": sha(blank_attestation),
        }
        blank_rejection = expect_reject("blank review workbook", blank_reg, source_manifest,
                                        blank, blank_attestation)

    runner_checks = check_runner_wiring()
    report = {
        "status": "PASS_REVIEW_GATE_MECHANICS_ONLY",
        "synthetic_complete_fixture": valid,
        "rejected_cases": {
            "non_approving_disposition": revise_rejection,
            "non_independent_declaration": independence_rejection,
            "stale_source_hash": stale_rejection,
            "blank_review_workbook": blank_rejection,
        },
        "runner_wiring": runner_checks,
        "limitations": [
            "All fixture identities and judgments are synthetic and existed only in a temporary directory.",
            "This does not establish that a real reviewer is independent or that any cue judgment is true.",
            "No R83 data were generated, no model was loaded or trained, and no benchmark was scored.",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
