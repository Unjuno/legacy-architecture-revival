#!/usr/bin/env python3
"""Independently verify R102 attempt-002 bounded prefix labels.

This verifier uses regex-position BFS over Table-2 patterns. The label writer
uses the nine-state M0 transition table, so this provides a distinct oracle.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from collections import defaultdict, deque
from pathlib import Path

import torch
import numpy as np

from experiments.faustus_r102.common import PROPERTIES, m0_accepted, validate_request
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor, permute_validated
from experiments.faustus_r102.model_prefix import PrefixSupervisionView
from experiments.faustus_r102.prefix_targets import cumulative_prefix_records
from experiments.faustus_r102.train_attempt002 import MAX_TRAIN_WALL_SECONDS, fit_one
from experiments.faustus_r102.generate_attempt002 import (
    CONFIRM_CELLS, CONFIRM_SEEDS, DEV_SEEDS, FIT_DEV_CELLS, FIT_SEEDS,
)
from scripts.verify_faustus_r102 import PATTERNS, normalized_input, regex_oracle

MAX_PREFIX = 15


def canonical_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                        ensure_ascii=False) + "\n").encode()


def sha256(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def regex_acceptance_distances(validated):
    """Shortest edge count to each accepted record, via regex-position BFS."""
    _, edges, origins = validated
    graph = defaultdict(list)
    for u, label, inverse, v in edges:
        graph[u].append((label, inverse, v))
    result = {}
    for marker, origin in origins.items():
        for prop, pattern in PATTERNS.items():
            queue = deque([(origin, 0, 0)])
            best = {(origin, 0): 0}
            while queue:
                node, position, distance = queue.popleft()
                if distance != best[(node, position)]:
                    continue
                if position == len(pattern):
                    row = (marker, node, prop)
                    result[row] = min(result.get(row, distance), distance)
                    continue
                label, inverse = pattern[position]
                next_states = []
                if label == "D*":
                    next_states.append((node, position + 1, distance))
                    next_states.extend((target, position, distance + 1)
                                       for edge_label, edge_inverse, target in graph.get(node, ())
                                       if (edge_label, edge_inverse) == ("D", inverse))
                else:
                    next_states.extend((target, position + 1, distance + 1)
                                       for edge_label, edge_inverse, target in graph.get(node, ())
                                       if (edge_label, edge_inverse) == (label, inverse))
                for target, next_position, next_distance in next_states:
                    key = (target, next_position)
                    if next_distance < best.get(key, 1 << 60):
                        best[key] = next_distance
                        queue.append((target, next_position, next_distance))
    return result


def expected_prefix_rows(validated, max_steps=MAX_PREFIX):
    distances = regex_acceptance_distances(validated)
    return {step: {row for row, distance in distances.items() if distance <= step}
            for step in range(1, max_steps + 1)}


def mechanics_fixture():
    """Hand-built paths include every property, D* variation, cycles, duplicates."""
    edges = []
    origins = {}
    next_node = 0
    for index, (prop, pattern) in enumerate(PATTERNS.items()):
        origin = next_node
        current = origin
        next_node += 1
        origins[f"m_{index}_{prop}"] = origin
        for label, inverse in pattern:
            if label == "D*":
                for _ in range(index % 3):
                    target = next_node
                    next_node += 1
                    edges.append([current, "D", inverse, target])
                    current = target
            else:
                target = next_node
                next_node += 1
                edges.append([current, label, inverse, target])
                current = target
        # Distinct D cycles exercise repeated product states without changing
        # the shortest-witness targets.
        if next_node > 2:
            edges.append([current, "D", False, origin])
    # Explicitly exercise an accepted witness longer than the auxiliary horizon.
    long_origin = next_node
    origins["m_long_elaboration"] = long_origin
    current = long_origin
    for label, inverse in (("I", False),) + (("D", False),) * 18 + (("S", False), ("C", False)):
        edges.append([current, label, inverse, next_node + 1])
        current = next_node + 1
        next_node += 1
    long_row = ("m_long_elaboration", current, "Elaboration")
    origins["m_unmatched"] = next_node
    next_node += 1
    edges.extend(edges[:2])  # input duplicates are canonicalized by both readers
    request = {"nodes": next_node, "edges": edges, "origins": origins}
    return validate_request(request), long_row


def verify_fixture():
    validated, long_row = mechanics_fixture()
    expected = expected_prefix_rows(validated)
    actual = regex_oracle(validated)
    m0 = m0_accepted(validated)
    generated = cumulative_prefix_records(validated, MAX_PREFIX)
    if m0 != actual:
        raise AssertionError("fixture full M0 output differs from independent regex oracle")
    if {step: set(rows) for step, rows in generated.items()} != expected:
        raise AssertionError("M0 prefix-label writer differs from independent regex-position BFS")
    if not expected[MAX_PREFIX] <= actual:
        raise AssertionError("bounded prefix contains a row absent from complete regex closure")
    if long_row not in actual or long_row in expected[MAX_PREFIX]:
        raise AssertionError("fixture failed to preserve a valid path beyond the prefix horizon")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(75002)
    serving = RecurrentRelationalGNN(hidden_dim=16).eval()
    torch.manual_seed(75002)
    training_view = PrefixSupervisionView(hidden_dim=16).eval()
    if any(not torch.equal(serving.state_dict()[key], training_view.state_dict()[key])
           for key in serving.state_dict()):
        raise AssertionError("paired endpoint/prefix model initialization differs")
    training_view.load_state_dict(serving.state_dict(), strict=True)
    origins = origin_tensor(validated)
    edges = edge_indices(validated)
    serving_logits = {depth: serving(validated[0], origins, edges, depth)
                      for depth in (8, 16)}
    training_logits = {depth: training_view(validated[0], origins, edges, depth)
                       for depth in (8, 16)}
    if any(not torch.equal(serving_logits[depth], training_logits[depth]) for depth in (8, 16)):
        raise AssertionError("prefix-training model changes final serving logits")

    marker_reordered = validate_request({
        "nodes": validated[0],
        "edges": [list(edge) for edge in validated[1]],
        "origins": dict(reversed(list(validated[2].items()))),
    })
    marker_logits = training_view(marker_reordered[0], origin_tensor(marker_reordered),
                                  edge_indices(marker_reordered), 8)
    original_marker_rows = {name: index for index, name in enumerate(validated[2])}
    reordered_marker_rows = {name: index for index, name in enumerate(marker_reordered[2])}
    if any(not torch.equal(training_logits[8][original_marker_rows[name]],
                           marker_logits[reordered_marker_rows[name]])
           for name in validated[2]):
        raise AssertionError("model outputs do not follow marker-origin ordering")

    permutation = {old: validated[0] - 1 - old for old in range(validated[0])}
    permuted = permute_validated(validated, permutation)
    permuted_logits = training_view(permuted[0], origin_tensor(permuted),
                                    edge_indices(permuted), 8)
    for old_node, new_node in permutation.items():
        if not torch.allclose(permuted_logits[:, new_node, :],
                              training_logits[8][:, old_node, :], atol=1e-6, rtol=1e-5):
            raise AssertionError("prefix model is not node-permutation equivariant")
    guard_probe = """from experiments.faustus_r102.train_attempt002 import install_confirmation_file_guard
