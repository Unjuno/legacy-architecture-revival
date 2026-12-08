#!/usr/bin/env python3
"""One-row R104 ONNX/tokenizer/pair-feature integration smoke; no labels or training."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments.r104_role_aware_pooling.features import mark_mentions_by_surface_order, ordered_pair_features

MODEL_SHA = "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21"
TOKENIZER_SHA = "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037"

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--runtime-deps", type=Path, help="optional directory containing onnxruntime wheel dependencies")
    ap.add_argument("--tokenizer-deps", type=Path, help="optional directory containing the pinned tokenizers package")
    a = ap.parse_args()
    model = a.model_dir / "onnx/model_quint8_avx2.onnx"
    tok_path = a.model_dir / "tokenizer.json"
    if sha(model) != MODEL_SHA or sha(tok_path) != TOKENIZER_SHA:
        raise SystemExit("pinned model/tokenizer hash mismatch")
    if a.runtime_deps:
        sys.path.append(str(a.runtime_deps))
    if a.tokenizer_deps:
        sys.path.insert(0, str(a.tokenizer_deps))
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    with a.fit.open(encoding="utf-8") as f:
        row = json.loads(next(f))
    fact = row["facts"][0]
    marked = mark_mentions_by_surface_order(fact["text"], fact["source"], fact["target"])
    tok = Tokenizer.from_file(str(tok_path))
    tok.enable_truncation(max_length=128)
    encoded = tok.encode(marked.text)
    ids = np.asarray([encoded.ids], dtype=np.int64)
    mask = np.asarray([encoded.attention_mask], dtype=np.int64)
    type_ids = np.asarray([encoded.type_ids], dtype=np.int64)
    session = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
    available = {item.name: item.type for item in session.get_inputs()}
    feed = {}
    for name, value in (("input_ids", ids), ("attention_mask", mask), ("token_type_ids", type_ids)):
        if name in available:
            feed[name] = value if "int64" in available[name] else value.astype(np.int32)
    hidden = session.run([session.get_outputs()[0].name], feed)[0][0]
    feature = ordered_pair_features(hidden, mask[0], encoded.offsets, marked.e1_span, marked.e2_span)
    if hidden.shape[1] != 384 or feature.shape != (1536,) or not np.isfinite(feature).all():
        raise SystemExit("hidden/feature shape or finiteness check failed")
    print(json.dumps({
        "status": "PASS_SINGLE_ROW_ONNX_PAIR_FEATURE_MECHANICS",
        "hidden_state_shape": list(hidden.shape),
        "pair_feature_shape": list(feature.shape),
        "tokenizer_offset_count": len(encoded.offsets),
        "labels_used_for_features": False,
        "training_or_scoring": False,
        "model_sha256": sha(model),
        "tokenizer_sha256": sha(tok_path),
    }, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
