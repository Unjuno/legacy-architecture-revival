#!/usr/bin/env python3
"""Verify one fit-only QUITE source/target probability discrepancy."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from decimal import Decimal
from pathlib import Path

SOURCE_COMMIT = "2d5197b867452da937ab9cd44091ec962da8a0b4"
REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{SOURCE_COMMIT}/data/quite-corpus"
TARGET = "0.5::pressure(zero); 0.25::pressure(low); 0.25::pressure(normal); 0.45::pressure(high) :- intubation(normal), kinkedtube, ventilatortube(low)."
INPUT = ("If Intubation is done correctly, but the tube is kinked and the ventilator tube is in state LOW, "
         "the pressure in the system will be HIGH in 45 out of 100 cases, LOW or NORMAL in 25 cases, "
         "and ZERO in 5 cases.")
PROB = re.compile(r"([0-9]+(?:\.[0-9]+)?)::")


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "legacy-architecture-revival-fit-label-audit"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"unexpected HTTP {response.status} for pinned public source")
        return response.read()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--skip-network", action="store_true", help="verify archived fit row only")
    args = ap.parse_args()
    archive = REPO_ROOT / "results/r80_quite_h1_schema_archive_20261206_r2"
    manifest = json.loads((archive / "data_manifest.json").read_text(encoding="utf-8"))
    train_path = archive / "train.jsonl"
    train_rows = [json.loads(line) for line in train_path.read_text(encoding="utf-8").splitlines() if line]
    matches = [row for row in train_rows if row.get("group") == "ALARM" and row.get("subnetwork") == "alarm0"
               and row.get("kind") == "premise" and row.get("record_index") == 17]
    if len(matches) != 1:
        raise ValueError("expected exactly one archived fit row ALARM/alarm0 premise 17")
    row = matches[0]
    if row.get("split") != "train" or row.get("input") != INPUT or row.get("target") != TARGET:
        raise ValueError("archived fit row differs from frozen discrepancy fixture")
    probabilities = [Decimal(x) for x in PROB.findall(row["target"])]
    target_mass = sum(probabilities, Decimal("0"))
    observed = {
        "status": "FIT_SOURCE_PAIR_DISCREPANCY",
        "classification": "HIGH_CONFIDENCE_TEXT_TARGET_MISMATCH; LOW_OR_NORMAL_PHRASE_AMBIGUOUS",
        "scope": "one already-used fit row only; no dev/confirmation/test/prediction/model data",
        "source_commit": SOURCE_COMMIT,
        "fit_row": {k: row[k] for k in ("group", "subnetwork", "split", "kind", "record_index", "input", "target")},
        "target_probability_literals": [str(x) for x in probabilities],
        "target_probability_sum": str(target_mass),
        "zero_case_text_fraction": "0.05",
        "zero_target_probability": "0.5",
        "zero_state_ratio": 10.0,
        "caution": "The wording 'LOW or NORMAL in 25 cases' is not parsed as an exact per-state claim. The mismatch statement rests on ZERO in 5 cases versus target pressure(zero)=0.5 and on the target AD mass sum 1.45.",
        "archive_train_sha256": sha_bytes(train_path.read_bytes()),
        "official_file_hashes": {
            "alarm0.json": manifest["source_file_sha256"]["alarm0.json"],
            "premises/alarm0.pl": manifest["source_file_sha256"]["premises/alarm0.pl"]},
        "network_verified": False,
        "benchmark_claim": False,
        "historical_cause_claim": False,
    }
    if not args.skip_network:
        data_raw = get(f"{DATA_ROOT}/data/alarm0.json")
        pl_raw = get(f"{DATA_ROOT}/problog_data/premises/alarm0.pl")
        data_sha, pl_sha = sha_bytes(data_raw), sha_bytes(pl_raw)
        if data_sha != observed["official_file_hashes"]["alarm0.json"] or pl_sha != observed["official_file_hashes"]["premises/alarm0.pl"]:
            raise ValueError("pinned upstream file hash mismatch")
        source_row = json.loads(data_raw)["numeric_premises"][17]
        source_block = next((block for block in pl_raw.decode("utf-8").split("\n\n")
                             if block.startswith("% Premise 17\n")), None)
        if source_row.get("content") != INPUT or source_block != "% Premise 17\n" + TARGET:
            raise ValueError("pinned upstream source pair differs from the archived pair")
        observed["network_verified"] = True
        observed["upstream_sha256"] = {"alarm0.json": data_sha, "premises/alarm0.pl": pl_sha}
        observed["upstream_url"] = DATA_ROOT
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(observed, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": observed["status"], "network_verified": observed["network_verified"],
                      "target_probability_sum": observed["target_probability_sum"],
                      "zero_state_ratio": observed["zero_state_ratio"]}, sort_keys=True))


if __name__ == "__main__":
    main()
