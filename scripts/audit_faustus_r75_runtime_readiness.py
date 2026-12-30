#!/usr/bin/env python3
"""Data-free readiness audit for the pinned R75 MiniLM CPU runtime."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import subprocess
from pathlib import Path

import numpy as np
import onnxruntime as ort
import sklearn
import tokenizers
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
LOCK = ROOT / "experiments/faustus_r75/requirements-lock.txt"
EXPECTED_VERSIONS = {
    "numpy": "2.3.5",
    "scikit_learn": "1.8.0",
    "onnxruntime": "1.32.0",
    "tokenizers": "0.23.3",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cpu_flags() -> set[str]:
    try:
        text = Path("/proc/cpuinfo").read_text(errors="replace")
    except OSError:
        return set()
    match = re.search(r"(?m)^flags\s*:\s*(.+)$", text)
    return set(match.group(1).split()) if match else set()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path, help="local pinned model asset directory; no download is attempted")
    args = parser.parse_args()
    model_dir = args.model_dir.resolve()
    manifest = json.loads(MANIFEST.read_text())
    expected = {
        artifact["path"]: artifact["sha256"]
        for artifact in manifest["artifacts"]
        if artifact["path"] in {"onnx/model_quint8_avx2.onnx", "tokenizer.json"}
    }
    artifact_results = {}
    for rel, digest in expected.items():
        path = model_dir / rel
        artifact_results[rel] = {
            "exists": path.is_file(),
            "bytes": path.stat().st_size if path.is_file() else None,
            "sha256": sha(path) if path.is_file() else None,
            "expected_sha256": digest,
        }
        if not path.is_file() or artifact_results[rel]["sha256"] != digest:
            raise SystemExit(f"pinned model asset missing or hash mismatch: {rel}")

    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    sample = "A source entity has a relation to a target entity."
    encoded = tokenizer.encode(sample)
    token_ids = encoded.ids
    attention = encoded.attention_mask
    type_ids = encoded.type_ids
    input_ids = np.asarray([token_ids], dtype=np.int64)
    attention_mask = np.asarray([attention], dtype=np.int64)
    token_type_ids = np.asarray([type_ids], dtype=np.int64)

    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(
        str(model_dir / "onnx/model_quint8_avx2.onnx"),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    names = {item.name: item.type for item in session.get_inputs()}
    inputs = {
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "token_type_ids": token_type_ids,
    }
    feed = {
        name: values if "int64" in names[name] else values.astype(np.int32)
        for name, values in inputs.items()
        if name in names
    }
    outputs = session.run(None, feed)
    output = np.asarray(outputs[0])
    finite = bool(np.isfinite(output).all())
    if not finite:
        raise SystemExit("ONNX smoke inference produced non-finite output")
    static_mask = attention_mask[:, :, None].astype(output.dtype)
    static_pooled = (output * static_mask).sum(axis=1) / np.maximum(static_mask.sum(axis=1), 1e-9)

    dynamic_tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    dynamic_tokenizer.no_padding()
    dynamic_tokenizer.enable_truncation(max_length=128)
    dynamic_encoding = dynamic_tokenizer.encode(sample)
    dynamic_arrays = {
        "input_ids": np.asarray([dynamic_encoding.ids], dtype=np.int64),
        "attention_mask": np.asarray([dynamic_encoding.attention_mask], dtype=np.int64),
        "token_type_ids": np.asarray([dynamic_encoding.type_ids], dtype=np.int64),
    }
    dynamic_feed = {
        name: values if "int64" in names[name] else values.astype(np.int32)
        for name, values in dynamic_arrays.items() if name in names
    }
    dynamic_output = np.asarray(session.run(None, dynamic_feed)[0])
    dynamic_mask = dynamic_arrays["attention_mask"][:, :, None].astype(dynamic_output.dtype)
    dynamic_pooled = (dynamic_output * dynamic_mask).sum(axis=1) / np.maximum(dynamic_mask.sum(axis=1), 1e-9)
    if not np.isfinite(dynamic_output).all():
        raise SystemExit("dynamic-shape ONNX smoke inference produced non-finite output")

    pad_id = dynamic_tokenizer.token_to_id("[PAD]")
    if pad_id is None:
        raise SystemExit("pinned tokenizer has no [PAD] token")
    pad_count = len(token_ids) - len(dynamic_encoding.ids)
    manual_padded_ids = dynamic_encoding.ids + [pad_id] * pad_count
    manual_padded_attention = dynamic_encoding.attention_mask + [0] * pad_count
    manual_padded_types = dynamic_encoding.type_ids + [0] * pad_count
    manual_pooled_inputs = {
        "input_ids": np.asarray([manual_padded_ids], dtype=np.int64),
        "attention_mask": np.asarray([manual_padded_attention], dtype=np.int64),
        "token_type_ids": np.asarray([manual_padded_types], dtype=np.int64),
    }
    manual_feed = {
        name: values if "int64" in names[name] else values.astype(np.int32)
        for name, values in manual_pooled_inputs.items() if name in names
    }
    manual_output = np.asarray(session.run(None, manual_feed)[0])
    manual_mask = manual_pooled_inputs["attention_mask"][:, :, None].astype(manual_output.dtype)
    manual_pooled = (manual_output * manual_mask).sum(axis=1) / np.maximum(manual_mask.sum(axis=1), 1e-9)

    def comparison(left: np.ndarray, right: np.ndarray) -> dict:
        left_flat, right_flat = left.ravel(), right.ravel()
        denominator = np.linalg.norm(left_flat) * np.linalg.norm(right_flat)
        return {
            "max_abs_difference": float(np.max(np.abs(left - right))),
            "mean_abs_difference": float(np.mean(np.abs(left - right))),
            "cosine_similarity": float(np.dot(left_flat, right_flat) / denominator),
        }

    try:
        lscpu = subprocess.run(["lscpu"], capture_output=True, text=True, check=False).stdout
    except OSError:
        lscpu = ""
    model_line = next((line.split(":", 1)[1].strip() for line in lscpu.splitlines() if line.startswith("Model name:")), None)
    hypervisor_line = next((line.split(":", 1)[1].strip() for line in lscpu.splitlines() if line.startswith("Hypervisor vendor:")), None)
    try:
        governor = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
    except OSError:
        governor = None
    lock_text = LOCK.read_text()
    lock_digest = sha(LOCK)
    versions = {
        "numpy": np.__version__,
        "scikit_learn": sklearn.__version__,
        "onnxruntime": ort.__version__,
        "tokenizers": tokenizers.__version__,
    }
    lock_version_names = {"numpy": "numpy", "scikit_learn": "scikit-learn", "onnxruntime": "onnxruntime", "tokenizers": "tokenizers"}
    lock_versions = {
        package: next((line.split("==", 1)[1].split()[0] for line in lock_text.splitlines() if line.startswith(lock_name + "==")), None)
        for package, lock_name in lock_version_names.items()
    }
    lock_versions_match = lock_versions == EXPECTED_VERSIONS
    versions_match = versions == EXPECTED_VERSIONS
    locked_packages = {
        line.split("==", 1)[0].lower().replace("_", "-"): line.split("==", 1)[1].split()[0]
        for line in lock_text.splitlines()
        if "==" in line and not line.lstrip().startswith("#")
    }
    installed_versions = {name: importlib.metadata.version(name) for name in locked_packages if _distribution_exists(name)}
    missing_packages = sorted(set(locked_packages) - set(installed_versions))
    mismatched_packages = {
        name: {"locked": locked_packages[name], "installed": installed_versions[name]}
        for name in installed_versions if installed_versions[name] != locked_packages[name]
    }
    installed_lock_match = not missing_packages and not mismatched_packages
    providers = session.get_providers()
    avx2_available = "avx2" in cpu_flags()
    if not versions_match or not lock_versions_match or not installed_lock_match or "CPUExecutionProvider" not in providers or not avx2_available:
        raise SystemExit("runtime readiness preflight failed: version/lock/provider/AVX2/dependency check mismatch")
    report = {
        "status": "RUNTIME_SMOKE_PASS_DATA_FREE",
        "scope": "pinned-artifact integrity and one neutral-string CPU inference; no R75 templates or benchmark rows loaded or generated",
        "audit_script_sha256": sha(Path(__file__).resolve()),
        "model": {
            "local_model_dir": str(model_dir),
            "id": manifest["model_id"],
            "revision": manifest["immutable_revision"],
            "artifact_results": artifact_results,
        },
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "cpu_model": model_line,
            "logical_cpu_count": os.cpu_count(),
            "hypervisor_vendor": hypervisor_line,
            "cpu0_scaling_governor": governor,
            "avx2_available": avx2_available,
            "runtime_providers": providers,
            "package_versions": versions,
            "expected_versions": EXPECTED_VERSIONS,
            "version_match": versions_match,
            "requirements_lock": str(LOCK.relative_to(ROOT)),
            "requirements_lock_sha256": lock_digest,
            "requirements_lock_has_hashes": "--hash=sha256:" in lock_text,
            "requirements_lock_versions": lock_versions,
            "requirements_lock_version_match": lock_versions_match,
            "all_locked_packages_installed_at_exact_versions": installed_lock_match,
            "missing_locked_packages": missing_packages,
            "locked_package_version_mismatches": mismatched_packages,
        },
        "tokenization": {
            "neutral_sample": sample,
            "input_sequence_length": len(token_ids),
            "active_token_count": int(sum(attention)),
            "configured_padding": tokenizer.padding,
            "configured_truncation": tokenizer.truncation,
            "dynamic_sequence_length": len(dynamic_encoding.ids),
            "same_active_token_ids": token_ids[:sum(attention)] == dynamic_encoding.ids,
            "same_tensor_after_manual_dynamic_padding": (
                np.array_equal(input_ids, manual_pooled_inputs["input_ids"])
                and np.array_equal(attention_mask, manual_pooled_inputs["attention_mask"])
                and np.array_equal(token_type_ids, manual_pooled_inputs["token_type_ids"])
            ),
            "static_vs_dynamic_pooled_output": comparison(static_pooled, dynamic_pooled),
            "static_vs_manual_repadding_pooled_output": comparison(static_pooled, manual_pooled),
            "note": "the pinned tokenizer JSON statically pads short inputs to 128 tokens; dynamic sequence length changes this quantized encoder output even with identical active token IDs, so preserve and record the padding policy",
        },
        "smoke_inference": {
            "output_shapes": [list(np.asarray(value).shape) for value in outputs],
            "finite_output": finite,
            "dynamic_output_shape": list(dynamic_output.shape),
            "dynamic_output_finite": bool(np.isfinite(dynamic_output).all()),
            "session_intra_op_threads": options.intra_op_num_threads,
            "session_inter_op_threads": options.inter_op_num_threads,
        },
        "interpretation_limits": [
            "This is not an H1 model fit, validation result, or performance benchmark.",
            "The executor CPU and local environment do not by themselves freeze the future benchmark environment.",
            "AVX2 is reported because the pinned ONNX artifact is AVX2-specific; different hardware requires a pre-registered artifact change.",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


def _distribution_exists(name: str) -> bool:
    try:
        importlib.metadata.version(name)
        return True
    except importlib.metadata.PackageNotFoundError:
        return False


if __name__ == "__main__":
    main()
