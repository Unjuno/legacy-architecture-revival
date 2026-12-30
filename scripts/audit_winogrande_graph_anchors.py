#!/usr/bin/env python3
"""Measure exact option-to-sentence lexical anchor coverage on train only."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_winogrande_train_source import (  # noqa: E402
    EOCD_RANGE, CENTRAL_RANGE, central_directory, extract_target, fetch,
)

TRAIN = "winogrande_1.1/train_debiased.jsonl"
TOKEN = re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)*", re.I)


def tokens(value: str) -> list[str]:
    return [match.group(0).casefold().replace("’", "'") for match in TOKEN.finditer(value)]


def contains_span(haystack: list[str], needle: list[str]) -> bool:
    if not needle:
        return False
    return any(haystack[i:i + len(needle)] == needle for i in range(len(haystack) - len(needle) + 1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("results/winogrande_graph_anchor_feasibility_20261205_r1/profile.json"))
    args = ap.parse_args()
    ranges: list[dict[str, object]] = []
    fetch(*EOCD_RANGE, ranges)
    central = fetch(*CENTRAL_RANGE, ranges)
    entries = central_directory(central)
    raw = extract_target(TRAIN, entries[TRAIN], ranges)
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    strata = Counter()
    missing = Counter()
    lengths = Counter()
    for row in rows:
        if not isinstance(row.get("sentence"), str) or not isinstance(row.get("option1"), str) or not isinstance(row.get("option2"), str):
            missing["required_field"] += 1
            continue
        sentence = row["sentence"].replace("_", " ")
        context = tokens(sentence)
        option_spans = [tokens(row[key]) for key in ("option1", "option2")]
        if not all(option_spans):
            missing["empty_option_tokens"] += 1
            continue
        present = [contains_span(context, option) for option in option_spans]
        strata["both"] += int(all(present))
        strata["one"] += int(sum(present) == 1)
        strata["neither"] += int(not any(present))
        lengths[str(len(option_spans[0]))] += 1
        lengths[str(len(option_spans[1]))] += 1
    n = sum(strata.values())
    both, one = strata["both"], strata["one"]
    report = {
        "status": "PASS" if n and both / n >= 0.70 and (both + one) / n >= 0.90 else "FAIL_OR_UNCERTAIN",
        "interpretation": "train-only exact lexical anchor feasibility; no prediction or graph quality claim",
        "rows": n, "both_options_anchored": both, "both_options_fraction": both / n if n else None,
        "exactly_one_option_anchored": one, "at_least_one_option_fraction": (both + one) / n if n else None,
        "neither_option_anchored": strata["neither"], "unusable_rows": dict(missing),
        "option_token_length_counts_for_two_slots": dict(sorted(lengths.items(), key=lambda item: int(item[0]))),
        "train_member": TRAIN, "train_member_sha256": hashlib.sha256(raw).hexdigest(),
        "requested_ranges": ranges, "label_file_requested": False,
        "dev_or_test_payload_requested": False, "text_or_ids_saved": False,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if report["status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
