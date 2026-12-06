#!/usr/bin/env python3
"""Export exact R75 candidate forms into a blank independent-review CSV."""
import argparse, csv, json
from pathlib import Path

FIELDS = [
    "review_item_id", "lineage_id", "split", "label", "template_id", "template_text",
    "expected_source_role", "expected_target_role", "registered_truth_condition",
    "registered_non_entailments", "entailment_decision", "edge_direction_correct",
    "extra_edge_present", "naturalness_1_to_5", "reviewer_notes", "proposed_revision",
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("registry", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    registry = json.loads(args.registry.read_text())
    if args.output.exists():
        raise FileExistsError(args.output)
    records = []
    for lineage in registry["lineages"]:
        for label, item in lineage["templates"].items():
            records.append({
                "review_item_id": f"{lineage['lineage_id']}-{label}",
                "lineage_id": lineage["lineage_id"], "split": lineage["split"], "label": label,
                "template_id": item["template_id"], "template_text": item["text"],
                "expected_source_role": item["source_role"], "expected_target_role": item["target_role"],
                "registered_truth_condition": item["truth_condition"],
                "registered_non_entailments": " | ".join(item["non_entailments"]),
                "entailment_decision": "", "edge_direction_correct": "", "extra_edge_present": "",
                "naturalness_1_to_5": "", "reviewer_notes": "", "proposed_revision": "",
            })
    if len(records) != 140:
        raise ValueError(f"expected 140 review rows, got {len(records)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    print(json.dumps({"rows": len(records), "output": str(args.output), "status": "BLANK_REVIEW_WORKBOOK"}))

if __name__ == "__main__":
    main()
