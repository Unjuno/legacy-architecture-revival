#!/usr/bin/env python3
"""Cross-audit archived HDC/R80 verification ledgers without loading data/models."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = {
    "r80": ROOT / "results/r80_replay_reverification_20261208_r1",
    "fewrel": ROOT / "results/hdc_fewrel_train_reverification_20261208_r1",
    "digits": ROOT / "results/hdc_digit_archive_reverification_20261208_r1",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_manifest(manifest: Path, base: Path) -> dict:
    checked = 0
    errors = []
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        expected, relative = line.split(maxsplit=1)
        relative = relative.lstrip(" *")
        path = base / relative
        if not path.is_file():
            errors.append(f"missing: {relative}")
        elif sha256(path) != expected:
            errors.append(f"hash mismatch: {relative}")
        checked += 1
    return {"manifest": str(manifest.relative_to(ROOT)), "entries": checked,
            "status": "PASS" if not errors else "FAIL", "errors": errors}


def main() -> None:
    r80 = json.loads((ARCHIVES["r80"] / "verification.json").read_text())
    seeds = r80["per_seed"]
    expected_pairs = {(model, seed) for model in ("A_random_t5", "B_pretrained_flan_t5")
                      for seed in (17, 23, 41)}
    observed_pairs = {(row["method"], row["seed"]) for row in seeds}
    seed_errors = []
    if observed_pairs != expected_pairs or len(seeds) != len(expected_pairs):
        seed_errors.append("model/seed grid mismatch")
    for row in seeds:
        if row.get("answerable_qe") != 60 or row.get("numeric_accuracy") != 0.0:
            seed_errors.append(f"unexpected numeric outcome: {row.get('method')} seed {row.get('seed')}")
        if row.get("solver_valid_count") != 0 or row.get("solver_valid_rate") != 0.0:
            seed_errors.append(f"unexpected solver-valid outcome: {row.get('method')} seed {row.get('seed')}")
    if r80.get("status") != "INDEPENDENT_PROBLOG_REPLAY_MATCH":
        seed_errors.append("R80 replay status mismatch")
    if r80.get("prediction_rows") != 1122 or r80.get("problog_replayed_qes") != 372:
        seed_errors.append("R80 replay counts mismatch")
    if r80.get("confirmation_scored") is not False:
        seed_errors.append("confirmation unexpectedly scored")

    manifests = [
        check_manifest(ARCHIVES["r80"] / "SHA256SUMS", ARCHIVES["r80"]),
        check_manifest(ARCHIVES["fewrel"] / "SHA256SUMS", ROOT),
        check_manifest(ARCHIVES["digits"] / "SHA256SUMS", ROOT),
    ]
    report = {
        "scope": "archive and seed-ledger cross-audit; no raw data/model execution",
        "r80": {
            "source_verifier_status": r80.get("status"),
            "prediction_rows": r80.get("prediction_rows"),
            "problog_replayed_qes": r80.get("problog_replayed_qes"),
            "gold_oracle_exact": r80.get("gold_oracle_exact"),
            "confirmation_scored": r80.get("confirmation_scored"),
            "per_seed": [{k: row.get(k) for k in (
                "method", "seed", "answerable_qe", "numeric_accuracy",
                "solver_valid_count", "solver_valid_rate", "all_program_exact_match_rate"
            )} for row in seeds],
            "ledger_status": "PASS" if not seed_errors else "FAIL",
            "errors": seed_errors,
        },
        "manifest_checks": manifests,
        "manifest_status": "PASS" if all(x["status"] == "PASS" for x in manifests) else "FAIL",
        "limitations": [
            "This cross-audit validates saved verifier outputs and file manifests; it is not a second model execution.",
            "The HDC result conclusions remain task- and route-specific as stated in their archived reports.",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if seed_errors or report["manifest_status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
