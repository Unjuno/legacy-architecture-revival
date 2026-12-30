#!/usr/bin/env python3
"""Independent audit for R84 generated input/gold archives.

This file deliberately does not import generate_data.py, marker_runtime.py,
or train_mlp.py. An optional fresh subprocess replay imports only NumPy serving.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import networkx as nx


FIT_SEEDS = [83011, 83013, 83017, 83019, 83029]
DEV_SEEDS = [84011, 84013, 84017, 84019, 84029]
CONFIRM_SEEDS = [85011, 85013, 85017, 85019, 85029]


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                rows.append(json.loads(line))
            except Exception as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
    return rows


def independent_distances(edges: list[list[int]], facts: list[int]) -> list[int | None]:
    adjacency: list[list[int]] = [[] for _ in range(16)]
    for source, target in edges:
        adjacency[source].append(target)
    distances: list[int | None] = [None] * 16
    queue: deque[int] = deque()
    for fact in facts:
        if distances[fact] is None:
            distances[fact] = 0
            queue.append(fact)
    while queue:
        node = queue.popleft()
        distance = distances[node]
        assert distance is not None
        for next_node in adjacency[node]:
            if distances[next_node] is None:
                distances[next_node] = distance + 1
                queue.append(next_node)
    return distances


def graph_from_edges(edges: list[list[int]]) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_nodes_from(range(16))
    graph.add_edges_from((int(a), int(b)) for a, b in edges)
    return graph


def graph_signature(graph: nx.DiGraph) -> tuple[Any, ...]:
    return (tuple(sorted(graph.nodes())), tuple(sorted(graph.edges())))


def verify_sumfile(root: Path) -> None:
    path = root / "SHA256SUMS"
    if not path.exists():
        raise ValueError(f"missing archive checksum file: {path}")
    seen = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        expected, name = line.split("  ", 1)
        if name in seen or name == "SHA256SUMS":
            raise ValueError(f"duplicate or recursive checksum entry at {path}:{line_number}")
        seen.add(name)
        file_path = root / name
        if not file_path.is_file() or sha_file(file_path) != expected:
            raise ValueError(f"checksum mismatch: {file_path}")
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    if seen != actual:
        raise ValueError(f"checksum manifest coverage mismatch: missing={sorted(actual-seen)}, extra={sorted(seen-actual)}")


def iter_topologies(root: Path):
    for name in ["fit.jsonl", "dev.jsonl", "confirm_inputs.jsonl"]:
        path = root / name
        if path.exists():
            for row in read_jsonl(path):
                yield row["theory_id"], row["edges"]


def verify_isomorphism_disjoint(roots: list[Path]) -> int:
    buckets: dict[str, list[tuple[str, nx.DiGraph, Path]]] = defaultdict(list)
    signatures: set[tuple[Any, ...]] = set()
    comparisons = 0
    for root in roots:
        for theory_id, edges in iter_topologies(root):
            graph = graph_from_edges(edges)
            signature = graph_signature(graph)
            if signature in signatures:
                raise ValueError(f"exact labeled graph duplicate detected: {root}/{theory_id}")
            signatures.add(signature)
            whash = nx.weisfeiler_lehman_graph_hash(graph, iterations=4, digest_size=16)
            for old_id, old_graph, old_root in buckets[whash]:
                comparisons += 1
                if nx.is_isomorphic(graph, old_graph):
                    raise ValueError(f"isomorphic graph leakage: {old_root}/{old_id} and {root}/{theory_id}")
            buckets[whash].append((theory_id, graph, root))
    return comparisons


def validate_common_theory(row: dict[str, Any], split: str, theory_index: int) -> None:
    if row.get("split") != split:
        raise ValueError(f"split field mismatch: {row.get('theory_id')}")
    if row.get("n_nodes") != 16:
        raise ValueError(f"wrong node count: {row.get('theory_id')}")
    edges = row.get("edges")
    if not isinstance(edges, list) or not edges:
        raise ValueError(f"missing edges: {row.get('theory_id')}")
    if edges != sorted(edges) or len(edges) != len({tuple(x) for x in edges}):
        raise ValueError(f"unsorted or duplicate edges: {row.get('theory_id')}")
    for edge in edges:
        if len(edge) != 2 or any(not isinstance(x, int) or not 0 <= x < 16 for x in edge):
            raise ValueError(f"invalid edge: {row.get('theory_id')}")
        if edge[0] == edge[1]:
            raise ValueError(f"self-loop not allowed by frozen generator: {row.get('theory_id')}")
    expected_seed = row["cluster_seed"] * 2_000_003 + row["graph_index"] * 10_000 + row["trial"]
    if row.get("rng_seed") != expected_seed:
        raise ValueError(f"RNG seed formula mismatch: {row.get('theory_id')}")
    if row.get("seed_cluster_index") not in range(5) or row.get("graph_index") != theory_index:
        raise ValueError(f"seed cluster/index mismatch: {row.get('theory_id')}")


def verify_labeled_split(path: Path, split: str, expected_seeds: list[int]) -> dict[str, Any]:
    rows = read_jsonl(path)
    if len(rows) != 1000:
        raise ValueError(f"{path} must contain 1000 theories, found {len(rows)}")
    allowed_depths = {"fit": [1, 2, 3, 4], "dev": [1, 2, 3, 4]}[split]
    expected_per_positive_depth = 4
    if split in {"fit", "dev"}:
        expected_groups = {f"positive_depth_{d}": expected_per_positive_depth for d in allowed_depths}
        expected_groups["negative"] = 16
    theory_ids = set()
    queries_total = 0
    for idx, row in enumerate(rows):
        validate_common_theory(row, split, idx % 200)
        cluster_index = idx // 200
        if row.get("seed_cluster_index") != cluster_index:
            raise ValueError(f"non-contiguous seed cluster: {row.get('theory_id')}")
        if row.get("cluster_seed") != expected_seeds[cluster_index]:
            raise ValueError(f"unexpected generator seed: {row.get('theory_id')}")
        if row["theory_id"] in theory_ids:
            raise ValueError(f"duplicate theory ID: {row['theory_id']}")
        theory_ids.add(row["theory_id"])
        if row.get("theory_id") != f"{split}_c{cluster_index}_g{idx % 200:04d}":
            raise ValueError(f"theory ID/order mismatch: {row.get('theory_id')}")
        groups = row.get("queries_by_stratum")
        if set(groups or {}) != set(expected_groups):
            raise ValueError(f"unexpected strata in {row['theory_id']}")
        seen_pairs = set()
        for stratum, expected_count in expected_groups.items():
            group = groups[stratum]
            if len(group) != expected_count:
                raise ValueError(f"wrong query count {stratum}: {row['theory_id']}")
            if [q["query_sha256"] for q in group] != sorted(q["query_sha256"] for q in group):
                raise ValueError(f"query order mismatch: {row['theory_id']} {stratum}")
            for q in group:
                facts = q.get("facts")
                target = q.get("target")
                if not facts or facts != sorted(set(facts)) or any(x not in range(16) for x in facts) or target not in range(16):
                    raise ValueError(f"invalid query structure: {row['theory_id']}")
                pair = (tuple(facts), target)
                if pair in seen_pairs:
                    raise ValueError(f"duplicate query pair: {row['theory_id']}")
                seen_pairs.add(pair)
                body = {"facts": facts, "target": target}
                qhash = sha_bytes(canonical(body))
                if q.get("query_sha256") != qhash:
                    raise ValueError(f"query hash mismatch: {row['theory_id']}")
                if q.get("query_id") != hashlib.sha256(f"{row['theory_id']}:{qhash}".encode()).hexdigest():
                    raise ValueError(f"query ID mismatch: {row['theory_id']}")
                distances = independent_distances(row["edges"], facts)
                distance = distances[target]
                if stratum == "negative":
                    if q["label"] != 0 or q["shortest_depth"] is not None or distance is not None:
                        raise ValueError(f"negative label/oracle mismatch: {row['theory_id']}")
                else:
                    expected_depth = int(stratum.rsplit("_", 1)[1])
                    if q["label"] != 1 or q["shortest_depth"] != expected_depth or distance != expected_depth:
                        raise ValueError(f"positive label/depth/oracle mismatch: {row['theory_id']}")
                queries_total += 1
    return {"split": split, "theories": len(rows), "queries": queries_total, "clusters": 5}


def verify_confirmation(root: Path) -> dict[str, Any]:
    input_rows = read_jsonl(root / "confirm_inputs.jsonl")
    gold_rows = read_jsonl(root / "confirm_gold.jsonl")
    subset_rows = read_jsonl(root / "timing_subsets.jsonl")
    if not (len(input_rows) == len(gold_rows) == len(subset_rows) == 1000):
        raise ValueError("confirmation input/gold/subset row counts must all be 1000")
    for idx, (inp, gold, subsets) in enumerate(zip(input_rows, gold_rows, subset_rows)):
        allowed_input_keys = {"theory_id", "n_nodes", "edges", "queries"}
        if set(inp) != allowed_input_keys or inp.get("n_nodes") != 16:
            raise ValueError(f"confirmation input schema leak or mismatch: {inp.get('theory_id')}")
        if not isinstance(inp.get("edges"), list) or inp["edges"] != sorted(inp["edges"]):
            raise ValueError(f"confirmation edge ordering mismatch: {inp['theory_id']}")
        if any(len(e) != 2 or any(not isinstance(x, int) or not 0 <= x < 16 for x in e) or e[0] == e[1] for e in inp["edges"]):
            raise ValueError(f"invalid confirmation edge: {inp['theory_id']}")
        allowed_query_keys = {"query_id", "query_sha256", "facts", "target"}
        if any(set(q) != allowed_query_keys for q in inp["queries"]):
            raise ValueError(f"confirmation query has label metadata: {inp['theory_id']}")
        if inp["theory_id"] != gold["theory_id"] or inp["theory_id"] != subsets["theory_id"]:
            raise ValueError(f"confirmation theory ID mismatch at row {idx}")
        if inp["theory_id"] != f"confirm_c{idx // 200}_g{idx % 200:04d}":
            raise ValueError(f"confirmation theory ID/order mismatch at row {idx}")
        if gold.get("seed_cluster_index") != idx // 200 or gold.get("graph_index") != idx % 200:
            raise ValueError(f"confirmation order/index mismatch: {inp['theory_id']}")
        if gold.get("cluster_seed") != CONFIRM_SEEDS[idx // 200]:
            raise ValueError(f"confirmation seed mismatch: {inp['theory_id']}")
        if gold.get("trial") not in range(1000):
            raise ValueError(f"confirmation trial out of range: {inp['theory_id']}")
        expected_seed = gold["cluster_seed"] * 2_000_003 + gold["graph_index"] * 10_000 + gold["trial"]
        if gold.get("rng_seed") != expected_seed:
            raise ValueError(f"confirmation RNG formula mismatch: {inp['theory_id']}")
        gold_by_id = {q["query_id"]: q for q in gold["gold"]}
        input_by_id = {q["query_id"]: q for q in inp["queries"]}
        if len(inp["queries"]) != 256 or len(gold["gold"]) != 256 or len(input_by_id) != 256 or len(gold_by_id) != 256 or set(input_by_id) != set(gold_by_id):
            raise ValueError(f"confirmation input/gold query IDs do not align: {inp['theory_id']}")
        if len(inp["edges"]) != len({tuple(edge) for edge in inp["edges"]}):
            raise ValueError(f"duplicate confirmation edge: {inp['theory_id']}")
        seen = set()
        for qid, q in input_by_id.items():
            facts = q["facts"]
            target = q["target"]
            if not facts or facts != sorted(set(facts)) or any(x not in range(16) for x in facts) or target not in range(16):
                raise ValueError(f"invalid confirmation query: {inp['theory_id']}")
            pair = (tuple(facts), target)
            if pair in seen:
                raise ValueError(f"duplicate confirmation query: {inp['theory_id']}")
            seen.add(pair)
            query_hash = sha_bytes(canonical({"facts": facts, "target": target}))
            if q["query_sha256"] != query_hash or qid != hashlib.sha256(f"{inp['theory_id']}:{query_hash}".encode()).hexdigest():
                raise ValueError(f"confirmation query hash mismatch: {inp['theory_id']}")
            gold_q = gold_by_id[qid]
            if gold_q["query_sha256"] != query_hash:
                raise ValueError(f"confirmation gold input hash mismatch: {inp['theory_id']}")
            distance = independent_distances(inp["edges"], facts)[target]
            if distance is None:
                if gold_q["label"] != 0 or gold_q["shortest_depth"] is not None or gold_q["stratum"] != "negative":
                    raise ValueError(f"confirmation negative label mismatch: {inp['theory_id']}")
            else:
                if gold_q["label"] != 1 or gold_q["shortest_depth"] != distance or gold_q["stratum"] != f"positive_depth_{distance}":
                    raise ValueError(f"confirmation positive label/depth mismatch: {inp['theory_id']}")
        depth_counts = {d: sum(q["stratum"] == f"positive_depth_{d}" for q in gold["gold"]) for d in range(5, 9)}
        if depth_counts != {5: 32, 6: 32, 7: 32, 8: 32}:
            raise ValueError(f"confirmation depth balance mismatch: {inp['theory_id']} {depth_counts}")
        if sum(q["label"] == 0 for q in gold["gold"]) != 128:
            raise ValueError(f"confirmation label balance mismatch: {inp['theory_id']}")
        by_qid = {q["query_id"]: q for q in gold["gold"]}
        qsets = subsets["query_ids_by_q"]
        if set(qsets) != {"1", "16", "64", "256"}:
            raise ValueError(f"confirmation density keys mismatch: {inp['theory_id']}")
        for q, expected_count in [(1, 1), (16, 16), (64, 64), (256, 256)]:
            ids = qsets[str(q)]
            if len(ids) != expected_count or len(set(ids)) != expected_count or any(x not in by_qid for x in ids):
                raise ValueError(f"confirmation Q={q} subset invalid: {inp['theory_id']}")
        set1, set16, set64, set256 = (set(qsets[str(q)]) for q in [1, 16, 64, 256])
        if not (set1 <= set16 <= set64 <= set256):
            raise ValueError(f"confirmation query density nesting mismatch: {inp['theory_id']}")
        for q, depths, negs in [(16, range(5, 9), 8), (64, range(5, 9), 32), (256, range(5, 9), 128)]:
            chosen = [by_qid[x] for x in qsets[str(q)]]
            if sum(x["label"] == 0 for x in chosen) != negs:
                raise ValueError(f"confirmation Q={q} negative balance mismatch: {inp['theory_id']}")
            expected_per_depth = {16: 2, 64: 8, 256: 32}[q]
            if any(sum(x["stratum"] == f"positive_depth_{d}" for x in chosen) != expected_per_depth for d in depths):
                raise ValueError(f"confirmation Q={q} depth balance mismatch: {inp['theory_id']}")
        assigned_strata = [f"positive_depth_{d}" for d in range(5, 9)] + ["negative"]
        q1 = by_qid[qsets["1"][0]]
        if q1["stratum"] != assigned_strata[gold["graph_index"] % 5]:
            raise ValueError(f"confirmation Q=1 stratum assignment mismatch: {inp['theory_id']}")
    return {"split": "confirm", "theories": len(input_rows), "queries": 256 * len(input_rows), "labels_separated": True}


def verify_prediction_archive(root: Path) -> dict[str, Any]:
    """Independent route/output checks, invoked once runners are implemented."""
    pred_path = root / "predictions.jsonl"
    if not pred_path.exists():
        raise ValueError(f"missing predictions: {pred_path}")
    predictions = read_jsonl(pred_path)
    expected_hash = sha_file(pred_path)
    manifest_path = root / "prediction_manifest.json"
    if not manifest_path.exists():
        raise ValueError("missing prediction manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("predictions_sha256") != expected_hash:
        raise ValueError("prediction hash mismatch")
    return {"prediction_rows": len(predictions), "prediction_sha256": expected_hash, "status": "PREDICTION_AUDIT_SCAFFOLD"}


def verify_dev_predictions(data_path: Path, prediction_path: Path) -> dict[str, Any]:
    """Independent label replay for one indexed prediction stream."""
    data_rows = read_jsonl(data_path)
    prediction_rows = read_jsonl(prediction_path)
    if len(prediction_rows) == 0:
        raise ValueError("empty development prediction stream")
    expected = []
    for theory in data_rows:
        for stratum in sorted(theory["queries_by_stratum"]):
            for query in theory["queries_by_stratum"][stratum]:
                expected.append((theory["theory_id"], query["query_id"], query["label"], query["facts"], query["target"], theory["edges"]))
    if len(expected) != len(prediction_rows):
        raise ValueError(f"prediction row count mismatch: {len(prediction_rows)} != {len(expected)}")
    correct = 0
    for idx, (prediction, item) in enumerate(zip(prediction_rows, expected)):
        theory_id, query_id, label, facts, target, edges = item
        if prediction.get("theory_id") != theory_id or prediction.get("query_id") != query_id or prediction.get("index") != idx:
            raise ValueError(f"prediction identity/order mismatch at row {idx}")
        value = prediction.get("prediction")
        if value not in (0, 1):
            raise ValueError(f"invalid prediction at row {idx}")
        distances = independent_distances(edges, facts)
        oracle = int(distances[target] is not None)
        if oracle != label:
            raise ValueError(f"dev label/oracle mismatch at row {idx}")
        correct += value == oracle
    return {"rows": len(expected), "correct": correct, "accuracy": correct / len(expected), "predictions_sha256": sha_file(prediction_path), "status": "PASS_INDEPENDENT_DEV_REPLAY"}


def verify_feature_and_numpy_prediction(code_dir: Path, data_path: Path, model_dir: Path, prediction_path: Path, seed: int) -> dict[str, Any]:
    """Fresh subprocess replay; checker imports serving code, never training code."""
    import subprocess
    import sys
    checker = r'''import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, sys.argv[1])
from serve_mlp import load_model, predict
data_path, model_path, pred_path = map(Path, sys.argv[2:5])
model = load_model(model_path)
rows = [json.loads(x) for x in pred_path.read_text().splitlines()]
dev = [json.loads(x) for x in data_path.read_text().splitlines()]
expected=[]
for t in dev:
  for name in sorted(t['queries_by_stratum']):
    for q in t['queries_by_stratum'][name]: expected.append((t,q))
if len(rows)!=len(expected): raise SystemExit('prediction count mismatch')
for i, (row,(theory,q)) in enumerate(zip(rows,expected)):
  if row.get('theory_id')!=theory['theory_id'] or row.get('query_id')!=q['query_id'] or row.get('index')!=i: raise SystemExit(f'identity mismatch {i}')
  if predict(model,theory['edges'],q['facts'],q['target']) != row.get('prediction'): raise SystemExit(f'NumPy serving replay mismatch {i}')
print(json.dumps({'status':'PASS_NUMPY_FRESH_PROCESS_REPLAY','rows':len(rows)}))'''
    completed = subprocess.run([sys.executable, "-c", checker, str(code_dir), str(data_path), str(model_dir / f"seed_{seed}.npz"), str(prediction_path)], capture_output=True, text=True, check=True)
    return json.loads(completed.stdout)


def verify_training_replay(fit_path: Path, model_dir: Path) -> dict[str, Any]:
    """Independently recalculate the declared fit-row count and weight shapes."""
    manifest_path = model_dir / "training_manifest.json"
    if not manifest_path.is_file():
        raise ValueError("missing training manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = 0
    for theory in read_jsonl(fit_path):
        rows += sum(len(group) for group in theory["queries_by_stratum"].values())
    if manifest.get("fit_sha256") != sha_file(fit_path) or manifest.get("train_rows") != rows:
        raise ValueError("training manifest fit hash/row mismatch")
    if [x.get("seed") for x in manifest.get("models", [])] != [17, 29, 43]:
        raise ValueError("training seed list mismatch")
    for row in manifest["models"]:
        path = model_dir / row["weights"]
        if sha_file(path) != row["sha256"]:
            raise ValueError(f"model hash mismatch: {path}")
        import numpy as np
        with np.load(path, allow_pickle=False) as weights:
            expected = {"w0": (128, 288), "b0": (128,), "w1": (128, 128), "b1": (128,), "w2": (1, 128), "b2": (1,)}
            if any(weights[key].shape != shape for key, shape in expected.items()):
                raise ValueError(f"model shape mismatch: {path}")
    return {"status": "PASS_TRAINING_ARCHIVE_INTEGRITY", "fit_rows": rows, "seeds": [17, 29, 43]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--known-archive", type=Path, action="append", default=[])
    parser.add_argument("--models", type=Path, help="optional model directory for independent NumPy dev replay")
    parser.add_argument("--dev-results", type=Path, help="development predictions/report directory")
    parser.add_argument("--code-lock", type=Path, required=True, help="verify an exact frozen code lock")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if not args.code_lock.is_file():
        raise SystemExit("--code-lock is required for frozen archive verification")
    lock = json.loads(args.code_lock.read_text(encoding="utf-8"))
    repo = Path(__file__).resolve().parents[2]
    if not lock or "experiments/r84_marker_reachability/verify_data.py" not in lock:
        raise SystemExit("--code-lock is empty or omits independent verifier")
    for rel, expected in lock.items():
        candidate = repo / rel
        if not candidate.is_file() or sha_file(candidate) != expected:
            raise SystemExit(f"frozen code hash mismatch: {rel}")
    root = args.archive
    verify_sumfile(root)
    manifest = json.loads((root / "generation_manifest.json").read_text(encoding="utf-8"))
    lock_path = Path(manifest["code_lock_path"])
    if not lock_path.is_absolute():
        lock_path = Path(__file__).resolve().parents[2] / lock_path
    if sha_file(lock_path) != manifest.get("code_lock_sha256"):
        raise ValueError("code lock file hash mismatch")
    for rel_path, expected in manifest.get("code_lock", {}).items():
        candidate = Path(__file__).resolve().parents[2] / rel_path
        if not candidate.is_file() or sha_file(candidate) != expected:
            raise ValueError(f"frozen code hash mismatch: {rel_path}")
    repo = Path(__file__).resolve().parents[2]
    for path_key, hash_key in [("environment_record", "environment_record_sha256"), ("dependency_record", "dependency_record_sha256")]:
        record = repo / manifest[path_key]
        if not record.is_file() or sha_file(record) != manifest.get(hash_key):
            raise ValueError(f"{path_key} hash mismatch")
    if not manifest.get("code_lock") or "experiments/r84_marker_reachability/generate_data.py" not in manifest["code_lock"]:
        raise ValueError("manifest code lock is incomplete")
    if manifest.get("stage") == "confirm":
        if "experiments/r84_marker_reachability/confirm_routes.py" not in manifest["code_lock"] or "experiments/r84_marker_reachability/independent_predictions.py" not in manifest["code_lock"]:
            raise ValueError("confirmation manifest omits frozen evaluator/route code")
    stage = manifest.get("stage")
    reports = []
    topology_roots = list(args.known_archive) + [root]
    if stage == "fit_dev":
        if args.known_archive:
            raise ValueError("fit_dev verification must not use prior archives")
        reports.append(verify_labeled_split(root / "fit.jsonl", "fit", FIT_SEEDS))
        reports.append(verify_labeled_split(root / "dev.jsonl", "dev", DEV_SEEDS))
        if args.models is not None:
            reports.append(verify_training_replay(root / "fit.jsonl", args.models))
    elif stage == "confirm":
        if not args.known_archive:
            raise ValueError("confirmation verification requires known fit/development archives")
        reports.append(verify_confirmation(root))
    else:
        raise ValueError(f"unexpected generation stage: {stage}")
    if (root / "predictions.jsonl").exists():
        reports.append(verify_prediction_archive(root))
    dev_results = args.dev_results or root
    for prediction_path in sorted(dev_results.glob("dev_predictions_seed_*.jsonl")):
        seed = int(prediction_path.stem.rsplit("_", 1)[1])
        reports.append({"file": prediction_path.name, **verify_dev_predictions(root / "dev.jsonl", prediction_path)})
        manifest_path = dev_results / "prediction_manifest.json"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("predictions", {}).get(prediction_path.name) != sha_file(prediction_path):
                raise ValueError(f"prediction hash mismatch: {prediction_path.name}")
        if args.models is not None:
            reports.append(verify_feature_and_numpy_prediction(Path(__file__).resolve().parent, root / "dev.jsonl", args.models, prediction_path, seed))
    iso_comparisons = verify_isomorphism_disjoint(topology_roots)
    report = {
        "status": "PASS_DATA_AUDIT",
        "stage": stage,
        "archive": str(root),
        "split_reports": reports,
        "isomorphism_pair_checks_after_WL_filter": iso_comparisons,
        "independent_implementation": "stdlib deque BFS plus NetworkX exact DiGraphMatcher",
        "imports_generator_or_marker": False,
    }
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
