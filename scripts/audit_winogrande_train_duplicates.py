#!/usr/bin/env python3
"""Train-only, text-free duplicate audit for WinoGrande v1.1 debiased rows."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_winogrande_train_source import (  # noqa: E402
    CENTRAL_RANGE, EOCD_RANGE, TARGETS, central_directory, extract_target, fetch,
)


def norm(value: str) -> str:
    return " ".join(value.casefold().split())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("results/winogrande_train_source_preflight_20261205_r1/duplicate_audit.json"))
    args = ap.parse_args()
    ranges: list[dict[str, object]] = []
    fetch(*EOCD_RANGE, ranges)
    cd = fetch(*CENTRAL_RANGE, ranges)
    entries = central_directory(cd)
    members = {name: extract_target(name, entries[name], ranges) for name in sorted(TARGETS)}
    raw_rows = members["winogrande_1.1/train_debiased.jsonl"].decode("utf-8").splitlines()
    rows = [json.loads(line) for line in raw_rows if line.strip()]

    exact: dict[tuple[str, str, str], list[tuple[str, str, str]]] = defaultdict(list)
    unordered: dict[tuple[str, str, str], list[tuple[str, str, str]]] = defaultdict(list)
    sentences: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for row in rows:
        sent, opt1, opt2 = (norm(row[k]) for k in ("sentence", "option1", "option2"))
        answer = str(row["answer"])
        winner = opt1 if answer == "1" else opt2 if answer == "2" else "INVALID"
        exact[(sent, opt1, opt2)].append((answer, winner, "ordered"))
        ordered_opts = tuple(sorted((opt1, opt2)))
        unordered[(sent, *ordered_opts)].append((answer, winner, "ordered" if (opt1, opt2) == ordered_opts else "swapped"))
        sentences[sent].append((answer, winner, "ordered"))

    def summary(groups: dict[tuple[str, ...], list[tuple[str, str, str]]]) -> dict[str, object]:
        repeated = [values for values in groups.values() if len(values) > 1]
        return {
            "groups_with_duplicates": len(repeated),
            "excess_rows": sum(len(group) - 1 for group in repeated),
            "max_group_size": max((len(group) for group in repeated), default=1),
            "groups_with_multiple_winner_texts": sum(len({item[1] for item in group}) > 1 for group in repeated),
            "groups_with_mixed_ordering": sum(len({item[2] for item in group}) > 1 for group in repeated),
            "label_position_counts_in_repeated_groups": {
                label: sum(item[0] == label for group in repeated for item in group) for label in ("1", "2")
            },
        }

    report = {
        "status": "DESCRIPTIVE_TRAIN_ONLY",
        "rows": len(rows),
        "ordered_sentence_options": summary(exact),
        "sentence_options_order_invariant": summary(unordered),
        "sentence_only": summary(sentences),
        "requested_train_members": sorted(TARGETS),
        "requested_ranges": ranges,
        "dev_or_test_payload_requested": False,
        "text_or_ids_saved": False,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
