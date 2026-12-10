#!/usr/bin/env python3
"""Independent R19 replay, relation audit, executor check and H1 decision."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import resource
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import onnxruntime as ort
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import FeatureUnion, Pipeline
from tokenizers import Tokenizer
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/faustus_minimal"))
import relation_task_v2 as source_task  # noqa: E402

PLAN = ROOT / "experiments/faustus_r19/template_manifest_v1.json"
REGISTERED_PLAN = ROOT / "research/R19_FAUSTUS_MINILM_H1_PLAN.md"
AMENDMENT = ROOT / "research/R19_PRE_DATA_AMENDMENT.md"
MODEL_MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
GENERATOR = ROOT / "experiments/faustus_r19/generate_data.py"
RUNNER = ROOT / "experiments/faustus_r19/run_candidate.py"
VERIFIER = Path(__file__).resolve()
TASK_SOURCE = ROOT / "experiments/faustus_minimal/relation_task_v2.py"
ENGINE_SOURCE = ROOT / "experiments/faustus_minimal/marker_states.py"
LABELS = ("I", "D", "S", "C", "F", "V", "=", "#")
CLASSES = ("positive", "N1_near_miss", "N2_disjoint")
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


def feature_replay(texts: list[str], model_dir: Path) -> np.ndarray:
    """Rebuild mean pooled MiniLM vectors without calling the experiment runner."""
    spec = json.loads(MODEL_MANIFEST.read_text())
    for asset in spec["artifacts"]:
        local = model_dir / asset["path"]
        if local.stat().st_size != asset["size_bytes"] or sha(local) != asset["sha256"]:
            raise ValueError(f"MiniLM asset digest mismatch: {asset['path']}")
    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    opts.inter_op_num_threads = 1
    opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(str(model_dir / "onnx/model_quint8_avx2.onnx"),
                                   sess_options=opts, providers=["CPUExecutionProvider"])
    input_specs = {x.name: x.type for x in session.get_inputs()}
    output_name = session.get_outputs()[0].name
    vectors = []
    for start in range(0, len(texts), 32):
        encodings = tokenizer.encode_batch(texts[start:start + 32])
        width = max(map(lambda x: len(x.ids), encodings))
        ids = np.zeros((len(encodings), width), np.int64)
        mask = np.zeros_like(ids)
        type_ids = np.zeros_like(ids)
        for row, enc in enumerate(encodings):
            n = len(enc.ids)
            ids[row, :n] = enc.ids
            mask[row, :n] = enc.attention_mask
            type_ids[row, :n] = enc.type_ids

        def cast(name, value):
            return value if "int64" in input_specs[name] else value.astype(np.int32)

        feed = {}
        if "input_ids" in input_specs:
            feed["input_ids"] = cast("input_ids", ids)
        if "attention_mask" in input_specs:
            feed["attention_mask"] = cast("attention_mask", mask)
        if "token_type_ids" in input_specs:
            feed["token_type_ids"] = cast("token_type_ids", type_ids)
        hidden = session.run([output_name], feed)[0]
        if hidden.ndim == 3:
            weighted_mask = mask[..., None].astype(hidden.dtype)
            pooled = (hidden * weighted_mask).sum(axis=1) / np.maximum(weighted_mask.sum(axis=1), 1e-9)
        elif hidden.ndim == 2:
            pooled = hidden
        else:
            raise ValueError(f"unexpected vector output rank: {hidden.ndim}")
        denom = np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)
        vectors.append((pooled / denom).astype(np.float32))
    result = np.concatenate(vectors, axis=0)
    if result.shape != (len(texts), 384):
        raise ValueError(f"unexpected replay embedding shape: {result.shape}")
    return result


def sparse_model(seed: int, c: float) -> Pipeline:
    return Pipeline([
        ("features", FeatureUnion([
            ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True,
                                      sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), lowercase=True,
                                      sublinear_tf=True)),
        ])),
        ("classifier", LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)),
    ])


def rule_prediction(text: str) -> str | None:
    text = text.lower()
    grammar = {
        "I": [r"\bmember\b", r"\bindividual\b", r"\binstantiat", r"\bcase\b", r"\binstances\b", r"\bexemplar\b", r"\bextension\b"],
        "D": [r"\bnarrower\b", r"\btaxonomic\b", r"\brefines?\b", r"\bsubordinate\b", r"\binherits?\b", r"\bmore specific\b", r"\bhierarchy\b", r"\bspecializ", r"\bsubsumed\b", r"\bmore general\b"],
        "S": [r"\bschema\b", r"\bfield\b", r"\bpropert", r"\battribute\b", r"\bslot\b", r"\bstructure\b"],
        "C": [r"\badmits?\b", r"\brestricts?\b", r"\bvalue-type\b", r"\baccepts?\b", r"\bdomain\b", r"\brequires?\b", r"\bpermits?\b", r"\bconstrains?\b", r"\blimits?\b"],
        "F": [r"\bcontent\b", r"\bpayload\b", r"\bpopulated\b", r"\bassigned item\b", r"\btakes?\b.*\bvalue\b", r"\boccupied by filler\b", r"\bholds? filler\b", r"\bcontains the assigned\b"],
        "V": [r"\binterpreted\b", r"\blens\b", r"\bviewing\b", r"\bstandpoint\b", r"\bperspective\b", r"\bviewpoint\b", r"\bviewed\b", r"\bframe\b"],
        "=": [r"\bsame referent\b", r"\bprecisely the entity\b", r"\bco-referr", r"\bsame individual\b", r"\bsingle shared object\b", r"\banother designation\b", r"\bsingle referential identity\b", r"\btwo names for one entity\b"],
        "#": [r"\bseparate referent", r"\bnot coreferential\b", r"\bdifferent entity\b", r"\bdistinct individual", r"\bother than\b", r"\bdoes not denote the same entity\b", r"\bseparate objects\b", r"\bdistinct in identity\b"],
    }
    found = [label for label, patterns in grammar.items()
             if any(re.search(pattern, text) for pattern in patterns)]
    return found[0] if len(found) == 1 else None


def decode_graph(raw: dict) -> dict:
    return {node: [(e[0], bool(e[1]), e[2]) for e in edges] for node, edges in raw.items()}


def graph_from_labels(statements: list[dict], labels: list[str | None]) -> dict:
    graph: dict[str, list[tuple[str, bool, str]]] = {}
    for fact, label in zip(statements, labels):
        if label not in LABELS:
            continue
        u, v = fact["source"], fact["target"]
        graph.setdefault(u, []).append((label, False, v))
        graph.setdefault(v, []).append((label, True, u))
    return graph


def elaboration_endpoints(graph: dict, origin: str) -> set[str]:
    """Direct Table-2 path matcher, separately written from the Figure-8 DFA."""
    found: set[str] = set()
    stack = [(origin, 0, frozenset((origin,)))]
    while stack:
        node, state, visited = stack.pop()
        if state == 3:
            found.add(node)
        for label, inverse, target in graph.get(node, ()):
            if target in visited:
                continue
            edge = (label, inverse)
            nxt = None
            if state == 0 and edge == ("I", False):
                nxt = 1
            elif state == 1 and edge == ("D", False):
                nxt = 1
            elif state == 1 and edge == ("S", False):
                nxt = 2
            elif state == 2 and edge == ("C", False):
                nxt = 3
            elif state == 3 and edge == ("D", False):
                nxt = 3
            if nxt is not None:
                stack.append((target, nxt, visited | {target}))
    return found


def direct_double_elaboration(graph: dict, origins: dict, target: str) -> bool:
    left, right = origins.values()
    a = elaboration_endpoints(graph, left)
    b = elaboration_endpoints(graph, right)
    shared = a & b
    return target in shared and len(shared) == 1


def label_stats(gold: list[str], pred: list[str | None]) -> dict:
    return {"accuracy": float(accuracy_score(gold, pred)),
            "micro_f1": float(f1_score(gold, pred, labels=LABELS, average="micro", zero_division=0)),
            "macro_f1": float(f1_score(gold, pred, labels=LABELS, average="macro", zero_division=0))}


def bootstrap_delta(rows: list[dict]) -> dict:
    buckets: dict[tuple[int, int, str, int, int], list[int]] = defaultdict(list)
    for row in rows:
        seed = int(row["query_id"].split("-s", 1)[1].split("-", 1)[0])
        for model_seed in MODEL_SEEDS:
            b = int(row["target_predictions"][f"B_{model_seed}"]["correct"])
            a = int(row["target_predictions"]["A"]["correct"])
            buckets[(model_seed, seed, row["class"], row["prefix_d"], row["suffix_d"])].append(b - a)
    graph_seeds = sorted({key[1] for key in buckets})
    rng = random.Random(20261205)
    draws = []
    for _ in range(10_000):
        selected_models = [rng.choice(MODEL_SEEDS) for _ in MODEL_SEEDS]
        sampled = []
        for model_seed in selected_models:
            selected_graphs = [rng.choice(graph_seeds) for _ in graph_seeds]
            for graph_seed in selected_graphs:
                for cls in CLASSES:
                    for prefix in range(3):
                        for suffix in range(3):
                            cell = buckets[(model_seed, graph_seed, cls, prefix, suffix)]
                            sampled.extend(rng.choice(cell) for _ in cell)
        draws.append(sum(sampled) / len(sampled))
    lo, hi = np.quantile(np.asarray(draws), [0.025, 0.975], method="linear")
    observed = np.mean([x for values in buckets.values() for x in values])
    return {"method": "hierarchical paired bootstrap: model seed > graph seed > class/path-depth cell examples",
            "replicates": 10_000, "seed": 20261205, "observed_B_minus_A": float(observed),
            "ci95": [float(lo), float(hi)], "test_graph_seeds": graph_seeds}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=("validation", "test"), required=True)
    ap.add_argument("--input-dir", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--validation-audit", type=Path)
    args = ap.parse_args()
    errors: list[str] = []
    manifest = json.loads((args.input_dir / "data_manifest.json").read_text())
    template_doc = json.loads(PLAN.read_text())
    metrics_path = args.run_dir / "metrics.json"
    predictions_path = args.run_dir / "predictions.jsonl"
    relation_predictions_path = args.run_dir / "relation_predictions.jsonl"
    features_path = args.run_dir / "features.npz"
    metrics = json.loads(metrics_path.read_text())
    train_path = args.input_dir / "train_validation.jsonl"
    query_path = args.input_dir / f"{args.split}_queries.jsonl"
    relation_path = args.input_dir / "test_relation_rows.jsonl" if args.split == "test" else train_path
    expected_hashes = {"train_validation_sha256": sha(train_path),
                       f"{args.split}_queries_sha256": sha(query_path),
                       "relation_evaluation_input_sha256": sha(relation_path),
                       "template_manifest_sha256": sha(PLAN),
                       "model_manifest_sha256": sha(MODEL_MANIFEST),
                       "data_manifest_sha256": sha(args.input_dir / "data_manifest.json")}
    if metrics.get("split") != args.split:
        errors.append("runner split mismatch")
    for field, value in expected_hashes.items():
        actual_key = {"train_validation_sha256": "train_validation_sha256",
                      f"{args.split}_queries_sha256": "evaluation_input_sha256",
                      "relation_evaluation_input_sha256": "relation_evaluation_input_sha256",
                      "template_manifest_sha256": "template_manifest_sha256",
                      "model_manifest_sha256": "model_manifest_sha256",
                      "data_manifest_sha256": "data_manifest_sha256"}[field]
        if metrics.get(actual_key) != value:
            errors.append(f"metric provenance mismatch: {actual_key}")
    code_hashes = {"generator": sha(GENERATOR), "runner": sha(RUNNER),
                   "verifier": sha(VERIFIER), "task_source": sha(TASK_SOURCE),
                   "engine_source": sha(ENGINE_SOURCE)}
    if metrics.get("code_sha256") != code_hashes:
        errors.append("runner source-code hash mismatch")
    if manifest.get("generator_sha256") != code_hashes["generator"] or \
            manifest.get("task_source_sha256") != code_hashes["task_source"] or \
            manifest.get("engine_source_sha256") != code_hashes["engine_source"]:
        errors.append("generated input source-code hash mismatch")
    if args.split == "test" and manifest.get("test_generated") is not True:
        errors.append("test split was not opened through the validation gate")
    if args.split == "test" and (not args.validation_audit or not args.validation_audit.exists()):
        errors.append("test verifier requires the validation audit artifact")
    if args.split == "validation" and manifest.get("test_generated") is not False:
        errors.append("test data should not exist during validation audit")
    if args.split == "validation" and (args.input_dir / "test_queries.jsonl").exists():
        errors.append("test query file exists before validation gate")
    if args.split == "validation" and (args.input_dir / "test_relation_rows.jsonl").exists():
        errors.append("standalone test relation file exists before validation gate")
    if (manifest.get("train_validation_sha256") != sha(train_path) or
            manifest.get(f"{args.split}_queries_sha256") != sha(query_path)):
        errors.append("R19 data manifest does not match input bytes")
    if args.split == "test" and manifest.get("test_relation_rows_sha256") != sha(relation_path):
        errors.append("R19 standalone relation inputs do not match data manifest")
    if template_doc.get("plan_sha256") != sha(REGISTERED_PLAN) or template_doc.get("amendment_sha256") != sha(AMENDMENT):
        errors.append("R19 template registry is not bound to the committed plan/amendment")
    if args.split == "test":
        if not args.validation_audit or not args.validation_audit.exists():
            errors.append("test audit missing validation gate report")
        else:
            vg = json.loads(args.validation_audit.read_text())
            if vg.get("decision") != "PASS_R19_VALIDATION_ADEQUACY" or vg.get("independent_audit") != "PASS":
                errors.append("validation audit did not pass the frozen gate")
            if manifest.get("validation_audit_sha256") != sha(args.validation_audit):
                errors.append("test inputs are not bound to supplied validation audit")

    training = read_rows(train_path)
    train = [r for r in training if r["split"] == "train"]
    dev = [r for r in training if r["split"] == "validation"]
    relation_rows = dev if args.split == "validation" else read_rows(relation_path)
    if len(relation_rows) != 800:
        errors.append("expected 800 all-label relation evaluation items")
    if any(sum(row["label"] == label for row in relation_rows) != 100 for label in LABELS):
        errors.append("standalone relation evaluation label counts are not balanced")
    if any(row["family"] != (6 if args.split == "validation" else 7) for row in relation_rows):
        errors.append("relation evaluation statements use the wrong template family")
    queries = read_rows(query_path)
    if len(train) != 1600 or len(dev) != 800:
        errors.append("unexpected train/validation relation-row count")
    templates = template_doc["templates"]
    all_entities: dict[str, str] = {}
    for row in training:
        if row["label"] not in LABELS:
            errors.append("unknown supervised primitive link label")
            continue
        if row["split"] not in ("train", "validation"):
            errors.append("unknown supervised relation split")
        if ((row["split"] == "validation" and row["family"] != 6) or
                (row["split"] == "train" and row["family"] not in range(6))):
            errors.append("supervised relation statement uses a template from the wrong split")
        template = templates[row["label"]][row["family"]]
        before_a, rest = template.split("{a}")
        between, after_b = rest.split("{b}")
        expression = re.escape(before_a) + r"(?P<a>.*?)" + re.escape(between) + r"(?P<b>.*?)" + re.escape(after_b)
        match = re.fullmatch(expression, row["text"])
        if not match:
            errors.append(f"supervised text does not match frozen template {row['row_id']}")
        else:
            expected_prefix = f"term_{row['split']}_"
            if not match.group("a").startswith(expected_prefix) or not match.group("b").startswith(expected_prefix):
                errors.append(f"entity namespace/split mismatch {row['row_id']}")
        for entity in re.findall(r"term_[a-z]+_\d+_(?:source|target)", row["text"]):
            owner = all_entities.setdefault(entity, row["split"])
            if owner != row["split"]:
                errors.append("entity token crosses relation split")
                break
    seed_query_counts = defaultdict(int)
    gold_flat: list[str] = []
    eval_flat = [fact for query in queries for fact in query["statements"]]
    for query in queries:
        seed_query_counts[query["graph_seed"]] += 1
        if query["class"] not in CLASSES:
            errors.append("unknown query class")
        if query["gold"] != (query["class"] == "positive"):
            errors.append("query class/gold mismatch")
        facts = query["statements"]
        expected_facts = set()
        for src, edges in query["graph"].items():
            for label, inverse, dst in edges:
                expected_facts.add((dst, label, src) if inverse else (src, label, dst))
        actual_facts = {(f["source"], f["label"], f["target"]) for f in facts}
        if expected_facts != actual_facts:
            errors.append(f"graph-to-text fact mismatch {query['query_id']}")
        for fact in facts:
            if fact["text"] != templates[fact["label"]][7].format(a=fact["source"], b=fact["target"]):
                errors.append(f"evaluation statement template mismatch {query['query_id']}")
        direct_gold = direct_double_elaboration(decode_graph(query["graph"]), query["origins"], query["target"])
        if direct_gold != query["gold"] or source_task.independent_label(
                decode_graph(query["graph"]), query["origins"], query["target"]) != query["gold"]:
            errors.append(f"gold path oracle mismatch {query['query_id']}")
        gold_flat.extend(f["label"] for f in facts)
    expected_seeds = (591, 592, 593) if args.split == "validation" else (601, 602, 603, 604, 605)
    expected_per_seed = 135 if args.split == "validation" else 270
    if sorted(seed_query_counts) != list(expected_seeds) or any(seed_query_counts[s] != expected_per_seed for s in expected_seeds):
        errors.append("R19 query seed/cell counts do not match the frozen protocol")
    if args.split == "test":
        relation_ids = [row["row_id"] for row in relation_rows]
        if len(set(relation_ids)) != 800:
            errors.append("standalone relation evaluation IDs are not unique")
        for row in relation_rows:
            expected_text = templates[row["label"]][7].format(a=row["source"], b=row["target"])
            if row["text"] != expected_text or not row["source"].startswith("term_testrel_") or not row["target"].startswith("term_testrel_"):
                errors.append(f"standalone relation item violates its frozen test template: {row['row_id']}")

    prediction_rows = read_rows(predictions_path)
    pred_by_id = {r["query_id"]: r for r in prediction_rows}
    if len(pred_by_id) != len(prediction_rows) or set(pred_by_id) != {q["query_id"] for q in queries}:
        errors.append("prediction query identifiers mismatch/duplicate")
    query_by_id = {q["query_id"]: q for q in queries}
    for saved_row in prediction_rows:
        source = query_by_id.get(saved_row.get("query_id"))
        if source is None or any(saved_row.get(key) != source.get(key)
                                 for key in ("graph_seed", "class", "prefix_d", "suffix_d", "gold", "target")):
            errors.append(f"saved query metadata mismatch: {saved_row.get('query_id')}")
            break

    flat_train_text = [r["text"] for r in train]
    flat_dev_text = [r["text"] for r in dev]
    flat_eval_text = [r["text"] for r in eval_flat]
    relation_texts = [r["text"] for r in relation_rows]
    replay_train = feature_replay(flat_train_text, args.model_dir)
    replay_dev = feature_replay(flat_dev_text, args.model_dir)
    replay_eval = feature_replay(flat_eval_text, args.model_dir)
    replay_relation = replay_dev if args.split == "validation" else feature_replay(relation_texts, args.model_dir)
    with np.load(features_path, allow_pickle=False) as archive:
        x_train = archive["train_embeddings"]
        x_dev = archive["validation_embeddings"]
        x_eval = archive["evaluation_embeddings"]
        x_relation = archive["relation_evaluation_embeddings"]
    if not np.allclose(x_train, replay_train, rtol=1e-5, atol=1e-6):
        errors.append("train embedding replay mismatch")
    if not np.allclose(x_dev, replay_dev, rtol=1e-5, atol=1e-6):
        errors.append("validation embedding replay mismatch")
    if not np.allclose(x_eval, replay_eval, rtol=1e-5, atol=1e-6):
        errors.append("evaluation embedding replay mismatch")
    if not np.allclose(x_relation, replay_relation, rtol=1e-5, atol=1e-6):
        errors.append("standalone relation embedding replay mismatch")

    y_train = [r["label"] for r in train]
    y_dev = [r["label"] for r in dev]
    refit_predictions: dict[str, list[str]] = {}
    refit_relation_predictions: dict[str, list[str]] = {}
    refit_meta = []
    for seed in MODEL_SEEDS:
        selected = {}
        for system in ("B", "F"):
            best = None
            for c in C_VALUES:
                if system == "B":
                    model = LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)
                    model.fit(x_train, y_train)
                    val_pred = model.predict(x_dev)
                else:
                    model = sparse_model(seed, c)
                    model.fit(flat_train_text, y_train)
                    val_pred = model.predict(flat_dev_text)
                score = f1_score(y_dev, val_pred, labels=LABELS, average="macro", zero_division=0)
                if best is None or score > best[0] or (score == best[0] and c < best[1]):
                    best = (score, c)
            selected[system] = best
            if system == "B":
                model = LogisticRegression(C=best[1], solver="lbfgs", max_iter=1000, random_state=seed)
                model.fit(x_train, y_train)
                pred = model.predict(x_eval).tolist()
                relation_pred = model.predict(x_relation).tolist()
                converged = int(model.n_iter_.max()) < 1000
                n_iter = int(model.n_iter_.max())
            else:
                model = sparse_model(seed, best[1])
                model.fit(flat_train_text, y_train)
                pred = model.predict(flat_eval_text).tolist()
                relation_pred = model.predict(relation_texts).tolist()
                converged = int(model.named_steps["classifier"].n_iter_.max()) < 1000
                n_iter = int(model.named_steps["classifier"].n_iter_.max())
            key = f"{system}_{seed}"
            refit_predictions[key] = pred
            refit_relation_predictions[key] = relation_pred
            saved = next((h for h in metrics["head_fits"] if h["system"] == key), None)
            if not saved or selected[system][1] != saved["selected_C"] or converged != saved["converged"]:
                errors.append(f"independent refit selection/convergence mismatch {key}")
            refit_meta.append({"system": key, "selected_C": selected[system][1],
                               "validation_macro_f1": selected[system][0],
                               "converged": converged, "n_iter": n_iter})

    expected_edge = {"A": [rule_prediction(f["text"]) for f in eval_flat],
                     "O": [f["label"] for f in eval_flat], **refit_predictions}
    expected_relation = {"A": [rule_prediction(r["text"]) for r in relation_rows],
                         "O": [r["label"] for r in relation_rows], **refit_relation_predictions}
    saved_relation_rows = read_rows(relation_predictions_path)
    saved_relation_by_id = {r["row_id"]: r for r in saved_relation_rows}
    relation_mismatch_count = 0
    if len(saved_relation_by_id) != len(saved_relation_rows) or set(saved_relation_by_id) != {r["row_id"] for r in relation_rows}:
        errors.append("standalone relation prediction IDs mismatch/duplicate")
    relation_input_by_id = {r["row_id"]: r for r in relation_rows}
    for saved_row in saved_relation_rows:
        source = relation_input_by_id.get(saved_row.get("row_id"))
        if source is None or any(saved_row.get(key) != source.get(key)
                                 for key in ("label", "family", "text")):
            errors.append(f"saved standalone relation input mismatch: {saved_row.get('row_id')}")
            break
    relation_gold_for_metrics = [r["label"] for r in relation_rows]
    relation_metrics = {}
    for method, expected_labels in expected_relation.items():
        saved_labels = [saved_relation_by_id.get(r["row_id"], {}).get("predictions", {}).get(method)
                        for r in relation_rows]
        if expected_labels != saved_labels:
            relation_mismatch_count += sum(a != b for a, b in zip(expected_labels, saved_labels)) or 1
        relation_metrics[method] = label_stats(relation_gold_for_metrics, expected_labels)
    offset = 0
    per_method_correct: dict[str, list[int]] = defaultdict(list)
    mismatch_count = relation_mismatch_count
    for query in queries:
        saved = pred_by_id.get(query["query_id"])
        n = len(query["statements"])
        if not saved:
            offset += n
            continue
        for method, all_preds in expected_edge.items():
            labels = all_preds[offset:offset + n]
            saved_labels = [saved.get("fact_predictions", {}).get(method, {}).get(f["fact_id"])
                            for f in query["statements"]]
            if labels != saved_labels:
                mismatch_count += sum(a != b for a, b in zip(labels, saved_labels)) or 1
            graph = graph_from_labels(query["statements"], labels)
            answer = direct_double_elaboration(graph, query["origins"], query["target"])
            correct = answer == query["gold"]
            saved_answer = saved.get("target_predictions", {}).get(method, {})
            if saved_answer.get("predicted") != answer or saved_answer.get("correct") != correct:
                mismatch_count += 1
            per_method_correct[method].append(int(correct))
        graph_oracle_answer = direct_double_elaboration(decode_graph(query["graph"]), query["origins"], query["target"])
        if graph_oracle_answer != query["gold"]:
            mismatch_count += 1
        offset += n

    target_accuracy = {method: float(np.mean(vals)) for method, vals in per_method_correct.items() if vals}
    if target_accuracy != metrics.get("target_accuracy"):
        # exact dict floats should agree, but show mismatch instead of silently accepting it
        if set(target_accuracy) != set(metrics.get("target_accuracy", {})) or any(
                abs(target_accuracy[k] - metrics["target_accuracy"][k]) > 1e-12 for k in target_accuracy):
            errors.append("independently recomputed target accuracy differs from runner metrics")
    for method in relation_metrics:
        saved_metrics = metrics["relation_metrics"].get(method, {})
        if any(abs(relation_metrics[method][key] - saved_metrics.get(key, -1)) > 1e-12
               for key in relation_metrics[method]):
            errors.append(f"relation metric mismatch: {method}")
    if mismatch_count:
        errors.append(f"prediction/executor mismatches: {mismatch_count}")

    if args.split == "validation":
        gate = all(relation_metrics[f"B_{seed}"]["micro_f1"] >= .90 and
                   relation_metrics[f"B_{seed}"]["macro_f1"] >= .85 and
                   target_accuracy[f"B_{seed}"] >= .85 and
                   next(h for h in refit_meta if h["system"] == f"B_{seed}")["converged"]
                   for seed in MODEL_SEEDS) and target_accuracy.get("O") == 1.0
        decision = "PASS_R19_VALIDATION_ADEQUACY" if gate and not errors else "FAIL_R19_VALIDATION_ADEQUACY"
        analysis = {"candidate_adequacy_gate_recomputed": gate}
    else:
        ci = bootstrap_delta(prediction_rows)
        b_mean = float(np.mean([target_accuracy[f"B_{seed}"] for seed in MODEL_SEEDS]))
        a_acc = target_accuracy["A"]
        b_macro = float(np.mean([relation_metrics[f"B_{seed}"]["macro_f1"] for seed in MODEL_SEEDS]))
        a_macro = relation_metrics["A"]["macro_f1"]
        passed = (b_mean >= .85 and b_mean - a_acc >= .02 and ci["ci95"][0] > 0 and
                  b_macro > a_macro and target_accuracy["O"] == 1.0 and not errors)
        failed = b_mean < .85 or ci["ci95"][1] <= 0
        decision = "H1_PASS" if passed else ("H1_FAIL" if failed or errors else "H1_UNCERTAIN")
        analysis = {"b_mean_target_accuracy": b_mean, "a_target_accuracy": a_acc,
                    "b_minus_a": b_mean - a_acc, "b_mean_edge_macro_f1": b_macro,
                    "a_edge_macro_f1": a_macro, "bootstrap": ci,
                    "confirmatory_H1": decision}
    if metrics.get("decision") != ("TEST_H1_METRICS_RECORDED_PENDING_AUDIT" if args.split == "test" else decision):
        errors.append("runner decision state is inconsistent with protocol stage")
    # The audit decision must incorporate every provenance, replay, and metric
    # error, including errors found after the statistical decision was computed.
    if args.split == "validation":
        decision = "PASS_R19_VALIDATION_ADEQUACY" if gate and not errors else "FAIL_R19_VALIDATION_ADEQUACY"
    else:
        if errors:
            decision = "H1_UNCERTAIN"
    report = {"protocol": "R19 FAUSTUS MiniLM H1", "split": args.split,
              "decision": decision, "independent_audit": "PASS" if not errors else "FAIL",
              "errors": errors, "n_queries": len(queries), "n_facts": len(eval_flat),
              "n_relation_items": len(relation_rows),
              "prediction_mismatches": mismatch_count,
              "embedding_replay": {"train_rows": len(replay_train), "validation_rows": len(replay_dev),
                                   "evaluation_rows": len(replay_eval), "relation_rows": len(replay_relation),
                                   "rtol": 1e-5, "atol": 1e-6},
              "target_accuracy": target_accuracy, "relation_metrics": relation_metrics,
              "model_refit": refit_meta, "analysis": analysis,
              "provenance": {"data_manifest_sha256": sha(args.input_dir / "data_manifest.json"),
                             "train_validation_sha256": sha(train_path),
                             "evaluation_input_sha256": sha(query_path),
                             "relation_evaluation_input_sha256": sha(relation_path),
                             "metrics_sha256": sha(metrics_path),
                             "predictions_sha256": sha(predictions_path),
                             "relation_predictions_sha256": sha(relation_predictions_path),
                             "features_sha256": sha(features_path),
                             "template_manifest_sha256": sha(PLAN),
                             "model_manifest_sha256": sha(MODEL_MANIFEST),
                             "code_sha256": code_hashes},
              "claim_boundary": ["project-generated synthetic R19 task only",
                                 "partial Figure-8 recognizer and Table-3 proposer only",
                                 "H2/H3 not tested", "no complete efficiency result",
                                 "no historical-cause claim"],
              "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"split": args.split, "decision": decision,
                      "independent_audit": report["independent_audit"], "errors": errors,
                      "analysis": analysis}))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
