#!/usr/bin/env python3
"""Profile R75 candidate metadata against the registered audit-spec fields.

This is a data-free completeness diagnostic. It does not approve semantics,
make human review decisions, or authorize generation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")
TAG_FIELDS = ("voice", "construction", "negation", "modifiers")
REVIEW_FIELDS = ("reviewer_role", "review_date", "decision", "rationale", "revisions")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(registry_path: Path) -> tuple[dict, list[dict]]:
    registry = json.loads(registry_path.read_text())
    rows: list[dict] = []
    tag_values = {key: Counter() for key in TAG_FIELDS}
    review_values = {key: Counter() for key in REVIEW_FIELDS}
    missing_top: Counter = Counter()
    missing_tags: Counter = Counter()
    missing_review: Counter = Counter()
    for lineage in registry.get("lineages", []):
        for label in LABELS:
            item = lineage.get("templates", {}).get(label, {})
            for field in ("template_id", "text", "source_role", "target_role", "surface_argument_order", "truth_condition", "non_entailments", "primary_triggers", "linguistic_tags", "review"):
                if field not in item:
                    missing_top[field] += 1
            tags = item.get("linguistic_tags") or {}
            review = item.get("review") or {}
            for field in TAG_FIELDS:
                value = tags.get(field)
                if field not in tags:
                    missing_tags[field] += 1
                tag_values[field][str(value)] += 1
            for field in REVIEW_FIELDS:
                value = review.get(field)
                if field not in review:
                    missing_review[field] += 1
                review_values[field][json.dumps(value, sort_keys=True)] += 1
            rows.append({
                "lineage_id": lineage.get("lineage_id", ""),
                "split": lineage.get("split", ""),
                "label": label,
                "template_id": item.get("template_id", ""),
                "voice": tags.get("voice", "MISSING"),
                "construction": tags.get("construction", "MISSING"),
                "negation": tags.get("negation", "MISSING"),
                "modifiers": tags.get("modifiers", "MISSING"),
                "reviewer_role": review.get("reviewer_role", "MISSING"),
                "review_date": review.get("review_date", "MISSING"),
                "decision": review.get("decision", "MISSING"),
                "rationale_present": bool(review.get("rationale")),
                "revisions_count": len(review.get("revisions", [])) if isinstance(review.get("revisions"), list) else None,
            })
    status_counts = {
        "PENDING_REVIEW": {key: tag_values[key].get('PENDING_REVIEW', 0) for key in TAG_FIELDS},
        "missing_tag_fields": dict(missing_tags),
        "review_fields": {key: dict(values) for key, values in review_values.items()},
        "missing_review_fields": dict(missing_review),
        "missing_top_level_fields": dict(missing_top),
    }
    report = {
        "status": "DATA_FREE_METADATA_COMPLETENESS_DIAGNOSTIC",
        "registry_path": str(registry_path),
        "registry_sha256": sha(registry_path),
        "script_sha256": sha(Path(__file__)),
        "template_count": len(rows),
        "split_counts": dict(Counter(row["split"] for row in rows)),
        "labels": dict(Counter(row["label"] for row in rows)),
        "required_metadata_profile": status_counts,
        "interpretation_limit": "Field presence and pending markers are not semantic judgments. This diagnostic neither substitutes for qualified independent review nor changes the FAIL_DO_NOT_GENERATE gate.",
    }
    return report, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    path = args.registry if args.registry.is_absolute() else ROOT / args.registry
    report, rows = audit(path)
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
