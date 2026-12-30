#!/usr/bin/env python3
"""Run R19 frozen-rule, sparse, MiniLM and oracle groups on one split."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
from sklearn.pipeline import FeatureUnion, Pipeline
from tokenizers import Tokenizer
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/faustus_minimal"))
import relation_task_v2 as task  # noqa: E402
from marker_states import propagate, propose_collisions  # noqa: E402

TEMPLATE = ROOT / "experiments/faustus_r19/template_manifest_v1.json"
MODEL_MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
GENERATOR = ROOT / "experiments/faustus_r19/generate_data.py"
RUNNER = Path(__file__).resolve()
VERIFIER = ROOT / "scripts/verify_faustus_r19.py"
TASK_SOURCE = ROOT / "experiments/faustus_minimal/relation_task_v2.py"
ENGINE_SOURCE = ROOT / "experiments/faustus_minimal/marker_states.py"
LABELS = ("I", "D", "S", "C", "F", "V", "=", "#")
MODEL_SEEDS = (17, 23, 41)
C_VALUES = (0.1, 1.0, 10.0)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def load_model(model_dir: Path) -> tuple[Tokenizer, ort.InferenceSession, dict]:
    manifest = json.loads(MODEL_MANIFEST.read_text())
    for asset in manifest["artifacts"]:
        path = model_dir / asset["path"]
        if not path.exists() or path.stat().st_size != asset["size_bytes"] or sha(path) != asset["sha256"]:
            raise ValueError(f"MiniLM artifact integrity mismatch: {asset['path']}")
    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(str(model_dir / "onnx/model_quint8_avx2.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    return tokenizer, session, manifest


def encode_texts(texts: list[str], tokenizer: Tokenizer, session: ort.InferenceSession) -> tuple[np.ndarray, dict]:
    inputs = {item.name: item.type for item in session.get_inputs()}
    output = session.get_outputs()[0].name
    vectors: list[np.ndarray] = []
    token_seconds = 0.0
    forward_seconds = 0.0
    for offset in range(0, len(texts), 32):
        chunk = texts[offset:offset + 32]
        t0 = time.perf_counter()
        tokens = tokenizer.encode_batch(chunk)
        token_seconds += time.perf_counter() - t0
        width = max(len(token.ids) for token in tokens)
        ids = np.zeros((len(tokens), width), dtype=np.int64)
        mask = np.zeros_like(ids)
        types = np.zeros_like(ids)
        for ix, token in enumerate(tokens):
            length = len(token.ids)
            ids[ix, :length] = token.ids
            mask[ix, :length] = token.attention_mask
            types[ix, :length] = token.type_ids

        def cast(name: str, value: np.ndarray) -> np.ndarray:
            return value if "int64" in inputs[name] else value.astype(np.int32)

        feed = {}
        if "input_ids" in inputs:
            feed["input_ids"] = cast("input_ids", ids)
        if "attention_mask" in inputs:
            feed["attention_mask"] = cast("attention_mask", mask)
        if "token_type_ids" in inputs:
            feed["token_type_ids"] = cast("token_type_ids", types)
        t0 = time.perf_counter()
        hidden = session.run([output], feed)[0]
        if hidden.ndim == 3:
            float_mask = mask[..., None].astype(hidden.dtype)
            pooled = np.sum(hidden * float_mask, axis=1) / np.maximum(np.sum(float_mask, axis=1), 1e-9)
        elif hidden.ndim == 2:
            pooled = hidden
        else:
            raise ValueError(f"unexpected MiniLM output rank: {hidden.ndim}")
        norm = np.linalg.norm(pooled, axis=1, keepdims=True)
        vectors.append((pooled / np.maximum(norm, 1e-12)).astype(np.float32))
        forward_seconds += time.perf_counter() - t0
    x = np.concatenate(vectors, axis=0)
    if x.shape != (len(texts), 384):
        raise ValueError(f"unexpected R19 embedding matrix shape {x.shape}")
    return x, {"tokenization_seconds": token_seconds, "forward_pooling_seconds": forward_seconds}


def sparse_model(seed: int, c: float) -> Pipeline:
    features = FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), lowercase=True, sublinear_tf=True)),
    ])
    return Pipeline([("features", features),
                     ("classifier", LogisticRegression(C=c, solver="lbfgs", max_iter=1000,
                                                        random_state=seed))])


def rule_label(text: str) -> str | None:
    """Source-informed broad phrase features, frozen independently of R19 training."""
    t = text.lower()
    matches: list[str] = []
    patterns = {
        "I": (r"\bmember\b", r"\bindividual\b", r"\binstantiat", r"\bcase\b", r"\binstances\b", r"\bexemplar\b", r"\bextension\b"),
        "D": (r"\bnarrower\b", r"\btaxonomic\b", r"\brefines?\b", r"\bsubordinate\b", r"\binherits?\b", r"\bmore specific\b", r"\bhierarchy\b", r"\bspecializ", r"\bsubsumed\b", r"\bmore general\b"),
        "S": (r"\bschema\b", r"\bfield\b", r"\bpropert", r"\battribute\b", r"\bslot\b", r"\bstructure\b"),
        "C": (r"\badmits?\b", r"\brestricts?\b", r"\bvalue-type\b", r"\baccepts?\b", r"\bdomain\b", r"\brequires?\b", r"\bpermits?\b", r"\bconstrains?\b", r"\blimits?\b"),
        "F": (r"\bcontent\b", r"\bpayload\b", r"\bpopulated\b", r"\bassigned item\b", r"\btakes?\b.*\bvalue\b", r"\boccupied by filler\b", r"\bholds? filler\b", r"\bcontains the assigned\b"),
        "V": (r"\binterpreted\b", r"\blens\b", r"\bviewing\b", r"\bstandpoint\b", r"\bperspective\b", r"\bviewpoint\b", r"\bviewed\b", r"\bframe\b"),
        "=": (r"\bsame referent\b", r"\bprecisely the entity\b", r"\bco-referr", r"\bsame individual\b", r"\bsingle shared object\b", r"\banother designation\b", r"\bsingle referential identity\b", r"\btwo names for one entity\b"),
        "#": (r"\bseparate referent", r"\bnot coreferential\b", r"\bdifferent entity\b", r"\bdistinct individual", r"\bother than\b", r"\bdoes not denote the same entity\b", r"\bseparate objects\b", r"\bdistinct in identity\b"),
    }
    import re
    for label, cues in patterns.items():
        if any(re.search(cue, t) for cue in cues):
            matches.append(label)
    return matches[0] if len(matches) == 1 else None


def decode_graph(graph: dict) -> dict:
    return {node: [(edge[0], bool(edge[1]), edge[2]) for edge in edges]
            for node, edges in graph.items()}


def compile_graph(statements: list[dict], labels: list[str | None]) -> dict:
    graph: dict[str, list[tuple[str, bool, str]]] = {}
    for row, label in zip(statements, labels):
        if label not in LABELS:
            continue
        source, target = row["source"], row["target"]
        graph.setdefault(source, []).append((label, False, target))
        graph.setdefault(target, []).append((label, True, source))
    return graph


def target_candidate(graph: dict, origins: dict, target: str) -> bool:
    accepted = propagate(graph, origins)
    return any(row["suggestion_class"] == "Double Elaboration" and row["concept"] == target
               for row in propose_collisions(accepted))


def score_labels(gold: list[str], predicted: list[str | None]) -> dict:
    p, r, f, _ = precision_recall_fscore_support(gold, predicted, labels=LABELS,
                                                 average="micro", zero_division=0)
    macro = f1_score(gold, predicted, labels=LABELS, average="macro", zero_division=0)
    return {"accuracy": accuracy_score(gold, predicted), "micro_precision": p,
            "micro_recall": r, "micro_f1": f, "macro_f1": macro}


def run_queries(queries: list[dict], predictions_by_query: dict[str, dict[str, list[str | None]]]) -> tuple[list[dict], dict]:
    rows: list[dict] = []
    times: dict[str, float] = {}
    for query in queries:
        methods = predictions_by_query[query["query_id"]]
        result = {"query_id": query["query_id"], "graph_seed": query["graph_seed"],
                  "class": query["class"], "prefix_d": query["prefix_d"],
                  "suffix_d": query["suffix_d"], "gold": query["gold"], "target": query["target"],
                  "fact_gold": {r["fact_id"]: r["label"] for r in query["statements"]},
                  "fact_predictions": {}, "target_predictions": {}}
        for key, labels in methods.items():
            if key == "O":
                continue
            t0 = time.perf_counter()
            predicted_graph = compile_graph(query["statements"], labels)
            answer = target_candidate(predicted_graph, query["origins"], query["target"])
            times[key] = times.get(key, 0.0) + time.perf_counter() - t0
            result["fact_predictions"][key] = {r["fact_id"]: label for r, label in zip(query["statements"], labels)}
            result["target_predictions"][key] = {"predicted": answer, "correct": answer == query["gold"]}
        t0 = time.perf_counter()
        gold_answer = target_candidate(decode_graph(query["graph"]), query["origins"], query["target"])
        times["O"] = times.get("O", 0.0) + time.perf_counter() - t0
        result["target_predictions"]["O"] = {"predicted": gold_answer, "correct": gold_answer == query["gold"]}
        result["fact_predictions"]["O"] = result["fact_gold"]
        rows.append(result)
    return rows, times


def aggregate(split: str, queries: list[dict], rows: list[dict], relation_gold: list[str], relation_pred: dict,
              head_meta: list[dict], stage_times: dict, exec_times: dict) -> dict:
    methods = ["A", "O", *[f"F_{s}" for s in MODEL_SEEDS], *[f"B_{s}" for s in MODEL_SEEDS]]
    relation_metrics = {}
    for method in methods:
        labels = relation_pred[method]
        relation_metrics[method] = score_labels(relation_gold, labels)
    target_acc = {method: sum(row["target_predictions"][method]["correct"] for row in rows) / len(rows)
                  for method in methods}
    exact_graph = {}
    for method in methods:
        exact_graph[method] = sum(
            row["fact_predictions"][method] == row["fact_gold"] for row in rows
        ) / len(rows)
    b_seed_acc = [target_acc[f"B_{s}"] for s in MODEL_SEEDS]
    candidate_gate = (all(relation_metrics[f"B_{s}"]["micro_f1"] >= .90 and
                          relation_metrics[f"B_{s}"]["macro_f1"] >= .85 and
                          target_acc[f"B_{s}"] >= .85 and
                          next(item for item in head_meta if item["system"] == f"B_{s}")["converged"]
                          for s in MODEL_SEEDS) and target_acc["O"] == 1.0)
    decision = ("PASS_R19_VALIDATION_ADEQUACY" if candidate_gate else "FAIL_R19_VALIDATION_ADEQUACY") if split == "validation" else "TEST_H1_METRICS_RECORDED_PENDING_AUDIT"
    return {"protocol": "R19 FAUSTUS MiniLM H1", "split": split, "decision": decision,
            "n_queries": len(rows), "n_relation_items": len(relation_gold),
            "relation_metrics": relation_metrics, "target_accuracy": target_acc,
            "exact_graph_accuracy": exact_graph,
            "b_mean_target_accuracy": float(np.mean(b_seed_acc)),
            "target_accuracy_by_class": {cls: {m: sum(r["target_predictions"][m]["correct"] for r in rows if r["class"] == cls) / sum(r["class"] == cls for r in rows) for m in methods} for cls in ("positive", "N1_near_miss", "N2_disjoint")},
            "head_fits": head_meta, "candidate_adequacy_gate": candidate_gate if split == "validation" else None,
            "stage_times_seconds": stage_times, "executor_complete_path_seconds": exec_times,
            "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "hardware": {"platform": platform.platform(), "machine": platform.machine(),
                         "logical_cpu_count": os.cpu_count()},
            "runtime_versions": {"python": sys.version, "numpy": np.__version__,
                                 "scikit_learn": sklearn.__version__, "onnxruntime": ort.__version__}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=("validation", "test"), required=True)
    ap.add_argument("--input-dir", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--validation-gate", type=Path)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    data_manifest_path = args.input_dir / "data_manifest.json"
    data_manifest = json.loads(data_manifest_path.read_text())
    expected = {"generator_sha256": sha(GENERATOR), "template_manifest_sha256": sha(TEMPLATE),
                "model_manifest_sha256": sha(MODEL_MANIFEST),
                "task_source_sha256": sha(TASK_SOURCE), "engine_source_sha256": sha(ENGINE_SOURCE)}
    if any(data_manifest.get(k) != v for k, v in expected.items()):
        raise ValueError("R19 input provenance mismatch")
    if args.split == "validation":
        if data_manifest.get("test_generated") is not False:
            raise ValueError("validation run must not see test inputs")
        eval_path = args.input_dir / "validation_queries.jsonl"
        relation_path = None
        relation_rows = [r for r in read_rows(args.input_dir / "train_validation.jsonl")
                         if r["split"] == "validation"]
    else:
        if not args.validation_gate or not args.validation_gate.exists():
            raise ValueError("test run requires a passing independent validation gate")
        gate = json.loads(args.validation_gate.read_text())
        if gate.get("decision") != "PASS_R19_VALIDATION_ADEQUACY" or gate.get("independent_audit") != "PASS":
            raise ValueError("R19 validation gate has not passed independent audit")
        if data_manifest.get("test_generated") is not True:
            raise ValueError("R19 test data were not generated after validation gate")
        if data_manifest.get("validation_gate_sha256") != sha(args.validation_gate):
            raise ValueError("R19 test inputs are not bound to the supplied validation gate")
        eval_path = args.input_dir / "test_queries.jsonl"
        relation_path = args.input_dir / "test_relation_rows.jsonl"
        if sha(relation_path) != data_manifest.get("test_relation_rows_sha256"):
            raise ValueError("R19 standalone test relation input hash mismatch")
        relation_rows = read_rows(relation_path)
    train_path = args.input_dir / "train_validation.jsonl"
    if sha(train_path) != data_manifest.get("train_validation_sha256") or sha(eval_path) != data_manifest.get(f"{args.split}_queries_sha256"):
        raise ValueError("R19 input hash mismatch")
    supervised = read_rows(train_path)
    train = [r for r in supervised if r["split"] == "train"]
    dev = [r for r in supervised if r["split"] == "validation"]
    queries = read_rows(eval_path)
    if not queries:
        raise ValueError("R19 evaluation query split is empty")
    eval_statements = [s for q in queries for s in q["statements"]]
    eval_texts = [r["text"] for r in eval_statements]
    relation_eval_texts = [r["text"] for r in relation_rows]
    asset_load_start = time.perf_counter()
    tokenizer, session, model_doc = load_model(args.model_dir)
    model_asset_load_seconds = time.perf_counter() - asset_load_start
    t0 = time.perf_counter()
    x_train, train_cost = encode_texts([r["text"] for r in train], tokenizer, session)
    x_dev, dev_cost = encode_texts([r["text"] for r in dev], tokenizer, session)
    x_eval, eval_cost = encode_texts(eval_texts, tokenizer, session)
    if args.split == "validation":
        x_relation_eval = x_dev
        relation_cost = {"tokenization_seconds": 0.0, "forward_pooling_seconds": 0.0}
    else:
        x_relation_eval, relation_cost = encode_texts(relation_eval_texts, tokenizer, session)
    stage_times = {"embedding_train_seconds": train_cost["tokenization_seconds"] + train_cost["forward_pooling_seconds"],
                   "embedding_validation_seconds": dev_cost["tokenization_seconds"] + dev_cost["forward_pooling_seconds"],
                   "embedding_evaluation_seconds": eval_cost["tokenization_seconds"] + eval_cost["forward_pooling_seconds"],
                   "train_tokenization_seconds": train_cost["tokenization_seconds"],
                   "train_forward_pooling_seconds": train_cost["forward_pooling_seconds"],
                   "validation_tokenization_seconds": dev_cost["tokenization_seconds"],
                   "validation_forward_pooling_seconds": dev_cost["forward_pooling_seconds"],
                   "evaluation_tokenization_seconds": eval_cost["tokenization_seconds"],
                   "evaluation_forward_pooling_seconds": eval_cost["forward_pooling_seconds"],
                   "relation_evaluation_tokenization_seconds": relation_cost["tokenization_seconds"],
                   "relation_evaluation_forward_pooling_seconds": relation_cost["forward_pooling_seconds"],
                   "model_asset_load_seconds": model_asset_load_seconds,
                   "candidate_fit_predict_seconds": 0.0}
    stage_times["all_feature_extraction_seconds"] = time.perf_counter() - t0
    np.savez_compressed(args.output_dir / "features.npz", train_embeddings=x_train,
                        validation_embeddings=x_dev, evaluation_embeddings=x_eval,
                        relation_evaluation_embeddings=x_relation_eval)

    gold_train = [r["label"] for r in train]
    gold_dev = [r["label"] for r in dev]
    relation_gold = [r["label"] for r in relation_rows]
    relation_pred: dict[str, list[str | None]] = {
        "A": [rule_label(r["text"]) for r in relation_rows],
        "O": [r["label"] for r in relation_rows],
    }
    for s in MODEL_SEEDS:
        relation_pred[f"F_{s}"] = []
        relation_pred[f"B_{s}"] = []
    train_text, dev_text = [r["text"] for r in train], [r["text"] for r in dev]
    head_meta = []
    model_arrays: dict[str, np.ndarray] = {}
    tfidf_vocabularies = None
    prediction_by_query = {q["query_id"]: {"A": [], "O": []} for q in queries}
    for query in queries:
        prediction_by_query[query["query_id"]]["A"] = [rule_label(r["text"]) for r in query["statements"]]
        prediction_by_query[query["query_id"]]["O"] = [r["label"] for r in query["statements"]]
    for seed in MODEL_SEEDS:
        for family, name in (("B", f"B_{seed}"), ("F", f"F_{seed}")):
            t0 = time.perf_counter()
            best = None
            for c in C_VALUES:
                if family == "B":
                    model = LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)
                    model.fit(x_train, gold_train)
                    pred_dev = model.predict(x_dev)
                else:
                    model = sparse_model(seed, c)
                    model.fit(train_text, gold_train)
                    pred_dev = model.predict(dev_text)
                score = f1_score(gold_dev, pred_dev, labels=LABELS, average="macro", zero_division=0)
                if best is None or score > best[0] or (score == best[0] and c < best[1]):
                    best = (score, c)
            if family == "B":
                model = LogisticRegression(C=best[1], solver="lbfgs", max_iter=1000, random_state=seed)
                model.fit(x_train, gold_train)
                pred_eval = model.predict(x_eval).tolist()
                pred_relation = model.predict(x_relation_eval).tolist()
                converged = int(model.n_iter_.max()) < 1000
                n_iter = int(model.n_iter_.max())
                model_arrays[f"{name}_coef"] = model.coef_
                model_arrays[f"{name}_intercept"] = model.intercept_
                model_arrays[f"{name}_classes"] = np.asarray(model.classes_, dtype="U")
            else:
                model = sparse_model(seed, best[1])
                model.fit(train_text, gold_train)
                pred_eval = model.predict(eval_texts).tolist()
                pred_relation = model.predict(relation_eval_texts).tolist()
                converged = int(model.named_steps["classifier"].n_iter_.max()) < 1000
                n_iter = int(model.named_steps["classifier"].n_iter_.max())
                classifier = model.named_steps["classifier"]
                model_arrays[f"{name}_coef"] = classifier.coef_
                model_arrays[f"{name}_intercept"] = classifier.intercept_
                model_arrays[f"{name}_classes"] = np.asarray(classifier.classes_, dtype="U")
                if tfidf_vocabularies is None:
                    tfidf_vocabularies = {
                        branch: {token: index for token, index in transformer.vocabulary_.items()}
                        for branch, transformer in model.named_steps["features"].transformer_list
                    }
            stage_times["candidate_fit_predict_seconds"] += time.perf_counter() - t0
            head_meta.append({"system": name, "seed": seed, "selected_C": best[1],
                              "validation_macro_f1": best[0], "converged": converged,
                              "n_iter": n_iter, "train_rows": len(train), "validation_rows": len(dev)})
            relation_pred[name] = pred_relation
            offset = 0
            for query in queries:
                count = len(query["statements"])
                prediction_by_query[query["query_id"]][name] = pred_eval[offset:offset + count]
                offset += count

    np.savez_compressed(args.output_dir / "fitted_coefficients.npz", **model_arrays)
    (args.output_dir / "tfidf_vocabularies.json").write_text(
        json.dumps(tfidf_vocabularies or {}, sort_keys=True) + "\n")

    rows, exec_times = run_queries(queries, prediction_by_query)
    metrics = aggregate(args.split, queries, rows, relation_gold, relation_pred,
                        head_meta, stage_times, exec_times)
    model_sizes = {key: int(value.nbytes) for key, value in model_arrays.items()}
    metrics["saved_artifacts"] = {
        "miniLM_pinned_asset_bytes": sum(asset["size_bytes"] for asset in model_doc["artifacts"]),
        "feature_archive_bytes": (args.output_dir / "features.npz").stat().st_size,
        "fitted_coefficients_archive_bytes": (args.output_dir / "fitted_coefficients.npz").stat().st_size,
        "tfidf_vocabularies_bytes": (args.output_dir / "tfidf_vocabularies.json").stat().st_size,
        "parameter_arrays_bytes": model_sizes,
        "parameter_array_total_bytes": sum(model_sizes.values()),
    }
    metrics.update({"data_manifest_sha256": sha(data_manifest_path),
                    "train_validation_sha256": sha(train_path),
                    "evaluation_input_sha256": sha(eval_path),
                    "relation_evaluation_input_sha256": sha(relation_path) if relation_path else sha(train_path),
                    "template_manifest_sha256": sha(TEMPLATE),
                    "model_manifest_sha256": sha(MODEL_MANIFEST),
                    "code_sha256": {"generator": sha(GENERATOR), "runner": sha(RUNNER),
                                    "verifier": sha(VERIFIER), "task_source": sha(TASK_SOURCE),
                                    "engine_source": sha(ENGINE_SOURCE)}})
    relation_output = []
    for i, item in enumerate(relation_rows):
        relation_output.append({"row_id": item["row_id"], "label": item["label"],
                                "family": item["family"], "text": item["text"],
                                "predictions": {method: preds[i] for method, preds in relation_pred.items()}})
    (args.output_dir / "relation_predictions.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in relation_output))
    (args.output_dir / "predictions.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    metrics["saved_artifacts"]["query_predictions_bytes"] = (args.output_dir / "predictions.jsonl").stat().st_size
    metrics["saved_artifacts"]["relation_predictions_bytes"] = (args.output_dir / "relation_predictions.jsonl").stat().st_size
    (args.output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"split": args.split, "decision": metrics["decision"],
                      "candidate_gate": metrics["candidate_adequacy_gate"],
                      "target_accuracy": metrics["target_accuracy"],
                      "relation_metrics": metrics["relation_metrics"],
                      "stage_times_seconds": stage_times,
                      "n_queries": metrics["n_queries"],
                      "n_relation_items": metrics["n_relation_items"]}, indent=2))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