install_confirmation_file_guard()
open('/etc/hostname').read()
try:
    open('/tmp/r102_attempt002_confirmation_guard_probe.json').read()
except PermissionError:
    print('BLOCKED')
else:
    raise SystemExit('confirmation file guard failed')
"""
    probe = subprocess.run([sys.executable, "-c", guard_probe], capture_output=True,
                           text=True, check=False)
    if probe.returncode != 0 or "BLOCKED" not in probe.stdout:
        raise AssertionError("training confirmation-path open guard failed its subprocess probe")
    target_guard_probe = """from experiments.faustus_r102.confirm_attempt002 import install_target_file_guard
install_target_file_guard()
open('/etc/hostname').read()
try:
    open('/tmp/targets/r102_attempt002_probe.json').read()
except PermissionError:
    print('BLOCKED')
else:
    raise SystemExit('target file guard failed')
"""
    target_probe = subprocess.run([sys.executable, "-c", target_guard_probe],
                                  capture_output=True, text=True, check=False)
    if target_probe.returncode != 0 or "BLOCKED" not in target_probe.stdout:
        raise AssertionError("confirmation target-file open guard failed its subprocess probe")
    with tempfile.TemporaryDirectory(prefix="r102-attempt002-budget-guard-") as temp_dir:
        partial = fit_one("E", 75002, [], [], np.ones(len(PROPERTIES), dtype=np.float32),
                          Path(temp_dir), time.monotonic() - MAX_TRAIN_WALL_SECONDS - 1)
        if (not partial["budget_hit"] or partial["best_epoch"] != 0
                or partial["postfit_development_evaluation"] != "SKIPPED_BUDGET_EXHAUSTED"
                or partial["dev_timing_rows"] != {}
                or not (Path(temp_dir) / partial["checkpoint"]).is_file()):
            raise AssertionError("budget exhaustion did not preserve an initial checkpoint and skip dev work")
    # Monotonicity is required for cumulative <=t reachability.
    prior = set()
    for step in range(1, MAX_PREFIX + 1):
        current = expected[step]
        if not prior <= current:
            raise AssertionError(f"fixture prefix is not cumulative at step {step}")
        prior = current
    return {"status": "PASS", "fixture_nodes": validated[0],
            "fixture_edges": len(validated[1]), "fixture_origins": len(validated[2]),
            "prefix_steps": MAX_PREFIX, "accepted_at_15": len(expected[MAX_PREFIX]),
            "serving_logits_identical_to_endpoint_model": True,
            "paired_seed_initialization_identical": True,
            "marker_ordering_equivariance": True,
            "node_permutation_equivariance": True,
            "training_confirmation_file_guard": "PASS",
            "confirmation_target_file_guard": "PASS",
            "budget_exhaustion_short_circuit": "PASS",
            "oracle": "regex-position BFS, independent of M0 transition table"}


def verify_data(root: Path):
    inputs = json.loads((root / "inputs_manifest.json").read_text())
    targets = json.loads((root / "targets_manifest.json").read_text())
    prefixes = json.loads((root / "prefix_targets_manifest.json").read_text())
    label_generation = json.loads((root / "label_generation_manifest.json").read_text())
    training_manifest = json.loads((root / "training_manifest.json").read_text())
    freeze = json.loads((root / "code_freeze.json").read_text())
    if label_generation.get("code_commit") != freeze.get("git_commit"):
        raise AssertionError("label generation used a different code freeze")
    if label_generation.get("input_manifest_sha256") != sha256(root / "inputs_manifest.json"):
        raise AssertionError("label generation input manifest digest mismatch")
    for manifest_name, key in (("targets_manifest.json", "targets_manifest_sha256"),
                               ("prefix_targets_manifest.json", "prefix_targets_manifest_sha256")):
        if label_generation.get(key) != sha256(root / manifest_name):
            raise AssertionError(f"label generation digest mismatch: {manifest_name}")
    input_verification_path = root / "input_verification.json"
    if label_generation.get("input_verification_sha256") != sha256(input_verification_path):
        raise AssertionError("label generation pre-label audit digest mismatch")
    if label_generation.get("prefix_targets_development") != 0 or label_generation.get("prefix_targets_confirmation") != 0:
        raise AssertionError("label generation manifest claims non-fit prefix labels")
    expected_training_manifest = {
        "protocol": "R102_PREREGISTRATION_002",
        "fit_inputs_manifest": "inputs_manifest_fit.json",
        "development_inputs_manifest": "inputs_manifest_development.json",
        "fit_targets_manifest": "targets_manifest_fit.json",
        "development_targets_manifest": "targets_manifest_development.json",
        "fit_prefix_targets_manifest": "prefix_targets_manifest_fit.json",
        "sha256": training_manifest.get("sha256"),
    }
    if training_manifest != expected_training_manifest or "confirmation" in json.dumps(training_manifest).lower():
        raise AssertionError("training manifest contains unexpected fields or confirmation references")
    if set(training_manifest["sha256"]) != {
        "inputs_manifest_fit.json", "inputs_manifest_development.json",
        "targets_manifest_fit.json", "targets_manifest_development.json",
        "prefix_targets_manifest_fit.json",
    }:
        raise AssertionError("training manifest hash coverage mismatch")
    for manifest_name, digest in training_manifest["sha256"].items():
        if sha256(root / manifest_name) != digest:
            raise AssertionError(f"training manifest digest mismatch: {manifest_name}")
    input_by_path = {row["path"]: row for row in inputs}
    target_by_input = {row["path"].replace("targets/", "inputs/"): row for row in targets}
    for split in ("fit", "development", "confirmation"):
        split_targets = json.loads((root / f"targets_manifest_{split}.json").read_text())
        if split_targets != [row for row in targets if row["split"] == split]:
            raise AssertionError(f"split-specific target manifest mismatch: {split}")
        split_inputs = json.loads((root / f"inputs_manifest_{split}.json").read_text())
        if split_inputs != [row for row in inputs if row["split"] == split]:
            raise AssertionError(f"split-specific input manifest mismatch: {split}")
    prefix_fit_manifest = json.loads((root / "prefix_targets_manifest_fit.json").read_text())
    if prefix_fit_manifest != [row for row in prefixes if row["split"] == "fit"]:
        raise AssertionError("fit-only prefix manifest differs from combined manifest")
    for manifest_name, digest in label_generation.get("split_manifest_sha256", {}).items():
        if sha256(root / manifest_name) != digest:
            raise AssertionError(f"split manifest digest mismatch: {manifest_name}")
    expected = set()
    for split, seeds, cells in (("fit", FIT_SEEDS, FIT_DEV_CELLS),
                                ("development", DEV_SEEDS, FIT_DEV_CELLS),
                                ("confirmation", CONFIRM_SEEDS, CONFIRM_CELLS)):
        for seed in seeds:
            for nodes, degree in cells:
                stem = f"s{seed}_n{nodes}_d{degree}.json"
                expected.add(f"inputs/{split}/{stem}")
    if set(input_by_path) != expected or len(inputs) != len(expected):
        raise AssertionError("input manifest does not match registered fresh graph grid")
    if set(target_by_input) != expected or len(targets) != len(expected):
        raise AssertionError("full target manifest does not match input coverage")
    expected_target_files = {row["path"] for row in targets}
    actual_target_files = {path.relative_to(root).as_posix()
                           for path in (root / "targets").rglob("*.json")}
    if actual_target_files != expected_target_files:
        raise AssertionError("unmanifested or missing full-target files")
    fit_inputs = {path: row for path, row in input_by_path.items()
                  if row["split"] == "fit"}
    fit_prefixes = {row["input_path"]: row for row in prefixes if row["split"] == "fit"}
    if set(fit_inputs) != set(fit_prefixes):
        raise AssertionError("fit input/full-target/prefix manifests do not match exactly")
    if any(row["split"] != "fit" for row in prefixes):
        raise AssertionError("prefix labels must exist only for fit graphs")
    expected_prefix_files = {row["path"] for row in prefixes}
    actual_prefix_files = {path.relative_to(root).as_posix()
                           for path in (root / "prefix_targets").rglob("*.json")}
    if actual_prefix_files != expected_prefix_files:
        raise AssertionError("unmanifested or missing fit-prefix files")

    for input_path, item in sorted(input_by_path.items()):
        path = root / input_path
        if sha256(path) != item["sha256"]:
            raise AssertionError(f"input digest mismatch: {input_path}")
        raw = json.loads(path.read_text())
        validated = normalized_input(raw)
        if validate_request(raw) != validated:
            raise AssertionError(f"independent input normalization mismatch: {input_path}")
        expected_full = regex_oracle(validated)
        target_item = target_by_input[input_path]
        if any(target_item.get(key) != item.get(key)
               for key in ("split", "seed", "nodes", "degree")):
            raise AssertionError(f"target manifest metadata mismatch: {input_path}")
        target_path = root / target_item["path"]
        if sha256(target_path) != target_item["sha256"]:
            raise AssertionError(f"full target digest mismatch: {target_item['path']}")
        target = json.loads(target_path.read_text())
        found_full = {tuple(row) for row in target["accepted"]}
        if found_full != expected_full:
            raise AssertionError(f"full target differs from regex oracle: {input_path}")

        if item["split"] != "fit":
            continue

        prefix_item = fit_prefixes[input_path]
        if any(prefix_item.get(key) != item.get(key)
               for key in ("split", "seed", "nodes", "degree")):
            raise AssertionError(f"prefix manifest metadata mismatch: {input_path}")
        prefix_path = root / prefix_item["path"]
        if sha256(prefix_path) != prefix_item["sha256"]:
            raise AssertionError(f"prefix digest mismatch: {prefix_item['path']}")
        payload = json.loads(prefix_path.read_text())
        if payload.get("input_path") != input_path or payload.get("max_steps") != MAX_PREFIX:
            raise AssertionError(f"prefix metadata mismatch: {input_path}")
        if set(payload.get("prefix", {})) != {str(step) for step in range(1, MAX_PREFIX + 1)}:
            raise AssertionError(f"prefix step coverage mismatch: {input_path}")
        expected = expected_prefix_rows(validated)
        prior = set()
        for step in range(1, MAX_PREFIX + 1):
            rows = {tuple(row) for row in payload["prefix"].get(str(step), [])}
            if rows != expected[step]:
                raise AssertionError(f"prefix oracle mismatch at step={step}: {input_path}")
            if not prior <= rows:
                raise AssertionError(f"prefix labels not monotone: {input_path} step={step}")
            prior = rows
        if not prior <= found_full:
            raise AssertionError(f"step-15 prefix exceeds complete M0 target: {input_path}")

    return {"status": "PASS", "input_graphs": len(input_by_path),
            "full_target_graphs": len(target_by_input), "fit_graphs": len(fit_inputs),
            "prefix_steps_per_graph": MAX_PREFIX,
            "full_and_prefix_oracle": "independent regex-position BFS",
            "prefix_is_not_full_target": True,
            "inputs_manifest_sha256": sha256(root / "inputs_manifest.json"),
            "targets_manifest_sha256": sha256(root / "targets_manifest.json"),
            "prefix_targets_manifest_sha256": sha256(root / "prefix_targets_manifest.json"),
            "development_prefix_files": 0, "confirmation_prefix_files": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    report = {"mechanics_fixture": verify_fixture()}
    if args.data:
        report["data"] = verify_data(args.data)
    report["status"] = "PASS" if all(
        row.get("status") == "PASS" for row in report.values() if isinstance(row, dict)
    ) else "FAIL"
    if args.data:
        (args.data / "data_verification.json").write_bytes(canonical_bytes(report))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(canonical_bytes(report))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
