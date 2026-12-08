#!/usr/bin/env python3
"""Exercise the R75 review-intake verifier using temporary synthetic entries.

All completed-looking values in this fixture are explicitly synthetic and are
never written into the repository's review workbook or candidate registry.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(semantic_source: Path, metadata_source: Path, registry: Path, invalid_field: str | None = None) -> dict:
    with tempfile.TemporaryDirectory(prefix="r75-intake-smoke-") as temp:
        directory = Path(temp)
        paths = []
        for source, name in ((semantic_source, "semantic.csv"), (metadata_source, "metadata.csv")):
            with source.open(newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                fields, rows = reader.fieldnames, list(reader)
            for row in rows:
                if name == "semantic.csv":
                    row.update(
                        entailment_decision="APPROVED",
                        edge_direction_correct="YES",
                        extra_edge_present="NO",
                        naturalness_1_to_5="5",
                        reviewer_notes="synthetic mechanics fixture only",
                        proposed_revision="",
                    )
                    if invalid_field and row["review_item_id"] == "L001-I":
                        row[invalid_field] = "MAYBE"
                else:
                    row.update(
                        reviewed_primary_trigger_phrases="fixture phrase",
                        trigger_rationale="synthetic mechanics fixture only",
                        reviewed_voice="active",
                        reviewed_construction="fixture",
                        reviewed_negation="none",
                        reviewed_modifiers="none",
                        reviewer_role="synthetic fixture only",
                        review_date="2099-01-01",
                        review_notes="not a real review",
                    )
            output = directory / name
            with output.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            paths.append(output)
        command = [
            "python", str(ROOT / "scripts/verify_faustus_r75_review_intake.py"),
            "--semantic", str(paths[0]), "--metadata", str(paths[1]), "--registry", str(registry),
        ]
        result = subprocess.run(command, capture_output=True, text=True, cwd=ROOT)
        parsed = json.loads(result.stdout)
        expected = "STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENCE_AND_SEMANTIC_AUDIT"
        valid_expected = invalid_field is None
        expected_code = 0 if valid_expected else 2
        if result.returncode != expected_code or (parsed.get("status") == expected) != valid_expected:
            raise SystemExit(f"synthetic mechanics smoke failed: {result.stderr}\n{result.stdout}")
        return {
            "status": "MECHANICS_SMOKE_PASS" if valid_expected else "INVALID_ENUMERATION_REJECTED",
            "synthetic_rows": parsed["expected_registry_rows"],
            "verifier_outcome": parsed["status"],
            "note": "Values were synthetic mechanics placeholders in a temporary directory; they are not review decisions and were not saved as review data.",
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--semantic", type=Path, default=ROOT / "research/R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv")
    parser.add_argument("--metadata", type=Path, default=ROOT / "results/r75_v8r7_trigger_tag_worksheet_20261207_r1/blank_worksheet.csv")
    parser.add_argument("--registry", type=Path, default=ROOT / "experiments/faustus_r75/template_registry_candidate_v8_r7.json")
    args = parser.parse_args()
    paths = [p if p.is_absolute() else ROOT / p for p in (args.semantic, args.metadata, args.registry)]
    cases = [run(*paths), run(*paths, invalid_field="edge_direction_correct"), run(*paths, invalid_field="extra_edge_present")]
    print(json.dumps({"status": "ALL_SYNTHETIC_CASES_PASS", "cases": cases}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
