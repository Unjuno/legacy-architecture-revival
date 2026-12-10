#!/usr/bin/env python3
"""Fail-closed completeness check for returned R75 review worksheets.

Checks identity, row alignment, and required nonempty fields. It cannot verify
reviewer independence, semantic correctness, or approve a candidate registry.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEMANTIC_FIELDS = (
    "review_item_id", "lineage_id", "split", "label", "template_id", "template_text",
    "expected_source_role", "expected_target_role", "registered_truth_condition",
    "registered_non_entailments", "entailment_decision", "edge_direction_correct", "extra_edge_present",
    "naturalness_1_to_5", "reviewer_notes", "proposed_revision",
)
METADATA_FIELDS = (
    "review_item_id", "lineage_id", "split", "label", "template_id", "template_text",
    "reviewed_primary_trigger_phrases", "trigger_rationale", "reviewed_voice",
    "reviewed_construction", "reviewed_negation", "reviewed_modifiers",
    "reviewer_role", "review_date", "review_notes",
    "declared_label_trigger_inventory_reference", "surface_token_match_reference",
)
DECISIONS = {"APPROVED", "REVISE", "REJECTED"}
COMMON_IDENTITY_FIELDS = ("lineage_id", "split", "label", "template_id", "template_text")


def surface_tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path, expected_fields: tuple[str, ...], kind: str) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if tuple(reader.fieldnames or ()) != expected_fields:
                errors.append(f"{kind}: header mismatch")
                return [], errors
            rows = list(reader)
    except Exception as exc:
        return [], [f"{kind}: cannot read CSV: {exc}"]
    return rows, errors


def verify(semantic_path: Path, metadata_path: Path, registry_path: Path) -> dict:
    semantic, errors = read_csv(semantic_path, SEMANTIC_FIELDS, "semantic workbook")
    metadata, meta_errors = read_csv(metadata_path, METADATA_FIELDS, "trigger/tag worksheet")
    errors.extend(meta_errors)
    registry = json.loads(registry_path.read_text())
    expected = {}
    for lineage in registry.get("lineages", []):
        for label, item in lineage.get("templates", {}).items():
            rid = f"{lineage['lineage_id']}-{label}"
            expected[rid] = {
                "lineage_id": lineage["lineage_id"], "split": lineage["split"],
                "label": label, "template_id": item["template_id"], "template_text": item["text"],
                "expected_source_role": item["source_role"],
                "expected_target_role": item["target_role"],
                "registered_truth_condition": item["truth_condition"],
                "registered_non_entailments": " | ".join(item["non_entailments"]),
                "declared_label_trigger_inventory_reference": json.dumps(item["primary_triggers"], ensure_ascii=False),
                "surface_token_match_reference": json.dumps(
                    [term for term in item["primary_triggers"]
                     if surface_tokens(item["text"].replace("{a}", " ").replace("{b}", " "))
                     & {term.lower(), term.lower()+"s", term.lower()+"ed", term.lower()+"ing"}],
                    ensure_ascii=False,
                ),
            }
    by_kind = {"semantic": semantic, "metadata": metadata}
    duplicate_ids = {}
    identity_errors = Counter()
    for kind, rows in by_kind.items():
        ids = [row.get("review_item_id", "") for row in rows]
        duplicates = sorted(item for item, count in Counter(ids).items() if item and count > 1)
        missing_ids = sorted(set(expected) - set(ids))
        unknown_ids = sorted(set(ids) - set(expected))
        duplicate_ids[kind] = duplicates
        if duplicates:
            identity_errors[f"{kind}:duplicate_ids"] += len(duplicates)
        if missing_ids:
            identity_errors[f"{kind}:missing_ids"] += len(missing_ids)
        if unknown_ids:
            identity_errors[f"{kind}:unknown_ids"] += len(unknown_ids)
        for row in rows:
            rid = row.get("review_item_id", "")
            if rid not in expected:
                continue
            exp = expected[rid]
            identity_fields = COMMON_IDENTITY_FIELDS
            if kind == "semantic":
                identity_fields += ("expected_source_role", "expected_target_role", "registered_truth_condition", "registered_non_entailments")
            else:
                identity_fields += ("declared_label_trigger_inventory_reference", "surface_token_match_reference")
            for field in identity_fields:
                value = exp[field]
                if row.get(field, "") != value:
                    identity_errors[f"{kind}:mismatched_{field}"] += 1
    sem_map = {row.get("review_item_id", ""): row for row in semantic}
    meta_map = {row.get("review_item_id", ""): row for row in metadata}
    missing_semantic = Counter()
    missing_metadata = Counter()
    invalid_decisions = Counter()
    invalid_naturalness = Counter()
    invalid_binary_answers = Counter()
    revise_without_revision = 0
    for rid in expected:
        sem = sem_map.get(rid, {})
        meta = meta_map.get(rid, {})
        for field in SEMANTIC_FIELDS[10:-1]:
            if not str(sem.get(field, "")).strip():
                missing_semantic[field] += 1
        decision = str(sem.get("entailment_decision", "")).strip().upper()
        if decision and decision not in DECISIONS:
            invalid_decisions[decision] += 1
        for field in ("edge_direction_correct", "extra_edge_present"):
            answer = str(sem.get(field, "")).strip().upper()
            if answer and answer not in {"YES", "NO"}:
                invalid_binary_answers[f"{field}:{answer}"] += 1
        if decision in {"REVISE", "REJECTED"} and not str(sem.get("proposed_revision", "")).strip():
            revise_without_revision += 1
        naturalness = str(sem.get("naturalness_1_to_5", "")).strip()
        if naturalness:
            try:
                if int(naturalness) not in range(1, 6):
                    invalid_naturalness[naturalness] += 1
            except ValueError:
                invalid_naturalness[naturalness] += 1
        for field in METADATA_FIELDS[6:15]:
            if not str(meta.get(field, "")).strip():
                missing_metadata[field] += 1
    all_fields_present = not any(identity_errors.values())
    complete = (
        all_fields_present and len(semantic) == len(metadata) == len(expected)
        and not any(missing_semantic.values()) and not any(missing_metadata.values())
        and not any(invalid_decisions.values()) and not any(invalid_naturalness.values())
        and not any(invalid_binary_answers.values())
        and revise_without_revision == 0
    )
    return {
        "status": "STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENCE_AND_SEMANTIC_AUDIT" if complete else "NOT_READY_REVIEW_INCOMPLETE_OR_MISALIGNED",
        "semantic_workbook_path": str(semantic_path),
        "semantic_workbook_sha256": sha(semantic_path),
        "metadata_worksheet_path": str(metadata_path),
        "metadata_worksheet_sha256": sha(metadata_path),
        "registry_sha256": sha(registry_path),
        "expected_registry_rows": len(expected),
        "semantic_rows": len(semantic),
        "metadata_rows": len(metadata),
        "identity_errors": dict(identity_errors),
        "duplicate_ids": duplicate_ids,
        "missing_semantic_fields_by_field": dict(missing_semantic),
        "missing_metadata_fields_by_field": dict(missing_metadata),
        "invalid_decisions": dict(invalid_decisions),
        "invalid_binary_answers": dict(invalid_binary_answers),
        "invalid_naturalness_values": dict(invalid_naturalness),
        "revise_or_reject_without_proposed_revision": revise_without_revision,
        "limitations": [
            "The checker does not verify reviewer independence, conflicts of interest, semantic entailment, naturalness quality, or factual correctness of annotations.",
            "A structurally complete review still requires separate human adjudication and a new frozen candidate/registry hash audit; this tool never edits or approves the registry.",
        ],
        "errors": errors,
        "verifier_sha256": sha(Path(__file__)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--semantic", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    args = parser.parse_args()
    paths = [args.semantic, args.metadata, args.registry]
    paths = [p if p.is_absolute() else ROOT / p for p in paths]
    result = verify(paths[0], paths[1], paths[2])
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] == "NOT_READY_REVIEW_INCOMPLETE_OR_MISALIGNED":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
