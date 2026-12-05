#!/usr/bin/env python3
"""R18 MiniLM offline relation representation candidate runner."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import resource
import platform
import sys
import time
import urllib.request
import warnings
from pathlib import Path

import numpy as np
import onnxruntime as ort
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from tokenizers import Tokenizer
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json"
MODEL_MANIFEST_PATH = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
GENERATOR_PATH = ROOT / "experiments/r18_minilm_h1/generate_data.py"
RUNNER_PATH = Path(__file__).resolve()
VERIFIER_PATH = ROOT / "scripts/verify_r18_minilm.py"
RELATIONS = ["parent_of", "part_of", "located_in", "works_for"]
TRAINING_SEEDS = [17, 23, 41]
EVALUATION_LABEL = {label: i for i, label in enumerate(RELATIONS)}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def download_assets(directory: Path, manifest: dict) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    revision = manifest["immutable_revision"]
    model_id = manifest["model_id"]
    results = {}
    for asset in manifest["artifacts"]:
        rel = asset["path"]
        dest = directory / rel
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://huggingface.co/{model_id}/resolve/{revision}/{rel}"
            request = urllib.request.Request(url, headers={"User-Agent": "legacy-architecture-revival/1.0"})
            with urllib.request.urlopen(request, timeout=120) as response, dest.open("wb") as out:
                while True:
                    chunk = response.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)
        actual_size = dest.stat().st_size
        actual_hash = sha256_file(dest)
        ok = actual_size == asset["size_bytes"] and actual_hash == asset["sha256"]
        results[rel] = {"bytes": actual_size, "sha256": actual_hash, "matches_manifest": ok}
        if not ok:
            raise RuntimeError(f"pinned artifact mismatch: {rel}: {results[rel]}")
    return results


def embed_texts(texts: list[str], tokenizer: Tokenizer, session: ort.InferenceSession,
                batch_size: int = 32) -> tuple[np.ndarray, float, float]:
    tokenizer.enable_truncation(max_length=128)
    embeddings = []
    tokenize_elapsed = 0.0
    inference_elapsed = 0.0
    input_names = {x.name: x.type for x in session.get_inputs()}
    output_name = session.get_outputs()[0].name
    for start in range(0, len(texts), batch_size):
        batch_text = texts[start:start + batch_size]
        started = time.perf_counter()
        encodings = tokenizer.encode_batch(batch_text)
        max_len = max(len(e.ids) for e in encodings)
        input_ids = np.zeros((len(encodings), max_len), dtype=np.int64)
        attention = np.zeros_like(input_ids)
        token_types = np.zeros_like(input_ids)
        for i, encoding in enumerate(encodings):
            n = len(encoding.ids)
            input_ids[i, :n] = encoding.ids
            attention[i, :n] = encoding.attention_mask
            token_types[i, :n] = encoding.type_ids
        tokenize_elapsed += time.perf_counter() - started
        feed = {}
        if "input_ids" in input_names:
            feed["input_ids"] = input_ids if "int64" in input_names["input_ids"] else input_ids.astype(np.int32)
        if "attention_mask" in input_names:
            feed["attention_mask"] = attention if "int64" in input_names["attention_mask"] else attention.astype(np.int32)
        if "token_type_ids" in input_names:
            feed["token_type_ids"] = token_types if "int64" in input_names["token_type_ids"] else token_types.astype(np.int32)
        started = time.perf_counter()
        outputs = session.run([output_name], feed)[0]
        if outputs.ndim == 3:
            mask = attention[:, :, None].astype(outputs.dtype)
            pooled = (outputs * mask).sum(axis=1) / np.maximum(mask.sum(axis=1), 1e-9)
        elif outputs.ndim == 2:
            pooled = outputs
        else:
            raise RuntimeError(f"unexpected ONNX output rank: {outputs.ndim}")
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        pooled = pooled / np.maximum(norms, 1e-12)
        if pooled.shape[1] != 384:
            raise RuntimeError(f"MiniLM embedding dimension differs from registered 384: {pooled.shape}")
        embeddings.append(pooled.astype(np.float32))
        inference_elapsed += time.perf_counter() - started
    return np.concatenate(embeddings, axis=0), tokenize_elapsed, inference_elapsed


def parse_a(fact: dict, templates: dict) -> str | None:
    for relation in RELATIONS:
        for template_id in (4, 5):
            expected = templates[relation][template_id].format(head=fact["head"], tail=fact["tail"])
            if fact["text"] == expected:
                return relation
    return None


def path_exists(facts: list[dict], relation_sequence: list[str], start: str, target: str,
                predicted_labels: dict[str, str | None]) -> bool:
    active = {start}
    for relation in relation_sequence:
        next_nodes = set()
        for fact in facts:
            if predicted_labels.get(fact["fact_id"]) == relation and fact["head"] in active:
                next_nodes.add(fact["tail"])
        active = next_nodes
        if not active:
            return False
    return target in active


def relation_metrics(gold: list[str], predicted: list[str | None]) -> dict:
    total_correct = sum(g == p for g, p in zip(gold, predicted))
    predicted_nonnull = sum(p is not None for p in predicted)
    precision = total_correct / predicted_nonnull if predicted_nonnull else 0.0
    recall = total_correct / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    class_f1 = []
    for label in RELATIONS:
        tp = sum(g == label and p == label for g, p in zip(gold, predicted))
        fp = sum(g != label and p == label for g, p in zip(gold, predicted))
        fn = sum(g == label and p != label for g, p in zip(gold, predicted))
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        class_f1.append(2 * p * r / (p + r) if p + r else 0.0)
    return {"micro_precision": precision, "micro_recall": recall, "micro_f1": f1,
            "macro_f1": sum(class_f1) / len(class_f1), "accuracy": total_correct / len(gold)}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=("validation", "test"), required=True)
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--model-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--validation-report", type=Path)
    args = p.parse_args()
    if args.split == "test" and args.validation_report is None:
        p.error("test mode requires --validation-report")
    template_doc = json.loads(TEMPLATE_PATH.read_text())
    templates = template_doc["templates"]
    model_manifest = json.loads(MODEL_MANIFEST_PATH.read_text())
    data_manifest_path = args.input_dir / "data_manifest.json"
    data_manifest = json.loads(data_manifest_path.read_text())
    if data_manifest["template_manifest_sha256"] != sha256_file(TEMPLATE_PATH):
        raise RuntimeError("template manifest hash mismatch")
    if data_manifest["generator_sha256"] != sha256_file(GENERATOR_PATH):
        raise RuntimeError("generator code hash mismatch")
    train_path = args.input_dir / "train.jsonl"
    eval_path = args.input_dir / f"{args.split}.jsonl"
    if args.split == "test":
        gate = json.loads(args.validation_report.read_text())
        if gate.get("decision") != "PASS_CANDIDATE_ADEQUACY":
            raise RuntimeError("validation gate did not pass; confirmatory test is sealed")
        if gate.get("model_manifest_sha256") != sha256_file(MODEL_MANIFEST_PATH):
            raise RuntimeError("validation gate model manifest differs")
        if gate.get("train_sha256") != sha256_file(train_path):
            raise RuntimeError("validation gate training input differs")
        validation_metrics = args.validation_report.parent / "metrics.json"
        validation_predictions = args.validation_report.parent / "predictions.jsonl"
        if gate.get("metrics_sha256") != sha256_file(validation_metrics):
            raise RuntimeError("validation metrics no longer match the independent audit")
        if gate.get("predictions_sha256") != sha256_file(validation_predictions):
            raise RuntimeError("validation predictions no longer match the independent audit")
        if gate.get("independent_audit") != "PASS":
            raise RuntimeError("validation verifier did not pass")
        expected_code = {
            "generator": sha256_file(GENERATOR_PATH),
            "runner": sha256_file(RUNNER_PATH),
            "verifier": sha256_file(VERIFIER_PATH),
        }
        if gate.get("code_sha256") != expected_code:
            raise RuntimeError("validation gate source code differs")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    stage_times = {}
    t0 = time.perf_counter()
    artifacts = download_assets(args.model_dir, model_manifest)
    stage_times["asset_download_and_hash_seconds"] = time.perf_counter() - t0
    onnx_path = args.model_dir / "onnx/model_quint8_avx2.onnx"
    tokenizer_path = args.model_dir / "tokenizer.json"
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    t0 = time.perf_counter()
    session = ort.InferenceSession(str(onnx_path), sess_options=options, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    stage_times["session_and_tokenizer_initialization_seconds"] = time.perf_counter() - t0
    train = read_jsonl(train_path)
    evaluation = read_jsonl(eval_path)
    for path in (train_path, eval_path):
        expected_file = data_manifest["split_files"].get(path.name, {})
        if expected_file.get("sha256") != sha256_file(path):
            raise RuntimeError(f"data checksum mismatch: {path.name}")
    expected_stories = {"train": 4000, "validation": 200, "test": 1000}
    if len(train) != expected_stories["train"] or len(evaluation) != expected_stories[args.split]:
        raise RuntimeError("input story count differs from preregistration")
    flat_train = [(s["story_id"], f) for s in train for f in s["facts"]]
    flat_eval = [(s["story_id"], f) for s in evaluation for f in s["facts"]]
    train_texts = [f["text"] for _, f in flat_train]
    eval_texts = [f["text"] for _, f in flat_eval]
    train_features, train_token_time, train_model_time = embed_texts(train_texts, tokenizer, session)
    eval_features, eval_token_time, eval_model_time = embed_texts(eval_texts, tokenizer, session)
    stage_times["train_tokenization_seconds"] = train_token_time
    stage_times["train_model_forward_and_pooling_seconds"] = train_model_time
    stage_times[f"{args.split}_tokenization_seconds"] = eval_token_time
    stage_times[f"{args.split}_model_forward_and_pooling_seconds"] = eval_model_time
    train_labels = [f["relation"] for _, f in flat_train]
    train_story_rows = [sid for sid, _ in flat_train]
    if train_features.shape[0] != len(train_labels):
        raise RuntimeError("training feature/label row mismatch")
    eval_story_fact_counts = [len(s["facts"]) for s in evaluation]
    eval_story_slices, pos = {}, 0
    for story, count in zip(evaluation, eval_story_fact_counts):
        n = count
        eval_story_slices[story["story_id"]] = (pos, pos + n)
        pos += n
    if pos != len(flat_eval):
        raise RuntimeError("evaluation row indexing mismatch")
    output_labels, model_records = {}, {}
    predictions_npz = {}
    for seed in TRAINING_SEEDS:
        chosen_ids = set(random.Random(seed).sample([s["story_id"] for s in train], int(0.9 * len(train))))
        row_mask = np.asarray([sid in chosen_ids for sid, _ in flat_train], dtype=bool)
        y = np.asarray([EVALUATION_LABEL[x] for x in train_labels], dtype=np.int64)
        model = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000, random_state=seed)
        caught = []
        started = time.perf_counter()
        with threadpool_limits(limits=1):
            with warnings.catch_warnings(record=True) as warning_records:
                warnings.simplefilter("always", ConvergenceWarning)
                model.fit(train_features[row_mask], y[row_mask])
                caught = [str(w.message) for w in warning_records if issubclass(w.category, ConvergenceWarning)]
        if not np.array_equal(model.classes_, np.arange(len(RELATIONS))):
            raise RuntimeError(f"training subset lacks one or more relation classes at seed {seed}")
        stage_times[f"head_fit_seed_{seed}_seconds"] = time.perf_counter() - started
        y_pred = model.predict(eval_features)
        pred_labels = [RELATIONS[int(i)] for i in y_pred]
        labels_by_story = {}
        for story in evaluation:
            lo, hi = eval_story_slices[story["story_id"]]
            labels_by_story[story["story_id"]] = {
                f["fact_id"]: pred_labels[i] for f, i in zip(story["facts"], range(lo, hi))
            }
        output_labels[str(seed)] = labels_by_story
        predictions_npz[f"coef_{seed}"] = model.coef_
        predictions_npz[f"intercept_{seed}"] = model.intercept_
        predictions_npz[f"classes_{seed}"] = model.classes_
        predictions_npz[f"eval_predictions_{seed}"] = y_pred
        model_records[str(seed)] = {
            "training_story_sample_n": len(chosen_ids), "n_iter": model.n_iter_.tolist(),
            "convergence_warnings": caught,
        }
    # Arrange seed predictions as a list aligned to story order, with dictionaries keyed by fact ID.
    eval_for_metrics = []
    for i, story in enumerate(evaluation):
        altered = dict(story)
        altered["_row_index"] = i
        eval_for_metrics.append(altered)
    labels_for_eval = {}
    # evaluate() consumes a seed->list aligned by story; each entry is a fact-id map.
    for seed in TRAINING_SEEDS:
        labels_for_eval[str(seed)] = [output_labels[str(seed)][s["story_id"]] for s in evaluation]
    # Compute all predictions directly to avoid exposing hidden metadata to the evaluator.
    all_fact_gold, all_fact_a = [], []
    rows_out = []
    answer_records = {"A": [], "O": []}
    for seed in TRAINING_SEEDS:
        answer_records[str(seed)] = []
    executor_time = {"A": 0.0, "O": 0.0, **{str(s): 0.0 for s in TRAINING_SEEDS}}
    for story in evaluation:
        facts = story["facts"]
        gold = {f["fact_id"]: f["relation"] for f in facts}
        parser = {f["fact_id"]: parse_a(f, templates) for f in facts}
        all_fact_gold.extend(gold.values())
        all_fact_a.extend(parser.values())
        method_facts = {"A": parser, "O": gold}
        for seed in TRAINING_SEEDS:
            method_facts[str(seed)] = output_labels[str(seed)][story["story_id"]]
        pred_row = {"story_id": story["story_id"], "fact_predictions": method_facts,
                    "query_predictions": {}}
        for q in story["queries"]:
            pred = {}
            for method, rels in method_facts.items():
                start = time.perf_counter()
                pred[method] = path_exists(facts, q["relations"], q["start"], q["target"], rels)
                executor_time[method] += time.perf_counter() - start
            pred_row["query_predictions"][q["query_id"]] = {
                "gold": q["answer"], "predicted": pred, "relations": q["relations"],
                "start": q["start"], "target": q["target"],
            }
            for method, value in pred.items():
                answer_records[method].append(value == q["answer"])
        rows_out.append(pred_row)
    relation = {"A": relation_metrics(all_fact_gold, all_fact_a)}
    relation["O"] = relation_metrics(all_fact_gold, all_fact_gold)
    exact_graph = {"A": 0, "O": 0, **{str(seed): 0 for seed in TRAINING_SEEDS}}
    for seed in TRAINING_SEEDS:
        preds = [output_labels[str(seed)][story["story_id"]][f["fact_id"]]
                 for story in evaluation for f in story["facts"]]
        relation[str(seed)] = relation_metrics(all_fact_gold, preds)
    relation_by_template = {}
    rows_by_story_id = {row["story_id"]: row for row in rows_out}
    for method in ["A", "O", *[str(x) for x in TRAINING_SEEDS]]:
        relation_by_template[method] = {}
        for template_id in range(4, 8):
            gold_stratum, pred_stratum = [], []
            for story in evaluation:
                fm = rows_by_story_id[story["story_id"]]
                for fact in story["facts"]:
                    if fact["template_id"] == template_id:
                        gold_stratum.append(fact["relation"])
                        pred_stratum.append(fm["fact_predictions"][method][fact["fact_id"]])
            relation_by_template[method][str(template_id)] = relation_metrics(gold_stratum, pred_stratum)
    for method in ["A", "O", *[str(x) for x in TRAINING_SEEDS]]:
        exact_graph[method] = sum(
            all(row["fact_predictions"][method].get(f["fact_id"]) == f["relation"] for f in story["facts"])
            for story, row in zip(evaluation, rows_out)
        ) / len(evaluation)
    answer_by_path_length = {}
    for length in range(2, 5):
        answer_by_path_length[str(length)] = {}
        for method in ["A", "O", *[str(x) for x in TRAINING_SEEDS]]:
            correct, count = 0, 0
            for story, row in zip(evaluation, rows_out):
                for query in story["queries"]:
                    if len(query["relations"]) == length:
                        count += 1
                        correct += row["query_predictions"][query["query_id"]]["predicted"][method] == query["answer"]
            answer_by_path_length[str(length)][method] = correct / count if count else None
    metrics = {
        "n_stories": len(evaluation), "n_facts": len(all_fact_gold),
        "n_queries": sum(len(s["queries"]) for s in evaluation),
        "relation_metrics": relation,
        "relation_metrics_by_evaluation_template_id": relation_by_template,
        "exact_graph_accuracy": exact_graph,
        "answer_accuracy": {key: float(sum(vals) / len(vals)) if vals else 0.0
                            for key, vals in answer_records.items()},
        "answer_accuracy_by_path_length": answer_by_path_length,
        "executor_elapsed_seconds_by_method": executor_time,
    }
    converged = all(not rec["convergence_warnings"] and max(rec["n_iter"]) < 2000
                    for rec in model_records.values())
    decision = "NOT_A_VALIDATION_RUN"
    if args.split == "validation":
        b_metrics = [relation[str(s)] for s in TRAINING_SEEDS]
        adequate = (converged and all(x["macro_f1"] >= 0.95 and x["micro_precision"] >= 0.95
                                     and x["micro_recall"] >= 0.95 for x in b_metrics)
                    and all(metrics["answer_accuracy"][str(s)] >= 0.90 for s in TRAINING_SEEDS)
                    and metrics["answer_accuracy"]["O"] == 1.0)
        decision = "PASS_CANDIDATE_ADEQUACY" if adequate else "FAIL_CANDIDATE_ADEQUACY"
    else:
        decision = "TEST_H1_METRICS_RECORDED_PENDING_AUDIT"
    # Add flattened gold relation references needed by the audit without re-reading sealed data later.
    for row in rows_out:
        story = next(s for s in evaluation if s["story_id"] == row["story_id"])
        row["fact_gold"] = {f["fact_id"]: f["relation"] for f in story["facts"]}
    np.savez_compressed(args.output_dir / "model_and_features.npz",
                        train_embeddings=train_features, eval_embeddings=eval_features,
                        train_labels=np.asarray([EVALUATION_LABEL[x] for x in train_labels]),
                        train_story_ids=np.asarray(train_story_rows),
                        **predictions_npz)
    predictions_path = args.output_dir / "predictions.jsonl"
    predictions_path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows_out))
    result = {
        "protocol": "R18 MiniLM relation representation feasibility/H1",
        "split": args.split, "decision": decision, "metrics": metrics,
        "training_heads": model_records, "all_heads_converged": converged,
        "model_id": model_manifest["model_id"], "model_revision": model_manifest["immutable_revision"],
        "model_manifest_sha256": sha256_file(MODEL_MANIFEST_PATH),
        "template_manifest_sha256": sha256_file(TEMPLATE_PATH),
        "data_manifest_sha256": sha256_file(data_manifest_path),
        "train_sha256": sha256_file(train_path), "evaluation_input_sha256": sha256_file(eval_path),
        "model_artifacts": artifacts, "onnx_input_names": [x.name for x in session.get_inputs()],
        "onnx_output_names": [x.name for x in session.get_outputs()],
        "providers": session.get_providers(), "stage_times_seconds": stage_times,
        "software_versions": {"python": platform.python_version(), "numpy": np.__version__,
                              "scikit_learn": __import__("sklearn").__version__,
                              "onnxruntime": ort.__version__, "tokenizers": __import__("tokenizers").__version__},
        "hardware": {"platform": platform.platform(), "machine": platform.machine(),
                     "processor": platform.processor(), "logical_cpu_count": __import__("os").cpu_count()},
        "inference_dtype": "quantized ONNX weights with output vectors cast to float32",
        "threads": {"onnx_intra_op": 1, "onnx_inter_op": 1, "batch_size": 32,
                    "python_process_count": 1},
        "code_sha256": {"generator": sha256_file(GENERATOR_PATH),
                        "runner": sha256_file(RUNNER_PATH),
                        "verifier": sha256_file(VERIFIER_PATH)},
        "max_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "features_shape": {"train": list(train_features.shape), "evaluation": list(eval_features.shape)},
        "claims": ["No H2, H3, overall efficiency, or historical-cause claim is made by this R18 run."],
    }
    result_path = args.output_dir / "metrics.json"
    result_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"split": args.split, "decision": decision, "metrics": metrics,
                      "stage_times_seconds": stage_times, "max_rss_kib": result["max_rss_kib"]}))


if __name__ == "__main__":
    main()
