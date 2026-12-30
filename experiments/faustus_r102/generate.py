"""Generate R102 synthetic inputs and M0 target sidecars after code freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

from experiments.faustus_minimal.marker_states import PATTERNS
from experiments.faustus_r102.common import validate_request

FIT_SEEDS = tuple(range(91001, 91040, 2))
DEV_SEEDS = tuple(range(92001, 92020, 2))
CONFIRM_SEEDS = tuple(range(93001, 93040, 2))
FIT_DEV_CELLS = ((256, 2), (256, 8), (800, 2), (800, 8))
CONFIRM_CELLS = FIT_DEV_CELLS + ((800, 32), (1600, 8))
LINK_TYPES = (("I", False), ("D", False), ("S", False), ("C", False),
              ("F", True), ("S", True), ("V", False), ("C", True))
MARKERS = 40


def expand_pattern(rng: random.Random, pattern):
    expanded = []
    for label, inverse in pattern:
        if label == "D*":
            expanded.extend([("D", inverse)] * rng.randrange(3))
        else:
            expanded.append((label, inverse))
    return expanded


def generate_graph(base_seed: int, n_nodes: int, degree: int):
    rng = random.Random(base_seed * 1_000_000 + n_nodes * 1_000 + degree)
    raw_edges = []
    for u in range(n_nodes):
        for _ in range(degree):
            link, inverse = rng.choice(LINK_TYPES)
            raw_edges.append((u, link, inverse, rng.randrange(n_nodes)))

    origins = {}
    property_by_marker = {}
    witness_edges = {}
    next_node = MARKERS
    hub = n_nodes - 1
    properties = tuple(PATTERNS)
    for i in range(MARKERS):
        marker = f"m{i:03d}"
        prop = properties[i % len(properties)]
        path = expand_pattern(rng, PATTERNS[prop])
        origins[marker] = i
        property_by_marker[marker] = prop
        current = i
        local_edges = []
        for j, (link, inverse) in enumerate(path):
            if j == len(path) - 1:
                target = hub
            else:
                target = next_node
                next_node += 1
            edge = (current, link, inverse, target)
            raw_edges.append(edge)
            local_edges.append(edge)
            current = target
        witness_edges[marker] = [list(edge) for edge in local_edges]
    if next_node >= hub:
        raise ValueError(f"witness node capacity overflow N={n_nodes}: next={next_node}, hub={hub}")

    normalized = sorted(set(raw_edges))
    request = {
        "nodes": n_nodes,
        "edges": [list(edge) for edge in normalized],
        "origins": dict(sorted(origins.items())),
    }
    # Exercise the exact serving validator before any target is computed.
    validate_request(request)
    audit = {
        "base_seed": base_seed,
        "nodes": n_nodes,
        "background_out_degree": degree,
        "property_by_marker": property_by_marker,
        "witness_edges": witness_edges,
        "raw_edge_count_before_dedup": len(raw_edges),
        "unique_edge_count": len(normalized),
    }
    return request, audit


def canonical_bytes(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def sha256(blob: bytes):
    return hashlib.sha256(blob).hexdigest()


def write_blob(path: Path, obj):
    blob = canonical_bytes(obj)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return {"path": path.as_posix(), "bytes": len(blob), "sha256": sha256(blob)}


def verify_freeze(freeze_path: str):
    from subprocess import check_output

    freeze = json.loads(Path(freeze_path).read_text())
    repo = Path(__file__).resolve().parents[2]
    current_commit = check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    if current_commit != freeze["git_commit"]:
        # The immutable freeze manifest is committed in one child commit whose
        # parent is the exact source commit it hashes. This avoids an
        # impossible self-referential commit hash in the manifest.
        parent_commit = check_output(["git", "rev-parse", "HEAD^"], cwd=repo, text=True).strip()
        if parent_commit != freeze["git_commit"]:
            raise RuntimeError("HEAD must be the frozen source commit or its direct freeze-manifest child")
    for rel, expected in freeze["code_sha256"].items():
        if sha256((repo / rel).read_bytes()) != expected:
            raise RuntimeError(f"frozen R102 code hash changed: {rel}")
    return freeze


def run(out_dir: str, freeze_path: str):
    freeze = verify_freeze(freeze_path)
    started = time.perf_counter()
    started_utc = datetime.now(timezone.utc).isoformat()
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(freeze_path, root / "code_freeze.json")
    manifest = {"inputs": [], "targets": [], "audit_metadata": []}
    splits = (("fit", FIT_SEEDS, FIT_DEV_CELLS),
              ("development", DEV_SEEDS, FIT_DEV_CELLS),
              ("confirmation", CONFIRM_SEEDS, CONFIRM_CELLS))
    for split, seeds, cells in splits:
        for seed in seeds:
            for n_nodes, degree in cells:
                request, audit = generate_graph(seed, n_nodes, degree)
                stem = f"s{seed}_n{n_nodes}_d{degree}"
                input_path = root / "inputs" / split / f"{stem}.json"
                audit_path = root / "audit_metadata" / split / f"{stem}.json"
                inp_rec = write_blob(input_path, request)
                audit_rec = write_blob(audit_path, audit)
                if any(edge[0] == edge[3] or edge[0] < 0 or edge[0] >= n_nodes or edge[3] < 0 or edge[3] >= n_nodes
                       for witness in audit["witness_edges"].values() for edge in witness):
                    raise RuntimeError(f"invalid planted witness edge in {stem}")
                common = {"split": split, "seed": seed, "nodes": n_nodes, "degree": degree}
                manifest["inputs"].append({**common, **inp_rec, "path": input_path.relative_to(root).as_posix()})
                manifest["audit_metadata"].append({**common, **audit_rec, "path": audit_path.relative_to(root).as_posix()})
    for name in ("inputs", "audit_metadata"):
        rows = manifest[name]
        write_blob(root / f"{name}_manifest.json", rows)
    audit_input_access(root)
    env = {
        "started_utc": started_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "input_generation_seconds": time.perf_counter() - started,
        "python": sys.version,
        "rng": "random.Random(base_seed * 1_000_000 + nodes * 1_000 + degree)",
        "target_generation": "separate label_faustus_r102.py command, gated on independent input_verification.json PASS",
        "independent_verifier_required": True,
        "confirmation_model_access": "prohibited until model/configuration hashes are frozen",
        "frozen_code_commit": freeze["git_commit"],
    }
    write_blob(root / "generation_manifest.json", env)
    print(json.dumps({k: len(v) for k, v in manifest.items()}, indent=2))


def audit_input_access(root: Path):
    """Inspect frozen serving/training sources for forbidden confirmation reads."""
    source_root = Path(__file__).resolve().parents[2]
    checks = {
        "common.py": ("meta", "property_by_marker", "witness_edges"),
        "model.py": ("meta", "property_by_marker", "witness_edges"),
        "route.py": ("audit_metadata", "property_by_marker", "targets/confirmation"),
        "train.py": ("targets/confirmation",),
        "confirm.py": ("targets/confirmation", "target_path"),
    }
    findings = []
    for filename, forbidden in checks.items():
        path = source_root / "experiments" / "faustus_r102" / filename
        source = path.read_text()
        for token in forbidden:
            if token in source:
                findings.append({"file": path.relative_to(source_root).as_posix(), "token": token})
    # This source audit is deliberately conservative and supplements, rather than
    # replaces, the separate target-free confirmation runner and split guards.
    report = {"status": "PASS" if not findings else "FAIL",
              "checked_sources": [f"experiments/faustus_r102/{x}" for x in checks],
              "forbidden_source_tokens": findings,
              "serving_input_contract": ["nodes", "edges", "origins"]}
    if findings:
        raise RuntimeError(f"input privilege source audit failed: {findings}")
    write_blob(root / "input_access_audit.json", report)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    run(args.out, args.freeze)


if __name__ == "__main__":
    main()
