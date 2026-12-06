#!/usr/bin/env python3
"""Independent aggregate verifier for R59; does not import the profiler."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

EXPECTED_SHA = "fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429"
EXPECTED_SIZE = 146_752_870
EXPECTED_ROWS = 100_000
PAIRS = {
    ("That blaring keenness happens.", "{B}"),
    ("This bubbling Cheever does not occurs.", "¬{A}"),
}
PAIRS_NORM = {
    (" ".join(unicodedata.normalize("NFKC", a).casefold().split()),
     " ".join(unicodedata.normalize("NFKC", b).casefold().split())) for a, b in PAIRS
}
FACT_RE = re.compile(r"(?<![\w])fact(\d+):")
ATOM_RE = re.compile(r"\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])?")
PREDARG_RE = re.compile(r"\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])")
QUANT_RE = re.compile(r"\((?:E?[xyz])\):")
OPS = re.compile(r"->|¬|&|(?<!\w)v(?!\w)|⊢|#F#")
CORE = ("hypothesis", "hypothesis_formula", "facts", "facts_formula", "proofs", "proofs_formula", "world_assump_label")


def size_bin(value):
    for upper in (0, 1, 2, 3, 4, 5, 8, 12, 20):
        if value is not None and value <= upper:
            return f"<={upper}"
    return "null" if value is None else ">20"


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                return h.hexdigest()
            h.update(b)


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s or "").casefold().split())


def delim_ok(s):
    match = {"(": ")", "{": "}", "[": "]"}
    reverse = {v: k for k, v in match.items()}
    stack = []
    for ch in s:
        if ch in match:
            stack.append(ch)
        elif ch in reverse:
            if not stack or stack[-1] != reverse[ch]:
                return False
            stack.pop()
    return not stack


def is_bounded(row):
    pair = f'{row.get("facts_formula") or ""} {row.get("hypothesis_formula") or ""}'
    if not pair.strip() or not delim_ok(row.get("facts_formula") or "") or not delim_ok(row.get("hypothesis_formula") or ""):
        return False
    if QUANT_RE.search(pair) or PREDARG_RE.search(pair) or "⊢" in pair or "#F#" in pair:
        return False
    atoms = set(ATOM_RE.findall(pair))
    return 0 < len(atoms) <= 8 and len(OPS.findall(pair)) <= 20 and len(FACT_RE.findall(row.get("facts_formula") or "")) <= 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--profile", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    p = args.input
    actual_sha, actual_size = digest(p), p.stat().st_size
    checks = {
        "source_sha256": actual_sha == EXPECTED_SHA,
        "source_size": actual_size == EXPECTED_SIZE,
    }
    rows = 0
    analysis_rows = 0
    labels = Counter()
    core_null = Counter()
    empty_fields = Counter()
    operators = Counter()
    atom_bins = Counter()
    depth_bins = Counter()
    step_bins = Counter()
    quantifier_formulas = 0
    delimiter_failures = 0
    delimiter_checks = 0
    bounded_labels = Counter()
    proof_lengths = Counter()
    mismatches = 0
    align_num = align_den = 0
    delim_num = delim_den = 0
    preview = 0
    preview_hashes = set()
    fp_seen = set()
    duplicates = 0
    for batch in pq.ParquetFile(p).iter_batches(batch_size=257):
        for row in batch.to_pylist():
            rows += 1
            pair = (norm(row.get("hypothesis") or ""), norm(row.get("hypothesis_formula") or ""))
            if pair in PAIRS_NORM:
                preview += 1
                key = "\n".join(pair)
                preview_hashes.add(hashlib.sha256(key.encode()).hexdigest())
                continue
            analysis_rows += 1
            for field in CORE:
                if row.get(field) is None:
                    core_null[field] += 1
                elif isinstance(row.get(field), str) and not row[field].strip():
                    empty_fields[field] += 1
            labels[str(row.get("world_assump_label"))] += 1
            a = list(row.get("proofs") or [])
            b = list(row.get("proofs_formula") or [])
            proof_lengths[f"{len(a)}/{len(b)}"] += 1
            mismatches += len(a) != len(b)
            text_ids = set(FACT_RE.findall(row.get("facts") or ""))
            form_ids = set(FACT_RE.findall(row.get("facts_formula") or ""))
            align_den += 1
            trans = row.get("num_translation_distractors")
            if form_ids.issubset(text_ids) and trans is not None and len(text_ids - form_ids) == int(trans):
                align_num += 1
            formulas = [row.get("hypothesis_formula") or "", row.get("facts_formula") or ""]
            formulas.extend(b)
            if row.get("negative_hypothesis_formula"):
                formulas.append(row["negative_hypothesis_formula"])
            for f in formulas:
                delim_den += 1
                valid = delim_ok(f)
                delim_num += valid
                delimiter_checks += 1
                delimiter_failures += not valid
                quantifier_formulas += bool(QUANT_RE.search(f))
                operators.update(OPS.findall(f))
            atom_bins[size_bin(len(set(ATOM_RE.findall(" ".join(formulas)))))] += 1
            depth_bins[size_bin(row.get("depth"))] += 1
            step_bins[size_bin(row.get("steps"))] += 1
            raw_fp = "\n".join((norm(row.get("facts") or ""), norm(row.get("facts_formula") or ""), norm(row.get("hypothesis_formula") or "")))
            fp = hashlib.sha256(raw_fp.encode()).hexdigest()
            if fp in fp_seen:
                duplicates += 1
            else:
                fp_seen.add(fp)
            if is_bounded(row):
                bounded_labels[str(row.get("world_assump_label"))] += 1

    profile = json.loads(args.profile.read_text())
    independent = {
        "rows": rows,
        "analysis_rows": analysis_rows,
        "core_null": dict(sorted(core_null.items())),
        "empty_formula_fields": dict(sorted(empty_fields.items())),
        "labels": dict(sorted(labels.items())),
        "formula_operators": dict(sorted(operators.items())),
        "quantifier_formulas": quantifier_formulas,
        "atom_count_bins": dict(sorted(atom_bins.items())),
        "proof_depth_bins": dict(sorted(depth_bins.items())),
        "step_bins": dict(sorted(step_bins.items())),
        "bounded_rows": sum(bounded_labels.values()),
        "bounded_labels": dict(sorted(bounded_labels.items())),
        "proof_list_lengths": dict(sorted(proof_lengths.items())),
        "proof_length_mismatches": mismatches,
        "fact_id_alignment": align_num,
        "fact_id_alignment_denominator": align_den,
        "delimiter_checks": delim_den,
        "delimiter_failures": delimiter_failures,
        "delimiter_valid": delim_num,
        "preview_exclusions": preview,
        "preview_key_hashes": sorted(preview_hashes),
        "duplicate_fingerprints": duplicates,
    }
    for key, value in independent.items():
        checks[f"match_{key}"] = profile.get(key) == value
    checks["row_count_expected"] = rows == EXPECTED_ROWS
    checks["preview_excluded"] = preview == profile.get("preview_exclusions")
    n = max(1, analysis_rows)
    rates = {field: 1 - core_null.get(field, 0) / n for field in CORE}
    gates = {
        "row_count": rows == EXPECTED_ROWS,
        "required_non_null": all(v >= 0.999 for v in rates.values()),
        "delimiter_integrity": delim_num / max(1, delim_den) >= 0.99,
        "proof_list_alignment": 1 - mismatches / n >= 0.99,
        "fact_id_alignment": align_num / max(1, align_den) >= 0.99,
        "bounded_row_count": sum(bounded_labels.values()) >= 10_000,
        "bounded_label_support": all(bounded_labels.get(label, 0) >= 1000 for label in ("PROVED", "DISPROVED", "UNKNOWN")),
    }
    expected_gate = {"criteria": gates, "required_non_null_rates": rates,
                     "delimiter_integrity_rate": delim_num / max(1, delim_den),
                     "proof_list_alignment_rate": 1 - mismatches / n,
                     "fact_id_alignment_rate": align_num / max(1, align_den),
                     "status": "PREFLIGHT_PASS" if all(gates.values()) else "PREFLIGHT_FAIL"}
    checks["gate_recomputed"] = profile.get("gate") == expected_gate
    checks["status_recomputed"] = profile.get("status") == expected_gate["status"]
    result = {"status": "INDEPENDENT_AUDIT_PASS" if all(checks.values()) else "INDEPENDENT_AUDIT_FAIL",
              "checks": checks, "independent_aggregates": independent,
              "input_sha256": actual_sha, "input_bytes": actual_size,
              "verifier": "scripts/verify_fldx2_train_profile.py"}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "failed_checks": [k for k, v in checks.items() if not v], "rows": rows}, sort_keys=True))
    return 0 if result["status"] == "INDEPENDENT_AUDIT_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
