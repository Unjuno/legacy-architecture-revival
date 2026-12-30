#!/usr/bin/env python3
"""Aggregate-only structural profile of the pinned FLDx2 train shard."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pyarrow
import pyarrow.parquet as pq

DATASET_REVISION = "4ed4bc0dac57ebe4b34020070f29f8105d672e57"
TRAIN_SHA256 = "fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429"
TRAIN_BYTES = 146_752_870
EXPECTED_ROWS = 100_000
PREVIEW_PAIRS = {
    ("That blaring keenness happens.", "{B}"),
    ("This bubbling Cheever does not occurs.", "¬{A}"),
}
CORE = ("hypothesis", "hypothesis_formula", "facts", "facts_formula",
        "proofs", "proofs_formula", "world_assump_label")
ATOM_RE = re.compile(r"\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])?")
PREDICATE_ARG_RE = re.compile(r"\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])")
QUANTIFIER_RE = re.compile(r"\((?:E?[xyz])\):")
FACT_ID_RE = re.compile(r"(?<![\w])fact(\d+):")
OP_RE = re.compile(r"->|¬|&|(?<!\w)v(?!\w)|⊢|#F#")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def norm(s: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def balanced(s: str) -> bool:
    pairs = {"(": ")", "{": "}", "[": "]"}
    closers = {v: k for k, v in pairs.items()}
    stack: list[str] = []
    for ch in s:
        if ch in pairs:
            stack.append(ch)
        elif ch in closers:
            if not stack or stack.pop() != closers[ch]:
                return False
    return not stack


def as_list(value) -> list:
    return list(value) if value is not None else []


def fact_ids(value) -> set[str]:
    return set(FACT_ID_RE.findall(value or ""))


def preview_match(row: dict) -> bool:
    pair = (norm(row.get("hypothesis") or ""),
            norm(row.get("hypothesis_formula") or ""))
    return pair in {(norm(a), norm(b)) for a, b in PREVIEW_PAIRS}


def bounded_propositional(row: dict) -> bool:
    formulas = [row.get("facts_formula") or "", row.get("hypothesis_formula") or ""]
    text = " ".join(formulas)
    if not text or not all(balanced(x) for x in formulas):
        return False
    if QUANTIFIER_RE.search(text) or PREDICATE_ARG_RE.search(text):
        return False
    if "⊢" in text or "#F#" in text:
        return False
    atoms = set(ATOM_RE.findall(text))
    ops = OP_RE.findall(text)
    ids = fact_ids(row.get("facts_formula") or "")
    return 0 < len(atoms) <= 8 and len(ops) <= 20 and len(ids) <= 5


def fresh() -> dict:
    return {
        "rows": 0,
        "analysis_rows": 0,
        "core_null": Counter(),
        "labels": Counter(),
        "proof_list_lengths": Counter(),
        "proof_length_mismatches": 0,
        "fact_id_alignment": 0,
        "fact_id_alignment_denominator": 0,
        "delimiter_checks": 0,
        "delimiter_failures": 0,
        "formula_operators": Counter(),
        "quantifier_formulas": 0,
        "atom_count_bins": Counter(),
        "proof_depth_bins": Counter(),
        "step_bins": Counter(),
        "bounded_rows": 0,
        "bounded_labels": Counter(),
        "preview_exclusions": 0,
        "preview_key_hashes": set(),
        "fingerprints": set(),
        "duplicate_fingerprints": 0,
        "empty_formula_fields": Counter(),
    }


def bin_count(value, bins=(0, 1, 2, 3, 4, 5, 8, 12, 20)) -> str:
    if value is None:
        return "null"
    for upper in bins:
        if value <= upper:
            return f"<={upper}"
    return f">{bins[-1]}"


def add_row(s: dict, row: dict) -> None:
    s["rows"] += 1
    if preview_match(row):
        s["preview_exclusions"] += 1
        key = "\n".join((norm(row.get("hypothesis") or ""),
                         norm(row.get("hypothesis_formula") or "")))
        s["preview_key_hashes"].add(hashlib.sha256(key.encode("utf-8")).hexdigest())
        return
    s["analysis_rows"] += 1
    for field in CORE:
        if row.get(field) is None:
            s["core_null"][field] += 1
        elif isinstance(row.get(field), str) and not row[field].strip():
            s["empty_formula_fields"][field] += 1

    label = row.get("world_assump_label")
    s["labels"][str(label)] += 1
    ptxt, pform = as_list(row.get("proofs")), as_list(row.get("proofs_formula"))
    s["proof_list_lengths"][f"{len(ptxt)}/{len(pform)}"] += 1
    s["proof_length_mismatches"] += len(ptxt) != len(pform)

    ft, ff = row.get("facts") or "", row.get("facts_formula") or ""
    t_ids, f_ids = fact_ids(ft), fact_ids(ff)
    trans = row.get("num_translation_distractors")
    s["fact_id_alignment_denominator"] += 1
    if f_ids <= t_ids and trans is not None and len(t_ids - f_ids) == int(trans):
        s["fact_id_alignment"] += 1

    formulas = [row.get("hypothesis_formula") or "", ff]
    formulas.extend(pform)
    if row.get("negative_hypothesis_formula"):
        formulas.append(row["negative_hypothesis_formula"])
    for f in formulas:
        s["delimiter_checks"] += 1
        s["delimiter_failures"] += not balanced(f)
        s["quantifier_formulas"] += bool(QUANTIFIER_RE.search(f))
        s["formula_operators"].update(OP_RE.findall(f))

    atoms = set(ATOM_RE.findall(" ".join(formulas)))
    s["atom_count_bins"][bin_count(len(atoms))] += 1
    s["proof_depth_bins"][bin_count(row.get("depth"))] += 1
    s["step_bins"][bin_count(row.get("steps"))] += 1

    fp_input = "\n".join((norm(ft), norm(ff), norm(row.get("hypothesis_formula") or "")))
    fp = hashlib.sha256(fp_input.encode("utf-8")).hexdigest()
    if fp in s["fingerprints"]:
        s["duplicate_fingerprints"] += 1
    else:
        s["fingerprints"].add(fp)

    if bounded_propositional(row):
        s["bounded_rows"] += 1
        s["bounded_labels"][str(label)] += 1


def clean(s: dict) -> dict:
    for key in ("core_null", "labels", "proof_list_lengths", "formula_operators",
                "atom_count_bins", "proof_depth_bins", "step_bins", "bounded_labels",
                "empty_formula_fields"):
        s[key] = dict(sorted(s[key].items()))
    s["preview_key_hashes"] = sorted(s["preview_key_hashes"])
    del s["fingerprints"]
    s["delimiter_valid"] = s["delimiter_checks"] - s["delimiter_failures"]
    return s


def gate_summary(s: dict) -> dict:
    n = max(1, s["analysis_rows"])
    required_non_null = {field: 1 - s["core_null"].get(field, 0) / n for field in CORE}
    labels_ok = all(s["bounded_labels"].get(label, 0) >= 1000
                    for label in ("PROVED", "DISPROVED", "UNKNOWN"))
    criteria = {
        "row_count": s["rows"] == EXPECTED_ROWS,
        "required_non_null": all(v >= 0.999 for v in required_non_null.values()),
        "delimiter_integrity": (s["delimiter_valid"] / max(1, s["delimiter_checks"])) >= 0.99,
        "proof_list_alignment": (1 - s["proof_length_mismatches"] / n) >= 0.99,
        "fact_id_alignment": (s["fact_id_alignment"] / max(1, s["fact_id_alignment_denominator"])) >= 0.99,
        "bounded_row_count": s["bounded_rows"] >= 10_000,
        "bounded_label_support": labels_ok,
    }
    return {"criteria": criteria, "required_non_null_rates": required_non_null,
            "delimiter_integrity_rate": s["delimiter_valid"] / max(1, s["delimiter_checks"]),
            "proof_list_alignment_rate": 1 - s["proof_length_mismatches"] / n,
            "fact_id_alignment_rate": s["fact_id_alignment"] / max(1, s["fact_id_alignment_denominator"]),
            "status": "PREFLIGHT_PASS" if all(criteria.values()) else "PREFLIGHT_FAIL"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    sha = sha256_file(args.input)
    size = args.input.stat().st_size
    if sha != TRAIN_SHA256 or size != TRAIN_BYTES:
        raise SystemExit(f"source integrity mismatch: size={size}, sha256={sha}")

    pfile = pq.ParquetFile(args.input)
    rows = fresh()
    batches = 0
    for batch in pfile.iter_batches(batch_size=512):
        batches += 1
        for row in batch.to_pylist():
            add_row(rows, row)
    result = clean(rows)
    gate = gate_summary(result)
    mem = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith(("MemTotal:", "MemAvailable:")):
            name, value, unit = line.split()
            mem[name.rstrip(":")] = {"value": int(value), "unit": unit}
    result.update({
        "status": gate["status"],
        "gate": gate,
        "dataset": "hitachi-nlp/FLDx2",
        "dataset_revision": DATASET_REVISION,
        "path": "data/train-00000-of-00001.parquet",
        "source_bytes": size,
        "source_sha256": sha,
        "expected_rows": EXPECTED_ROWS,
        "batch_size": 512,
        "batches": batches,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version.split()[0],
            "pyarrow": pyarrow.__version__,
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "cpu_affinity_count": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "memory_kib": mem,
            "free_disk_bytes": shutil.disk_usage(args.input.parent).free,
        },
        "protocol": "research/R59_FLDX2_TRAIN_PREFLIGHT_PLAN.md",
        "profiler": "scripts/profile_fldx2_train.py",
        "no_raw_records_saved": True,
    })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "rows", "preview_exclusions", "bounded_rows", "labels", "source_sha256")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
