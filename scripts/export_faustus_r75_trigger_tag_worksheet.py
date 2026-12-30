#!/usr/bin/env python3
"""Export a blank, additive R75 per-form trigger/tag review worksheet.

The registry and existing semantic workbook are read-only inputs. Candidate
answers are deliberately blank; the output is a reviewer aid, not adjudication.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("I", "D", "S", "C", "F")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def trigger_variants(term: str) -> set[str]:
    word = term.strip().lower()
    return {word, word + "s", word + "ed", word + "ing"}


def export(registry_path: Path, output_path: Path) -> dict:
    registry = json.loads(registry_path.read_text())
    fields = [
        "review_item_id", "lineage_id", "split", "label", "template_id", "template_text",
        "reviewed_primary_trigger_phrases", "trigger_rationale",
        "reviewed_voice", "reviewed_construction", "reviewed_negation", "reviewed_modifiers",
        "reviewer_role", "review_date", "review_notes",
        "declared_label_trigger_inventory_reference", "surface_token_match_reference",
    ]
    rows = []
    for lineage in registry.get("lineages", []):
        for label in LABELS:
            item = lineage["templates"][label]
            surface = tokens(item["text"].replace("{a}", " ").replace("{b}", " "))
            declared = [str(x).strip() for x in item.get("primary_triggers", []) if str(x).strip()]
            matched = [term for term in declared if surface & trigger_variants(term)]
            rows.append({
                "review_item_id": f"{lineage['lineage_id']}-{label}",
                "lineage_id": lineage["lineage_id"],
                "split": lineage["split"],
                "label": label,
                "template_id": item["template_id"],
                "template_text": item["text"],
                "reviewed_primary_trigger_phrases": "",
                "trigger_rationale": "",
                "reviewed_voice": "",
                "reviewed_construction": "",
                "reviewed_negation": "",
                "reviewed_modifiers": "",
                "reviewer_role": "",
                "review_date": "",
                "review_notes": "",
                "declared_label_trigger_inventory_reference": json.dumps(declared, ensure_ascii=False),
                "surface_token_match_reference": json.dumps(matched, ensure_ascii=False),
            })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return {
        "status": "BLANK_ADDITIVE_REVIEW_AID",
        "registry_sha256": sha(registry_path),
        "worksheet_sha256": sha(output_path),
        "script_sha256": sha(Path(__file__)),
        "row_count": len(rows),
        "rows_by_split": {split: sum(row["split"] == split for row in rows) for split in ("train", "validation", "confirmation")},
        "review_answer_cells_blank": all(not row[key] for row in rows for key in fields[6:15]),
        "note": "Reference inventory/match columns are provided only after the reviewer-recording fields; exact template text is primary. No approval or semantic decision is populated.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    registry = args.registry if args.registry.is_absolute() else ROOT / args.registry
    output = args.output if args.output.is_absolute() else ROOT / args.output
    print(json.dumps(export(registry, output), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
