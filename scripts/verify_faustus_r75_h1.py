#!/usr/bin/env python3
"""Independent replay audit for a scored R75 H1 run.

Refits the B/F text-to-edge models from the development rows, replays all route
predictions, and independently recomputes metrics and bootstrap. It does not
import the H1 runner or its metric helpers.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import re
import importlib.metadata
import importlib.util
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import FeatureUnion, Pipeline
from threadpoolctl import threadpool_limits
from tokenizers import Tokenizer

LABELS = ("I", "D", "S", "C", "F")
ROUTES = ("A", "O", "B_7511", "B_7512", "B_7513", "F_7511", "F_7512", "F_7513")
QUERY_RE = re.compile(r"^Do markers from ([A-Z0-9]{10}) by Elaboration and from ([A-Z0-9]{10}) by Filler collide at ([A-Z0-9]{10}) as Concretion\?$")
ID_RE = re.compile(r"(?<![A-Z0-9])[A-Z0-9]{10}(?![A-Z0-9])")
C_GRID = (0.1, 1.0, 10.0)
SEEDS = (7511, 7512, 7513)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def mark_entities(text: str) -> tuple[str, list[str]]:
    matches = list(ID_RE.finditer(text))
    ids = [m.group(0) for m in matches]
    if len(ids) != 2 or len(set(ids)) != 2:
        raise ValueError("training/evaluation fact must have two distinct entity IDs")
    normalized = text
    for i in range(len(matches) - 1, -1, -1):
        normalized = normalized[:matches[i].start()] + f"entity{i}" + normalized[matches[i].end():]
    return normalized, ids


def make_sparse_features() -> FeatureUnion:
    return FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), lowercase=True, sublinear_tf=True)),
    ])


def make_estimator(family: str, seed: int, c: float):
    classifier = LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)
    if family == "B":
        return classifier
    return Pipeline([("features", make_sparse_features()), ("classifier", classifier)])


def role_macro_f1(gold: list[str], predicted: list[str]) -> float:
    labels = ("0", "1") if set(gold) <= {"0", "1"} else LABELS
    return float(f1_score(gold, predicted, labels=labels, average="macro", zero_division=0))


def encode_text(text: str, tokenizer: Tokenizer, session: ort.InferenceSession) -> np.ndarray:
    encoded = tokenizer.encode(text)
    ids = np.asarray([encoded.ids], dtype=np.int64)
    mask = np.asarray([encoded.attention_mask], dtype=np.int64)
    types = np.asarray([encoded.type_ids], dtype=np.int64)
    accepted = {x.name: x.type for x in session.get_inputs()}
    values = {"input_ids": ids, "attention_mask": mask, "token_type_ids": types}
    feed = {name: value if "int64" in accepted[name] else value.astype(np.int32)
            for name, value in values.items() if name in accepted}
    hidden = np.asarray(session.run(None, feed)[0])
    if hidden.ndim == 3:
        weight = mask[..., None].astype(hidden.dtype)
        pooled = np.sum(hidden * weight, axis=1) / np.maximum(weight.sum(axis=1), 1e-9)
    elif hidden.ndim == 2:
        pooled = hidden
    else:
        raise ValueError("unexpected ONNX output rank during independent encoder replay")
    norm = np.linalg.norm(pooled, axis=1, keepdims=True)
    vector = (pooled / np.maximum(norm, 1e-12)).astype(np.float32)[0]
    if vector.shape != (384,) or not np.isfinite(vector).all():
        raise ValueError("invalid MiniLM vector during independent replay")
    return vector


def load_replay_encoder(model_dir: Path) -> tuple[Tokenizer, ort.InferenceSession]:
    tok = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
    tok.enable_truncation(max_length=128)
    tok.enable_padding(direction="right", pad_id=0, pad_token="[PAD]", length=128)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(str(model_dir / "onnx/model_quint8_avx2.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    return tok, session


def load_train_rows(development: Path) -> tuple[list[str], dict[str, list[str]], list[str]]:
    inputs = jsonl(development / "train_inputs.jsonl")
    gold = jsonl(development / "train_gold.jsonl")
    by_id = {x["row_id"]: x for x in gold}
    if len(by_id) != len(gold) or len(inputs) != len(gold):
        raise ValueError("training input/gold rows do not align")
    texts, groups = [], []
    ys = {"label": [], "source_index": [], "target_index": []}
    for row in inputs:
        truth = by_id[row["row_id"]]
        text, ids = mark_entities(row["text"])
        if truth["label"] not in LABELS or truth["source_id"] not in ids or truth["target_id"] not in ids:
            raise ValueError("training target incompatible with visible row")
        texts.append(text)
        groups.append(truth["lineage_id"])
        ys["label"].append(truth["label"])
        ys["source_index"].append(str(ids.index(truth["source_id"])))
        ys["target_index"].append(str(ids.index(truth["target_id"])))
    if set(groups) != {f"L{i:03d}" for i in range(1, 13)}:
        raise ValueError("training archive does not contain the 12 registered lineages")
    return texts, ys, groups


def fit_and_replay(run: Path, development: Path, evaluation: Path, stage: str,
                   model_dir: Path, predictions: list[dict[str, Any]]) -> dict[str, Any]:
    """Refit all B/F heads from training rows, then independently replay fact predictions."""
    train_texts, ys, groups = load_train_rows(development)
    tokenizer, encoder = load_replay_encoder(model_dir)
    x_b = np.asarray([encode_text(t, tokenizer, encoder) for t in train_texts], dtype=np.float32)
    model_data = np.load(run / "fitted_models.npz")
    fit_records = json.loads((run / "metrics.json").read_text())["training"]["models"]
    saved_vocab = json.loads((run / "f_tfidf_vocabularies.json").read_text())
    selected = {}
    fitted: dict[str, dict[str, LogisticRegression]] = {}
    splits = list(GroupKFold(n_splits=5).split(np.arange(len(train_texts)), ys["label"], groups))
    for seed in SEEDS:
        for family in ("B", "F"):
            x_train = x_b if family == "B" else train_texts
            route = f"{family}_{seed}"
            fitted[route] = {}
            for head in ("label", "source_index", "target_index"):
                y = ys[head]
                best: tuple[float, float] | None = None
                cv_records = []
                for c in C_GRID:
                    gold_all, pred_all = [], []
                    fold_scores = []
                    for train_idx, held_idx in splits:
                        clf = make_estimator(family, seed, c)
                        fit_x = x_train[train_idx] if family == "B" else [x_train[i] for i in train_idx]
                        held_x = x_train[held_idx] if family == "B" else [x_train[i] for i in held_idx]
                        clf.fit(fit_x, [y[i] for i in train_idx])
                        predicted = clf.predict(held_x).tolist()
                        fold_gold = [y[i] for i in held_idx]
                        fold_scores.append(role_macro_f1(fold_gold, predicted))
                        gold_all.extend(fold_gold)
                        pred_all.extend(predicted)
                    score = role_macro_f1(gold_all, pred_all)
                    cv_records.append({"C": c, "pooled_macro_f1": score, "fold_macro_f1": fold_scores})
                    candidate = (score, -c)
                    if best is None or candidate > best:
                        best = candidate
                assert best is not None
                chosen = -best[1]
                record = fit_records[route][head]
                if chosen != record.get("selected_C"):
                    raise ValueError(f"{route}/{head}: independently selected C mismatch")
                for cv, stored in zip(cv_records, record.get("cv", [])):
                    if (cv["C"] != stored["C"] or not close(cv["pooled_macro_f1"], stored["pooled_macro_f1"])
                            or not close(cv["fold_macro_f1"], stored["fold_macro_f1"])):
                        raise ValueError(f"{route}/{head}: independent CV record mismatch")
                clf = make_estimator(family, seed, chosen)
                clf.fit(x_train, y)
                if family == "F" and seed == SEEDS[0] and head == "label":
                    vocab = {branch: {token: int(index) for token, index in transformer.vocabulary_.items()}
                             for branch, transformer in clf.named_steps["features"].transformer_list}
                    if vocab != saved_vocab:
                        raise ValueError("refitted TF-IDF vocabulary differs from saved vocabulary")
                prefix = f"{route}_{head}"
                fitted_classifier = clf if family == "B" else clf.named_steps["classifier"]
                if not np.array_equal(fitted_classifier.classes_, model_data[f"{prefix}_classes"]):
                    raise ValueError(f"{route}/{head}: fitted class order mismatch")
                if not np.allclose(fitted_classifier.coef_, model_data[f"{prefix}_coef"], rtol=1e-7, atol=1e-8):
                    raise ValueError(f"{route}/{head}: fitted coefficient replay mismatch")
                if not np.allclose(fitted_classifier.intercept_, model_data[f"{prefix}_intercept"], rtol=1e-7, atol=1e-8):
                    raise ValueError(f"{route}/{head}: fitted intercept replay mismatch")
                fitted[route][head] = clf
                selected[f"{route}/{head}"] = chosen

    split = "validation" if stage == "development" else "confirmation"
    eval_inputs = jsonl(evaluation / f"{split}_inputs.jsonl")
    eval_gold = jsonl(evaluation / f"{split}_gold.jsonl")
    if len(eval_inputs) != len(predictions):
        raise ValueError("evaluation rows and prediction story counts differ")
    parser_spec = importlib.util.spec_from_file_location("r75_parser_a_replay", Path(__file__).resolve().parents[1] / "scripts/audit_faustus_r75_parser_a_train_only_v2.py")
    parser_module = importlib.util.module_from_spec(parser_spec)
    parser_spec.loader.exec_module(parser_module)
    for input_story, gold_story, saved_story in zip(eval_inputs, eval_gold, predictions):
        if input_story["story_id"] != saved_story["story_id"]:
            raise ValueError("evaluation story order differs during model replay")
        gold_edges = {x["fact_id"]: x for x in gold_story["edges"]}
        mentions = [mark_entities(fact["text"]) for fact in input_story["facts"]]
        texts, ids = zip(*mentions)
        x_b_eval = np.asarray([encode_text(text, tokenizer, encoder) for text in texts], dtype=np.float32)
        saved_facts = saved_story["facts"]
        for route in ("A", "O"):
            if set(saved_facts[route][i]["fact_id"] for i in range(len(saved_facts[route]))) != set(gold_edges):
                raise ValueError(f"{route}: saved fact inventory mismatch")
            route_by_id = {x["fact_id"]: x for x in saved_facts[route]}
            for fact in input_story["facts"]:
                truth = gold_edges[fact["fact_id"]]
                if route == "O":
                    expected = {"predicted_label": truth["label"], "predicted_source": truth["source_id"], "predicted_target": truth["target_id"]}
                else:
                    parsed = parser_module.predict(fact["text"])
                    expected = {"predicted_label": parsed["label"], "predicted_source": parsed["source"], "predicted_target": parsed["target"]}
                if expected != {k: route_by_id[fact["fact_id"]][k] for k in expected}:
                    raise ValueError(f"{route}/{fact['fact_id']}: Parser A or gold-structure replay mismatch")
        for seed in SEEDS:
            for family in ("B", "F"):
                route = f"{family}_{seed}"
                heads = fitted[route]
                x_eval = x_b_eval if family == "B" else list(texts)
                label_pred = heads["label"].predict(x_eval)
                source_pred = heads["source_index"].predict(x_eval)
                target_pred = heads["target_index"].predict(x_eval)
                for i, fact in enumerate(input_story["facts"]):
                    source_i, target_i = int(source_pred[i]), int(target_pred[i])
                    valid = source_i in (0, 1) and target_i in (0, 1) and source_i != target_i
                    actual = {"predicted_label": str(label_pred[i]),
                              "predicted_source": ids[i][source_i] if valid else None,
                              "predicted_target": ids[i][target_i] if valid else None}
                    stored = saved_facts[route][i]
                    if stored["fact_id"] != fact["fact_id"]:
                        raise ValueError(f"{route}: saved fact order mismatch")
                    if actual != {k: stored[k] for k in actual}:
                        raise ValueError(f"{route}/{fact['fact_id']}: independently refitted text-to-edge prediction mismatch")
    return {"refitted_routes": sorted(fitted), "selected_C": selected, "training_rows_refit": len(train_texts),
            "evaluation_stories_replayed": len(predictions), "status": "PASS"}


def close(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-12)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return a == b


def score_edges(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n == 0:
        raise ValueError("empty edge set")
    gold = [x["gold_label"] for x in rows]
    pred = [x["predicted_label"] if x["predicted_label"] in LABELS else "__ABSTAIN__" for x in rows]
    correct = sum(p == g for p, g in zip(pred, gold))
    class_f1 = []
    for label in LABELS:
        tp = sum(p == g == label for p, g in zip(pred, gold))
        fp = sum(p == label and g != label for p, g in zip(pred, gold))
        fn = sum(p != label and g == label for p, g in zip(pred, gold))
        denom = 2 * tp + fp + fn
        class_f1.append(0.0 if denom == 0 else 2 * tp / denom)
    direction = [x["predicted_source"] == x["gold_source"] and x["predicted_target"] == x["gold_target"] for x in rows]
    exact = [p == g and d for p, g, d in zip(pred, gold, direction)]
    abstain = sum(p == "__ABSTAIN__" for p in pred)
    return {"edges": n, "label_accuracy": correct / n, "label_micro_precision": correct / n,
            "label_micro_recall": correct / n, "label_micro_f1": correct / n,
            "label_macro_f1": sum(class_f1) / len(LABELS), "direction_accuracy": sum(direction) / n,
            "exact_edge_accuracy": sum(exact) / n, "abstentions": abstain}


def closure(seed: set[str], edges: list[dict[str, Any]], label: str) -> set[str]:
    reached, frontier = set(seed), list(seed)
    while frontier:
        node = frontier.pop()
        for edge in edges:
            if edge["predicted_label"] == label and edge["predicted_source"] == node and edge["predicted_target"] not in reached:
                reached.add(edge["predicted_target"])
                frontier.append(edge["predicted_target"])
    return reached


def direct_answer(edges: list[dict[str, Any]], e_origin: str, f_origin: str, target: str) -> bool:
    # Independent relational interpretation of Table 2, not the marker DFA.
    i_targets = {e["predicted_target"] for e in edges if e["predicted_label"] == "I" and e["predicted_source"] == e_origin}
    elaboration_nodes = {e["predicted_target"] for e in edges if e["predicted_label"] == "S" and e["predicted_source"] in closure(i_targets, edges, "D")}
    elaboration_nodes = {e["predicted_target"] for e in edges if e["predicted_label"] == "C" and e["predicted_source"] in elaboration_nodes}
    elaboration_targets = closure(elaboration_nodes, edges, "D")
    f_nodes = {e["predicted_source"] for e in edges if e["predicted_label"] == "F" and e["predicted_target"] == f_origin}
    f_nodes = {e["predicted_source"] for e in edges if e["predicted_label"] == "S" and e["predicted_target"] in f_nodes}
    f_nodes = {e["predicted_target"] for e in edges if e["predicted_label"] == "I" and e["predicted_source"] in f_nodes}
    filler_targets = closure(f_nodes, edges, "D")
    return e_origin != f_origin and target in elaboration_targets.intersection(filler_targets)


def score_story(gold: dict[str, Any], input_story: dict[str, Any], prediction: dict[str, Any]) -> dict[str, Any]:
    gold_edges = {e["fact_id"]: e for e in gold["edges"]}
    routes = prediction["facts"]
    if set(routes) != set(ROUTES):
        raise ValueError("prediction route set mismatch")
    result = {}
    query_preds = prediction["queries"]
    if len(query_preds) != len(gold["queries"]):
        raise ValueError("query prediction count mismatch")
    for route in ROUTES:
        rows = routes[route]
        if len(rows) != len(gold_edges) or {x["fact_id"] for x in rows} != set(gold_edges):
            raise ValueError(f"{route}: fact IDs mismatch")
        normalized = []
        for row in rows:
            edge = gold_edges[row["fact_id"]]
            if any(row.get(k) != v for k, v in (("gold_label", edge["label"]), ("gold_source", edge["source_id"]), ("gold_target", edge["target_id"]))):
                raise ValueError(f"{route}: embedded gold differs from archive")
            normalized.append(row)
        metrics = score_edges(normalized)
        answer_ok, all_ok, parse_ok = [], [], []
        for qpred, qgold, qinput in zip(query_preds, gold["queries"], input_story["queries"]):
            if qpred["query_id"] != qgold["query_id"]:
                raise ValueError("query IDs/order mismatch")
            match = QUERY_RE.fullmatch(qinput["text"])
            parse_valid = match is not None and match.groups() == (qgold["elaboration_origin"], qgold["filler_origin"], qgold["target_id"])
            if bool(qpred["parse_valid"]) != bool(parse_valid):
                raise ValueError("stored query-parse outcome differs from independent replay")
            if parse_valid:
                parse_ok.append(1)
            route_pred = qpred["predictions"][route]
            edges = routes[route]
            replayed_answer = direct_answer(edges, *match.groups()) if parse_valid else None
            if route_pred["answer"] is not replayed_answer:
                raise ValueError(f"{route}: stored answer differs from independent graph replay")
            expected_correct = replayed_answer is not None and bool(replayed_answer) == bool(qgold["answer"])
            if bool(route_pred["correct"]) != bool(expected_correct):
                raise ValueError(f"{route}: stored query correctness is not replayable")
            if parse_valid:
                answer_ok.append(int(expected_correct))
            all_ok.append(int(expected_correct))
        metrics.update({"story_id": gold["story_id"],
                        "target_accuracy_conditional": sum(answer_ok) / len(answer_ok) if answer_ok else None,
                        "all_query_accuracy": sum(all_ok) / len(all_ok) if all_ok else None,
                        "query_parse_accuracy": sum(parse_ok) / len(query_preds)})
        result[route] = metrics
    return result


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    keys = ("label_accuracy", "label_micro_precision", "label_micro_recall", "label_micro_f1", "label_macro_f1",
            "direction_accuracy", "exact_edge_accuracy", "target_accuracy_conditional", "all_query_accuracy", "query_parse_accuracy")
    output = {k: sum(x[k] for x in rows if x[k] is not None) / sum(x[k] is not None for x in rows) if any(x[k] is not None for x in rows) else None for k in keys}
    output["stories"] = len(rows)
    output["abstentions"] = sum(x["abstentions"] for x in rows)
    return output


def adjudicate(stage: str, pooled: dict[str, dict[str, Any]], bootstrap: dict[str, Any] | None) -> dict[str, Any]:
    a, o = pooled["A"], pooled["O"]
    b = [pooled[f"B_{seed}"] for seed in (7511, 7512, 7513)]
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
        passed = criteria["independent_gold_executor_100pct"] and criteria["A_below_ceiling"] and criteria["A_above_floor"] and all(v for k, v in criteria.items() if k.startswith("B_"))
        return {"status": "PASS_DEVELOPMENT_GATE" if passed else "FAIL_DEVELOPMENT_GATE", "criteria": criteria,
                "note": "A development pass permits registration of a confirmation gate only after independent audit; it is not an H1 confirmation result."}
    lower = bootstrap["ci95_percentile"][0] if bootstrap else None
    upper = bootstrap["ci95_percentile"][1] if bootstrap else None
    b_mean = float(np.mean([x["target_accuracy_conditional"] for x in b]))
    criteria["B_minus_A_at_least_3pp"] = bootstrap is not None and bootstrap["observed_B_minus_A"] >= 0.03
    criteria["B_minus_A_CI95_lower_gt_0"] = lower is not None and lower > 0
    passed = (b_mean >= .90 and bootstrap is not None and bootstrap["observed_B_minus_A"] >= .03
              and all(x["label_macro_f1"] >= .85 for x in b)
              and all(x["direction_accuracy"] >= .90 for x in b)
              and all(x["query_parse_accuracy"] >= .95 for x in b)
              and criteria["independent_gold_executor_100pct"] and lower is not None and lower > 0)
    if a["target_accuracy_conditional"] is not None and a["target_accuracy_conditional"] >= .995:
        status = "NOT_INFORMATIVE_CEILING"
    elif passed:
        status = "PASS"
    elif b_mean < .90 or (upper is not None and upper <= 0):
        status = "FAIL"
    else:
        status = "UNCERTAIN"
    return {"status": status, "criteria": criteria, "B_mean_target_accuracy": b_mean,
            "observed_B_minus_A": bootstrap["observed_B_minus_A"] if bootstrap else None,
            "B_minus_A_ci95": [lower, upper], "A_target_accuracy": a["target_accuracy_conditional"]}


def verify_archive_manifest(archive: Path, expected_stage: str) -> dict[str, Any]:
    manifest_path = archive / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("stage") != expected_stage:
        raise ValueError(f"archive stage mismatch: expected {expected_stage}")
    files = manifest.get("file_sha256")
    if not isinstance(files, dict) or not files:
        raise ValueError("archive manifest lacks file hash map")
    if expected_stage == "development":
        expected_files = {"train_inputs.jsonl", "train_gold.jsonl", "validation_inputs.jsonl", "validation_gold.jsonl"}
        expected_counts = {"train_inputs": 10000, "train_gold": 10000, "validation_inputs": 100, "validation_gold": 100}
    else:
        expected_files = {"confirmation_inputs.jsonl", "confirmation_gold.jsonl"}
        expected_counts = {"confirmation_inputs": 200, "confirmation_gold": 200}
    if set(files) != expected_files or manifest.get("counts") != expected_counts:
        raise ValueError(f"archive inventory/count mismatch for {expected_stage}")
    for name, expected in files.items():
        path = (archive / name).resolve()
        if archive.resolve() not in path.parents or not path.is_file() or sha(path) != expected:
            raise ValueError(f"archive file hash mismatch: {name}")
    expected_sum_names = sorted([*files, "manifest.json"])
    expected_sums = "".join(f"{sha(archive / name)}  {name}\n" for name in expected_sum_names)
    if (archive / "SHA256SUMS").read_text() != expected_sums:
        raise ValueError("archive SHA256SUMS mismatch")
    return manifest


def verify(run: Path, archive: Path, development: Path, registry: Path, model_dir: Path) -> dict[str, Any]:
    metrics_path = run / "metrics.json"
    metrics = json.loads(metrics_path.read_text())
    root = Path(__file__).resolve().parents[1]
    source_hashes = {
        "runner_sha256": root / "scripts/run_faustus_r75_h1.py",
        "independent_h1_verifier_sha256": Path(__file__).resolve(),
        "corpus_verifier_sha256": root / "scripts/verify_faustus_r75_corpus.py",
        "generator_sha256": root / "scripts/generate_faustus_r75_data.py",
        "parser_a_sha256": root / "scripts/audit_faustus_r75_parser_a_train_only_v2.py",
        "marker_engine_sha256": root / "experiments/faustus_minimal/marker_states.py",
        "oracle_sha256": root / "experiments/faustus_r75/oracle.py",
        "dependency_lock_sha256": root / "experiments/faustus_r75/requirements-lock.txt",
        "model_manifest_sha256": root / "experiments/r18_minilm_h1/model_manifest_v1.json",
    }
    for key, path in source_hashes.items():
        if metrics.get(key) != sha(path):
            raise ValueError(f"source hash mismatch: {key}")
    registry_sha = sha(registry)
    if metrics.get("registry_sha256") != registry_sha:
        raise ValueError("template registry hash mismatch")
    stage = metrics["stage"]
    if stage not in ("development", "confirmation"):
        raise ValueError("unknown H1 run stage")
    dev_manifest = verify_archive_manifest(development, "development")
    eval_manifest = verify_archive_manifest(archive, "development" if stage == "development" else "confirmation")
    if stage == "development" and development.resolve() != archive.resolve():
        raise ValueError("development run must evaluate the development archive")
    if metrics.get("development_manifest_sha256") != sha(development / "manifest.json"):
        raise ValueError("development archive manifest hash mismatch")
    if metrics.get("evaluation_manifest_sha256") != sha(archive / "manifest.json"):
        raise ValueError("evaluation archive manifest hash mismatch")
    for report_key, manifest, path in (("development_corpus_audit", dev_manifest, development),
                                       ("evaluation_corpus_audit", eval_manifest, archive)):
        audit = metrics.get(report_key, {})
        if (audit.get("status") != "INDEPENDENT_CORPUS_AUDIT_PASS"
                or audit.get("archive_manifest_sha256") != sha(path / "manifest.json")
                or audit.get("registry_sha256") != registry_sha
                or audit.get("stage") != manifest.get("stage")):
            raise ValueError(f"run does not bind a passing corpus audit: {report_key}")
    model_manifest = json.loads((root / "experiments/r18_minilm_h1/model_manifest_v1.json").read_text())
    model_record = metrics.get("model", {})
    if (model_record.get("id") != model_manifest["model_id"]
            or model_record.get("revision") != model_manifest["immutable_revision"]
            or model_record.get("tokenizer_padding_length") != 128
            or model_record.get("tokenizer_truncation_length") != 128
            or model_record.get("tokenizer_padding_direction") != "right"
            or model_record.get("pooling") != "attention-mask mean; L2 normalization"):
        raise ValueError("reported model/tokenizer configuration differs from registered setup")
    training = metrics.get("training", {})
    if (training.get("rows") != 10000 or training.get("seeds") != [7511, 7512, 7513]
            or training.get("C_grid") != [0.1, 1.0, 10.0]
            or training.get("lineages") != [f"L{i:03d}" for i in range(1, 13)]):
        raise ValueError("training data/model selection protocol mismatch")
    env = metrics.get("environment", {})
    if env.get("packages") != {"numpy": "2.3.5", "scikit-learn": "1.8.0", "onnxruntime": "1.32.0", "tokenizers": "0.23.3"}:
        raise ValueError("recorded packages differ from locked R75 environment")
    if "CPUExecutionProvider" not in env.get("providers", []):
        raise ValueError("recorded inference backend is not ONNX Runtime CPU")
    required_model_assets = {"tokenizer.json", "onnx/model_quint8_avx2.onnx"}
    assets = {item["path"]: item for item in model_manifest["artifacts"]}
    for relative in required_model_assets:
        item = assets.get(relative)
        path = (model_dir / relative).resolve()
        if (item is None or model_dir.resolve() not in path.parents or not path.is_file()
                or path.stat().st_size != item["size_bytes"] or sha(path) != item["sha256"]):
            raise ValueError(f"pinned model asset mismatch: {relative}")
    expected_encoder_bytes = sum(item["size_bytes"] for item in model_manifest["artifacts"]
                                 if item["path"] in required_model_assets)
    if metrics.get("model_capacity", {}).get("pinned_minilm_asset_bytes") != expected_encoder_bytes:
        raise ValueError("pinned encoder capacity mismatch")
    sums = {}
    for line in (run / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if name in sums or sha(run / name) != digest:
            raise ValueError(f"run artifact checksum mismatch: {name}")
        sums[name] = digest
    for required in ("predictions.jsonl", "bootstrap_draws.npz", "fitted_models.npz", "f_tfidf_vocabularies.json", "metrics.json"):
        if required not in sums:
            raise ValueError(f"missing checksummed artifact {required}")
    split = "validation" if metrics["stage"] == "development" else "confirmation"
    gold_rows = jsonl(archive / f"{split}_gold.jsonl")
    input_rows = jsonl(archive / f"{split}_inputs.jsonl")
    predictions = jsonl(run / "predictions.jsonl")
    if [x["story_id"] for x in predictions] != [x["story_id"] for x in gold_rows] or [x["story_id"] for x in input_rows] != [x["story_id"] for x in gold_rows]:
        raise ValueError("prediction/input/gold story IDs/order differ")
    expected_versions = {"numpy": "2.3.5", "scikit-learn": "1.8.0", "onnxruntime": "1.32.0", "tokenizers": "0.23.3"}
    if {name: importlib.metadata.version(name) for name in expected_versions} != expected_versions:
        raise ValueError("independent replay environment package versions differ from lock")
    model_replay = fit_and_replay(run, development, archive, stage, model_dir, predictions)
    story_scores = {route: [] for route in ROUTES}
    for truth, input_story, prediction in zip(gold_rows, input_rows, predictions):
        replayed = score_story(truth, input_story, prediction)
        for route in ROUTES:
            story_scores[route].append(replayed[route])
    expected_by_story = {route: [row for row in story_scores[route]] for route in ROUTES}
    if not close(expected_by_story, metrics["metrics_by_story"]):
        raise ValueError("independently replayed per-story metrics differ")
    pooled = {route: aggregate(story_scores[route]) for route in ROUTES}
    if not close(pooled, metrics["metrics_by_route"]):
        raise ValueError("independently replayed aggregate metrics differ")
    bootstrap_meta = metrics.get("bootstrap")
    if not bootstrap_meta:
        raise ValueError("scored run lacks its preregistered bootstrap")
    if bootstrap_meta.get("seed") != 7501 or bootstrap_meta.get("replicates") != 10000 or bootstrap_meta.get("unit") != "story_cluster":
        raise ValueError("bootstrap configuration differs from preregistration")
    by_story = []
    for prediction, truth, input_story in zip(predictions, gold_rows, input_rows):
        b, a = [], []
        for qpred, qgold, qinput in zip(prediction["queries"], truth["queries"], input_story["queries"]):
            match = QUERY_RE.fullmatch(qinput["text"])
            valid = match is not None and match.groups() == (qgold["elaboration_origin"], qgold["filler_origin"], qgold["target_id"])
            if valid:
                b.extend(float(qpred["predictions"][f"B_{seed}"]["correct"]) for seed in (7511, 7512, 7513))
                a.append(float(qpred["predictions"]["A"]["correct"]))
        if len(b) != 3 * len(a) or not a:
            raise ValueError("bootstrap query pairing invalid")
        b = np.asarray(b).reshape(-1, 3).mean(axis=1)
        by_story.append((float(b.mean()), float(np.mean(a))))
    differences = np.asarray([b - a for b, a in by_story])
    observed = float(differences.mean())
    rng = np.random.Generator(np.random.PCG64(int(bootstrap_meta["seed"])))
    draws = np.empty(int(bootstrap_meta["replicates"]))
    for i in range(len(draws)):
        draws[i] = float(np.mean(differences[rng.integers(0, len(differences), size=len(differences))]))
    interval = [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]
    saved = np.load(run / "bootstrap_draws.npz")["difference_draws"]
    if not close(observed, bootstrap_meta["observed_B_minus_A"]) or not close(interval, bootstrap_meta["ci95_percentile"]) or not np.array_equal(draws, saved):
        raise ValueError("bootstrap replay mismatch")
    replayed_bootstrap = {"observed_B_minus_A": observed, "ci95_percentile": interval}
    train_encoder = metrics["timing"]["train_embedding"]
    eval_encoder = metrics["timing"]["evaluation_embedding"]
    expected_eval_facts = 25 * len(gold_rows)
    for record, count, name in ((train_encoder, 10000, "train"), (eval_encoder, expected_eval_facts, "evaluation")):
        if len(record.get("active_tokens", [])) != count or len(record.get("sequence_tokens", [])) != count:
            raise ValueError(f"{name} token-length record count mismatch")
        if any(x < 1 or x > 128 for x in record["active_tokens"]) or any(x != 128 for x in record["sequence_tokens"]):
            raise ValueError(f"{name} token-length/padding record mismatch")
        if any(record.get(k, -1) < 0 for k in ("tokenization_seconds", "forward_pooling_seconds")):
            raise ValueError(f"{name} encoder timing is invalid")
    if metrics["timing"].get("peak_rss_kib", 0) <= 0:
        raise ValueError("missing process peak RSS measurement")
    adjudicated = adjudicate(metrics["stage"], pooled, replayed_bootstrap)
    if not close(adjudicated, metrics["decision"]) or metrics["status"] != adjudicated["status"]:
        raise ValueError("independent H1 adjudication differs")
    capacity = metrics["model_capacity"]
    if capacity["f_tfidf_vocabulary_bytes"] != (run / "f_tfidf_vocabularies.json").stat().st_size:
        raise ValueError("TF-IDF vocabulary capacity mismatch")
    saved_model_arrays = np.load(run / "fitted_models.npz")
    if capacity["fitted_parameter_array_bytes"] != sum(value.nbytes for key, value in saved_model_arrays.items()
                                                        if key.endswith("_coef") or key.endswith("_intercept")):
        raise ValueError("fitted model parameter byte count mismatch")
    if capacity["fitted_model_npz_bytes"] != (run / "fitted_models.npz").stat().st_size:
        raise ValueError("fitted model archive byte count mismatch")
    saved_times = metrics["timing"]["per_story_route_seconds"]
    if set(saved_times) != set(ROUTES) or any(len(saved_times[r]) != len(predictions) or any(x < 0 for x in saved_times[r]) for r in ROUTES):
        raise ValueError("route timing record shape/range mismatch")
    for route in ROUTES:
        query_n = sum(len(x["queries"]) for x in predictions)
        values = np.asarray(saved_times[route], dtype=np.float64)
        summary = metrics["timing"]["per_route_summary"][route]
        expected_summary = {"story_count": len(values), "query_count": query_n,
                            "p50_seconds_per_query_amortized_by_story": float(np.quantile(values / np.asarray([len(x["queries"]) for x in predictions]), .5)),
                            "p95_seconds_per_query_amortized_by_story": float(np.quantile(values / np.asarray([len(x["queries"]) for x in predictions]), .95)),
                            "queries_per_second": float(query_n / max(float(values.sum()), 1e-12)),
                            "full_story_seconds": values.tolist()}
        if not close(summary, expected_summary):
            raise ValueError(f"timing summary arithmetic mismatch: {route}")
    return {"status": "INDEPENDENT_H1_REPLAY_PASS", "stage": metrics["stage"], "stories": len(gold_rows),
            "routes": pooled, "development_manifest_sha256": sha(development / "manifest.json"),
            "evaluation_manifest_sha256": sha(archive / "manifest.json"), "registry_sha256": registry_sha,
            "text_to_edge_model_replay": model_replay, "run_sha256": sha(metrics_path)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--archive", type=Path, required=True, help="evaluation archive used by this run")
    ap.add_argument("--development", type=Path, required=True, help="development training archive used by this run")
    ap.add_argument("--registry", type=Path, required=True)
    ap.add_argument("--model-dir", type=Path, required=True, help="pinned MiniLM asset directory")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    with threadpool_limits(limits=1):
        result = verify(args.run.resolve(), args.archive.resolve(), args.development.resolve(),
                        args.registry.resolve(), args.model_dir.resolve())
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        path = args.output.resolve()
        if path.exists():
            raise FileExistsError(path)
        path.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
