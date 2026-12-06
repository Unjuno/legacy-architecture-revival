#!/usr/bin/env python3
"""Run the preregistered, Aug-only grouped linear adequacy screen once."""
import argparse
import collections
import hashlib
import json
import os
import platform
import sys
from pathlib import Path

import joblib
import numpy as np
import scipy
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

STUDY = "R72b"
SEED = 7202026
SPLIT_PREFIX = "R72b-20261206-v1\0"
SOURCE_COMMIT = "c014153303c98de4d5f09d41c3a235cd869be5c8"
SOURCE_PREFIX = "data/LogicBench(Aug)/propositional_logic/"
SOURCE_ROOT = Path("results/r72_logicbench_aug_preflight_20261206_r2/source/propositional_logic")
MODEL_PARAMS = {"C": 1.0, "class_weight": "balanced", "solver": "liblinear", "max_iter": 1000}


def norm(value):
    return " ".join(str(value or "").casefold().split())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha(path.read_bytes())


def group_split(rel, context):
    key = (SPLIT_PREFIX + rel + "\0" + context).encode("utf-8")
    return "validation" if int.from_bytes(hashlib.sha256(key).digest(), "big") % 5 == 0 else "train"


def collect(root):
    rows = []
    source_records = []
    families = sorted((root / SOURCE_ROOT).glob("*/data_instances.json"))
    if len(families) != 8:
        raise ValueError(f"expected 8 pinned propositional files, found {len(families)}")
    for path in families:
        rel_local = path.relative_to(root / SOURCE_ROOT).as_posix()
        rel = SOURCE_PREFIX + rel_local
        raw = path.read_bytes()
        data = json.loads(raw)
        source_records.append({"path": rel, "bytes": len(raw), "sha256": sha(raw), "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()})
        for si, sample in enumerate(data["data_samples"]):
            context = norm(sample.get("context", ""))
            axiom = norm(sample.get("axiom", ""))
            if not context:
                raise ValueError(f"empty context: {rel} sample {si}")
            group = sha((rel + "\0" + context).encode())
            split = group_split(rel, context)
            for qi, qa in enumerate(sample["qa_pairs"]):
                question = norm(qa.get("question", ""))
                answer = norm(qa.get("answer", ""))
                if not question or answer not in {"yes", "no"}:
                    raise ValueError(f"unexpected question/label: {rel} sample {si} query {qi}")
                features = "axiom: " + axiom + " context: " + context + " question: " + question
                input_hash = sha(features.encode())
                rows.append({"family": rel_local.split("/")[0], "relative_path": rel, "sample_index": si, "query_index": qi, "group_id": group, "split": split, "input_hash": input_hash, "label": answer, "features": features})
    return rows, source_records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output if args.output.is_absolute() else root / args.output
    if out.exists():
        raise SystemExit(f"preserve attempt; output already exists: {out}")
    out.mkdir(parents=True)
    rows, sources = collect(root)
    train = [r for r in rows if r["split"] == "train"]
    valid = [r for r in rows if r["split"] == "validation"]
    if not train or not valid:
        raise ValueError(f"empty partition: train={len(train)} validation={len(valid)}")
    model = Pipeline([
        ("features", FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2), analyzer="word", lowercase=True, sublinear_tf=True)),
            ("char", TfidfVectorizer(ngram_range=(3, 5), analyzer="char", lowercase=True, sublinear_tf=True)),
        ])),
        ("classifier", LogisticRegression(**MODEL_PARAMS)),
    ])
    model.fit([r["features"] for r in train], [r["label"] for r in train])
    pred = model.predict([r["features"] for r in valid])
    predictions = []
    for r, p in zip(valid, pred, strict=True):
        predictions.append({k: r[k] for k in ("family", "relative_path", "sample_index", "query_index", "group_id", "split", "input_hash", "label")} | {"prediction": str(p)})
    model_path = out / "model.joblib"
    joblib.dump(model, model_path, compress=3)
    (out / "predictions.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in predictions))
    groups = sorted({r["group_id"] for r in valid})
    grouped = collections.defaultdict(list)
    for r in predictions:
        grouped[r["group_id"]].append(int(r["label"] == r["prediction"]))
    rng = np.random.default_rng(SEED)
    vals = np.array([np.mean(grouped[g]) for g in groups])
    draws = rng.integers(0, len(groups), size=(10000, len(groups)))
    boot = np.mean(vals[draws], axis=1)
    per_family = {}
    for family in sorted({r["family"] for r in valid}):
        subset = [r for r in predictions if r["family"] == family]
        per_family[family] = {"n": len(subset), "accuracy": sum(r["label"] == r["prediction"] for r in subset) / len(subset)}
    acc = sum(r["label"] == r["prediction"] for r in predictions) / len(predictions)
    lower, upper = np.quantile(boot, [0.025, 0.975], method="linear").tolist()
    family_pass = len(per_family) == 8 and all(v["accuracy"] >= .90 for v in per_family.values())
    status = "PASS_ADEQUACY" if acc >= .95 and family_pass and lower >= .95 else "FAIL_ADEQUACY"
    (out / "bootstrap_accuracy.npy").write_bytes(b"")
    np.save(out / "bootstrap_accuracy.npy", boot, allow_pickle=False)
    summary = {
        "study_id": STUDY, "status": status, "source_commit": SOURCE_COMMIT,
        "source_files": sources, "source_file_count": len(sources),
        "split_rule": "int(SHA256('R72b-20261206-v1\\0' + relative_family_path + '\\0' + normalized_context),16) mod 5 == 0 => validation",
        "model": {"features": "combined TF-IDF word 1-2 grams and character 3-5 grams", **MODEL_PARAMS},
        "training_rows": len(train), "validation_rows": len(valid),
        "training_groups": len({r["group_id"] for r in train}), "validation_groups": len(groups),
        "overall_accuracy": acc, "cluster_bootstrap": {"unit": "validation context groups", "draws": 10000, "seed": SEED, "ci95_percentile": [lower, upper], "lower_bound": lower},
        "per_family": per_family, "evaluation_payload_accessed": False,
        "environment": {"python": sys.version, "platform": platform.platform(), "numpy": np.__version__, "scipy": scipy.__version__, "scikit_learn": sklearn.__version__, "joblib": joblib.__version__, "cpu_count": os.cpu_count()},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    manifest_names = ("bootstrap_accuracy.npy", "model.joblib", "predictions.jsonl", "summary.json")
    manifest = []
    for name in manifest_names:
        path = out / name
        relpath = path.relative_to(root)
        manifest.append(f"{sha(path.read_bytes())}  {relpath.as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(manifest) + "\n")
    print(json.dumps({"study_id": STUDY, "status": status, "accuracy": acc, "ci95": [lower, upper], "families": per_family}, sort_keys=True))


if __name__ == "__main__":
    main()
