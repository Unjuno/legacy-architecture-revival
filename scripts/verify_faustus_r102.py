#!/usr/bin/env python3
"""Independent R102 regex oracle and archive/target verifier.

This file deliberately does not import the R102 generator, M0 executor, or GNN.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict, deque
from pathlib import Path

PATTERNS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}
EDGE_TYPES = {
    ("I", False), ("D", False), ("S", False), ("C", False),
    ("F", True), ("S", True), ("V", False), ("C", True),
}
COLLISION_RULES = (
    ("Elaboration", "Elaboration", "Double Elaboration"),
    ("Elaboration", "Ref", "Elaboration"),
    ("Ref", "Ref", "Reference Resolution"),
    ("Constraint", "View", "View Application"),
    ("Elaboration", "Filler", "Concretion"),
    ("Elaboration", "Filler", "Relation Concretion"),
)
FIT_SEEDS = tuple(range(91001, 91040, 2))
DEV_SEEDS = tuple(range(92001, 92020, 2))
CONFIRM_SEEDS = tuple(range(93001, 93040, 2))
FIT_DEV_CELLS = {(256, 2), (256, 8), (800, 2), (800, 8)}
CONFIRM_CELLS = FIT_DEV_CELLS | {(800, 32), (1600, 8)}
TABLE2_PATTERNS = {
    "Elaboration": (("I", False), ("D*", False), ("S", False), ("C", False), ("D*", False)),
    "Ref": (("I", False), ("D*", False)),
    "Filler": (("F", True), ("S", True), ("I", False), ("D*", False)),
    "View": (("I", False), ("D*", False), ("V", False), ("D*", False), ("C", True)),
    "Constraint": (("I", False), ("D*", False), ("S", False)),
}


def strict_load(path):
    def pairs_hook(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate JSON key {key}")
            out[key] = value
        return out
    return json.loads(Path(path).read_text(), object_pairs_hook=pairs_hook)


def normalized_input(raw):
    if not isinstance(raw, dict) or set(raw) != {"nodes", "edges", "origins"}:
        raise ValueError("serving input keys do not match registered contract")
    n = raw["nodes"]
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("invalid node count")
    edges = set()
    for row in raw["edges"]:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("malformed edge")
        u, link, inverse, v = row
        if isinstance(u, bool) or not isinstance(u, int) or isinstance(v, bool) or not isinstance(v, int):
            raise ValueError("noninteger node id")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("node ID out of range")
        if not isinstance(inverse, bool) or (link, inverse) not in EDGE_TYPES:
            raise ValueError("invalid edge type")
        edges.add((u, link, inverse, v))
    origins = raw["origins"]
    if not isinstance(origins, dict) or not origins:
        raise ValueError("invalid origins")
    for marker, node in origins.items():
        if not isinstance(marker, str) or not marker or isinstance(node, bool) or not isinstance(node, int) or not 0 <= node < n:
            raise ValueError("invalid origin mapping")
    return n, sorted(edges), dict(sorted(origins.items()))


def regex_oracle(validated):
    _, edges, origins = validated
    graph = defaultdict(list)
    for u, link, inverse, v in edges:
        graph[u].append((link, inverse, v))
    accepted = set()
    for marker, origin in origins.items():
        for prop, pattern in PATTERNS.items():
            queue = deque([(origin, 0)])
            seen = {(origin, 0)}
            while queue:
                node, position = queue.popleft()
                if position == len(pattern):
                    accepted.add((marker, node, prop))
                    continue
                label, inverse = pattern[position]
                if label == "D*":
                    nxt = (node, position + 1)
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
                    for edge_label, edge_inverse, target in graph.get(node, ()):
                        nxt = (target, position)
                        if (edge_label, edge_inverse) == ("D", inverse) and nxt not in seen:
                            seen.add(nxt)
                            queue.append(nxt)
                else:
                    for edge_label, edge_inverse, target in graph.get(node, ()):
                        nxt = (target, position + 1)
                        if (edge_label, edge_inverse) == (label, inverse) and nxt not in seen:
                            seen.add(nxt)
                            queue.append(nxt)
    return accepted


def regex_descriptors(accepted):
    by_node = defaultdict(lambda: defaultdict(set))
    for marker, node, prop in accepted:
        by_node[node][prop].add(marker)
    result = set()
    for node, shapes in by_node.items():
        for left0, right0, cls in COLLISION_RULES:
            left, right = sorted((left0, right0))
            a = tuple(sorted(shapes.get(left, set())))
            b = a if left == right else tuple(sorted(shapes.get(right, set())))
            if a and b:
                result.add((node, left, right, cls, a, b))
    return result


def digest(obj):
    return hashlib.sha256((json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()).hexdigest()


def path_matches_table2(prop, edges):
    labels = [(edge[1], edge[2]) for edge in edges]
    pattern = TABLE2_PATTERNS[prop]
    cursor = 0
    for label, inverse in pattern:
        if label == "D*":
            while cursor < len(labels) and labels[cursor] == ("D", inverse):
                cursor += 1
        else:
            if cursor >= len(labels) or labels[cursor] != (label, inverse):
                return False
            cursor += 1
    return cursor == len(labels)


def verify_data(root: Path, require_targets=True):
    errors = []
    try:
        freeze = strict_load(root / "code_freeze.json")
        generation = strict_load(root / "generation_manifest.json")
        if generation.get("frozen_code_commit") != freeze.get("git_commit"):
            errors.append(("generation_manifest", "freeze_commit_mismatch"))
        for rel, expected_hash in freeze["code_sha256"].items():
            path = Path(__file__).resolve().parents[1] / rel
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
                errors.append(("code_freeze", "source_hash_mismatch", rel))
        access_audit = strict_load(root / "input_access_audit.json")
        if access_audit.get("status") != "PASS":
            errors.append(("input_access_audit", "not_pass"))
        if require_targets:
            prelabel = strict_load(root / "input_verification.json")
            if prelabel.get("status") != "PASS" or prelabel.get("phase") != "prelabel_input_audit":
                errors.append(("input_verification", "not_pass_or_wrong_phase"))
            if prelabel.get("input_manifest_sha256") != hashlib.sha256((root / "inputs_manifest.json").read_bytes()).hexdigest():
                errors.append(("input_verification", "input_manifest_hash"))
            if prelabel.get("audit_manifest_sha256") != hashlib.sha256((root / "audit_metadata_manifest.json").read_bytes()).hexdigest():
                errors.append(("input_verification", "audit_manifest_hash"))
    except Exception as exc:
        errors.append(("freeze_or_generation_metadata", type(exc).__name__, str(exc)))
    im = strict_load(root / "inputs_manifest.json")
    tm = strict_load(root / "targets_manifest.json") if require_targets else []
    am = strict_load(root / "audit_metadata_manifest.json")
    expected = {
        "fit": (FIT_SEEDS, FIT_DEV_CELLS),
        "development": (DEV_SEEDS, FIT_DEV_CELLS),
        "confirmation": (CONFIRM_SEEDS, CONFIRM_CELLS),
    }
    expected_total = sum(len(seeds) * len(cells) for seeds, cells in expected.values())
    if len(im) != expected_total or (require_targets and len(tm) != expected_total) or len(am) != expected_total:
        errors.append(("manifests", "total_row_count", len(im), len(tm), len(am), expected_total))
    if {x.get("split") for x in im} != set(expected):
        errors.append(("inputs_manifest", "split_set"))
    if (require_targets and {x.get("split") for x in tm} != set(expected)) or {x.get("split") for x in am} != set(expected):
        errors.append(("sidecar_manifests", "split_set"))
    for split, (seeds, cells) in expected.items():
        irows = [x for x in im if x["split"] == split]
        trows = [x for x in tm if x["split"] == split]
        arows = [x for x in am if x["split"] == split]
        if len(irows) != len(seeds) * len(cells):
            errors.append((split, "input_count", len(irows)))
        if (require_targets and len(trows) != len(irows)) or len(arows) != len(irows):
            errors.append((split, "manifest_alignment"))
        if {x["seed"] for x in irows} != set(seeds):
            errors.append((split, "seed_set"))
        if {(x["nodes"], x["degree"]) for x in irows} != cells:
            errors.append((split, "cell_set"))
        actual_pairs = {(x["seed"], x["nodes"], x["degree"]) for x in irows}
        expected_pairs = {(seed, n, d) for seed in seeds for n, d in cells}
        if actual_pairs != expected_pairs or len(actual_pairs) != len(irows):
            errors.append((split, "seed_cell_pairs"))

    target_by_path = {row["path"]: row for row in tm}
    audit_by_path = {row["path"]: row for row in am}
    if require_targets and len(target_by_path) != len(tm):
        errors.append(("target_manifest", "duplicate_path"))
    if len(audit_by_path) != len(am):
        errors.append(("audit_manifest", "duplicate_path"))
    expected_target_paths = {f"targets/{row['split']}/{Path(row['path']).name}" for row in im}
    expected_audit_paths = {f"audit_metadata/{row['split']}/{Path(row['path']).name}" for row in im}
    if require_targets and set(target_by_path) != expected_target_paths:
        errors.append(("target_manifest", "coverage_mismatch"))
    if set(audit_by_path) != expected_audit_paths:
        errors.append(("audit_manifest", "coverage_mismatch"))
    if require_targets:
        label_report = strict_load(root / "label_generation_report.json")
        if label_report.get("status") != "TARGETS_GENERATED" or label_report.get("targets") != len(tm):
            errors.append(("label_generation_report", "status_or_count"))
        if label_report.get("input_verification_sha256") != hashlib.sha256((root / "input_verification.json").read_bytes()).hexdigest():
            errors.append(("label_generation_report", "input_audit_hash"))
        if label_report.get("target_manifest_sha256") != hashlib.sha256((root / "targets_manifest.json").read_bytes()).hexdigest():
            errors.append(("label_generation_report", "target_manifest_hash"))
    seen_inputs = set()
    for item in im:
        rel = item["path"]
        if rel in seen_inputs:
            errors.append((rel, "duplicate_input_manifest_path"))
            continue
        seen_inputs.add(rel)
        path = root / rel
        try:
            blob = path.read_bytes()
            if hashlib.sha256(blob).hexdigest() != item["sha256"]:
                errors.append((rel, "input_hash"))
                continue
            raw = strict_load(path)
            validated = normalized_input(raw)
            if item["nodes"] != validated[0]:
                errors.append((rel, "manifest_node_count"))
            if item["degree"] not in {d for n, d in CONFIRM_CELLS | FIT_DEV_CELLS}:
                errors.append((rel, "unregistered_degree"))
            accepted = regex_oracle(validated)
            expected_out = {
                "accepted": [list(x) for x in sorted(accepted)],
                "descriptors": [[node, left, right, cls, list(a), list(b)]
                                for node, left, right, cls, a, b in sorted(regex_descriptors(accepted))],
            }
            target_item = target_by_path.get(f"targets/{item['split']}/{Path(rel).name}") if require_targets else None
            audit_item = audit_by_path.get(f"audit_metadata/{item['split']}/{Path(rel).name}")
            if (require_targets and target_item is None) or audit_item is None:
                errors.append((rel, "missing_target_or_audit_manifest"))
                continue
            for sidecar in ([target_item] if require_targets else []) + [audit_item]:
                if any(sidecar.get(key) != item.get(key) for key in ("split", "seed", "nodes", "degree")):
                    errors.append((rel, "sidecar_metadata_mismatch"))
            if require_targets:
                target_path = root / target_item["path"]
                target_blob = target_path.read_bytes()
                if hashlib.sha256(target_blob).hexdigest() != target_item["sha256"]:
                    errors.append((rel, "target_hash"))
                else:
                    if strict_load(target_path) != expected_out:
                        errors.append((rel, "target_regex_mismatch"))
            audit_path = root / audit_item["path"]
            audit_blob = audit_path.read_bytes()
            if hashlib.sha256(audit_blob).hexdigest() != audit_item["sha256"]:
                errors.append((rel, "audit_hash"))
            else:
                metadata = strict_load(audit_path)
                if metadata["base_seed"] != item["seed"] or metadata["nodes"] != item["nodes"] or metadata["background_out_degree"] != item["degree"]:
                    errors.append((rel, "audit_manifest_mismatch"))
                if set(metadata["property_by_marker"]) != set(validated[2]):
                    errors.append((rel, "audit_marker_mismatch"))
                if set(metadata["witness_edges"]) != set(validated[2]):
                    errors.append((rel, "audit_witness_marker_mismatch"))
                if metadata["unique_edge_count"] != len(validated[1]):
                    errors.append((rel, "audit_unique_edge_count"))
                if metadata["raw_edge_count_before_dedup"] < metadata["unique_edge_count"]:
                    errors.append((rel, "audit_raw_edge_count"))
                if metadata["raw_edge_count_before_dedup"] != item["nodes"] * item["degree"] + sum(
                    len(path) for path in metadata["witness_edges"].values()):
                    errors.append((rel, "audit_raw_edge_formula"))
                if any(not isinstance(edge, list) or len(edge) != 4 or
                       edge[0] not in range(item["nodes"]) or edge[3] not in range(item["nodes"]) or
                       edge[0] == edge[3] or (edge[0], edge[1], edge[2], edge[3]) not in set(validated[1])
                       for witness in metadata["witness_edges"].values() for edge in witness):
                    errors.append((rel, "malformed_witness_metadata"))
                for marker, path in metadata["witness_edges"].items():
                    try:
                        prop = metadata["property_by_marker"][marker]
                        origin = validated[2][marker]
                        if prop not in TABLE2_PATTERNS or path[0][0] != origin or path[-1][3] != item["nodes"] - 1:
                            raise ValueError("witness origin/property/hub mismatch")
                        if any(path[i][3] != path[i + 1][0] for i in range(len(path) - 1)):
                            raise ValueError("witness edges are disconnected")
                        if not path_matches_table2(prop, path):
                            raise ValueError("witness labels do not match declared Table-2 property")
                    except Exception as exc:
                        errors.append((rel, "witness_semantics", marker, str(exc)))
        except Exception as exc:
            errors.append((rel, type(exc).__name__, str(exc)))
    return {"input_graphs": len(im), "target_files": len(tm), "audit_files": len(am),
            "independent_oracle": "regex-position BFS; no R102 executor imports",
            "phase": "full_target_audit" if require_targets else "prelabel_input_audit",
            "status": "PASS" if not errors else "FAIL", "error_count": len(errors), "errors": errors[:100]}


def verify_fixture():
    # A hand-authored long-D chain and duplicate edge test the unbounded closure
    # and set-valued input contract without generating any R102 dataset.
    n = 256
    edges = [[0, "I", False, 1]]
    edges.extend([[i, "D", False, i + 1] for i in range(1, 21)])
    edges.extend([[21, "S", False, 22], [21, "S", False, 22], [22, "C", False, 23]])
    req = {"nodes": n, "edges": edges, "origins": {"m0": 0}}
    accepted = regex_oracle(normalized_input(req))
    assert ("m0", 22, "Constraint") in accepted
    assert ("m0", 23, "Elaboration") in accepted
    assert regex_oracle(normalized_input({**req, "edges": edges[:-1]})) != accepted
    bad = {"nodes": n, "edges": [[0, "I", False, n]], "origins": {"m0": 0}}
    try:
        normalized_input(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-range endpoint was accepted")
    return {"status": "PASS", "fixture": "hand-authored 20-D chain with duplicate edge and invalid-ID rejection"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("result_dir", nargs="?")
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--inputs-only", action="store_true", help="audit inputs before target generation")
    args = parser.parse_args()
    if args.fixture:
        result = verify_fixture()
    elif args.result_dir:
        root = Path(args.result_dir)
        result = verify_data(root, require_targets=not args.inputs_only)
        report_name = "data_verification.json" if not args.inputs_only else "input_verification.json"
        if args.inputs_only:
            result["input_manifest_sha256"] = hashlib.sha256((root / "inputs_manifest.json").read_bytes()).hexdigest()
            result["audit_manifest_sha256"] = hashlib.sha256((root / "audit_metadata_manifest.json").read_bytes()).hexdigest()
        (root / report_name).write_text(json.dumps(result, indent=2) + "\n")
    else:
        parser.error("provide result_dir or --fixture")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
