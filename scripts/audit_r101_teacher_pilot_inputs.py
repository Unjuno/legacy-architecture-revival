#!/usr/bin/env python3
"""Independent pre-label structural audit for R101 teacher pilot inputs."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path
import subprocess


def rows(path):
    with Path(path).open() as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def body_rules(program):
    result = {}
    for item in program["rules"]:
        pair = tuple(map(int, item["body"]))
        head = int(item["head"])
        if pair in result:
            raise ValueError(f"duplicate rule pair {pair}")
        result[pair] = head
    return result


def verify_witness(program, graph, audit):
    edges = {tuple(map(int, edge)) for edge in graph["edges"]}
    path = list(map(int, audit["witness_path"]))
    if len(path) != 6 or len(set(path)) != 6:
        raise ValueError("witness path must contain six unique nodes")
    if not all(0 <= node < int(graph["nodes"]) for node in path):
        raise ValueError("witness node outside declared graph")
    endpoints = {int(k): tuple(map(int, v)) for k, v in audit["witness_endpoints"].items()}
    rule_rows = program["rules"]
    r0, r1 = map(int, rule_rows[0]["body"])
    d0_source, d0_target = endpoints[4]
    try:
        pos = path.index(d0_source)
    except ValueError as exc:
        raise ValueError("D0 source missing from witness path") from exc
    if pos + 2 >= len(path) or (path[pos + 2] != d0_target):
        raise ValueError("D0 endpoints are not a two-edge segment of the witness path")
    witness_edges = {(path[pos], r0, path[pos + 1]), (path[pos + 1], r1, path[pos + 2])}
    if not witness_edges <= edges:
        raise ValueError("D0 witness does not realize its base-pair rule")
    for item in rule_rows[1:]:
        head = int(item["head"])
        prior = head - 1
        left, right = map(int, item["body"])
        p0, p1 = endpoints[prior]
        h0, h1 = endpoints[head]
        if left == prior:
            base_edge = (p1, right, h1)
            valid = h0 == p0 and base_edge in edges and path.index(h1) == path.index(p1) + 1
        else:
            base_edge = (h0, left, p0)
            valid = h1 == p1 and base_edge in edges and path.index(p0) == path.index(h0) + 1
        if not valid:
            raise ValueError(f"D{head - 4} witness does not realize its body rule")
        witness_edges.add(base_edge)
    if len(witness_edges) != 5 or endpoints[7] != (path[0], path[-1]):
        raise ValueError("witness edge count or D3 path boundary mismatch")
    return witness_edges


def witness_depths(witness_edges, rules):
    proof = {tuple(edge): 0 for edge in witness_edges}
    for _ in range(4):
        snapshot = list(proof.items())
        by_source = collections.defaultdict(list)
        for (source, relation, target), depth in snapshot:
            by_source[(source, relation)].append((target, depth))
        additions = {}
        for item in rules:
            left, right = map(int, item["body"])
            head = int(item["head"])
            for (source, relation, middle), left_depth in snapshot:
                if relation != left:
                    continue
                for target, right_depth in by_source[(middle, right)]:
                    fact = (source, head, target)
                    candidate_depth = max(left_depth, right_depth) + 1
                    if fact not in proof or candidate_depth < proof[fact]:
                        additions[fact] = min(additions.get(fact, candidate_depth), candidate_depth)
        proof.update(additions)
    return proof


def audit(root: Path):
    manifest_path = root / "input_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("study_id") != "R101_TEACHER_DEPTH_PILOT_001":
        raise ValueError("wrong study id")
    if (root / "label_manifest.json").exists() or any(root.glob("program_*/fit_targets.jsonl")):
        raise ValueError("labels/targets already exist; pre-label audit must precede labeling")
    if manifest.get("stage") != "INPUT_ONLY_PRE_LABEL" or manifest.get("labels_generated") is not False:
        raise ValueError("input manifest is not explicitly pre-label")
    freeze_path = root / "code_freeze.json"
    if hashlib.sha256(freeze_path.read_bytes()).hexdigest() != manifest.get("code_freeze_sha256"):
        raise ValueError("frozen code manifest digest mismatch")
    freeze = json.loads(freeze_path.read_text())
    if subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() != freeze.get("git_commit"):
        raise ValueError("source commit differs from code freeze")
    for file_row in freeze.get("files", []):
        source_path = Path(file_row["path"])
        if not source_path.is_file() or hashlib.sha256(source_path.read_bytes()).hexdigest() != file_row["sha256"]:
            raise ValueError(f"frozen source file hash mismatch: {source_path}")
    if len(manifest.get("programs", [])) != 3 or len(manifest.get("splits", [])) != 6:
        raise ValueError("wrong program/split coverage")
    if {int(x["program_seed"]) for x in manifest["programs"]} != {101, 202, 303}:
        raise ValueError("program seed set mismatch")
    errors = []
    observed_graph_ids = {"fit": set(), "development": set()}
    summary = []
    for program_entry in manifest["programs"]:
        program_path = root / program_entry["path"]
        if hashlib.sha256(program_path.read_bytes()).hexdigest() != program_entry["sha256"]:
            raise ValueError(f"program hash mismatch: {program_path}")
        program = json.loads(program_path.read_text())
        pseed = int(program["program_seed"])
        rules = body_rules(program)
        if sorted(rules.values()) != [4, 5, 6, 7]:
            raise ValueError(f"program {pseed}: require exactly one rule per derived head")
        if any(not (0 <= a <= 7 and 0 <= b <= 7) for a, b in rules):
            raise ValueError(f"program {pseed}: relation id outside vocabulary")
        if rules.get(tuple(map(int, program["rules"][0]["body"]))) != 4:
            raise ValueError(f"program {pseed}: depth-1 rule malformed")
        for i, item in enumerate(program["rules"]):
            pair = tuple(map(int, item["body"]))
            expected_head = 4 + i
            if int(item["head"]) != expected_head:
                raise ValueError(f"program {pseed}: rule order/head mismatch")
            if i == 0:
                if pair[0] not in range(4) or pair[1] not in range(4) or pair[0] == pair[1]:
                    raise ValueError(f"program {pseed}: D0 requires an ordered distinct base pair")
            else:
                prior = expected_head - 1
                if pair.count(prior) != 1 or sum(x in range(4) for x in pair) != 1:
                    raise ValueError(f"program {pseed}: body must combine prior derived and one base relation")
        for split_entry in [x for x in manifest["splits"] if int(x["program_seed"]) == pseed]:
            split = split_entry["split"]
            expected_data_seed = {101: {"fit": 10101, "development": 10102},
                                  202: {"fit": 20201, "development": 20202},
                                  303: {"fit": 30301, "development": 30302}}[pseed][split]
            if int(split_entry["data_seed"]) != expected_data_seed:
                raise ValueError(f"program {pseed}/{split}: data seed mismatch")
            input_path = root / split_entry["inputs_path"]
            audit_path = root / split_entry["audit_path"]
            for path, expected in ((input_path, split_entry["inputs_sha256"]),
                                   (audit_path, split_entry["audit_sha256"])):
                if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                    raise ValueError(f"file hash mismatch: {path}")
            graph_rows = list(rows(input_path))
            audit_rows = list(rows(audit_path))
            if len(graph_rows) != 1200 or len(audit_rows) != 1200:
                raise ValueError(f"program {pseed}/{split}: expected 1,200 graph rows")
            if len({r["graph_id"] for r in graph_rows}) != len(graph_rows):
                raise ValueError(f"program {pseed}/{split}: duplicate graph ids")
            audit_by_id = {r["graph_id"]: r for r in audit_rows}
            if set(audit_by_id) != {r["graph_id"] for r in graph_rows}:
                raise ValueError(f"program {pseed}/{split}: audit/input IDs differ")
            for graph in graph_rows:
                gid = graph["graph_id"]
                if gid in observed_graph_ids[split]:
                    raise ValueError(f"graph ID crosses program blocks: {gid}")
                observed_graph_ids[split].add(gid)
                if graph.get("nodes") != 32:
                    raise ValueError(f"{gid}: node count must be 32")
                if set(graph) != {"graph_id", "nodes", "edges", "candidate_pairs"}:
                    raise ValueError(f"{gid}: input contains unexpected or target fields")
                edges = [tuple(map(int, edge)) for edge in graph["edges"]]
                if len(edges) != 21 or len(set(edges)) != 21:
                    raise ValueError(f"{gid}: expected 21 unique edges")
                if any(len(edge) != 3 or not (0 <= edge[0] < 32 and 0 <= edge[2] < 32 and 0 <= edge[1] < 8)
                       or edge[0] == edge[2] for edge in edges):
                    raise ValueError(f"{gid}: invalid edge")
                meta = audit_by_id[gid]
                if meta["split"] != split or int(meta["program_seed"]) != pseed:
                    raise ValueError(f"{gid}: audit partition/program mismatch")
                witness_edges = verify_witness(program, graph, meta)
                witness_nodes = set(map(int, meta["witness_path"]))
                distractors = set(edges) - witness_edges
                if any(source in witness_nodes or target in witness_nodes
                       for source, _, target in distractors):
                    raise ValueError(f"{gid}: distractor edge touches the planted witness component")
                proof = witness_depths(witness_edges, program["rules"])
                for depth in (1, 2, 3, 4):
                    head = 3 + depth
                    source, target = map(int, meta["witness_endpoints"][str(head)])
                    if proof.get((source, head, target)) != depth:
                        raise ValueError(f"{gid}: planted witness shortest depth {depth} is not exact")
                witness_counts = collections.Counter(edge[1] for edge in witness_edges)
                # The 5 path relations are specified by the serialized witness construction.
                for head in range(4, 8):
                    pair = tuple(map(int, graph["candidate_pairs"][str(head)][0]))
                    if pair != tuple(map(int, meta["witness_endpoints"][str(head)])):
                        raise ValueError(f"{gid}: witness must be candidate-pool entry zero")
                if set(graph["candidate_pairs"]) != {"4", "5", "6", "7"}:
                    raise ValueError(f"{gid}: wrong candidate-head set")
                for head, pool in graph["candidate_pairs"].items():
                    pairs = [tuple(map(int, pair)) for pair in pool]
                    if len(pairs) != 32 * 31 or len(set(pairs)) != 32 * 31:
                        raise ValueError(f"{gid}: candidate pool must cover every ordered non-self pair")
                    expected_pairs = {(s, t) for s in range(32) for t in range(32) if s != t}
                    if set(pairs) != expected_pairs:
                        raise ValueError(f"{gid}: candidate pool is not the complete ordered pair domain")
                    if any(s == t or not (0 <= s < 32 and 0 <= t < 32) for s, t in pairs):
                        raise ValueError(f"{gid}: invalid candidate pair")
                degree_count = collections.Counter(edge[1] for edge in edges)
                if any(degree_count[relation] - witness_counts[relation] != 2 for relation in range(8)):
                    raise ValueError(f"{gid}: require exactly two distractor edges per relation")
            summary.append({"program_seed": pseed, "split": split, "graphs": len(graph_rows),
                            "edges_per_graph": 21, "candidate_pairs_per_head": 32 * 31})
    if observed_graph_ids["fit"] & observed_graph_ids["development"]:
        raise ValueError("graph IDs cross fit/development")
    return {"status": "PASS", "errors": [], "summary": summary,
            "input_manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            "code_freeze_sha256": manifest["code_freeze_sha256"],
            "fit_graph_ids": len(observed_graph_ids["fit"]),
            "development_graph_ids": len(observed_graph_ids["development"])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data_root")
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    try:
        report = audit(Path(args.data_root))
    except Exception as exc:
        report = {"status": "FAIL", "errors": [f"{type(exc).__name__}: {exc}"]}
    Path(args.report).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "errors": report.get("errors", [])}, sort_keys=True))
    if report["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
