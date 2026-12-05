#!/usr/bin/env python3
"""Synthetic held-out cue-family extraction screen for the partial KODIAK DFA."""
import argparse
import hashlib
import json
import os
import platform
import random
import sys
import time
from pathlib import Path

import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_recall_fscore_support

try:
    from . import relation_task_v2 as task
    from .marker_states import propagate, propose_collisions
except ImportError:
    import relation_task_v2 as task
    from marker_states import propagate, propose_collisions

LINKS = ("I", "D", "S", "C", "F", "V", "=", "#")
SEEDS = (101, 202, 303, 404, 505)
MODEL_SEEDS = (17, 23, 29, 31, 37)
BOOTSTRAP_SEED = 314159
BOOTSTRAP_N = 10_000
CUES = {
    "I": ("is an instance of", "is an example of", "belongs to the class", "is a member of", "is one item in", "is classified under", "is an individual of", "is a specific case of"),
    "D": ("is a subclass of", "is a subtype of", "is a kind of", "is a narrower category than", "is a specialization of", "is taxonomically below", "is a child category of", "is a more specific class than"),
    "S": ("has the slot", "defines the field", "contains the property", "includes the attribute", "declares the role", "has a field named", "provides the property", "uses the slot"),
    "C": ("requires values of type", "is constrained to type", "accepts only values of type", "has a value restriction of", "permits fillers from type", "is limited to type", "requires a filler that is a", "allows only instances of"),
    "F": ("is filled by", "has the filler", "contains the value", "is assigned the value", "has as its content", "takes the value", "is populated with", "has a value of"),
    "V": ("is viewed from perspective", "has the viewpoint", "is seen under view", "uses the perspective", "is considered through view", "has the interpretive frame", "is represented in view", "is observed from standpoint"),
    "=": ("is identical to", "refers to the same entity as", "is coreferential with", "denotes the same object as", "is another name for", "is an alias of", "co-refers with", "names the same individual as"),
    "#": ("is distinct from", "does not refer to the same entity as", "is noncoreferential with", "denotes a different object from", "is not an alias of", "is separate from", "does not corefer with", "names a different individual from"),
}
FRAMES = ("{a} {cue} {b}.", "According to the record, {a} {cue} {b}.", "The record states that {a} {cue} {b}.")
CLASSES = ("positive", "N1_near_miss", "N2_disjoint")


def sentence(link, family, realization, a="ARG1", b="ARG2"):
    cue = CUES[link][family]
    return FRAMES[realization].format(a=a, cue=cue, b=b)


def hand_rule(text):
    hits = [link for link in LINKS if CUES[link][0] in text.lower()]
    return hits[0] if len(hits) == 1 else None


def make_model(seed, c):
    features = FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), lowercase=True, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), lowercase=True, sublinear_tf=True)),
    ])
    return __import__("sklearn.pipeline", fromlist=["Pipeline"]).Pipeline([
        ("features", features),
        ("classifier", LogisticRegression(C=c, solver="lbfgs", max_iter=1000, random_state=seed)),
    ])


def train_data(seed, per_label, families):
    rng = random.Random(seed)
    texts, labels = [], []
    options = [(f, r) for f in families for r in range(3)]
    for link in LINKS:
        for i in range(per_label):
            family, realization = options[i % len(options)]
            # Vary the controlled entity tokens; spans are still supplied as ARG1/ARG2.
            a, b = f"ARG1{i % 7}", f"ARG2{(i * 3) % 11}"
            text = sentence(link, family, realization, a, b)
            texts.append(text); labels.append(link)
    order = list(range(len(texts))); rng.shuffle(order)
    return [texts[i] for i in order], [labels[i] for i in order]


def edge_statements(graph, seed, index):
    # Recover each asserted fact from the generator's path-traversal adjacency.
    facts = set()
    for src, edges in graph.items():
        for link, inverse, dst in edges:
            facts.add((dst, link, src) if inverse else (src, link, dst))
    rows = []
    for j, (src, link, dst) in enumerate(sorted(facts)):
        # Test cue family 7 only. Direction is carried by the supplied spans.
        text = sentence(link, 7, (seed + index + j) % len(FRAMES))
        rows.append({"source": src, "destination": dst, "gold_link": link, "text": text})
    return rows


def compile_predictions(statements, predict):
    graph = {}
    for row in statements:
        link = predict(row["text"])
        if link is None:
            continue
        src, dst = row["source"], row["destination"]
        graph.setdefault(src, []).append((link, False, dst))
        graph.setdefault(dst, []).append((link, True, src))
    return graph


