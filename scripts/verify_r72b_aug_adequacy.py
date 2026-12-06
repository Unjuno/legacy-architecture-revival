#!/usr/bin/env python3
"""Independent audit of R72b artifacts; never requests evaluation data."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np

SOURCE_COMMIT = "c014153303c98de4d5f09d41c3a235cd869be5c8"
SOURCE_PREFIX = "data/LogicBench(Aug)/propositional_logic/"
SOURCE_ROOT = Path("results/r72_logicbench_aug_preflight_20261206_r2/source/propositional_logic")
SPLIT_PREFIX = "R72b-20261206-v1\0"
SEED = 7202026


def norm(value):
    return " ".join(str(value or "").casefold().split())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def expected_split(rel, context):
    key = (SPLIT_PREFIX + rel + "\0" + norm(context)).encode()
    return "validation" if int.from_bytes(hashlib.sha256(key).digest(), "big") % 5 == 0 else "train"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--verification-name", default="independent_verification.json")
    args = ap.parse_args()
    out = args.output.resolve()
    dest = out / args.verification_name
    if dest.exists():
        raise SystemExit("preserve existing verification output")
    root = Path(__file__).resolve().parents[1]
    summary = json.loads((out / "summary.json").read_text())
    errors = []
    if summary.get("source_commit") != SOURCE_COMMIT or summary.get("evaluation_payload_accessed") is not False:
        errors.append("source_or_eval_boundary")
    manifest_path = out / "SHA256SUMS"
    manifest_entries = {}
    for line in manifest_path.read_text().splitlines():
        digest, relpath = line.split("  ", 1)
        candidate = (root / relpath).resolve()
        try:
            candidate.relative_to(out)
        except ValueError:
            errors.append("manifest_path_escape")
            continue
        if relpath in manifest_entries or not candidate.is_file() or sha(candidate.read_bytes()) != digest:
            errors.append("manifest_digest_or_duplicate")
        manifest_entries[relpath] = digest
    required_manifest = {str((out / name).relative_to(root)) for name in (
        "bootstrap_accuracy.npy", "model.joblib", "predictions.jsonl", "summary.json",
    )}
    if not required_manifest.issubset(manifest_entries):
        errors.append("manifest_coverage")
    expected = {}
    source_records = []
    source_paths = sorted((root / SOURCE_ROOT).glob("*/data_instances.json"))
    for path in source_paths:
        local = path.relative_to(root / SOURCE_ROOT).as_posix()
        rel = SOURCE_PREFIX + local
        raw = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        source_records.append({"path": rel, "bytes": len(raw), "sha256": sha(raw), "git_blob_sha1": blob})
        obj = json.loads(raw)
        for si, sample in enumerate(obj["data_samples"]):
            context = norm(sample.get("context", ""))
            group = sha((rel + "\0" + context).encode())
            split = expected_split(rel, context)
            for qi, qa in enumerate(sample["qa_pairs"]):
                q = norm(qa.get("question", ""))
                axiom = norm(sample.get("axiom", ""))
                features = "axiom: " + axiom + " context: " + context + " question: " + q
                key = (local.split("/")[0], rel, si, qi)
                expected[key] = {"family": local.split("/")[0], "relative_path": rel, "sample_index": si, "query_index": qi, "group_id": group, "split": split, "input_hash": sha(features.encode()), "label": norm(qa.get("answer", "")), "features": features}
    if len(source_paths) != 8 or source_records != summary.get("source_files"):
        errors.append("source_manifest")
    rows = [json.loads(line) for line in (out / "predictions.jsonl").read_text().splitlines() if line]
    seen = set()
    for row in rows:
        key = (row.get("family"), row.get("relative_path"), row.get("sample_index"), row.get("query_index"))
        if key in seen:
            errors.append("duplicate_prediction")
        seen.add(key)
        if key not in expected:
            errors.append("unexpected_prediction")
            continue
        exp = expected[key]
        identity_fields = ("family", "relative_path", "sample_index", "query_index", "group_id", "split", "input_hash", "label")
        if any(row.get(k) != exp[k] for k in identity_fields):
            errors.append("prediction_identity_or_split")
        if row.get("split") != "validation":
            errors.append("nonvalidation_prediction")
        if row.get("prediction") not in {"yes", "no"}:
            errors.append("invalid_label")
    val_keys = {k for k, v in expected.items() if v["split"] == "validation"}
    if seen != val_keys:
        errors.append("prediction_coverage")
    if len(rows) != summary.get("validation_rows"):
        errors.append("validation_count")
    grouped = collections.defaultdict(list)
    per_family = collections.defaultdict(list)
    for row in rows:
        ok = int(row["label"] == row["prediction"])
        grouped[row["group_id"]].append(ok)
        per_family[row["family"]].append(ok)
    acc = sum(map(sum, grouped.values())) / len(rows) if rows else 0
    families = {k: {"n": len(v), "accuracy": sum(v) / len(v)} for k, v in sorted(per_family.items())}
    if abs(acc - summary.get("overall_accuracy", -1)) > 1e-15 or families != summary.get("per_family"):
        errors.append("metric_reproduction")
    groups = sorted(grouped)
    vals = np.array([np.mean(grouped[g]) for g in groups])
    boot = np.random.default_rng(SEED).integers(0, len(groups), size=(10000, len(groups)))
    samples = np.mean(vals[boot], axis=1)
    lower, upper = np.quantile(samples, [0.025, 0.975], method="linear").tolist()
    saved = np.load(out / "bootstrap_accuracy.npy", allow_pickle=False)
    if not np.array_equal(saved, samples):
        errors.append("bootstrap_samples")
    if summary.get("cluster_bootstrap", {}).get("ci95_percentile") != [lower, upper]:
        errors.append("bootstrap_ci")
    if not (out / "model.joblib").is_file():
        errors.append("model_missing")
    try:
        model = joblib.load(out / "model.joblib")
        ordered = sorted(val_keys, key=lambda k: (k[1], k[2], k[3]))
        replay = model.predict([expected[k]["features"] for k in ordered])
        observed = {(r["family"], r["relative_path"], r["sample_index"], r["query_index"]): r["prediction"] for r in rows}
        if any(str(pred) != observed.get(k) for k, pred in zip(ordered, replay, strict=True)):
            errors.append("model_prediction_replay")
    except Exception as exc:
        errors.append("model_load_or_replay:" + type(exc).__name__)
    status_gate = acc >= .95 and len(families) == 8 and all(x["accuracy"] >= .90 for x in families.values()) and lower >= .95
    if (summary.get("status") == "PASS_ADEQUACY") != status_gate:
        errors.append("decision_gate")
    result = {"study_id": "R72b", "audit_revision": 2, "status": "PASS" if not errors else "FAIL", "errors": errors, "source_files": len(source_paths), "validation_predictions": len(rows), "accuracy": acc, "bootstrap_ci95": [lower, upper], "model_reload_replay": "PASS" if "model_prediction_replay" not in errors else "FAIL", "manifest_file_count": len(manifest_entries), "eval_payload_opened": False}
    dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"study_id": "R72b", "status": result["status"], "errors": len(errors), "accuracy": acc, "ci95": [lower, upper]}, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
