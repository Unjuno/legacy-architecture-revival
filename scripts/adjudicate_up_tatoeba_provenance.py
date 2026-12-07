#!/usr/bin/env python3
"""Combine the frozen R89 batch lookup and unmatched-only diagnostic."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provenance", type=Path, required=True)
    parser.add_argument("--diagnostic", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    batch = json.loads(args.provenance.read_text())
    diagnostic = json.loads(args.diagnostic.read_text())
    if batch.get("status") == "INCOMPLETE_CHECKPOINT" or diagnostic.get("status") != "COMPLETE":
        raise ValueError("both source-query artifacts must be complete")
    if batch.get("observed_git_blob_sha1") != diagnostic.get("source_git_blob_sha1"):
        raise ValueError("batch and diagnostic refer to different pinned source blobs")
    if batch.get("protocol", "").split(";")[0] != "R89 amendment 001":
        raise ValueError("unexpected base protocol")
    base = batch["sentence_metadata"]
    missing = [row for row in base if row.get("matched_source_count") == 0]
    if len(missing) != diagnostic.get("input_missing_count"):
        raise ValueError("diagnostic does not cover exactly the base unmatched rows")
    expected_hashes = {row["text_sha256"] for row in missing}
    diagnostic_hashes = {row["text_sha256"] for row in diagnostic["results"]}
    if expected_hashes != diagnostic_hashes:
        raise ValueError("diagnostic input hashes differ from base unmatched hashes")

    eligible_licenses = {"CC BY 2.0 FR", "CC0 1.0"}
    adjudicated = [row for row in base if row.get("matched_source_count", 0) > 0]
    adjudicated.extend(row for row in diagnostic["results"] if row.get("matched_source_count", 0) > 0)
    matches = [match for row in adjudicated for match in row["matches"]]
    text_hashes = [row["text_sha256"] for row in adjudicated]
    source_ids = [match["id"] for match in matches]
    if len(text_hashes) != len(set(text_hashes)):
        raise ValueError("duplicate normalized corpus text hash across match records")
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("one Tatoeba ID maps to multiple corpus text records; manual adjudication required")
    bad = [match for match in matches if not (
        match.get("lang") == "vie"
        and match.get("license") in eligible_licenses
        and bool(match.get("owner"))
        and match.get("is_unapproved") is False
    )]
    unresolved = [row["text_sha256"] for row in diagnostic["results"] if row.get("matched_source_count", 0) == 0]
    eligible = len(adjudicated) == len(matches) and not bad
    full_pass = eligible and not unresolved and batch.get("all_search_results_untruncated") and not batch.get("api_query_errors")
    rows = []
    for row in adjudicated:
        match = row["matches"][0]
        rows.append({
            "text_sha256": row["text_sha256"],
            "tatoeba_id": match["id"],
            "owner": match["owner"],
            "license": match["license"],
            "lang": match["lang"],
            "is_unapproved": match["is_unapproved"],
            "match_mode": match["match_mode"],
        })
    output = {
        "protocol": "R89 amendments 001+002; label-blind provenance adjudication; no text/labels/models",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_git_blob_sha1": batch["observed_git_blob_sha1"],
        "source_file_sha256": batch["file_sha256"],
        "corpus_text_record_count": batch["sentence_text_record_count"],
        "unique_normalized_text_count": batch["unique_strict_normalized_text_count"],
        "batch_matched_count": batch["tatoeba_match_count_distribution"].get("1", 0),
        "diagnostic_recovered_count": diagnostic["single_query_match_count_distribution"].get("1", 0),
        "verified_record_count": len(adjudicated),
        "verified_unique_tatoeba_id_count": len(set(source_ids)),
        "unresolved_record_count": len(unresolved),
        "unresolved_text_sha256": sorted(unresolved),
        "license_counts": dict(sorted(Counter(match["license"] for match in matches).items())),
        "match_mode_counts": dict(sorted(Counter(match["match_mode"] for match in matches).items())),
        "all_verified_rows_have_owner_license_approval_and_vietnamese_language": not bad,
        "rights_eligible_subset_candidate": eligible,
        "full_corpus_rights_gate": "PASS_PREFLIGHT" if full_pass else "UNCERTAIN_OR_FAIL",
        "records": sorted(rows, key=lambda row: row["text_sha256"]),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key not in {"records", "unresolved_text_sha256"}}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