def candidate(graph, origins, target):
    rows = propose_collisions(propagate(graph, origins))
    return any(x["suggestion_class"] == "Double Elaboration" and x["concept"] == target for x in rows)


def development_check():
    assert len(CUES) == 8 and all(len(v) == 8 for v in CUES.values())
    assert all(hand_rule(sentence(link, 0, 0)) == link for link in LINKS)
    assert all(hand_rule(sentence(link, 7, 0)) is None for link in LINKS)
    assert task.check_development_fixtures() == 27
    # Check that typed facts reconstructed from path adjacencies preserve the DFA labels.
    for label in CLASSES:
        base = task.generate_base(17, 1, label, 1, 1)
        assert task.independent_label(base["graph"], base["origins"], base["target"]) == (label == "positive")
    return {"status": "PASS", "checks": 36}


def stratified_bootstrap(rows):
    # First average paired B-A effects over graph examples within each query stratum,
    # then model seeds; resample seed and graph examples at their registered levels.
    strata = {}
    for row in rows:
        key = (row["model_seed"], row["class"], row["prefix_d"], row["suffix_d"], row["seed"], row["example_index"])
        strata.setdefault(key, {})[row["system"]] = int(row["correct"])
    by_group = {}
    for (model_seed, cls, p, q, _graph_seed, _example_index), pred in strata.items():
        by_group.setdefault((model_seed, cls, p, q), []).append(pred["B"] - pred["A"])
    rng = random.Random(BOOTSTRAP_SEED)
    vals = []
    for _ in range(BOOTSTRAP_N):
        sampled_seeds = [rng.choice(MODEL_SEEDS) for _ in MODEL_SEEDS]
        seedmeans = []
        for seed in sampled_seeds:
            clsmeans = []
            for cls in CLASSES:
                shape_means = []
                for p in range(3):
                    for q in range(3):
                        group = by_group[(seed, cls, p, q)]
                        shape_means.append(sum(rng.choice(group) for _ in group) / len(group))
                clsmeans.append(sum(shape_means) / len(shape_means))
            seedmeans.append(sum(clsmeans) / len(clsmeans))
        vals.append(sum(seedmeans) / len(seedmeans))
    vals.sort()
    return {"method": "hierarchical paired bootstrap over model seeds then graphs within class x path-shape", "replicates": BOOTSTRAP_N, "seed": BOOTSTRAP_SEED, "ci95_low": vals[249], "ci95_high": vals[9749]}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(datadir):
    """Freeze all generated inputs without fitting/scoring any evaluation case."""
    datadir.mkdir(parents=True, exist_ok=False)
    train_rows = []
    for model_seed in MODEL_SEEDS:
        for split, data_seed, count, fams in (
            ("train", model_seed, 300, range(6)),
            ("validation", model_seed + 1000, 100, (6,)),
        ):
            texts, labels = train_data(data_seed, count, fams)
            train_rows.extend({"model_seed": model_seed, "split": split, "text": t, "label": y} for t, y in zip(texts, labels))
    query_rows = []
    for graph_seed in SEEDS:
        example_index = 0
        for cls in CLASSES:
            for p in range(3):
                for q in range(3):
                    for _ in range(10):
                        base = task.generate_base(graph_seed, example_index, cls, p, q)
                        independent = task.independent_label(base["graph"], base["origins"], base["target"])
                        if independent != (cls == "positive"):
                            raise AssertionError("oracle labeler disagreement during data lock")
                        query_rows.append({"seed": graph_seed, "example_index": example_index, "class": cls, "prefix_d": p, "suffix_d": q, "gold": cls == "positive", "graph": base["graph"], "origins": base["origins"], "target": base["target"], "statements": edge_statements(base["graph"], graph_seed, example_index)})
                        example_index += 1
    train_path = datadir / "train_validation.jsonl"
    query_path = datadir / "locked_queries.jsonl"
    train_path.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in train_rows))
    query_path.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in query_rows))
    manifest = {"status": "LOCKED_INPUTS_PRE_EVALUATION", "script_sha256": sha256(Path(__file__)), "train_validation_sha256": sha256(train_path), "locked_queries_sha256": sha256(query_path), "query_count": len(query_rows), "train_validation_row_count": len(train_rows), "graph_seeds": SEEDS, "model_seeds": MODEL_SEEDS, "note": "No models were fit and no evaluation predictions or aggregate outcomes were inspected when these files were prepared."}
    (datadir / "input_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


def run(outdir, datadir):
    # Refuse accidental overwrite so every run remains an immutable artifact.
    outdir.mkdir(parents=True, exist_ok=False)
    input_manifest = json.loads((datadir / "input_manifest.json").read_text())
    train_path, query_path = datadir / "train_validation.jsonl", datadir / "locked_queries.jsonl"
    if sha256(train_path) != input_manifest["train_validation_sha256"] or sha256(query_path) != input_manifest["locked_queries_sha256"]:
        raise RuntimeError("locked input hash mismatch")
    training = [json.loads(x) for x in train_path.read_text().splitlines()]
    queries = [json.loads(x) for x in query_path.read_text().splitlines()]
    rows = []
    all_statements = []
    edge_rows = []
    model_meta = []
    start_train = time.perf_counter()
    for model_seed in MODEL_SEEDS:
        train = [r for r in training if r["model_seed"] == model_seed and r["split"] == "train"]
        dev = [r for r in training if r["model_seed"] == model_seed and r["split"] == "validation"]
        x, y = [r["text"] for r in train], [r["label"] for r in train]
        xv, yv = [r["text"] for r in dev], [r["label"] for r in dev]
        best = None
        for c in (0.1, 1, 10):
            model = make_model(model_seed, c)
            model.fit(x, y)
            score = f1_score(yv, model.predict(xv), labels=LINKS, average="macro")
            if best is None or score > best[0] or (score == best[0] and c < best[1]):
                best = (score, c, model)
        model_meta.append({"model_seed": model_seed, "selected_C": best[1], "validation_macro_f1": best[0], "train_statements": len(x), "validation_statements": len(xv)})
        for base in queries:
            statements = base["statements"]
            all_statements.extend({"model_seed": model_seed, "graph_seed": base["seed"], "example_index": base["example_index"], "class": base["class"], "prefix_d": base["prefix_d"], "suffix_d": base["suffix_d"], **s} for s in statements)
            prediction_cache = {}
            def cached_predict(text):
                if text not in prediction_cache:
                    prediction_cache[text] = best[2].predict([text])[0]
                return prediction_cache[text]
            systems = {
                "O": base["graph"],
                "A": compile_predictions(statements, hand_rule),
                "B": compile_predictions(statements, cached_predict),
            }
            for system, graph in systems.items():
                pred = candidate(graph, base["origins"], base["target"])
                rows.append({"model_seed": model_seed, "seed": base["seed"], "example_index": base["example_index"], "class": base["class"], "prefix_d": base["prefix_d"], "suffix_d": base["suffix_d"], "system": system, "gold": base["gold"], "predicted": bool(pred), "correct": bool(pred) == base["gold"], "edge_count": sum(map(len, graph.values()))})
            gold_edges = {(src, link, inv, dst) for src, es in base["graph"].items() for link, inv, dst in es}
            for system in ("A", "B"):
                got = {(src, link, inv, dst) for src, es in systems[system].items() for link, inv, dst in es}
                edge_rows.append({"model_seed": model_seed, "seed": base["seed"], "example_index": base["example_index"], "system": system,
                    "gold_edges": len(gold_edges), "predicted_edges": len(got), "tp": len(gold_edges & got), "fp": len(got - gold_edges), "fn": len(gold_edges - got)})
    train_seconds = time.perf_counter() - start_train
    (outdir / "statements.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in all_statements))
    (outdir / "predictions.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in rows))
    (outdir / "edge_counts.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in edge_rows))
    # Aggregate paired candidate effects and edge micro-F1 by model seed.
    target = {}
    for r in rows:
        target.setdefault((r["model_seed"], r["seed"], r["example_index"]), {})[r["system"]] = r
    gains = {str(ms): sum(v["B"]["correct"] - v["A"]["correct"] for (m, _, _), v in target.items() if m == ms) / sum(1 for m, _, _ in target if m == ms) for ms in MODEL_SEEDS}
    edge_summary = {}
    for system in ("A", "B"):
        es = [r for r in edge_rows if r["system"] == system]
        tp, fp, fn = (sum(r[k] for r in es) for k in ("tp", "fp", "fn"))
        edge_summary[system] = {"micro_precision": tp / max(1, tp + fp), "micro_recall": tp / max(1, tp + fn), "micro_f1": 2 * tp / max(1, 2 * tp + fp + fn), "counts": {"tp": tp, "fp": fp, "fn": fn}}
    accuracy = {s: sum(r["correct"] for r in rows if r["system"] == s) / sum(1 for r in rows if r["system"] == s) for s in ("O", "A", "B")}
    accuracy_by_class = {cls: {s: sum(r["correct"] for r in rows if r["system"] == s and r["class"] == cls) / sum(1 for r in rows if r["system"] == s and r["class"] == cls) for s in ("O", "A", "B")} for cls in CLASSES}
    boot_rows = [r for r in rows if r["system"] in ("A", "B")]
    ci = stratified_bootstrap(boot_rows)
    gain = accuracy["B"] - accuracy["A"]
    status = "PASS" if gain >= .02 and ci["ci95_low"] > 0 and sum(g > 0 for g in gains.values()) >= 4 and edge_summary["B"]["micro_f1"] > edge_summary["A"]["micro_f1"] else ("FAIL" if ci["ci95_high"] <= 0 else "UNCERTAIN")
    summary = {"status": status, "synthetic_only": True, "accuracy": accuracy, "accuracy_by_class": accuracy_by_class, "B_minus_A_pp": gain * 100, "per_model_seed_gain": gains, "edge_micro": edge_summary, "bootstrap": ci, "validation": model_meta, "query_count_per_system": len(rows) // 3, "paired_queries_per_model_seed": len(rows) // 15, "wall_train_and_eval_seconds": train_seconds}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"protocol": "research/R1_SYNTHETIC_SURFACE_H1_PLAN.md", "protocol_registered_commit": "b79d2d97a69224425a886b2c0eff754878970742", "predata_scope_amendment_commit": "15230b7d413b3c94a05727b8436066eecb54ab18", "input_manifest": input_manifest, "experiment_script_sha256": sha256(Path(__file__)), "development_check": development_check(), "graph_seeds": SEEDS, "model_seeds": MODEL_SEEDS, "bootstrap_seed": BOOTSTRAP_SEED, "python": sys.version, "platform": platform.platform(), "numpy": np.__version__, "sklearn": sklearn.__version__, "OMP_NUM_THREADS": os.getenv("OMP_NUM_THREADS"), "MKL_NUM_THREADS": os.getenv("MKL_NUM_THREADS"), "notes": ["project-authored synthetic text and graph", "all argument spans supplied", "test cue family 7 only", "no external model or corpus", "H1 synthetic only; H2, H3 and historical causation not evaluated"]}
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def summarize_saved(rawdir):
    """Recompute registered aggregate statistics from immutable prediction files."""
    rows = [json.loads(x) for x in (rawdir / "predictions.jsonl").read_text().splitlines()]
    edge_rows = [json.loads(x) for x in (rawdir / "edge_counts.jsonl").read_text().splitlines()]
    target = {}
    for r in rows:
        target.setdefault((r["model_seed"], r["seed"], r["example_index"]), {})[r["system"]] = r
    gains = {str(ms): sum(v["B"]["correct"] - v["A"]["correct"] for (m, _, _), v in target.items() if m == ms) / sum(1 for m, _, _ in target if m == ms) for ms in MODEL_SEEDS}
    edge_summary = {}
    for system in ("A", "B"):
        es = [r for r in edge_rows if r["system"] == system]
        tp, fp, fn = (sum(r[k] for r in es) for k in ("tp", "fp", "fn"))
        edge_summary[system] = {"micro_precision": tp / max(1, tp + fp), "micro_recall": tp / max(1, tp + fn), "micro_f1": 2 * tp / max(1, 2 * tp + fp + fn), "counts": {"tp": tp, "fp": fp, "fn": fn}}
    accuracy = {s: sum(r["correct"] for r in rows if r["system"] == s) / sum(1 for r in rows if r["system"] == s) for s in ("O", "A", "B")}
    accuracy_by_class = {cls: {s: sum(r["correct"] for r in rows if r["system"] == s and r["class"] == cls) / sum(1 for r in rows if r["system"] == s and r["class"] == cls) for s in ("O", "A", "B")} for cls in CLASSES}
    ci = stratified_bootstrap([r for r in rows if r["system"] in ("A", "B")])
    gain = accuracy["B"] - accuracy["A"]
    status = "PASS" if gain >= .02 and ci["ci95_low"] > 0 and sum(g > 0 for g in gains.values()) >= 4 and edge_summary["B"]["micro_f1"] > edge_summary["A"]["micro_f1"] else ("FAIL" if ci["ci95_high"] <= 0 else "UNCERTAIN")
    relation_metrics = json.loads((rawdir / "relation_label_metrics.json").read_text()) if (rawdir / "relation_label_metrics.json").exists() else None
    summary = {"status": status, "synthetic_only": True, "accuracy": accuracy, "accuracy_by_class": accuracy_by_class, "B_minus_A_pp": gain * 100, "per_model_seed_gain": gains, "edge_micro": edge_summary, "relation_label_metrics": relation_metrics, "bootstrap": ci, "prediction_rows": len(rows), "query_count_per_system": len(rows) // 3, "paired_queries_per_model_seed": len(rows) // 15, "aggregation_from_saved_raw_predictions": True}
    (rawdir / "summary_recomputed.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def save_statement_predictions(datadir, rawdir):
    """Recover per-assertion predictions and edge-label metrics from locked inputs."""
    input_manifest = json.loads((datadir / "input_manifest.json").read_text())
    if sha256(datadir / "train_validation.jsonl") != input_manifest["train_validation_sha256"] or sha256(datadir / "locked_queries.jsonl") != input_manifest["locked_queries_sha256"]:
        raise RuntimeError("locked input hash mismatch")
    train_rows = [json.loads(x) for x in (datadir / "train_validation.jsonl").read_text().splitlines()]
    queries = [json.loads(x) for x in (datadir / "locked_queries.jsonl").read_text().splitlines()]
    rows, selections = [], []
    for model_seed in MODEL_SEEDS:
        train = [r for r in train_rows if r["model_seed"] == model_seed and r["split"] == "train"]
        dev = [r for r in train_rows if r["model_seed"] == model_seed and r["split"] == "validation"]
        x, y = [r["text"] for r in train], [r["label"] for r in train]
        xv, yv = [r["text"] for r in dev], [r["label"] for r in dev]
        best = None
        for c in (0.1, 1, 10):
            model = make_model(model_seed, c)
            model.fit(x, y)
            score = f1_score(yv, model.predict(xv), labels=LINKS, average="macro")
            if best is None or score > best[0] or (score == best[0] and c < best[1]):
                best = (score, c, model)
        selections.append({"model_seed": model_seed, "selected_C": best[1], "validation_macro_f1": best[0]})
        cache = {}
        for query in queries:
            for statement in query["statements"]:
                text = statement["text"]
                if text not in cache:
                    cache[text] = best[2].predict([text])[0]
                rows.append({"model_seed": model_seed, "graph_seed": query["seed"], "example_index": query["example_index"], "class": query["class"], "prefix_d": query["prefix_d"], "suffix_d": query["suffix_d"], "text": text, "gold_link": statement["gold_link"], "A_predicted_link": hand_rule(text), "B_predicted_link": cache[text]})
    outpath = rawdir / "statement_predictions.jsonl"
    outpath.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    metrics = {}
    gold = [r["gold_link"] for r in rows]
    for system, field in (("A", "A_predicted_link"), ("B", "B_predicted_link")):
        pred = [r[field] or "__NO_LINK__" for r in rows]
        # Missing links are false negatives for every eight-way source label.
        precision, recall, f1, _ = precision_recall_fscore_support(gold, pred, labels=LINKS, zero_division=0)
        metrics[system] = {"macro_f1_8_labels": f1_score(gold, pred, labels=LINKS, average="macro", zero_division=0), "micro_f1_8_labels": f1_score(gold, pred, labels=LINKS, average="micro", zero_division=0), "accuracy": sum(a == b for a, b in zip(gold, pred)) / len(gold), "per_label": {link: {"precision": float(precision[i]), "recall": float(recall[i]), "f1": float(f1[i])} for i, link in enumerate(LINKS)}, "n_statements": len(gold)}
    artifact = {"metrics": metrics, "validation_selection": selections, "statement_prediction_sha256": sha256(outpath), "analysis_script_sha256": sha256(Path(__file__)), "status": "SYNTHETIC_TEST_CUE_FAMILY_ONLY"}
    (rawdir / "relation_label_metrics.json").write_text(json.dumps(artifact, indent=2) + "\n")
    print(json.dumps(artifact, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    p.add_argument("--out", type=Path)
    p.add_argument("--prepare", type=Path, help="create locked inputs only; no scoring")
    p.add_argument("--data", type=Path, help="locked input directory produced by --prepare")
    p.add_argument("--summarize", type=Path, help="recompute metrics from saved predictions.jsonl and edge_counts.jsonl")
    p.add_argument("--extract-analysis", nargs=2, metavar=("DATA", "RAW"), help="fit registered models and save per-statement test predictions")
    a = p.parse_args()
    if a.check:
        print(json.dumps(development_check(), indent=2)); return
    if a.prepare is not None:
        prepare(a.prepare); return
    if a.summarize is not None:
        summarize_saved(a.summarize); return
    if a.extract_analysis is not None:
        save_statement_predictions(Path(a.extract_analysis[0]), Path(a.extract_analysis[1])); return
    if a.out is None or a.data is None:
        p.error("--out and --data required unless --check or --prepare")
    run(a.out, a.data)


if __name__ == "__main__":
    main()
