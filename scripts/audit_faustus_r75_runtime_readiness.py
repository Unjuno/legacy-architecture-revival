#!/usr/bin/env python3
"""Data-free readiness audit for the pinned R75 MiniLM CPU runtime."""
from __future__ import annotations

import argparse
import hashlib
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
LOCK = ROOT / "experiments/r18_minilm_h1/requirements-lock.txt"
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
    providers = session.get_providers()
    check = subprocess.run([str(Path(os.sys.executable)), "-m", "pip", "check"], capture_output=True, text=True, check=False)
    pip_check_ok = check.returncode == 0
    avx2_available = "avx2" in cpu_flags()
    if not versions_match or not lock_versions_match or "CPUExecutionProvider" not in providers or not avx2_available or not pip_check_ok:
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
            "pip_check_pass": pip_check_ok,
            "pip_check_output": check.stdout.strip(),
        },
        "tokenization": {
            "neutral_sample": sample,
            "input_sequence_length": len(token_ids),
            "active_token_count": int(sum(attention)),
            "configured_padding": tokenizer.padding,
            "configured_truncation": tokenizer.truncation,
            "note": "the pinned tokenizer JSON statically pads short inputs to 128 tokens; count this work in the complete B path",
        },
        "smoke_inference": {
            "output_shapes": [list(np.asarray(value).shape) for value in outputs],
            "finite_output": finite,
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


if __name__ == "__main__":
    main()
