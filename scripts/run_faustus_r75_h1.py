#!/usr/bin/env python3
"""Run registered R75 H1 development or confirmation route comparisons.

The command is fail-closed: data archives must pass the independent corpus
verifier, the template registry must pass its human-review freeze gate, model
assets must match the immutable manifest, and outputs are never overwritten.
This runner does not generate corpus data.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import FeatureUnion, Pipeline
from threadpoolctl import threadpool_limits
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments/faustus_minimal"))
sys.path.insert(0, str(ROOT / "scripts"))

from experiments.faustus_r75.oracle import parse_query  # noqa: E402
from experiments.faustus_minimal.marker_states import propagate, propose_collisions  # noqa: E402
from verify_faustus_r75_template_registry import validate as validate_registry  # noqa: E402
from verify_faustus_r75_corpus import verify_archive  # noqa: E402
from audit_faustus_r75_parser_a_train_only_v2 import predict as predict_a  # noqa: E402

MODEL_MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
RUNNER = Path(__file__).resolve()
VERIFIER = ROOT / "scripts/verify_faustus_r75_corpus.py"
H1_VERIFIER = ROOT / "scripts/verify_faustus_r75_h1.py"
GENERATOR = ROOT / "scripts/generate_faustus_r75_data.py"
LOCK = ROOT / "experiments/faustus_r75/requirements-lock.txt"
PARSER_A = ROOT / "scripts/audit_faustus_r75_parser_a_train_only_v2.py"
MARKER_ENGINE = ROOT / "experiments/faustus_minimal/marker_states.py"
ORACLE = ROOT / "experiments/faustus_r75/oracle.py"
LABELS = ("I", "D", "S", "C", "F")
SEEDS = (7511, 7512, 7513)
C_VALUES = (0.1, 1.0, 10.0)
ID_RE = re.compile(r"(?<![A-Z0-9])[A-Z0-9]{10}(?![A-Z0-9])")
BOOTSTRAP_SEED = 7501
BOOTSTRAP_REPLICATES = 10000


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def marked_text(text: str) -> tuple[str, list[str]]:
    matches = list(ID_RE.finditer(text))
    ids = [match.group(0) for match in matches]
    if len(ids) != 2 or len(set(ids)) != 2:
        raise ValueError(f"each R75 fact must contain two distinct entity IDs: {text!r}")
    normalized = text
    for i in range(len(matches) - 1, -1, -1):
        normalized = normalized[:matches[i].start()] + f"entity{i}" + normalized[matches[i].end():]
    return normalized, ids


def load_training(inputs: list[dict[str, Any]], gold: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str], list[str], list[str], list[str], list[str]]:
    by_id = {row["row_id"]: row for row in gold}
    if len(by_id) != len(gold) or len(inputs) != len(gold):
        raise ValueError("train input/gold row counts or IDs are not one-to-one")
    examples, texts, labels, src_indices, tgt_indices, groups = [], [], [], [], [], []
    for item in inputs:
        truth = by_id.get(item["row_id"])
        if truth is None:
            raise ValueError(f"missing train gold row {item['row_id']}")
        normalized, ids = marked_text(item["text"])
        if truth["source_id"] not in ids or truth["target_id"] not in ids:
            raise ValueError(f"gold entity pair does not occur in input row {item['row_id']}")
        if truth["label"] not in LABELS:
            raise ValueError(f"unknown train label {truth['label']}")
        src_indices.append(str(ids.index(truth["source_id"])))
        tgt_indices.append(str(ids.index(truth["target_id"])))
        texts.append(normalized)
        labels.append(truth["label"])
        groups.append(truth["lineage_id"])
        examples.append({"row_id": item["row_id"], "text": item["text"], "label": truth["label"],
                         "source_id": truth["source_id"], "target_id": truth["target_id"],
                         "lineage_id": truth["lineage_id"], "normalized_text": normalized, "ids": ids})
    if set(groups) != {f"L{i:03d}" for i in range(1, 13)}:
        raise ValueError("training rows do not contain exactly the 12 registered training lineages")
    return examples, texts, labels, src_indices, tgt_indices, groups


def load_model(model_dir: Path) -> tuple[Tokenizer, ort.InferenceSession, dict[str, Any]]:
    manifest = json.loads(MODEL_MANIFEST.read_text())
    expected = {item["path"]: item for item in manifest["artifacts"]}
    required = ("tokenizer.json", "onnx/model_quint8_avx2.onnx")
    for relative in required:
        asset = expected.get(relative)
        path = model_dir / relative
        if asset is None or not path.is_file() or path.stat().st_size != asset["size_bytes"] or sha(path) != asset["sha256"]:
            raise ValueError(f"pinned R75 model asset missing or digest/size mismatch: {relative}")
    tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.enable_padding(direction="right", pad_id=0, pad_token="[PAD]", length=128)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(str(model_dir / "onnx/model_quint8_avx2.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    return tokenizer, session, manifest


def encode_one(text: str, tokenizer: Tokenizer, session: ort.InferenceSession) -> tuple[np.ndarray, dict[str, float]]:
    t0 = time.perf_counter()
    encoding = tokenizer.encode(text)
    token_seconds = time.perf_counter() - t0
    token_ids = np.asarray([encoding.ids], dtype=np.int64)
    mask = np.asarray([encoding.attention_mask], dtype=np.int64)
    types = np.asarray([encoding.type_ids], dtype=np.int64)
    input_types = {item.name: item.type for item in session.get_inputs()}
    candidates = {"input_ids": token_ids, "attention_mask": mask, "token_type_ids": types}
    feed = {name: value if "int64" in input_types[name] else value.astype(np.int32)
            for name, value in candidates.items() if name in input_types}
    t0 = time.perf_counter()
    hidden = np.asarray(session.run(None, feed)[0])
    if hidden.ndim == 3:
        float_mask = mask[..., None].astype(hidden.dtype)
        pooled = np.sum(hidden * float_mask, axis=1) / np.maximum(np.sum(float_mask, axis=1), 1e-9)
    elif hidden.ndim == 2:
        pooled = hidden
    else:
        raise ValueError(f"unexpected ONNX output rank {hidden.ndim}")
    norm = np.linalg.norm(pooled, axis=1, keepdims=True)
    vector = (pooled / np.maximum(norm, 1e-12)).astype(np.float32)[0]
    forward_seconds = time.perf_counter() - t0
    if vector.shape != (384,) or not np.isfinite(vector).all():
        raise ValueError(f"unexpected MiniLM vector shape/content {vector.shape}")
    return vector, {"tokenization_seconds": token_seconds, "forward_pooling_seconds": forward_seconds,
                    "active_tokens": float(sum(encoding.attention_mask)), "sequence_tokens": float(len(encoding.ids))}


def sparse_model(seed: int, c: float) -> Pipeline:
    features = FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), lowercase=True, sublinear_tf=True)),
    ])
    return Pipeline([("features", features),
                     ("classifier", LogisticRegression(C=c, solver="lbfgs", max_iter=1000,
                                                        random_state=seed))])


def classifier(family: str, seed: int, c: float):
    if family == "B":
        return LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)
    return sparse_model(seed, c)


def macro_f1(gold: list[str], predicted: list[str]) -> float:
    # Source/target-index heads are binary; including absent relation classes
    # in their macro average would silently bias C selection toward a different
    # objective. Labels are inferred only from the observed training targets.
    labels = ("0", "1") if set(gold) <= {"0", "1"} else LABELS
    return float(f1_score(gold, predicted, labels=labels, average="macro", zero_division=0))


def select_c(family: str, seed: int, x: Any, y: list[str], groups: list[str]) -> tuple[float, list[dict[str, Any]]]:
    labels = LABELS if set(y) <= set(LABELS) else ("0", "1")
    folds = list(GroupKFold(n_splits=5).split(np.arange(len(y)), y, groups))
    results = []
    for c in C_VALUES:
        gold_all, pred_all = [], []
        fold_scores = []
        for train_idx, held_idx in folds:
            model = classifier(family, seed, c)
            if family == "B":
                model.fit(x[train_idx], [y[i] for i in train_idx])
                pred = model.predict(x[held_idx]).tolist()
            else:
                model.fit([x[i] for i in train_idx], [y[i] for i in train_idx])
                pred = model.predict([x[i] for i in held_idx]).tolist()
            gold = [y[i] for i in held_idx]
            fold_scores.append(macro_f1(gold, pred))
            gold_all.extend(gold); pred_all.extend(pred)
        pooled = macro_f1(gold_all, pred_all)
        results.append({"C": c, "pooled_macro_f1": pooled, "fold_macro_f1": fold_scores})
    winner = min(results, key=lambda row: (-row["pooled_macro_f1"], row["C"]))
    return float(winner["C"]), results


def fit_route(family: str, seed: int, xs: dict[str, Any], ys: dict[str, list[str]], groups: list[str]):
    models, meta = {}, {}
    for head in ("label", "source_index", "target_index"):
        chosen_c, cv = select_c(family, seed, xs[head], ys[head], groups)
        model = classifier(family, seed, chosen_c)
        if family == "B":
            model.fit(xs[head], ys[head])
            converged = int(model.n_iter_.max()) < 1000
            iterations = int(model.n_iter_.max())
        else:
            model.fit(xs[head], ys[head])
            clf = model.named_steps["classifier"]
            converged = int(clf.n_iter_.max()) < 1000
            iterations = int(clf.n_iter_.max())
        models[head] = model
        meta[head] = {"selected_C": chosen_c, "cv": cv, "converged": converged, "n_iter": iterations}
    return models, meta


def predict_route(family: str, models: dict[str, Any], normalized_texts: list[str], features: np.ndarray | None = None) -> list[dict[str, Any]]:
    if family == "B":
        xs = features
    else:
        xs = normalized_texts
    return [{
        "label": str(models["label"].predict([x] if family == "F" else x.reshape(1, -1))[0]),
        "source_index": int(models["source_index"].predict([x] if family == "F" else x.reshape(1, -1))[0]),
        "target_index": int(models["target_index"].predict([x] if family == "F" else x.reshape(1, -1))[0]),
    } for x in (xs if family == "F" else features)]


def compile_graph(edges: list[dict[str, Any]]) -> dict[str, list[tuple[str, bool, str]]]:
    graph: dict[str, list[tuple[str, bool, str]]] = {}
    for edge in edges:
        label, source, target = edge.get("label"), edge.get("source_id"), edge.get("target_id")
        if label not in LABELS or source is None or target is None:
            continue
        graph.setdefault(source, []).append((label, False, target))
        graph.setdefault(target, []).append((label, True, source))
    return graph


def marker_answer(graph: dict[str, list[tuple[str, bool, str]]], e_origin: str, f_origin: str, target: str) -> bool:
    accepted = propagate(graph, {"Elaboration": e_origin, "Filler": f_origin})
    return any(item["concept"] == target and item["suggestion_class"] == "Concretion"
               for item in propose_collisions(accepted))


def bootstrap_difference(by_story: dict[str, tuple[list[float], list[float]]]) -> dict[str, Any]:
    story_ids = sorted(by_story)
    b_story = np.asarray([np.mean(by_story[s][0]) for s in story_ids], dtype=np.float64)
    a_story = np.asarray([np.mean(by_story[s][1]) for s in story_ids], dtype=np.float64)
    observed = float(np.mean(b_story - a_story))
    rng = np.random.Generator(np.random.PCG64(BOOTSTRAP_SEED))
    draws = np.empty(BOOTSTRAP_REPLICATES, dtype=np.float64)
    for i in range(BOOTSTRAP_REPLICATES):
        chosen = rng.integers(0, len(story_ids), size=len(story_ids))
        draws[i] = float(np.mean(b_story[chosen] - a_story[chosen]))
    return {"unit": "story_cluster", "seed": BOOTSTRAP_SEED, "replicates": BOOTSTRAP_REPLICATES,
            "observed_B_minus_A": observed, "ci95_percentile": [float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))],
            "draws": draws.tolist()}


def validate_environment() -> dict[str, Any]:
    expected = {"numpy": "2.3.5", "scikit-learn": "1.8.0", "onnxruntime": "1.32.0", "tokenizers": "0.23.3"}
    actual = {name: importlib.metadata.version(name) for name in expected}
    if actual != expected:
        raise RuntimeError(f"R75 locked package versions mismatch: {actual}")
    if ort.get_available_providers().count("CPUExecutionProvider") != 1:
        raise RuntimeError("CPUExecutionProvider unavailable or unexpectedly duplicated")
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"
    cpu_model = None
    try:
        for line in Path("/proc/cpuinfo").read_text(errors="replace").splitlines():
            if line.lower().startswith(("model name", "hardware")):
                cpu_model = line.split(":", 1)[-1].strip()
                break
    except OSError:
        pass
    governor_path = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor")
    governor = governor_path.read_text().strip() if governor_path.is_file() else None
    return {"python": platform.python_version(), "platform": platform.platform(), "packages": actual,
            "providers": ort.get_available_providers(), "cpu_count": os.cpu_count(), "cpu_model": cpu_model,
            "cpu0_governor": governor, "lock_sha256": sha(LOCK)}


def self_check() -> dict[str, Any]:
    """One in-memory route fixture; it creates no archive rows or model output."""
    text = "The catalogue lists individual ABCDEFGHIJ among the members of class KLMNOPQRST."
    parsed_a = predict_a(text)
    if (parsed_a.get("label"), parsed_a.get("source"), parsed_a.get("target")) != ("I", "ABCDEFGHIJ", "KLMNOPQRST"):
        raise RuntimeError(f"Parser A self-check failed: {parsed_a}")
    query = "Do markers from ABCDEFGHIJ by Elaboration and from UVWXYZ1234 by Filler collide at PQRSTU5678 as Concretion?"
    if parse_query(query) != ("ABCDEFGHIJ", "UVWXYZ1234", "PQRSTU5678"):
        raise RuntimeError("fixed query parser self-check failed")
    edges = [
        {"label": "I", "source_id": "ABCDEFGHIJ", "target_id": "CLASSAAAAA"},
        {"label": "D", "source_id": "CLASSAAAAA", "target_id": "FRAMEAAAAA"},
        {"label": "S", "source_id": "FRAMEAAAAA", "target_id": "SLOTAAAAAA"},
        {"label": "C", "source_id": "SLOTAAAAAA", "target_id": "TYPEAAAAAA"},
        {"label": "D", "source_id": "TYPEAAAAAA", "target_id": "PQRSTU5678"},
        {"label": "F", "source_id": "SLOTAAAAAA", "target_id": "FILLERAAAA"},
        {"label": "F", "source_id": "SLOTAAAAAA", "target_id": "UVWXYZ1234"},
        {"label": "I", "source_id": "FRAMEFFFFF", "target_id": "CLASSFFFFF"},
        {"label": "D", "source_id": "CLASSFFFFF", "target_id": "PQRSTU5678"},
        {"label": "S", "source_id": "FRAMEFFFFF", "target_id": "SLOTAAAAAA"},
    ]
    result = marker_answer(compile_graph(edges), "ABCDEFGHIJ", "UVWXYZ1234", "PQRSTU5678")
    if not result:
        raise RuntimeError("fixed marker executor self-check failed")
    return {"status": "RUNNER_DATA_FREE_FIXTURE_PASS", "corpus_rows_written": 0,
            "parser_a_label": parsed_a["label"], "marker_positive": result,
            "query_parse": "PASS", "model_assets_loaded": False}


def main() -> None:
    run_wall_start = time.perf_counter()
    run_cpu_start = time.process_time()
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stage", choices=("development", "confirmation"))
    mode.add_argument("--self-check", action="store_true", help="one in-memory fixture; no model/data files loaded")
    ap.add_argument("--registry", type=Path)
    ap.add_argument("--development", type=Path, help="verified development archive (train rows always come from here)")
    ap.add_argument("--evaluation", type=Path, help="confirmation archive; omit for development stage")
    ap.add_argument("--gate", type=Path, help="required passing development gate for confirmation")
    ap.add_argument("--model-dir", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if args.self_check:
        print(json.dumps(self_check(), indent=2, sort_keys=True))
        return
    for name in ("registry", "development", "model_dir", "output"):
        if getattr(args, name) is None:
            ap.error(f"--{name.replace('_', '-')} is required for a scored run")
    registry_path = args.registry.resolve()
    development = args.development.resolve()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"immutable output already exists: {output}")
    registry_report = validate_registry(registry_path)
    if registry_report.get("status") != "PASS_FREEZE_GATE":
        raise RuntimeError("R75 runner blocked: template registry has not passed human review and freeze audit")
    dev_audit = verify_archive(development, registry_path)
    if dev_audit.get("status") != "INDEPENDENT_CORPUS_AUDIT_PASS":
        raise RuntimeError("development archive failed independent verifier")
    if args.stage == "development":
        if args.evaluation is not None or args.gate is not None:
            ap.error("--evaluation/--gate are only valid for confirmation")
        eval_archive = development
        eval_audit = dev_audit
        eval_inputs = read_jsonl(eval_archive / "validation_inputs.jsonl")
        eval_gold = read_jsonl(eval_archive / "validation_gold.jsonl")
    else:
        if args.evaluation is None or args.gate is None:
            ap.error("confirmation requires --evaluation and --gate")
        eval_archive = args.evaluation.resolve()
        eval_audit = verify_archive(eval_archive, registry_path, development, args.gate.resolve())
        if eval_audit.get("status") != "INDEPENDENT_CORPUS_AUDIT_PASS":
            raise RuntimeError("confirmation archive failed independent verifier")
        eval_inputs = read_jsonl(eval_archive / "confirmation_inputs.jsonl")
        eval_gold = read_jsonl(eval_archive / "confirmation_gold.jsonl")

    env = validate_environment()
    train_inputs = read_jsonl(development / "train_inputs.jsonl")
    train_gold = read_jsonl(development / "train_gold.jsonl")
    train, train_texts, labels, src_y, tgt_y, groups = load_training(train_inputs, train_gold)
    model_load_start = time.perf_counter()
    tokenizer, session, model_manifest = load_model(args.model_dir.resolve())
    model_asset_load_seconds = time.perf_counter() - model_load_start

    stage_times: dict[str, float] = {}
    t0 = time.perf_counter()
    train_vectors, train_encoder = [], {"tokenization_seconds": 0.0, "forward_pooling_seconds": 0.0,
                                       "active_tokens": [], "sequence_tokens": []}
    for text in train_texts:
        vector, timing = encode_one(text, tokenizer, session)
        train_vectors.append(vector)
        train_encoder["tokenization_seconds"] += timing["tokenization_seconds"]
        train_encoder["forward_pooling_seconds"] += timing["forward_pooling_seconds"]
        train_encoder["active_tokens"].append(timing["active_tokens"])
        train_encoder["sequence_tokens"].append(timing["sequence_tokens"])
    x_b = np.asarray(train_vectors, dtype=np.float32)
    stage_times["train_embedding_seconds"] = time.perf_counter() - t0
    stage_times["train_embedding_tokenization_seconds"] = train_encoder["tokenization_seconds"]
    stage_times["train_embedding_forward_pooling_seconds"] = train_encoder["forward_pooling_seconds"]

    xs = {"label": x_b, "source_index": x_b, "target_index": x_b}
    ys = {"label": labels, "source_index": src_y, "target_index": tgt_y}
    route_models: dict[str, Any] = {}
    fit_meta: dict[str, Any] = {}
    fit_start = time.perf_counter()
    for seed in SEEDS:
        for family, route_name in (("B", f"B_{seed}"), ("F", f"F_{seed}")):
            x_family = xs if family == "B" else {head: train_texts for head in ys}
            models, metadata = fit_route(family, seed, x_family, ys, groups)
            route_models[route_name] = models
            fit_meta[route_name] = metadata
    stage_times["model_selection_and_fit_seconds"] = time.perf_counter() - fit_start

    gold_by_story = {row["story_id"]: row for row in eval_gold}
    if len(gold_by_story) != len(eval_gold) or len(eval_inputs) != len(eval_gold):
        raise ValueError("evaluation input/gold stories do not match one-to-one")
    predictions = []
    metric_rows: dict[str, list[dict[str, Any]]] = {"A": [], "O": []}
    for seed in SEEDS:
        metric_rows[f"B_{seed}"] = []
        metric_rows[f"F_{seed}"] = []
    story_pair_scores: dict[str, tuple[list[float], list[bool]]] = {}
    eval_encoder = {"tokenization_seconds": 0.0, "forward_pooling_seconds": 0.0,
                    "active_tokens": [], "sequence_tokens": []}
    route_story_seconds: dict[str, list[float]] = {name: [] for name in metric_rows}
    for input_story in eval_inputs:
        story_id = input_story["story_id"]
        truth_story = gold_by_story[story_id]
        gold_edges = truth_story["edges"]
        if len(input_story["facts"]) != len(gold_edges) or len(input_story["queries"]) != len(truth_story["queries"]):
            raise ValueError(f"{story_id}: input/gold counts disagree")
        normalized, mention_lists, vectors, encoder_meta = [], [], [], []
        normalization_seconds = 0.0
        for fact in input_story["facts"]:
            normalize_t0 = time.perf_counter()
            norm_text, ids = marked_text(fact["text"])
            normalization_seconds += time.perf_counter() - normalize_t0
            normalized.append(norm_text); mention_lists.append(ids)
            vector, timing = encode_one(norm_text, tokenizer, session)
            vectors.append(vector); encoder_meta.append(timing)
            for key in ("tokenization_seconds", "forward_pooling_seconds"):
                eval_encoder[key] += timing[key]
            eval_encoder["active_tokens"].append(timing["active_tokens"])
            eval_encoder["sequence_tokens"].append(timing["sequence_tokens"])
        x_eval = np.asarray(vectors, dtype=np.float32)

        route_edges: dict[str, list[dict[str, Any]]] = {}
        route_predict_seconds: dict[str, float] = {}
        for method in ("A", "O"):
            route_t0 = time.perf_counter()
            parsed_edges = []
            for fact, mentions, gold_edge in zip(input_story["facts"], mention_lists, gold_edges):
                if method == "A":
                    parsed = predict_a(fact["text"])
                    parsed_edges.append({"label": parsed["label"], "source_id": parsed["source"], "target_id": parsed["target"]})
                else:
                    parsed_edges.append({"label": gold_edge["label"], "source_id": gold_edge["source_id"], "target_id": gold_edge["target_id"]})
            route_edges[method] = parsed_edges
            route_predict_seconds[method] = time.perf_counter() - route_t0
        for seed in SEEDS:
            for family in ("B", "F"):
                name = f"{family}_{seed}"
                route_t0 = time.perf_counter()
                model_set = route_models[name]
                row_predictions = []
                for i, mentions in enumerate(mention_lists):
                    feature = x_eval[i:i + 1] if family == "B" else [normalized[i]]
                    edge_pred = {head: model_set[head].predict(feature)[0] for head in ("label", "source_index", "target_index")}
                    source_index, target_index = int(edge_pred["source_index"]), int(edge_pred["target_index"])
                    valid = source_index in (0, 1) and target_index in (0, 1) and source_index != target_index
                    row_predictions.append({"label": str(edge_pred["label"]),
                                            "source_id": mentions[source_index] if valid else None,
                                            "target_id": mentions[target_index] if valid else None})
                route_edges[name] = row_predictions
                route_predict_seconds[name] = time.perf_counter() - route_t0

        graph_cache, graph_build_seconds, marker_seconds = {}, {}, {}
        for name, edges in route_edges.items():
            graph_t0 = time.perf_counter()
            graph_cache[name] = compile_graph(edges)
            graph_build_seconds[name] = time.perf_counter() - graph_t0
            marker_seconds[name] = 0.0
        query_records = []
        query_parse_seconds = 0.0
        for input_query, gold_query in zip(input_story["queries"], truth_story["queries"]):
            parse_t0 = time.perf_counter()
            args_parsed = parse_query(input_query["text"])
            query_parse_seconds += time.perf_counter() - parse_t0
            shared_valid = args_parsed is not None and tuple(args_parsed) == (
                gold_query["elaboration_origin"], gold_query["filler_origin"], gold_query["target_id"])
            per_query = {"query_id": input_query["query_id"], "parse_valid": bool(shared_valid),
                         "gold": bool(gold_query["answer"]), "predictions": {}}
            for name, edges in route_edges.items():
                if shared_valid:
                    graph = graph_cache[name]
                    marker_t0 = time.perf_counter()
                    answer = marker_answer(graph, *args_parsed)
                    marker_seconds[name] = marker_seconds.get(name, 0.0) + time.perf_counter() - marker_t0
                    correct = answer == bool(gold_query["answer"])
                else:
                    answer, correct = None, False
                per_query["predictions"][name] = {"answer": answer, "correct": correct}
            query_records.append(per_query)

        gold_edge_map = {edge["fact_id"]: edge for edge in gold_edges}
        fact_predictions = {}
        for name, edges in route_edges.items():
            row_data = []
            for fact, pred in zip(input_story["facts"], edges):
                gold_edge = gold_edge_map[fact["fact_id"]]
                row_data.append({"fact_id": fact["fact_id"], "gold_label": gold_edge["label"],
                                 "predicted_label": pred.get("label"), "gold_source": gold_edge["source_id"],
                                 "gold_target": gold_edge["target_id"], "predicted_source": pred.get("source_id"),
                                 "predicted_target": pred.get("target_id")})
            fact_predictions[name] = row_data
            metrics = edge_metrics(row_data)
            answer_correct = [q["predictions"][name]["correct"] for q in query_records if q["parse_valid"]]
            all_query_correct = [q["predictions"][name]["correct"] for q in query_records]
            metrics.update({"story_id": story_id,
                            "target_accuracy_conditional": float(np.mean(answer_correct)) if answer_correct else None,
                            "all_query_accuracy": float(np.mean(all_query_correct)) if all_query_correct else None,
                            "query_parse_accuracy": float(np.mean([q["parse_valid"] for q in query_records]))})
            metric_rows[name].append(metrics)
            encoder_seconds = sum(x["tokenization_seconds"] + x["forward_pooling_seconds"] for x in encoder_meta) if name.startswith("B_") else 0.0
            normalization_cost = normalization_seconds if name.startswith(("B_", "F_")) else 0.0
            route_story_seconds[name].append(normalization_cost + encoder_seconds + route_predict_seconds[name]
                                             + query_parse_seconds + graph_build_seconds.get(name, 0.0)
                                             + marker_seconds.get(name, 0.0))
        # The registered B estimate averages seeds within each query before resampling story clusters.
        b_query = [float(np.mean([q["predictions"][f"B_{seed}"]["correct"] for seed in SEEDS]))
                   for q in query_records if q["parse_valid"]]
        a_query = [q["predictions"]["A"]["correct"] for q in query_records if q["parse_valid"]]
        story_pair_scores[story_id] = (b_query, a_query)
        predictions.append({"story_id": story_id, "facts": fact_predictions, "queries": query_records})

    for name in metric_rows:
        route_story_seconds[name] = route_story_seconds[name]
    bootstrap = bootstrap_difference(story_pair_scores) if story_pair_scores else None
    pooled = {name: aggregate_metrics(rows) for name, rows in metric_rows.items()}
    h1 = adjudicate(args.stage, pooled, bootstrap)

    output.mkdir(parents=True)
    (output / "predictions.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in predictions))
    np.savez_compressed(output / "bootstrap_draws.npz", difference_draws=np.asarray(bootstrap["draws"], dtype=np.float64) if bootstrap else np.asarray([]))
    model_arrays = {}
    f_vocab = {}
    for route_name, model_set in route_models.items():
        for head, model in model_set.items():
            if route_name.startswith("B_"):
                model_arrays[f"{route_name}_{head}_coef"] = model.coef_
                model_arrays[f"{route_name}_{head}_intercept"] = model.intercept_
                model_arrays[f"{route_name}_{head}_classes"] = np.asarray(model.classes_, dtype="U")
            else:
                clf = model.named_steps["classifier"]
                model_arrays[f"{route_name}_{head}_coef"] = clf.coef_
                model_arrays[f"{route_name}_{head}_intercept"] = clf.intercept_
                model_arrays[f"{route_name}_{head}_classes"] = np.asarray(clf.classes_, dtype="U")
                if not f_vocab:
                    f_vocab = {branch: {token: idx for token, idx in trans.vocabulary_.items()}
                               for branch, trans in model.named_steps["features"].transformer_list}
    np.savez_compressed(output / "fitted_models.npz", **model_arrays)
    (output / "f_tfidf_vocabularies.json").write_text(json.dumps(f_vocab, sort_keys=True) + "\n")
    route_timing_summary = {}
    for name, story_seconds in route_story_seconds.items():
        query_counts = np.asarray([len(story["queries"]) for story in predictions], dtype=np.float64)
        seconds = np.asarray(story_seconds, dtype=np.float64)
        per_query = seconds / np.maximum(query_counts, 1.0)
        route_timing_summary[name] = {
            "story_count": len(story_seconds), "query_count": int(query_counts.sum()),
            "p50_seconds_per_query_amortized_by_story": float(np.quantile(per_query, 0.50)),
            "p95_seconds_per_query_amortized_by_story": float(np.quantile(per_query, 0.95)),
            "queries_per_second": float(query_counts.sum() / max(float(seconds.sum()), 1e-12)),
            "full_story_seconds": story_seconds,
        }
    metrics_report = {
        "schema": "lar-r75-h1-run-v1", "stage": args.stage, "status": h1["status"], "decision": h1,
        "registry_sha256": sha(registry_path), "development_manifest_sha256": sha(development / "manifest.json"),
        "evaluation_manifest_sha256": sha(eval_archive / "manifest.json"),
        "model_manifest_sha256": sha(MODEL_MANIFEST), "generator_sha256": sha(GENERATOR),
        "runner_sha256": sha(RUNNER), "corpus_verifier_sha256": sha(VERIFIER),
        "independent_h1_verifier_sha256": sha(H1_VERIFIER),
        "parser_a_sha256": sha(PARSER_A), "marker_engine_sha256": sha(MARKER_ENGINE),
        "oracle_sha256": sha(ORACLE),
        "dependency_lock_sha256": sha(LOCK), "development_corpus_audit": dev_audit,
        "evaluation_corpus_audit": eval_audit, "environment": env,
        "model": {"id": model_manifest["model_id"], "revision": model_manifest["immutable_revision"],
                  "inference_dtype": "pinned AVX2 quantized ONNX; mean pooled and L2 normalized float32 output",
                  "tokenizer": "fixed right padding and max length 128; batch size 1",
                  "tokenizer_truncation_length": 128, "tokenizer_padding_length": 128,
                  "tokenizer_padding_direction": "right", "pooling": "attention-mask mean; L2 normalization"},
        "training": {"rows": len(train), "lineages": sorted(set(groups)), "seeds": list(SEEDS),
                     "C_grid": list(C_VALUES), "selection": "5-fold GroupKFold by train template lineage; pooled macro-F1; tie to smaller C",
                     "models": fit_meta},
        "metrics_by_route": pooled, "metrics_by_story": metric_rows,
        "bootstrap": {k: v for k, v in bootstrap.items() if k != "draws"} if bootstrap else None,
        "timing": {"train_embedding": train_encoder, "evaluation_embedding": eval_encoder,
                   "per_story_route_seconds": route_story_seconds,
                   "per_route_summary": route_timing_summary,
                   "model_asset_load_seconds": model_asset_load_seconds,
                   "startup_wall_seconds": time.perf_counter() - run_wall_start,
                   "selection_and_fit_seconds": stage_times.get("model_selection_and_fit_seconds", 0.0),
                   "process_cpu_seconds": time.process_time() - run_cpu_start,
                   "peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)},
        "model_capacity": {
            "pinned_minilm_asset_bytes": sum(item["size_bytes"] for item in model_manifest["artifacts"] if item["path"] in ("tokenizer.json", "onnx/model_quint8_avx2.onnx")),
            "fitted_parameter_array_bytes": int(sum(value.nbytes for key, value in model_arrays.items()
                                                     if key.endswith("_coef") or key.endswith("_intercept"))),
            "fitted_model_npz_bytes": (output / "fitted_models.npz").stat().st_size,
            "f_tfidf_vocabulary_bytes": (output / "f_tfidf_vocabularies.json").stat().st_size,
        },
        "saved_artifacts": {p.name: {"bytes": p.stat().st_size, "sha256": sha(p)} for p in output.iterdir() if p.is_file()},
        "limits": ["Parser A remains a train-only prototype until independent semantic review and a pre-evaluation freeze.",
                   "No R75 run has been executed from this code in this archive; this report is created only by a gated invocation.",
                   "R75 is synthetic and does not establish natural-language competence or historical failure cause."],
    }
    (output / "metrics.json").write_text(json.dumps(metrics_report, indent=2, sort_keys=True) + "\n")
    sums = [p for p in output.iterdir() if p.name != "SHA256SUMS"]
    (output / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.name}\n" for p in sorted(sums)))
    print(json.dumps({"stage": args.stage, "status": h1["status"], "decision": h1,
                      "output": str(output), "routes": pooled}, indent=2, sort_keys=True))


def edge_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    gold = [row["gold_label"] for row in rows]
    pred = [row["predicted_label"] if row["predicted_label"] in LABELS else "__ABSTAIN__" for row in rows]
    precision, recall, micro_f1, _ = precision_recall_fscore_support(gold, pred, labels=LABELS,
                                                                     average="micro", zero_division=0)
    macro_f1 = f1_score(gold, pred, labels=LABELS, average="macro", zero_division=0)
    direction = [row["predicted_source"] == row["gold_source"] and row["predicted_target"] == row["gold_target"] for row in rows]
    exact = [p == g and d for p, g, d in zip(pred, gold, direction)]
    return {"edges": len(rows), "label_accuracy": float(accuracy_score(gold, pred)),
            "label_micro_precision": float(precision), "label_micro_recall": float(recall),
            "label_micro_f1": float(micro_f1), "label_macro_f1": float(macro_f1),
            "direction_accuracy": float(np.mean(direction)), "exact_edge_accuracy": float(np.mean(exact)),
            "abstentions": int(sum(x == "__ABSTAIN__" for x in pred))}


def aggregate_metrics(stories: list[dict[str, Any]]) -> dict[str, Any]:
    scalar_keys = ("label_accuracy", "label_micro_precision", "label_micro_recall", "label_micro_f1",
                   "label_macro_f1", "direction_accuracy", "exact_edge_accuracy", "target_accuracy_conditional",
                   "all_query_accuracy", "query_parse_accuracy")
    result = {}
    for key in scalar_keys:
        vals = [row[key] for row in stories if row.get(key) is not None]
        result[key] = float(np.mean(vals)) if vals else None
    result["stories"] = len(stories)
    result["abstentions"] = sum(row["abstentions"] for row in stories)
    return result


def adjudicate(stage: str, metrics: dict[str, dict[str, Any]], bootstrap: dict[str, Any] | None) -> dict[str, Any]:
    a, o = metrics["A"], metrics["O"]
    b = [metrics[f"B_{seed}"] for seed in SEEDS]
    criteria = {
        "independent_gold_executor_100pct": o["target_accuracy_conditional"] == 1.0,
        "A_below_ceiling": a["target_accuracy_conditional"] is not None and a["target_accuracy_conditional"] < 0.995,
        "A_above_floor": a["target_accuracy_conditional"] is not None and a["target_accuracy_conditional"] >= 0.50,
        "B_edge_micro_f1_each_seed_ge_0_90": all(x["label_micro_f1"] >= 0.90 for x in b),
        "B_edge_macro_f1_each_seed_ge_0_85": all(x["label_macro_f1"] >= 0.85 for x in b),
        "B_direction_each_seed_ge_0_90": all(x["direction_accuracy"] >= 0.90 for x in b),
        "B_query_parse_ge_0_95": all(x["query_parse_accuracy"] >= 0.95 for x in b),
        "B_target_accuracy_each_seed_ge_0_90": all(x["target_accuracy_conditional"] >= 0.90 for x in b),
    }
    if stage == "development":
        if not criteria["independent_gold_executor_100pct"] or not criteria["A_below_ceiling"] or not criteria["A_above_floor"]:
            status = "FAIL_DEVELOPMENT_GATE"
        elif all(criteria[key] for key in criteria if key.startswith("B_")):
            status = "PASS_DEVELOPMENT_GATE"
        else:
            status = "FAIL_DEVELOPMENT_GATE"
        return {"status": status, "criteria": criteria,
                "note": "A development pass permits registration of a confirmation gate only after independent audit; it is not an H1 confirmation result."}
    lower = bootstrap["ci95_percentile"][0] if bootstrap else None
    upper = bootstrap["ci95_percentile"][1] if bootstrap else None
    b_mean = float(np.mean([x["target_accuracy_conditional"] for x in b]))
    criteria["B_minus_A_at_least_3pp"] = bootstrap is not None and bootstrap["observed_B_minus_A"] >= 0.03
    criteria["B_minus_A_CI95_lower_gt_0"] = lower is not None and lower > 0
    h1 = (b_mean >= 0.90 and bootstrap is not None and bootstrap["observed_B_minus_A"] >= 0.03
          and all(x["label_macro_f1"] >= 0.85 for x in b)
          and all(x["direction_accuracy"] >= 0.90 for x in b)
          and all(x["query_parse_accuracy"] >= 0.95 for x in b)
          and criteria["independent_gold_executor_100pct"] and lower is not None and lower > 0)
    if a["target_accuracy_conditional"] is not None and a["target_accuracy_conditional"] >= 0.995:
        status = "NOT_INFORMATIVE_CEILING"
    elif h1:
        status = "PASS"
    elif b_mean < 0.90 or (upper is not None and upper <= 0):
        status = "FAIL"
    else:
        status = "UNCERTAIN"
    return {"status": status, "criteria": criteria, "B_mean_target_accuracy": b_mean,
            "observed_B_minus_A": bootstrap["observed_B_minus_A"] if bootstrap else None,
            "B_minus_A_ci95": [lower, upper], "A_target_accuracy": a["target_accuracy_conditional"]}


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
