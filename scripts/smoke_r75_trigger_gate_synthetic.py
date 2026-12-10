#!/usr/bin/env python3
"""Exercise R75 registry trigger-gate branches with temporary fake metadata only.

This is a software guard smoke, never a semantic review or candidate approval.
It reads the r7 registry text, creates temporary copies with invented review
metadata, calls the read-only verifier, and removes all copies automatically.
It does not create task rows, labels, model fits, predictions, or data archives.
"""
from __future__ import annotations

import copy
import json
import re
import tempfile
from pathlib import Path

from verify_faustus_r75_template_registry import BOUND_DOCS, LABELS, SPLIT_COUNTS, sha, validate

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "experiments/faustus_r75/template_registry_candidate_v8_r7.json"
SPLIT_ORDER = ("train", "validation", "confirmation")
FIXTURE_ROLE = "independent human synthetic fixture only"
FIXTURE_DATE = "2026-12-07"
FIXTURE_RATIONALE = "Invented guard-test metadata; not a real semantic judgment."


def canonical(phrase: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", phrase.lower()).strip()


def synthetic_baseline() -> dict:
    doc = json.loads(REGISTRY.read_text())
    doc["status"] = "FROZEN_BEFORE_DATA_GENERATION"
    doc["source_hashes"] = {name: sha(path) for name, path in BOUND_DOCS.items()}
    inventories = {split: {label: set() for label in LABELS} for split in SPLIT_COUNTS}
    for lineage in doc["lineages"]:
        split = lineage["split"]
        for label, item in lineage["templates"].items():
            phrases = list(item["primary_triggers"])
            item["trigger_review"] = {
                "phrases": phrases,
                "reviewer_role": FIXTURE_ROLE,
                "review_date": FIXTURE_DATE,
                "rationale": FIXTURE_RATIONALE,
            }
            item["review"] = {
                "decision": "APPROVED",
                "reviewer_role": FIXTURE_ROLE,
                "review_date": FIXTURE_DATE,
                "rationale": FIXTURE_RATIONALE,
            }
            inventories[split][label].update(canonical(phrase) for phrase in phrases)

    overlaps = []
    for label in LABELS:
        for left_index, left in enumerate(SPLIT_ORDER):
            for right in SPLIT_ORDER[left_index + 1:]:
                for phrase in sorted(inventories[left][label] & inventories[right][label]):
                    overlaps.append({
                        "label": label,
                        "phrase": phrase,
                        "split_pair": [left, right],
                        "decision": "ACCEPT_NECESSARY_CUE",
                        "reviewer_role": FIXTURE_ROLE,
                        "review_date": FIXTURE_DATE,
                        "rationale": FIXTURE_RATIONALE,
                    })
    doc["trigger_overlap_adjudications"] = overlaps
    return doc


def mutate(doc: dict, case: str) -> str:
    item = next(lineage["templates"]["I"] for lineage in doc["lineages"] if lineage["lineage_id"] == "L001")
    overlaps = doc["trigger_overlap_adjudications"]
    if case == "mismatched_reviewed_phrase":
        item["trigger_review"]["phrases"] = ["synthetic phrase mismatch"]
        return "reviewed trigger phrases differ from primary_triggers"
    if case == "invalid_iso_date":
        item["trigger_review"]["review_date"] = "2026-99-99"
        return "trigger review date and rationale are required"
    if case == "missing_overlap":
        overlaps.pop(0)
        return "missing trigger overlap adjudication"
    if case == "duplicate_overlap":
        overlaps.append(copy.deepcopy(overlaps[0]))
        return "duplicate trigger overlap adjudication"
    if case == "unexpected_overlap":
        overlaps.append({
            "label": "I", "phrase": "synthetic extra phrase",
            "split_pair": ["train", "validation"],
            "decision": "ACCEPT_NECESSARY_CUE", "reviewer_role": FIXTURE_ROLE,
            "review_date": FIXTURE_DATE, "rationale": FIXTURE_RATIONALE,
        })
        return "unexpected trigger overlap adjudication"
    if case == "revise_overlap":
        overlaps[0]["decision"] = "REVISE_CANDIDATE"
        return "decision must be ACCEPT_NECESSARY_CUE"
    if case == "malformed_split_pair":
        overlaps[0]["split_pair"] = ["train", []]
        return "trigger overlap adjudication has an invalid label, phrase, or split_pair"
    if case == "non_independent_trigger_role":
        item["trigger_review"]["reviewer_role"] = "human author"
        return "trigger reviewer role must identify an independent human"
    if case == "non_independent_semantic_role":
        item["review"]["reviewer_role"] = "human author"
        return "reviewer_role must identify an independent human reviewer"
    raise ValueError(case)


def run_case(doc: dict) -> dict:
    with tempfile.TemporaryDirectory(prefix="r75-trigger-gate-smoke-") as temp:
        path = Path(temp) / "synthetic_registry.json"
        path.write_text(json.dumps(doc))
        return validate(path)


def main() -> None:
    baseline = run_case(synthetic_baseline())
    cases = []
    for name in (
        "mismatched_reviewed_phrase",
        "invalid_iso_date",
        "missing_overlap",
        "duplicate_overlap",
        "unexpected_overlap",
        "revise_overlap",
        "malformed_split_pair",
        "non_independent_trigger_role",
        "non_independent_semantic_role",
    ):
        doc = synthetic_baseline()
        expected = mutate(doc, name)
        report = run_case(doc)
        diagnostics = report["errors"] + report["review_errors"]
        cases.append({
            "case": name,
            "expected_diagnostic": expected,
            "status": report["status"],
            "target_diagnostic_found": any(expected in message for message in diagnostics),
            "diagnostic_examples": [message for message in diagnostics if expected in message][:2],
        })

    passed = (
        baseline["status"] == "PASS_FREEZE_GATE"
        and not baseline["errors"]
        and not baseline["review_errors"]
        and baseline["prior_cue_overlap_count"] == 0
        and all(case["status"] == "FAIL_DO_NOT_GENERATE" and case["target_diagnostic_found"] for case in cases)
    )
    result = {
        "schema": "R75_SYNTHETIC_TRIGGER_GATE_SMOKE_V1",
        "classification": "invented metadata fixture only; not a semantic review or candidate approval",
        "status": "PASS_NEGATIVE_BRANCH_SWEEP" if passed else "FAIL_VERIFICATION",
        "baseline": {
            "status": baseline["status"],
            "error_count": len(baseline["errors"]),
            "review_error_count": len(baseline["review_errors"]),
            "prior_cue_overlap_count": baseline["prior_cue_overlap_count"],
            "synthetic_overlap_adjudications": len(baseline["cross_split_trigger_overlap_adjudications"]),
        },
        "negative_cases": cases,
        "task_rows_generated": 0,
        "labels_generated": 0,
        "fits_run": 0,
        "predictions_generated": 0,
        "model_assets_read": False,
        "evaluation_data_read": False,
        "limitations": [
            "All reviewer roles, dates, rationales, and overlap decisions are fabricated test metadata.",
            "This does not validate human independence, semantic correctness, caller behavior, or every malformed JSON branch.",
            "Temporary synthetic registries are deleted and must never be copied into the actual R75 candidate.",
        ],
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
