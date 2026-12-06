#!/usr/bin/env python3
"""R78: aggregate-only schema audit of allowlisted QUITE numeric train rows."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import re
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

COMMIT = "2d5197b867452da937ab9cd44091ec962da8a0b4"
ROOT = f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB = "0d568d0e7d92151994e374c2ffc55a6e6d3de55d"
FIT = {"ALARM", "ASIA", "CHILD", "INSURANCE", "MUNIN"}
NUMBER = re.compile(r"(?<![\w.])(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")
PROB = re.compile(r"(?<![\w.])(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\s*::")
QUOTED = re.compile(r"'([^']*)'")
TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "legacy-architecture-revival-r78-audit"})
    with urllib.request.urlopen(req, timeout=60) as response:
        if response.status != 200:
            raise RuntimeError(f"unexpected HTTP {response.status}")
        return response.read()


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha_file(path: Path) -> str:
    return sha(path.read_bytes())


def skeleton(target: str) -> str:
    value = NUMBER.sub("#", target)
    value = QUOTED.sub("'@'", value)
    return re.sub(r"\s+", " ", value).strip()


def scan(target: str) -> tuple[bool, str, int, int]:
    """Recognize only the conservative ProbLog construct inventory used here."""
    text = target.strip()
    if not text:
        return False, "empty", 0, 0
    text = re.sub(r"\s+", " ", text).strip()
    if text.count("::") != len(PROB.findall(text)):
        return False, "unsupported_probability_syntax", len(PROB.findall(text)), 0
    probs = len(PROB.findall(text))
    rules = text.count(":-")
    if probs == 0:
        return False, "no_numeric_probability_literal", 0, rules
    if text.count("(") != text.count(")"):
        return False, "unbalanced_parentheses", probs, rules
    if text.count(".") == 0 or not text.rstrip().endswith("."):
        return False, "missing_period_terminator", probs, rules
    if text.count(";") and text.count("::") < 2:
        return False, "single_probability_disjunction", probs, rules
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.'(),;:%- >")
    if any(ch not in allowed for ch in text):
        return False, "unclassified_punctuation", probs, rules
    family = "conditional_annotated_disjunction" if rules and ";" in text else \
             "conditional_probabilistic_fact" if rules else \
             "annotated_disjunction_fact" if ";" in text else "probabilistic_fact"
    return True, family, probs, rules


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--registered-commit", required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True).strip()
    if head != args.registered_commit or dirty:
        raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
    metadata = fetch(f"{ROOT}/Metadata.csv")
    blob = hashlib.sha1(b"blob " + str(len(metadata)).encode() + b"\0" + metadata).hexdigest()
    if blob != META_BLOB:
        raise RuntimeError(f"metadata Git blob mismatch: {blob}")
    records = list(csv.DictReader(io.StringIO(metadata.decode("utf-8"))))
    selected = [(r["network_name"].strip(), r["filename"].strip()) for r in records
                if r["split"].strip().casefold() == "train" and r["network_name"].strip() in FIT]
    if {g for g, _ in selected} != FIT or len(selected) != 8:
        raise RuntimeError("frozen R56 fit allowlist/subnetwork count mismatch")

    per_group = defaultdict(Counter)
    group_hash = defaultdict(hashlib.sha256)
    all_skeletons = Counter()
    total = Counter()
    token_overlap_bins = Counter()
    lengths = Counter()
    family_counts = Counter()
    target_hashes = set()
    block_count_alignment = 0
    target_text_sha = hashlib.sha256()
    group_prolog_hash = defaultdict(hashlib.sha256)
    raw_bytes = 0
    row_count = 0
    for group, filename in selected:
        raw = fetch(f"{ROOT}/data/{filename}.json")
        prolog = fetch(f"{ROOT}/problog_data/premises/{filename}.pl")
        raw_bytes += len(raw) + len(prolog)
        group_hash[group].update(len(raw).to_bytes(8, "big"))
        group_hash[group].update(raw)
        group_prolog_hash[group].update(len(prolog).to_bytes(8, "big"))
        group_prolog_hash[group].update(prolog)
        payload = json.loads(raw.decode("utf-8"))
        rows = payload.get("numeric_premises", [])
        blocks = prolog.decode("utf-8").split("\n\n")
        per_group[group]["subnetworks"] += 1
        per_group[group]["rows"] += len(rows)
        per_group[group]["problog_blocks"] += len(blocks)
        per_group[group]["json_problog_count_aligned"] += int(len(rows) == len(blocks))
        block_count_alignment += int(len(rows) == len(blocks))
        if len(rows) != len(blocks):
            continue
        for index, row in enumerate(rows):
            row_count += 1
            text = row.get("content")
            target = blocks[index].replace(f"% Premise {index}\n", "", 1).strip()
            if not isinstance(text, str) or not text.strip() or not isinstance(target, str) or not target.strip():
                total["missing_input_or_target"] += 1
                per_group[group]["missing_input_or_target"] += 1
                continue
            total["nonempty_input_target"] += 1
            per_group[group]["nonempty_input_target"] += 1
            target_hashes.add(sha(target.encode("utf-8")))
            ok, family, probs, rules = scan(target)
            total["scanner_supported"] += int(ok)
            total["probability_literals"] += probs
            total["rules"] += rules
            per_group[group]["scanner_supported"] += int(ok)
            family_counts[family] += 1
            norm = skeleton(target)
            all_skeletons[norm] += 1
            target_tokens = set(TOKEN.findall(target.casefold()))
            input_tokens = set(TOKEN.findall(text.casefold()))
            overlap = len(target_tokens & input_tokens) / max(1, len(target_tokens))
            token_overlap_bins["0"] += int(overlap == 0)
            token_overlap_bins["(0,.25]"] += int(0 < overlap <= .25)
            token_overlap_bins["(.25,.5]"] += int(.25 < overlap <= .5)
            token_overlap_bins["(.5,1]"] += int(.5 < overlap < 1)
            token_overlap_bins["1"] += int(overlap == 1)
            lengths[str(min(len(target), 2048) // 128 * 128)] += 1
            target_text_sha.update(target.encode("utf-8"))
            target_text_sha.update(b"\0")

    unique_skeletons = len(all_skeletons)
    report = {
        "run": "R78 QUITE numeric-premise train schema audit",
        "status": "PASS_SCHEMA_FEASIBILITY" if len(selected) == 8 and block_count_alignment == 8 and row_count >= 100 and total["nonempty_input_target"] == row_count and total["scanner_supported"] / max(1, row_count) >= .95 else "FAIL_SCHEMA_FEASIBILITY",
        "source_commit": COMMIT,
        "registered_commit": head,
        "runner_sha256": sha_file(Path(__file__).resolve()),
        "protocol_sha256": sha_file(root / "research/R78_QUITE_TRAIN_SCHEMA_AUDIT.md"),
        "metadata_git_blob_sha1": blob,
        "metadata_sha256": sha(metadata),
        "official_train_groups_requested": sorted(FIT),
        "selected_official_train_subnetworks": len(selected),
        "official_validation_rows_requested": False,
        "official_test_rows_requested": False,
        "HAILFINDER_requested": False,
        "reserved_groups_requested": False,
        "reserved_groups": ["DIABETES", "HEPAR2"],
        "rows": row_count,
        "json_problog_aligned_subnetworks": block_count_alignment,
        "subnetwork_profiles": {g: dict(per_group[g]) for g in sorted(FIT)},
        "aggregate": {"nonempty_input_target": total["nonempty_input_target"],
                      "missing_input_or_target": total["missing_input_or_target"],
                      "scanner_supported": total["scanner_supported"],
                      "scanner_unsupported": row_count - total["scanner_supported"],
                      "probability_literals": total["probability_literals"], "rules": total["rules"],
                      "unique_normalized_target_skeletons": unique_skeletons,
                      "normalized_skeleton_types_with_frequency_ge_2": sum(n >= 2 for n in all_skeletons.values()),
                      "unique_exact_target_hashes": len(target_hashes),
                      "exact_target_duplicate_excess_count": row_count - len(target_hashes),
                      "token_overlap_bins": dict(sorted(token_overlap_bins.items())),
                      "target_length_bins_128_chars": dict(sorted(lengths.items()))},
        "scanner_family_counts": dict(sorted(family_counts.items())),
        "source_payload_sha256_by_group": {g: group_hash[g].hexdigest() for g in sorted(FIT)},
        "problog_payload_sha256_by_group": {g: group_prolog_hash[g].hexdigest() for g in sorted(FIT)},
        "problog_block_text_digest_sha256": target_text_sha.hexdigest(),
        "payload_bytes": raw_bytes,
        "retained_text_targets_or_example_ids": False,
        "model_fit_or_prediction": False,
        "runtime": {"python": sys.version.split()[0], "platform": platform.platform()},
        "interpretation": "A dependency-free syntactic inventory only; not a ProbLog parser or semantic validation.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
