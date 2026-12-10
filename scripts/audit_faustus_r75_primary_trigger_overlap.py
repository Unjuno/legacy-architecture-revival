#!/usr/bin/env python3
"""Audit r7 declared primary-trigger metadata against authored form text.

This reads only a candidate registry JSON. It creates no benchmark examples,
models, predictions, or data rows. Trigger overlap is descriptive and has no
automatic reject threshold.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")
SPLITS = ("train", "validation", "confirmation")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def simple_surface_forms(trigger: str) -> set[str]:
    """Conservative token variants; this does not claim semantic stemming."""
    word = trigger.lower()
    return {word, word + "s", word + "ed", word + "ing"}


def jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    return len(left & right) / len(union) if union else 1.0


def audit(registry_path: Path) -> dict:
    registry = json.loads(registry_path.read_text())
    lineages = registry.get("lineages", [])
    inventories: dict[str, dict[str, set[str]]] = {
        split: {label: set() for label in LABELS} for split in SPLITS
    }
    rows = []
    for lineage in lineages:
        split = lineage["split"]
        if split not in inventories:
            continue
        for label in LABELS:
            item = lineage["templates"][label]
            raw = item.get("primary_triggers", [])
            declared = {str(value).strip().lower() for value in raw if str(value).strip()}
            inventories[split][label].update(declared)
            text_tokens = tokens(item["text"].replace("{a}", " ").replace("{b}", " "))
            exact = sorted(trigger for trigger in declared if trigger in text_tokens)
            simple = sorted(
                trigger for trigger in declared
                if text_tokens & simple_surface_forms(trigger)
            )
            rows.append({
                "split": split,
                "lineage_id": lineage["lineage_id"],
                "label": label,
                "declared_trigger_inventory": sorted(declared),
                "exact_surface_token_matches": exact,
                "exact_or_simple_inflection_matches": simple,
                "unmatched_declared_triggers_under_simple_rule": sorted(declared - set(simple)),
            })

    overlap = {}
    for label in LABELS:
        overlap[label] = {}
        for i, left_split in enumerate(SPLITS):
            for right_split in SPLITS[i + 1:]:
                left = inventories[left_split][label]
                right = inventories[right_split][label]
                overlap[label][f"{left_split}_vs_{right_split}"] = {
                    "left_unique_count": len(left),
                    "right_unique_count": len(right),
                    "intersection_count": len(left & right),
                    "intersection": sorted(left & right),
                    "jaccard": jaccard(left, right),
                }

    label_sets = {label: [sorted(inventories[split][label]) for split in SPLITS] for label in LABELS}
    per_form_variation = {
        label: len({tuple(sorted(row["declared_trigger_inventory"])) for row in rows if row["label"] == label})
        for label in LABELS
    }
    return {
        "status": "METADATA_DIAGNOSTIC_ONLY",
        "scope": "Candidate registry metadata and exact authored template strings only; no corpus rows or evaluation data",
        "registry_path": str(registry_path),
        "registry_sha256": sha(registry_path),
        "script_sha256": sha(Path(__file__)),
        "lineage_counts": {split: sum(lineage.get("split") == split for lineage in lineages) for split in SPLITS},
        "template_rows": len(rows),
        "per_form_trigger_inventory_distinct_sets_by_label": per_form_variation,
        "split_trigger_inventories_by_label": label_sets,
        "cross_split_overlap_by_label": overlap,
        "surface_match_summary": {
            "forms_with_any_exact_trigger_token": sum(bool(row["exact_surface_token_matches"]) for row in rows),
            "forms_with_any_exact_or_simple_inflection_match": sum(bool(row["exact_or_simple_inflection_matches"]) for row in rows),
            "forms_with_no_match_under_simple_rule": sum(not row["exact_or_simple_inflection_matches"] for row in rows),
            "forms_where_all_declared_terms_match_under_simple_rule": sum(
                set(row["declared_trigger_inventory"]).issubset(set(row["exact_or_simple_inflection_matches"]))
                for row in rows
            ),
        },
        "per_form_surface_audit": rows,
        "interpretation_limit": (
            "A surface-token mismatch does not prove a semantic trigger is absent; the declared field may be a broad label-level cue inventory. "
            "However, registry audit spec requires primary trigger(s) per form and cross-split reuse reporting. Exact/simple suffix matching is descriptive, not semantic adjudication."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    args = parser.parse_args()
    path = args.registry if args.registry.is_absolute() else ROOT / args.registry
    print(json.dumps(audit(path), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
