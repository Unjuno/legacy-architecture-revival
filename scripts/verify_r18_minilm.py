#!/usr/bin/env python3
"""Independent audit of R18 generated inputs, ONNX embeddings, heads and answers."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import resource
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from sklearn.linear_model import LogisticRegression
from tokenizers import Tokenizer
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
RELATIONS = ["parent_of", "part_of", "located_in", "works_for"]
SEEDS = [17, 23, 41]
TEMPLATE_FILE = ROOT / "experiments/r18_minilm_h1/template_manifest_v1.json"
MODEL_FILE = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
GENERATOR = ROOT / "experiments/r18_minilm_h1/generate_data.py"
RUNNER = ROOT / "experiments/r18_minilm_h1/run_candidate.py"
VERIFIER = Path(__file__).resolve()
LABEL_ID = {name: i for i, name in enumerate(RELATIONS)}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for piece in iter(lambda: stream.read(1 << 20), b""):
            h.update(piece)
    return h.hexdigest()


def json_rows(path: Path) -> list[dict]:
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def feature_replay(texts: list[str], model_dir: Path) -> np.ndarray:
    """Separate ONNX/tokenizer path; does not import or call the candidate runner."""
    onnx_path = model_dir / "onnx/model_quint8_avx2.onnx"
    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    opts.inter_op_num_threads = 1
    opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(str(onnx_path), sess_options=opts, providers=["CPUExecutionProvider"])
    inputs = {item.name: item.type for item in session.get_inputs()}
    output = session.get_outputs()[0].name
    chunks = []
    for offset in range(0, len(texts), 32):
        tokens = tokenizer.encode_batch(texts[offset:offset + 32])
        width = max(len(item.ids) for item in tokens)
        ids = np.zeros((len(tokens), width), dtype=np.int64)
        mask = np.zeros_like(ids)
        types = np.zeros_like(ids)
        for ix, token in enumerate(tokens):
            length = len(token.ids)
            ids[ix, :length] = token.ids
            mask[ix, :length] = token.attention_mask
            types[ix, :length] = token.type_ids
        def cast(name: str, values: np.ndarray) -> np.ndarray:
            return values if "int64" in inputs[name] else values.astype(np.int32)
        feed = {}
        if "input_ids" in inputs:
            feed["input_ids"] = cast("input_ids", ids)
        if "attention_mask" in inputs:
            feed["attention_mask"] = cast("attention_mask", mask)
        if "token_type_ids" in inputs:
            feed["token_type_ids"] = cast("token_type_ids", types)
        hidden = session.run([output], feed)[0]
        if hidden.ndim == 3:
            mask_float = mask[..., None].astype(hidden.dtype)
            vectors = np.sum(hidden * mask_float, axis=1) / np.maximum(np.sum(mask_float, axis=1), 1e-9)
        elif hidden.ndim == 2:
            vectors = hidden
        else:
            raise ValueError(f"unexpected ONNX output rank {hidden.ndim}")
        lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
        normalized = (vectors / np.maximum(lengths, 1e-12)).astype(np.float32)
        if normalized.shape[1] != 384:
            raise ValueError("pinned model output is not the registered 384 dimensions")
        chunks.append(normalized)
    return np.concatenate(chunks, axis=0)


def ordered_path(facts: list[dict], labels: dict[str, str | None],
                 sequence: list[str], start: str, target: str) -> bool:
    frontier = {start}
    for relation in sequence:
        frontier = {edge["tail"] for edge in facts
                    if edge["head"] in frontier and labels.get(edge["fact_id"]) == relation}
        if not frontier:
            return False
    return target in frontier


def measure_relation(gold: list[str], pred: list[str | None]) -> dict:
    correct = sum(a == b for a, b in zip(gold, pred))
    n_pred = sum(x is not None for x in pred)
    precision = correct / n_pred if n_pred else 0.0
    recall = correct / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    per_label = []
    for label in RELATIONS:
        true_pos = sum(a == label and b == label for a, b in zip(gold, pred))
        false_pos = sum(a != label and b == label for a, b in zip(gold, pred))
        false_neg = sum(a == label and b != label for a, b in zip(gold, pred))
        p = true_pos / (true_pos + false_pos) if true_pos + false_pos else 0.0
        r = true_pos / (true_pos + false_neg) if true_pos + false_neg else 0.0
        per_label.append(2 * p * r / (p + r) if p + r else 0.0)
    return {"micro_precision": precision, "micro_recall": recall, "micro_f1": f1,
            "macro_f1": sum(per_label) / len(per_label), "accuracy": correct / len(gold)}


def semantic_input_audit(train: list[dict], eval_rows: list[dict], template_doc: dict, split: str) -> dict:
    entity_owners: dict[str, str] = {}
    story_ids: set[str] = set()
    template_map = template_doc["templates"]
    seen_template_ids: set[int] = set()
    for story in [*train, *eval_rows]:
        if story["story_id"] in story_ids:
            raise ValueError("story ID duplicate across loaded splits")
        story_ids.add(story["story_id"])
        facts = story["facts"]
        if not (4 <= len(facts) <= 8):
            raise ValueError("fact count outside registered bounds")
        for fact in facts:
            rel, tid = fact["relation"], fact["template_id"]
            if rel not in RELATIONS or not 0 <= tid < 8:
                raise ValueError("unknown relation or template ID")
            training_side = story["story_id"].startswith("train-")
            if training_side and tid not in {0, 1, 2, 3}:
                raise ValueError("evaluation template leaked into training split")
            if not training_side and tid not in {4, 5, 6, 7}:
                raise ValueError("training template leaked into evaluation split")
            expected = template_map[rel][tid].format(head=fact["head"], tail=fact["tail"])
            if fact["text"] != expected:
                raise ValueError("fact text does not match frozen template and ordered entities")
            if fact["head"] == fact["tail"]:
                raise ValueError("self-edge found")
            for node in (fact["head"], fact["tail"]):
                owner = entity_owners.setdefault(node, story["story_id"])
                if owner != story["story_id"]:
                    raise ValueError("entity name reused across stories/splits")
            seen_template_ids.add(tid)
        for query in story["queries"]:
            if not 2 <= len(query["relations"]) <= 4:
                raise ValueError("path depth outside registered range")
            expected_answer = ordered_path(facts, {f["fact_id"]: f["relation"] for f in facts},
                                           query["relations"], query["start"], query["target"])
            if bool(query["answer"]) != expected_answer:
                raise ValueError("gold query answer does not match independent graph oracle")
        if len(story["queries"]) != 2 or sorted(bool(q["answer"]) for q in story["queries"]) != [False, True]:
            raise ValueError("story must contain one positive and one negative query")
        graph_nodes = {node for fact in facts for node in (fact["head"], fact["tail"])}
        negative = next(q for q in story["queries"] if not q["answer"])
        if negative["target"] in graph_nodes:
            raise ValueError("negative target must be a disconnected entity")
    return {"n_loaded_stories": len(train) + len(eval_rows),
            "seen_template_ids": sorted(seen_template_ids), "split": split}


def parse_A_independent(fact: dict, templates: dict) -> str | None:
    for label, forms in templates.items():
        for form_id in (4, 5):
            if fact["text"] == forms[form_id].format(head=fact["head"], tail=fact["tail"]):
                return label
    return None


def bootstrap_h1(stories: list[dict], prediction_rows: list[dict]) -> dict:
    by_id = {row["story_id"]: row for row in prediction_rows}
    clusters: dict[int, list[tuple[bool, float]]] = {}
    seed_by_story = {}
    for story in stories:
        marker = story["story_id"].split("-s", 1)[1].split("-i", 1)[0]
        seed = int(marker)
        row = by_id[story["story_id"]]
        diffs = []
        for query in story["queries"]:
            qid = query["query_id"]
            ans_a = bool(row["query_predictions"][qid]["predicted"]["A"])
            b_scores = [bool(row["query_predictions"][qid]["predicted"][str(s)]) == bool(query["answer"])
                        for s in SEEDS]
            a_score = float(ans_a == bool(query["answer"]))
            diffs.append((a_score, sum(b_scores) / len(b_scores)))
        seed_by_story[story["story_id"]] = seed
        clusters.setdefault(seed, []).extend(diffs)
    seed_values = sorted(clusters)
    observed = sum(b - a for vals in clusters.values() for a, b in vals) / sum(len(v) for v in clusters.values())
    rng = random.Random(20261209)
    boot = []
    for _ in range(10000):
        sampled = [rng.choice(seed_values) for _ in seed_values]
        pairs = [pair for seed in sampled for pair in clusters[seed]]
        boot.append(sum(b - a for a, b in pairs) / len(pairs))
    lo, hi = np.quantile(np.asarray(boot), [0.025, 0.975], method="linear").tolist()
    b_acc = sum(b for vals in clusters.values() for _, b in vals) / sum(len(v) for v in clusters.values())
    return {"test_seed_clusters": seed_values, "b_minus_a_accuracy": observed,
            "b_mean_answer_accuracy": b_acc, "ci95": [float(lo), float(hi)],
            "bootstrap_resamples": 10000, "bootstrap_seed": 20261209}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--model-dir", type=Path, required=True)
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    args = p.parse_args()
    metrics_path = args.run_dir / "metrics.json"
    predictions_path = args.run_dir / "predictions.jsonl"
    archive_path = args.run_dir / "model_and_features.npz"
    info = json.loads(metrics_path.read_text())
    split = info["split"]
    template_doc = json.loads(TEMPLATE_FILE.read_text())
    model_doc = json.loads(MODEL_FILE.read_text())
    data_manifest_path = args.input_dir / "data_manifest.json"
    data_doc = json.loads(data_manifest_path.read_text())
    train_path = args.input_dir / "train.jsonl"
    eval_path = args.input_dir / f"{split}.jsonl"
    expected_hashes = {"template_manifest_sha256": digest(TEMPLATE_FILE),
                       "model_manifest_sha256": digest(MODEL_FILE),
                       "data_manifest_sha256": digest(data_manifest_path),
                       "train_sha256": digest(train_path),
                       "evaluation_input_sha256": digest(eval_path)}
    for field, value in expected_hashes.items():
        if info.get(field) != value:
            raise ValueError(f"metric provenance mismatch: {field}")
    code_hashes = {"generator": digest(GENERATOR), "runner": digest(RUNNER), "verifier": digest(VERIFIER)}
    if info.get("code_sha256") != code_hashes:
        raise ValueError("source code hash changed after the recorded run")
    if data_doc.get("generator_sha256") != code_hashes["generator"]:
        raise ValueError("generated inputs do not match the pinned generator")
    if model_doc["model_id"] != info["model_id"] or model_doc["immutable_revision"] != info["model_revision"]:
        raise ValueError("model identity mismatch")
    for asset in model_doc["artifacts"]:
        artifact_path = args.model_dir / asset["path"]
        if artifact_path.stat().st_size != asset["size_bytes"] or digest(artifact_path) != asset["sha256"]:
            raise ValueError(f"model asset integrity failure: {asset['path']}")
    for path in (train_path, eval_path):
        if data_doc["split_files"][path.name]["sha256"] != digest(path):
            raise ValueError(f"generated input checksum failure: {path.name}")
    train, eval_rows = json_rows(train_path), json_rows(eval_path)
    input_audit = semantic_input_audit(train, eval_rows, template_doc, split)
    flat_train = [(story["story_id"], fact) for story in train for fact in story["facts"]]
    flat_eval = [(story["story_id"], fact) for story in eval_rows for fact in story["facts"]]
    # An independently coded encoder replay verifies the saved representation vectors.
    x_train_replay = feature_replay([fact["text"] for _, fact in flat_train], args.model_dir)
    x_eval_replay = feature_replay([fact["text"] for _, fact in flat_eval], args.model_dir)
    with np.load(archive_path, allow_pickle=False) as saved:
        x_train, x_eval = saved["train_embeddings"], saved["eval_embeddings"]
        if x_train.shape != x_train_replay.shape or x_eval.shape != x_eval_replay.shape:
            raise ValueError("embedding shape mismatch")
        if not np.allclose(x_train, x_train_replay, rtol=1e-5, atol=1e-6):
            raise ValueError("independent training embedding replay mismatch")
        if not np.allclose(x_eval, x_eval_replay, rtol=1e-5, atol=1e-6):
            raise ValueError("independent evaluation embedding replay mismatch")
        gold_train = [fact["relation"] for _, fact in flat_train]
        train_story = [sid for sid, _ in flat_train]
        saved_train_y = saved["train_labels"].astype(int).tolist()
        if saved_train_y != [LABEL_ID[x] for x in gold_train]:
            raise ValueError("saved classifier label order mismatch")
        if saved["train_story_ids"].tolist() != train_story:
            raise ValueError("saved grouped training IDs mismatch")
        predicted_by_seed = {}
        model_audit = {}
        eval_labels = [fact["relation"] for _, fact in flat_eval]
        train_story_ids = [story["story_id"] for story in train]
        for seed in SEEDS:
            sample = set(random.Random(seed).sample(train_story_ids, int(0.9 * len(train_story_ids))))
            selected = np.asarray([sid in sample for sid in train_story], dtype=bool)
            y = np.asarray([LABEL_ID[x] for x in gold_train], dtype=np.int64)
            head = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000, random_state=seed)
            with threadpool_limits(limits=1):
                head.fit(x_train[selected], y[selected])
            if not np.array_equal(head.classes_, np.arange(len(RELATIONS))):
                raise ValueError(f"training sample omitted a class at seed {seed}")
            if not np.allclose(head.coef_, saved[f"coef_{seed}"], rtol=1e-5, atol=1e-6):
                raise ValueError(f"fitted head coefficient mismatch at seed {seed}")
            if not np.allclose(head.intercept_, saved[f"intercept_{seed}"], rtol=1e-5, atol=1e-6):
                raise ValueError(f"fitted head intercept mismatch at seed {seed}")
            expected_class = head.predict(x_eval)
            recorded_class = saved[f"eval_predictions_{seed}"]
            if not np.array_equal(expected_class, recorded_class):
                raise ValueError(f"saved head predictions mismatch at seed {seed}")
            predicted_by_seed[str(seed)] = [RELATIONS[int(i)] for i in expected_class]
            model_audit[str(seed)] = {"sampled_training_stories": len(sample),
                                      "max_iterations": int(head.n_iter_.max()),
                                      "converged": int(head.n_iter_.max()) < 2000}
    prediction_rows = json_rows(predictions_path)
    if len(prediction_rows) != len(eval_rows):
        raise ValueError("prediction/story row count mismatch")
    by_id = {row["story_id"]: row for row in prediction_rows}
    if set(by_id) != {story["story_id"] for story in eval_rows}:
        raise ValueError("prediction story IDs mismatch")
    flat_index = 0
    relation_gold = []
    relation_predictions = {"A": [], "O": [], **{str(s): [] for s in SEEDS}}
    answer_values = {"A": [], "O": [], **{str(s): [] for s in SEEDS}}
    exact_graph = {key: [] for key in relation_predictions}
    template_rows = {key: {str(t): ([], []) for t in range(4, 8)} for key in relation_predictions}
    path_rows = {str(d): {key: [] for key in relation_predictions} for d in range(2, 5)}
    for story in eval_rows:
        row = by_id[story["story_id"]]
        facts = story["facts"]
        ids = {fact["fact_id"] for fact in facts}
        if set(row["fact_gold"]) != ids:
            raise ValueError("fact gold IDs differ")
        for method in relation_predictions:
            if set(row["fact_predictions"][method]) != ids:
                raise ValueError(f"prediction fact IDs differ for {method}")
        expected_o = {fact["fact_id"]: fact["relation"] for fact in facts}
        expected_a = {fact["fact_id"]: parse_A_independent(fact, template_doc["templates"]) for fact in facts}
        if row["fact_predictions"]["O"] != expected_o or row["fact_gold"] != expected_o:
            raise ValueError("gold graph output mismatch")
        if row["fact_predictions"]["A"] != expected_a:
            raise ValueError("frozen parser A output mismatch")
        graph_ok = {key: True for key in relation_predictions}
        for fact in facts:
            fid = fact["fact_id"]
            relation_gold.append(fact["relation"])
            for key in relation_predictions:
                pred = row["fact_predictions"][key][fid]
                relation_predictions[key].append(pred)
                graph_ok[key] = graph_ok[key] and pred == fact["relation"]
                if fact["template_id"] >= 4:
                    template_rows[key][str(fact["template_id"])][0].append(fact["relation"])
                    template_rows[key][str(fact["template_id"])][1].append(pred)
            for seed in SEEDS:
                if row["fact_predictions"][str(seed)][fid] != predicted_by_seed[str(seed)][flat_index]:
                    raise ValueError(f"story prediction differs from fitted head at seed {seed}")
            flat_index += 1
        for key in exact_graph:
            exact_graph[key].append(float(graph_ok[key]))
        query_dict = row["query_predictions"]
        if set(query_dict) != {q["query_id"] for q in story["queries"]}:
            raise ValueError("query IDs differ")
        for query in story["queries"]:
            saved_q = query_dict[query["query_id"]]
            if saved_q["gold"] != query["answer"]:
                raise ValueError("saved query gold label mismatch")
            for key in answer_values:
                exp = ordered_path(facts, row["fact_predictions"][key], query["relations"],
                                   query["start"], query["target"])
                actual = saved_q["predicted"][key]
                if bool(exp) != bool(actual):
                    raise ValueError(f"saved executor answer mismatch: {key}")
                answer_values[key].append(float(bool(actual) == bool(query["answer"])))
                path_rows[str(len(query["relations"]))][key].append(
                    float(bool(actual) == bool(query["answer"]))
                )
    recomputed = {
        "relation_metrics": {key: measure_relation(relation_gold, val)
                             for key, val in relation_predictions.items()},
        "answer_accuracy": {key: sum(vals) / len(vals) for key, vals in answer_values.items()},
        "exact_graph_accuracy": {key: sum(vals) / len(vals) for key, vals in exact_graph.items()},
        "relation_metrics_by_evaluation_template_id": {
            key: {tid: measure_relation(*sets) for tid, sets in groups.items()}
            for key, groups in template_rows.items()
        },
        "answer_accuracy_by_path_length": {
            depth: {key: (sum(vals) / len(vals) if vals else None) for key, vals in values.items()}
            for depth, values in path_rows.items()
        },
    }
    if recomputed["answer_accuracy"] != info["metrics"]["answer_accuracy"]:
        raise ValueError("answer accuracy summary mismatch")
    if recomputed["exact_graph_accuracy"] != info["metrics"]["exact_graph_accuracy"]:
        raise ValueError("exact graph summary mismatch")
    # Float tolerance for aggregate relation metrics.
    def compare_metric_tree(a, b, path="root"):
        if isinstance(a, dict):
            if set(a) != set(b):
                raise ValueError(f"metric keys mismatch at {path}")
            for key in a:
                compare_metric_tree(a[key], b[key], f"{path}.{key}")
        elif isinstance(a, (float, int)) and isinstance(b, (float, int)):
            if not np.isclose(a, b, rtol=1e-12, atol=1e-12):
                raise ValueError(f"metric value mismatch at {path}: {a} vs {b}")
        elif a != b:
            raise ValueError(f"metric mismatch at {path}")
    compare_metric_tree(recomputed["relation_metrics"], info["metrics"]["relation_metrics"])
    compare_metric_tree(recomputed["relation_metrics_by_evaluation_template_id"],
                        info["metrics"]["relation_metrics_by_evaluation_template_id"])
    compare_metric_tree(recomputed["answer_accuracy_by_path_length"],
                        info["metrics"]["answer_accuracy_by_path_length"])
    if split == "validation":
        b_ok = all(recomputed["relation_metrics"][str(seed)]["macro_f1"] >= 0.95
                   and recomputed["relation_metrics"][str(seed)]["micro_precision"] >= 0.95
                   and recomputed["relation_metrics"][str(seed)]["micro_recall"] >= 0.95
                   and recomputed["answer_accuracy"][str(seed)] >= 0.90
                   and model_audit[str(seed)]["converged"] for seed in SEEDS)
        gate = b_ok and recomputed["answer_accuracy"]["O"] == 1.0
        decision = "PASS_CANDIDATE_ADEQUACY" if gate else "FAIL_CANDIDATE_ADEQUACY"
        if info.get("decision") != decision:
            raise ValueError("runner candidate gate differs from independent recomputation")
        if bool(info.get("all_heads_converged")) != all(x["converged"] for x in model_audit.values()):
            raise ValueError("head convergence status differs from independent refit")
        analysis = {"validation_gate_recomputed": gate, "confirmatory_H1": "NOT_RUN"}
    elif split == "test":
        if info.get("decision") != "TEST_H1_METRICS_RECORDED_PENDING_AUDIT":
            raise ValueError("test runner decision should remain pending independent audit")
        h1 = bootstrap_h1(eval_rows, prediction_rows)
        passed = h1["b_mean_answer_accuracy"] >= 0.95 and h1["ci95"][0] > 0.0 \
                 and h1["b_minus_a_accuracy"] >= 0.05 and recomputed["answer_accuracy"]["O"] == 1.0
        failed = h1["ci95"][1] < 0.05 or h1["b_mean_answer_accuracy"] < 0.95
        decision = "H1_PASS" if passed else ("H1_FAIL" if failed else "H1_UNCERTAIN")
        analysis = {"confirmatory_H1": decision, "bootstrap": h1}
    else:
        raise ValueError(f"unknown split {split}")
    report = {
        "protocol": "R18 MiniLM relation representation feasibility/H1",
        "split": split, "decision": decision, "input_audit": input_audit,
        "recomputed_metrics": recomputed, "model_head_audit": model_audit,
        "analysis": analysis,
        "n_prediction_stories": len(prediction_rows), "prediction_mismatches": 0,
        "embedding_replay": {"train_rows": int(len(x_train_replay)),
                             "evaluation_rows": int(len(x_eval_replay)),
                             "allclose_rtol": 1e-5, "allclose_atol": 1e-6},
        "model_manifest_sha256": expected_hashes["model_manifest_sha256"],
        "train_sha256": expected_hashes["train_sha256"],
        "template_manifest_sha256": expected_hashes["template_manifest_sha256"],
        "code_sha256": code_hashes,
        "provenance": {**expected_hashes, "code_sha256": code_hashes,
                       "metrics_sha256": digest(metrics_path),
                       "predictions_sha256": digest(predictions_path),
                       "features_sha256": digest(archive_path)},
        "independent_audit": "PASS",
        "claim_boundary": ["synthetic generated task only", "no H2/H3 result",
                           "no complete efficiency advantage", "no historical-causation claim"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"split": split, "decision": decision,
                      "n_prediction_stories": len(prediction_rows),
                      "n_fact_rows": len(relation_gold), "n_queries": sum(len(s["queries"]) for s in eval_rows)}))


if __name__ == "__main__":
    main()
