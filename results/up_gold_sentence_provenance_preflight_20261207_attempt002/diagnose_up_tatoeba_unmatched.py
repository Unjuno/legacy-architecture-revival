#!/usr/bin/env python3
"""One-query-per-string diagnosis for unmatched rows in the R89 batch audit."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import profile_up_tatoeba_provenance as profile


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--previous-provenance", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--delay", type=float, default=0.25)
    args = p.parse_args()
    data = args.input.read_bytes()
    if profile.git_blob_sha1(data) != profile.REPO_BLOB:
        raise ValueError("pinned Git blob mismatch")
    records = profile.extract_text_records(data)
    by_hash = {hashlib.sha256(profile.strict_normalize(t).encode("utf-8")).hexdigest(): t for t in records}
    prior = json.loads(args.previous_provenance.read_text())
    missing = [r for r in prior["sentence_metadata"] if r.get("matched_source_count") == 0]
    results = []
    for i, row in enumerate(missing, 1):
        text_hash = row["text_sha256"]
        text = by_hash.get(text_hash)
        if text is None:
            raise ValueError("unmatched hash not found in the pinned corpus text records")
        one = profile.query_batch([(profile.strict_normalize(text), text)], args.delay)[profile.strict_normalize(text)]
        one.pop("text_sha256", None)
        one.pop("punctuation_insensitive_sha256", None)
        results.append({"text_sha256": text_hash, **one})
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps({
            "protocol": "R89 amendment 002; single-query diagnosis only; labels/text excluded",
            "status": "INCOMPLETE_CHECKPOINT",
            "observed_at_utc": datetime.now(timezone.utc).isoformat(),
            "queries_completed": i,
            "queries_total": len(missing),
            "results": results,
        }, indent=2, sort_keys=True) + "\n")
        print(f"queried {i}/{len(missing)} unmatched strings", flush=True)
    output = {
        "protocol": "R89 amendment 002; single-query diagnosis only; labels/text excluded",
        "status": "COMPLETE",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_git_blob_sha1": profile.REPO_BLOB,
        "input_missing_count": len(missing),
        "single_query_match_count_distribution": {
            str(n): sum(r.get("matched_source_count") == n for r in results)
            for n in sorted({r.get("matched_source_count", 0) for r in results})
        },
        "results": results,
    }
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k != "results"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
