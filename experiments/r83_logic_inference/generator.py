"""Deterministic R83 fit/dev/confirmation generator (not yet registered).

This module is deliberately not invoked by the pre-data fixture. It refuses
to emit records until a registration record exists; confirmation additionally
requires a recorded development PASS. Generated records are project-authored
and intended for CC0 release.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import deque
from pathlib import Path

from .environment import validate_environment
from .review_gate import validate_review_gate

SPLITS = {
    "fit": {"start": 101000, "count": 800},
    "development": {"start": 202000, "count": 200},
    "confirmation": {"start": 303000, "count": 400},
}
HELDOUT_KEY = {"development": "development_heldout", "confirmation": "confirmation_heldout"}
ROOT = Path(__file__).resolve().parents[2]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _distances(nodes: list[str], edges: list[tuple[str, str]]) -> dict[tuple[str, str], int]:
    adjacency = {node: [] for node in nodes}
    for source, target in edges:
        adjacency[source].append(target)
    result = {}
    for source in nodes:
        distance = {source: 0}
        queue = deque([source])
        while queue:
            current = queue.popleft()
            for target in adjacency[current]:
                if target not in distance:
                    distance[target] = distance[current] + 1
                    queue.append(target)
        result.update({(source, target): depth for target, depth in distance.items() if source != target})
    return result


def _sample_component(rng: random.Random, nodes: list[str], required_positive_count: int,
                      max_query_depth: int) -> list[tuple[str, str]]:
    """Sample a six-edge DAG with enough multi-hop pairs for query strata."""
    for _ in range(10000):
        topo = rng.sample(nodes, len(nodes))
        candidates = [(topo[i], topo[j]) for i in range(len(topo)) for j in range(i + 1, len(topo))]
        edges = rng.sample(candidates, 6)
        distances = _distances(nodes, edges)
        multi_hop = sum(2 <= depth <= max_query_depth for depth in distances.values())
        if multi_hop >= required_positive_count:
            return edges
    raise RuntimeError("could not sample a component satisfying the frozen path-depth gate")


def _aliases(rng: random.Random, count: int = 20) -> list[str]:
    """Opaque randomized aliases whose spelling does not encode split or theory."""
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    words = set()
    while len(words) < count:
        word = "".join(rng.choice(alphabet) for _ in range(8))
        words.add(word)
    return [f"p{word}" for word in sorted(words)]


def _balanced_alias_map(rng: random.Random, nodes: list[str],
                        all_edges: list[tuple[str, str]]) -> dict[str, str]:
    """Choose aliases so each component has a balanced surface-pair direction."""
    for _ in range(10000):
        names = _aliases(rng, len(nodes))
        shuffled = rng.sample(names, len(names))
        mapping = dict(zip(nodes, shuffled))
        counts = {"A_TO_B": 0, "B_TO_A": 0}
        for source, target in all_edges:
            pair = sorted((mapping[source], mapping[target]))
            direction = classify_pair_from_edge(mapping[source], mapping[target], pair)
            counts[direction] += 1
        if abs(counts["A_TO_B"] - counts["B_TO_A"]) <= max(2, len(all_edges) // 4):
            return mapping
    raise RuntimeError("could not create alias labels with balanced edge directions")


def classify_pair_from_edge(source: str, target: str, pair: list[str]) -> str:
    if (source, target) == tuple(pair):
        return "A_TO_B"
    if (source, target) == tuple(reversed(pair)):
        return "B_TO_A"
    raise ValueError("candidate pair does not contain the edge endpoints")


def _choose_queries(rng: random.Random, seen_nodes: list[str], heldout_nodes: list[str],
                    seen_edges: list[tuple[str, str]], heldout_edges: list[tuple[str, str]],
                    split: str):
    seen_distance = _distances(seen_nodes, seen_edges)
    heldout_distance = _distances(heldout_nodes, heldout_edges)
    seen_positive = [(s, t, d) for (s, t), d in seen_distance.items() if 2 <= d <= 5]
    heldout_max = 6 if split == "development" else 8
    heldout_positive = [(s, t, d) for (s, t), d in heldout_distance.items() if 2 <= d <= heldout_max]
    if len(seen_positive) < 3 or len(heldout_positive) < 2:
        raise RuntimeError("component does not satisfy registered positive-query strata")
    selected = [(s, t, d, "SEEN_ONLY_POSITIVE") for s, t, d in rng.sample(seen_positive, 3)]
    selected += [(s, t, d, "HELDOUT_DEPENDENT_POSITIVE") for s, t, d in rng.sample(heldout_positive, 2)]

    all_nodes = seen_nodes + heldout_nodes
    all_edges = seen_edges + heldout_edges
    reachable = set(_distances(all_nodes, all_edges))
    negative_pairs = [(s, t) for s in all_nodes for t in all_nodes if s != t and (s, t) not in reachable]
    selected += [(s, t, 0, "NEGATIVE") for s, t in rng.sample(negative_pairs, 5)]
    rng.shuffle(selected)
    return selected


def _render_edge(source: str, target: str, family: dict, family_id: str,
                 seen: bool, row_id: str):
    text = family["template"].format(x=source, y=target)
    pair = sorted((source, target))
    label = classify_pair_from_edge(source, target, pair)
    row = {
        "row_id": row_id,
        "text": text,
        "candidate_pair": pair,
    }
    metadata = {"cue_family": family_id, "cue_status": "SEEN" if seen else "HELDOUT"}
    return row, label, metadata


def _render_no_edge(left: str, right: str, family: dict, row_id: str):
    pair = sorted((left, right))
    text = family["template"].format(x=pair[0], y=pair[1])
    row = {
        "row_id": row_id,
        "text": text,
        "candidate_pair": pair,
    }
    metadata = {"cue_family": family["id"], "cue_status": "SHARED_CONTROL"}
    return row, "NO_EDGE", metadata


def generate_theory(split: str, theory_id: int, seed: int, manifest: dict):
    if split not in SPLITS:
        raise ValueError(f"unknown split: {split}")
    rng = random.Random(seed)
    seen_nodes = [f"s{i}" for i in range(10)]
    heldout_nodes = [f"h{i}" for i in range(10)]
    heldout_max = 6 if split == "development" else 8
    seen_internal = _sample_component(rng, seen_nodes, 3, 5)
    heldout_internal = _sample_component(rng, heldout_nodes, 2, heldout_max)
    all_internal_edges = seen_internal + heldout_internal
    alias_map = _balanced_alias_map(rng, seen_nodes + heldout_nodes, all_internal_edges)
    seen_edges = [(alias_map[s], alias_map[t]) for s, t in seen_internal]
    heldout_edges = [(alias_map[s], alias_map[t]) for s, t in heldout_internal]
    seen_alias_nodes = [alias_map[n] for n in seen_nodes]
    heldout_alias_nodes = [alias_map[n] for n in heldout_nodes]

    fit_families = manifest["training"]
    heldout_families = manifest[HELDOUT_KEY[split]] if split != "fit" else []
    premise_records = []
    edge_rows = []
    seen_families = rng.sample(fit_families, len(fit_families))
    for index, (source, target) in enumerate(seen_edges):
        family = seen_families[index % len(seen_families)]
        row, label, metadata = _render_edge(source, target, family, family["id"], True, "")
        premise_records.append((row, label, metadata))
        edge_rows.append((source, target))
    if split != "fit":
        heldout_families = rng.sample(heldout_families, len(heldout_families))
        for index, (source, target) in enumerate(heldout_edges):
            family = heldout_families[index % len(heldout_families)]
            row, label, metadata = _render_edge(source, target, family, family["id"], False, "")
            premise_records.append((row, label, metadata))
            edge_rows.append((source, target))
    else:
        for index, (source, target) in enumerate(heldout_edges):
            family = seen_families[(index + 6) % len(seen_families)]
            row, label, metadata = _render_edge(source, target, family, family["id"], True, "")
            premise_records.append((row, label, metadata))
            edge_rows.append((source, target))

    no_edge_family = manifest["shared_controls"][0]
    non_edges = [(s, t) for s in seen_alias_nodes for t in heldout_alias_nodes]
    no_edge_pairs = rng.sample(non_edges, 6)
    for index, (left, right) in enumerate(no_edge_pairs):
        row, label, metadata = _render_no_edge(left, right, no_edge_family, "")
        premise_records.append((row, label, metadata))

    rng.shuffle(premise_records)
    premise_inputs = []
    premise_labels = {}
    premise_metadata = {}
    for index, (row, label, metadata) in enumerate(premise_records):
        row_id = f"p{index:02d}"
        row["row_id"] = row_id
        premise_inputs.append(row)
        premise_labels[row_id] = label
        premise_metadata[row_id] = metadata

    query_inputs = []
    query_labels = {}
    query_depths = {}
    query_strata = {}
    if split != "fit":
        queries = _choose_queries(rng, seen_alias_nodes, heldout_alias_nodes, seen_edges, heldout_edges, split)
        for index, (source, target, depth, stratum) in enumerate(queries):
            qid = f"q{index:02d}"
            query_inputs.append({"query_id": qid, "start": source, "target": target})
            query_labels[qid] = depth > 0
            query_depths[qid] = depth
            query_strata[qid] = stratum

    case_id = f"case_{rng.getrandbits(64):016x}"
    inputs = {
        "case_id": case_id,
        "aliases": sorted(alias_map.values()),
        "premises": premise_inputs,
        "queries": query_inputs,
    }
    gold = {
        "case_id": case_id,
        "split": split,
        "theory_id": theory_id,
        "premise_labels": premise_labels,
        "premise_metadata": premise_metadata,
        "gold_edges": [[s, t] for s, t in edge_rows],
        "query_labels": query_labels,
        "query_shortest_depth": query_depths,
        "query_strata": query_strata,
    }
    return inputs, gold


def generate_split(split: str, manifest_path: Path, prior_inputs: list[Path] | None = None,
                  prior_gold: list[Path] | None = None):
    spec = SPLITS[split]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    pairs = [generate_theory(split, theory_id, theory_id, manifest)
             for theory_id in range(spec["start"], spec["start"] + spec["count"])]
    used_aliases = set()
    used_case_ids = set()
    prior_inputs = prior_inputs or []
    prior_gold = prior_gold or []
    if len(prior_inputs) != len(prior_gold):
        raise ValueError("each prior input split requires its paired gold split")
    used_theory_ids = set()
    expected_prior_splits = {"fit": [], "development": ["fit"], "confirmation": ["fit", "development"]}[split]
    for prior_split, input_path, gold_path in zip(expected_prior_splits, prior_inputs, prior_gold):
        input_rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        gold_rows = [json.loads(line) for line in gold_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(input_rows) != len(gold_rows) or len(input_rows) != SPLITS[prior_split]["count"]:
            raise RuntimeError("prior input/gold split counts differ from the registered split")
        for record, labels in zip(input_rows, gold_rows):
            if labels["split"] != prior_split:
                raise RuntimeError(f"prior gold file is not the expected {prior_split} split")
            if record["case_id"] != labels["case_id"]:
                raise RuntimeError("prior input/gold case IDs differ")
            overlap = used_aliases.intersection(record["aliases"])
            if overlap:
                raise RuntimeError(f"prior split files contain alias overlap: {sorted(overlap)[:3]}")
            used_aliases.update(record["aliases"])
            if record["case_id"] in used_case_ids:
                raise RuntimeError("prior split files contain a duplicate case_id")
            used_case_ids.add(record["case_id"])
            if labels["theory_id"] in used_theory_ids:
                raise RuntimeError("prior split files contain a duplicate theory_id")
            used_theory_ids.add(labels["theory_id"])
    for inputs, gold in pairs:
        if gold["theory_id"] in used_theory_ids:
            raise RuntimeError("theory_id overlaps a prior split")
        used_theory_ids.add(gold["theory_id"])
        overlap = used_aliases.intersection(inputs["aliases"])
        if overlap:
            raise RuntimeError(f"alias overlap across split boundary: {sorted(overlap)[:3]}")
        used_aliases.update(inputs["aliases"])
        if inputs["case_id"] in used_case_ids:
            raise RuntimeError("duplicate case_id across split boundary")
        used_case_ids.add(inputs["case_id"])
    classes = {"A_TO_B": 0, "B_TO_A": 0, "NO_EDGE": 0}
    for _, gold in pairs:
        for label in gold["premise_labels"].values():
            classes[label] += 1
    total = sum(classes.values())
    if any(abs(count / total - 1 / 3) > 0.05 for count in classes.values()):
        raise RuntimeError(f"class balance outside 5 percentage point tolerance: {classes}")
    return pairs, classes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=tuple(SPLITS), required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--registration-record", type=Path, required=True)
    parser.add_argument("--review-source-manifest", type=Path, required=True)
    parser.add_argument("--review-workbook", type=Path, required=True)
    parser.add_argument("--review-attestation", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--verifier", type=Path, default=ROOT / "scripts/verify_r83_generated.py")
    parser.add_argument("--prior-input", type=Path, action="append", default=[])
    parser.add_argument("--prior-gold", type=Path, action="append", default=[])
    parser.add_argument("--confirmation-gate", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("cue_families.json"))
    args = parser.parse_args()
    registration = json.loads(args.registration_record.read_text(encoding="utf-8"))
    if registration.get("status") != "REGISTERED":
        raise SystemExit("refusing to generate before a REGISTERED protocol record exists")
    validate_review_gate(registration, args.review_source_manifest, args.review_workbook,
                         args.review_attestation, args.manifest)
    if (registration.get("model_id") != "BAAI/bge-small-en-v1.5"
            or registration.get("model_revision") != "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"):
        raise SystemExit("registration model ID/revision mismatch")
    if registration.get("training_seeds") != [17, 23, 41, 73, 101]:
        raise SystemExit("registration readout seeds differ from the frozen design")
    if registration.get("readout") != {"solver": "saga", "penalty": "l2", "C": 1.0, "max_iter": 3000, "tol": 1e-4}:
        raise SystemExit("registration readout hyperparameters differ from the frozen design")
    protocol_sha256 = _sha256(args.protocol)
    if registration.get("protocol_sha256") != protocol_sha256:
        raise SystemExit("registration record is not bound to the supplied protocol hash")
    if registration.get("generator_sha256") != _sha256(Path(__file__)):
        raise SystemExit("registration record is not bound to this generator version")
    if registration.get("verifier_sha256") != _sha256(args.verifier):
        raise SystemExit("registration record is not bound to this independent verifier version")
    if registration.get("cue_manifest_sha256") != _sha256(args.manifest):
        raise SystemExit("registration record is not bound to this cue manifest")
    registered_sources = {
        "baseline_a_sha256": ROOT / "experiments/r83_logic_inference/baseline_a.py",
        "executor_sha256": ROOT / "experiments/r83_logic_inference/executor.py",
        "semantics_sha256": ROOT / "experiments/r83_logic_inference/semantics.py",
        "oracle_sha256": ROOT / "experiments/r83_logic_inference/oracle.py",
        "feature_extractor_sha256": ROOT / "experiments/r83_logic_inference/feature_extractor.py",
        "training_runner_sha256": ROOT / "experiments/r83_logic_inference/train_head.py",
        "evaluation_runner_sha256": ROOT / "experiments/r83_logic_inference/evaluate.py",
        "model_asset_manifest_sha256": ROOT / "experiments/r83_logic_inference/model_manifest.json",
        "requirements_in_sha256": ROOT / "experiments/r83_logic_inference/requirements.in",
        "environment_lock_sha256": ROOT / "experiments/r83_logic_inference/requirements-lock.txt",
        "environment_guard_sha256": ROOT / "experiments/r83_logic_inference/environment.py",
        "review_gate_sha256": ROOT / "experiments/r83_logic_inference/review_gate.py",
    }
    for field, path in registered_sources.items():
        if registration.get(field) != _sha256(path):
            raise SystemExit(f"registration record is not bound to {field.removesuffix('_sha256')}")
    try:
        locked_package_count = validate_environment(ROOT / "experiments/r83_logic_inference/requirements-lock.txt")
    except RuntimeError as error:
        raise SystemExit(str(error)) from error
    if registration.get("registration_schema_sha256") != _sha256(ROOT / "experiments/r83_logic_inference/registration.schema.json"):
        raise SystemExit("registration record does not match the frozen registration schema")
    required_prior = {"fit": 0, "development": 1, "confirmation": 2}[args.split]
    if len(args.prior_input) != required_prior:
        raise SystemExit(f"{args.split} requires exactly {required_prior} prior input split files")
    if len(args.prior_gold) != required_prior:
        raise SystemExit(f"{args.split} requires exactly {required_prior} paired prior gold files")
    confirmation_gate_sha256 = None
    if args.split == "confirmation":
        if args.confirmation_gate is None:
            raise SystemExit("confirmation requires a separately archived development PASS gate")
        confirmation_gate = json.loads(args.confirmation_gate.read_text(encoding="utf-8"))
        if confirmation_gate.get("status") != "PASS" or confirmation_gate.get("protocol_sha256") != protocol_sha256:
            raise SystemExit("confirmation gate does not record PASS for this registered protocol")
        prior_input_hashes = [_sha256(path) for path in args.prior_input]
        prior_gold_hashes = [_sha256(path) for path in args.prior_gold]
        if (confirmation_gate.get("fit_inputs_sha256") != prior_input_hashes[0]
                or confirmation_gate.get("development_inputs_sha256") != prior_input_hashes[1]
                or confirmation_gate.get("fit_gold_sha256") != prior_gold_hashes[0]
                or confirmation_gate.get("development_gold_sha256") != prior_gold_hashes[1]):
            raise SystemExit("confirmation gate hashes do not match the supplied fit/development inputs and gold")
        confirmation_gate_sha256 = _sha256(args.confirmation_gate)
    pairs, classes = generate_split(args.split, args.manifest, args.prior_input, args.prior_gold)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    input_path = args.output_dir / "inputs.jsonl"
    gold_path = args.output_dir / "gold.jsonl"
    with input_path.open("x", encoding="utf-8") as in_stream, gold_path.open("x", encoding="utf-8") as gold_stream:
        for inputs, gold in pairs:
            in_stream.write(json.dumps(inputs, sort_keys=True, separators=(",", ":")) + "\n")
            gold_stream.write(json.dumps(gold, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "split": args.split,
        "theories": len(pairs),
        "seed_start": SPLITS[args.split]["start"],
        "seed_count": SPLITS[args.split]["count"],
        "premise_label_counts": classes,
        "data_license": "CC0-1.0",
        "protocol_sha256": protocol_sha256,
        "manifest_sha256": _sha256(args.manifest),
        "requirements_in_sha256": _sha256(ROOT / "experiments/r83_logic_inference/requirements.in"),
        "environment_lock_sha256": _sha256(ROOT / "experiments/r83_logic_inference/requirements-lock.txt"),
        "locked_package_count": locked_package_count,
        "generator_sha256": _sha256(Path(__file__)),
        "verifier_sha256": _sha256(args.verifier),
        "registration_sha256": _sha256(args.registration_record),
        "confirmation_gate_sha256": confirmation_gate_sha256,
        "prior_inputs_sha256": [_sha256(path) for path in args.prior_input],
        "prior_gold_sha256": [_sha256(path) for path in args.prior_gold],
        "inputs_sha256": _sha256(input_path),
        "gold_sha256": _sha256(gold_path),
    }
    (args.output_dir / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
