"""Strictly audit pinned WHiC train/dev metadata and lexical-pair leakage only."""
from __future__ import annotations
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from experiments.natlog_h1.whic_provider_adapters import exact_unique_token, parse_whic_tsv_line

SPLITS = {
    "train": {"path": Path("/tmp/legacy-whic-train-dev/train.tsv"),
              "bytes": 1_521_231, "git_blob": "a504076cb1a35cebac32ea11bf6bd2984c58bb91"},
    "dev": {"path": Path("/tmp/legacy-whic-train-dev/dev.tsv"),
            "bytes": 162_799, "git_blob": "218291676128b058fb5553a89cb4e78d9274d597"},
}


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def pair_key(row):
    a, b = row.target_left.casefold(), row.target_right.casefold()
    return tuple(sorted((a, b)))


def read_split(name, spec):
    data = spec["path"].read_bytes()
    actual = {"bytes": len(data), "git_blob": git_blob_sha1(data),
              "sha256": hashlib.sha256(data).hexdigest()}
    if actual["bytes"] != spec["bytes"] or actual["git_blob"] != spec["git_blob"]:
        raise RuntimeError(f"{name} source binding mismatch: {actual}")
    text = data.decode("utf-8", errors="strict")
    lines = text.splitlines(keepends=True)
    rows = [parse_whic_tsv_line(line, i + 1) for i, line in enumerate(lines)]
    labels = Counter(row.label for row in rows)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[pair_key(row)].append(i)
    return rows, actual, labels, groups


def main():
    raw = {name: read_split(name, spec) for name, spec in SPLITS.items()}
    train_keys, dev_keys = set(raw["train"][3]), set(raw["dev"][3])
    overlap = train_keys & dev_keys
    summaries = {}
    for name in ("train", "dev"):
        rows, source, labels, groups = raw[name]
        overlap_rows = {i for key in overlap for i in groups.get(key, ())}
        remaining = [(i, row) for i, row in enumerate(rows) if i not in overlap_rows]
        eligible, target_bad = [], 0
        for i, row in remaining:
            try:
                exact_unique_token(row.context_left, row.target_left)
                exact_unique_token(row.context_right, row.target_right)
                eligible.append((i, row))
            except ValueError:
                target_bad += 1
        remaining_keys = {pair_key(row) for _, row in remaining}
        summaries[name] = {
            **source,
            "rows": len(rows),
            "label_counts": {str(k): labels.get(k, 0) for k in (0, 1)},
            "unique_unordered_pair_keys": len(groups),
            "within_split_repeated_pair_groups": sum(len(ix) > 1 for ix in groups.values()),
            "cross_split_overlap_groups_excluded": len(overlap),
            "cross_split_overlap_rows_excluded": len(overlap_rows),
            "remaining_after_pair_exclusion": len(remaining),
            "rows_excluded_for_missing_or_repeated_exact_target": target_bad,
            "common_A_B_C_eligible_rows": len(eligible),
            "eligible_positive_count": sum(row.label == 1 for _, row in eligible),
            "eligible_negative_count": sum(row.label == 0 for _, row in eligible),
            "remaining_pair_keys_after_exclusion": len(remaining_keys),
        }
    if not (set(summaries["train"]) and set(summaries["dev"])):
        raise AssertionError("incomplete split summaries")
    train_rows = raw["train"][0]
    dev_rows = raw["dev"][0]
    excluded_train = set(i for key in overlap for i in raw["train"][3].get(key, ()))
    excluded_dev = set(i for key in overlap for i in raw["dev"][3].get(key, ()))
    remaining_train_keys = {pair_key(r) for i, r in enumerate(train_rows) if i not in excluded_train}
    remaining_dev_keys = {pair_key(r) for i, r in enumerate(dev_rows) if i not in excluded_dev}
    integrity_ok = (not (remaining_train_keys & remaining_dev_keys)
                    and sum(summaries[s]["rows"] for s in summaries) > 0)
    out = {
        "status": "PASS_TRAIN_DEV_INTEGRITY_ONLY" if integrity_ok else "FAIL_TRAIN_DEV_INTEGRITY",
        "registered_plan": "research/NATLOG_WHIC_TRAIN_DEV_INTEGRITY_AMENDMENT_001_20261210.md",
        "source_commit": "d3847c4009874017b39680d942755ebfcd0f6965",
        "license": "CC BY-SA 4.0; raw rows remain outside Git",
        "splits": summaries,
        "unique_unordered_pair_keys_overlapping": len(overlap),
        "test_accessed": False,
        "model_fit_or_prediction": False,
        "row_text_or_ids_emitted": False,
        "integrity_ok_after_preregistered_train_dev_exclusion": integrity_ok,
        "limits": ["does not audit train/test or dev/test overlap; test is sealed",
                   "does not assess POS, semantic accuracy, model quality or coverage",
                   "does not fit a model or authorize any test access"],
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    if out["status"] != "PASS_TRAIN_DEV_INTEGRITY_ONLY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
