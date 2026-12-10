"""Train five lightweight logistic readouts on the fit split only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import sklearn
import torch
import transformers
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

from .environment import validate_environment
from .feature_extractor import BGEOrderedSpanEncoder, MODEL_ID, MODEL_REVISION
from .review_gate import validate_review_gate


SEEDS = (17, 23, 41, 73, 101)
CLASSES = ("A_TO_B", "B_TO_A", "NO_EDGE")
ROOT = Path(__file__).resolve().parents[2]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def load_fit_rows(inputs_path: Path, gold_path: Path):
    inputs = read_jsonl(inputs_path)
    gold = read_jsonl(gold_path)
    if len(inputs) != len(gold):
        raise ValueError("fit input/gold theory counts differ")
    texts, pairs, labels = [], [], []
    for data, truth in zip(inputs, gold):
        if data["case_id"] != truth["case_id"] or truth["split"] != "fit":
            raise ValueError("mismatched or non-fit record supplied to readout training")
        if data["queries"]:
            raise ValueError("fit inputs must not contain answer queries")
        row_map = {row["row_id"]: row for row in data["premises"]}
        if set(row_map) != set(truth["premise_labels"]):
            raise ValueError("fit premise labels do not align with input rows")
        if set(truth["premise_labels"].values()) != set(CLASSES):
            raise ValueError("fit split does not contain all three relation classes")
        for row in data["premises"]:
            texts.append(row["text"])
            pairs.append(tuple(row["candidate_pair"]))
            labels.append(truth["premise_labels"][row["row_id"]])
    if not texts:
        raise ValueError("fit split contains no labeled premises")
    if set(labels) != set(CLASSES):
        raise ValueError("combined fit rows do not contain all classes")
    return texts, pairs, np.asarray(labels, dtype=object)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fit-inputs", type=Path, required=True)
    parser.add_argument("--fit-gold", type=Path, required=True)
    parser.add_argument("--fit-data-manifest", type=Path, required=True)
    parser.add_argument("--audit-report", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--registration-record", type=Path, required=True)
    parser.add_argument("--review-source-manifest", type=Path, required=True)
    parser.add_argument("--review-workbook", type=Path, required=True)
    parser.add_argument("--review-attestation", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--feature-extractor", type=Path, default=Path(__file__).with_name("feature_extractor.py"))
    parser.add_argument("--model-manifest", type=Path, default=Path(__file__).with_name("model_manifest.json"))
    args = parser.parse_args()

    try:
        locked_package_count = validate_environment(Path(__file__).with_name("requirements-lock.txt"))
    except RuntimeError as error:
        raise SystemExit(str(error)) from error

    registration = json.loads(args.registration_record.read_text(encoding="utf-8"))
    if registration.get("status") != "REGISTERED":
        raise SystemExit("refusing head training before the H1 protocol is REGISTERED")
    validate_review_gate(registration, args.review_source_manifest, args.review_workbook,
                         args.review_attestation, Path(__file__).with_name("cue_families.json"))
    if registration.get("protocol_sha256") != sha256(args.protocol):
        raise SystemExit("registration record does not match the supplied protocol hash")
    if registration.get("training_runner_sha256") != sha256(Path(__file__)):
        raise SystemExit("registration record does not match this head-training code")
    if registration.get("feature_extractor_sha256") != sha256(args.feature_extractor):
        raise SystemExit("registration record does not match this feature extractor")
    if registration.get("model_id") != MODEL_ID or registration.get("model_revision") != MODEL_REVISION:
        raise SystemExit("registration model ID/revision differs from this runner")
    if registration.get("training_seeds") != list(SEEDS):
        raise SystemExit("registered readout seeds differ from this runner")
    registered_sources = {
        "generator_sha256": ROOT / "experiments/r83_logic_inference/generator.py",
        "verifier_sha256": ROOT / "scripts/verify_r83_generated.py",
        "cue_manifest_sha256": Path(__file__).with_name("cue_families.json"),
        "baseline_a_sha256": Path(__file__).with_name("baseline_a.py"),
        "executor_sha256": Path(__file__).with_name("executor.py"),
        "semantics_sha256": Path(__file__).with_name("semantics.py"),
        "oracle_sha256": Path(__file__).with_name("oracle.py"),
        "evaluation_runner_sha256": Path(__file__).with_name("evaluate.py"),
        "registration_schema_sha256": Path(__file__).with_name("registration.schema.json"),
        "requirements_in_sha256": Path(__file__).with_name("requirements.in"),
        "environment_lock_sha256": Path(__file__).with_name("requirements-lock.txt"),
        "environment_guard_sha256": Path(__file__).with_name("environment.py"),
        "review_gate_sha256": Path(__file__).with_name("review_gate.py"),
    }
    for field, path in registered_sources.items():
        if registration.get(field) != sha256(path):
            raise SystemExit(f"registration record is not bound to {field.removesuffix('_sha256')}")
    expected_readout = {"solver": "saga", "penalty": "l2", "C": 1.0, "max_iter": 3000, "tol": 1e-4}
    if registration.get("readout") != expected_readout:
        raise SystemExit("registered readout hyperparameters differ from this runner")
    if registration.get("model_weights_sha256") != sha256(args.model_dir / "model.safetensors"):
        raise SystemExit("local pinned BGE weight hash differs from registration")
    model_manifest = json.loads(args.model_manifest.read_text(encoding="utf-8"))
    if model_manifest.get("model_id") != MODEL_ID or model_manifest.get("immutable_revision") != MODEL_REVISION:
        raise SystemExit("model asset manifest ID/revision mismatch")
    if registration.get("model_asset_manifest_sha256") != sha256(args.model_manifest):
        raise SystemExit("model asset manifest hash differs from registration")
    for asset in model_manifest["files"]:
        asset_path = args.model_dir / asset["path"]
        if asset_path.stat().st_size != asset["size_bytes"] or sha256(asset_path) != asset["sha256"]:
            raise SystemExit(f"pinned model asset mismatch: {asset['path']}")

    fit_data_manifest = json.loads(args.fit_data_manifest.read_text(encoding="utf-8"))
    if fit_data_manifest.get("split") != "fit" or fit_data_manifest.get("protocol_sha256") != sha256(args.protocol):
        raise SystemExit("fit data manifest does not identify this registered fit split")
    if fit_data_manifest.get("registration_sha256") != sha256(args.registration_record):
        raise SystemExit("fit data manifest was generated under a different registration record")
    for field in ("generator_sha256", "verifier_sha256", "manifest_sha256"):
        registered_field = {"manifest_sha256": "cue_manifest_sha256"}.get(field, field)
        if fit_data_manifest.get(field) != registration.get(registered_field):
            raise SystemExit(f"fit data manifest {field} differs from protocol registration")
    if fit_data_manifest.get("inputs_sha256") != sha256(args.fit_inputs) or fit_data_manifest.get("gold_sha256") != sha256(args.fit_gold):
        raise SystemExit("fit files do not match the generator manifest")
    audit = json.loads(args.audit_report.read_text(encoding="utf-8"))
    fit_audit = next((row for row in audit.get("records", []) if row.get("split") == "fit"), None)
    if audit.get("status") != "PASS_INDEPENDENT_RECORD_AND_ORACLE_AUDIT" or fit_audit is None:
        raise SystemExit("fit records lack a passing independent record/oracle audit")
    if fit_audit.get("inputs_sha256") != sha256(args.fit_inputs) or fit_audit.get("gold_sha256") != sha256(args.fit_gold):
        raise SystemExit("fit files do not match the independent audit report")

    started = time.perf_counter()
    texts, pairs, labels = load_fit_rows(args.fit_inputs, args.fit_gold)
    load_seconds = time.perf_counter() - started
    encoder_start = time.perf_counter()
    encoder = BGEOrderedSpanEncoder(args.model_dir, threads=2)
    encoder_load_seconds = time.perf_counter() - encoder_start
    feature_start = time.perf_counter()
    features = encoder.encode(texts, pairs, batch_size=32)
    feature_seconds = time.perf_counter() - feature_start
    if features.shape != (len(labels), 3 * encoder.hidden_size):
        raise RuntimeError("unexpected fit feature shape")

    args.output_dir.mkdir(parents=True, exist_ok=False)
    head_records = []
    for seed in SEEDS:
        estimator = LogisticRegression(
            solver="saga", penalty="l2", C=1.0, max_iter=3000, tol=1e-4,
            random_state=seed, n_jobs=1,
        )
        fit_start = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            estimator.fit(features, labels)
        fit_seconds = time.perf_counter() - fit_start
        head_path = args.output_dir / f"head_seed_{seed}.joblib"
        joblib.dump(estimator, head_path, compress=3)
        head_records.append({
            "seed": seed,
            "path": head_path.name,
            "sha256": sha256(head_path),
            "size_bytes": head_path.stat().st_size,
            "fit_seconds": fit_seconds,
            "n_iter": estimator.n_iter_.tolist(),
            "convergence_warnings": [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)],
        })

    manifest = {
        "status": "TRAINED_ON_FIT_ONLY",
        "protocol_sha256": sha256(args.protocol),
        "registration_sha256": sha256(args.registration_record),
        "fit_inputs_sha256": sha256(args.fit_inputs),
        "fit_gold_sha256": sha256(args.fit_gold),
        "fit_data_manifest_sha256": sha256(args.fit_data_manifest),
        "fit_audit_report_sha256": sha256(args.audit_report),
        "feature_extractor_sha256": sha256(args.feature_extractor),
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "readout": expected_readout,
        "model_weights_sha256": sha256(args.model_dir / "model.safetensors"),
        "model_asset_manifest_sha256": sha256(args.model_manifest),
        "requirements_in_sha256": sha256(Path(__file__).with_name("requirements.in")),
        "environment_lock_sha256": sha256(Path(__file__).with_name("requirements-lock.txt")),
        "environment_guard_sha256": sha256(Path(__file__).with_name("environment.py")),
        "locked_package_count": locked_package_count,
        "training_examples": len(labels),
        "feature_shape": list(features.shape),
        "label_counts": {label: int(np.sum(labels == label)) for label in CLASSES},
        "seeds": list(SEEDS),
        "offline_fit_data_load_seconds": load_seconds,
        "offline_encoder_load_seconds": encoder_load_seconds,
        "offline_feature_extraction_seconds": feature_seconds,
        "heads": head_records,
        "environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "sklearn": sklearn.__version__,
            "joblib": joblib.__version__,
            "numpy": np.__version__,
            "cpu_count": os.cpu_count(),
            "cpu_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "cpu_model": platform.processor(),
            "torch_threads": torch.get_num_threads(),
            "inference_dtype": "float32",
            "encoder_batch_size": 32,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "elapsed_seconds": time.perf_counter() - started,
    }
    manifest_path = args.output_dir / "training_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
