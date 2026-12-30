#!/usr/bin/env python3
"""Independently compare the FAUSTUS DFA with graph-level regex search."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.marker_states import propagate, propose_collisions

# Independent transcription of the Table 2 regular path languages. The
# verifier deliberately does not import the implementation's PATTERNS,
# TRANSITIONS, ACCEPT, or COLLISIONS constants.
PATHS = {
    "Elaboration": (("I", False, False), ("D", False, True), ("S", False, False),
                    ("C", False, False), ("D", False, True)),
    "Ref": (("I", False, False), ("D", False, True)),
    "Filler": (("F", True, False), ("S", True, False), ("I", False, False),
               ("D", False, True)),
    "View": (("I", False, False), ("D", False, True), ("V", False, False),
             ("D", False, True), ("C", True, False)),
    "Constraint": (("I", False, False), ("D", False, True), ("S", False, False)),
}
PAIR_CLASSES = {
    tuple(sorted(("Elaboration", "Elaboration"))): ("Double Elaboration",),
    tuple(sorted(("Elaboration", "Ref"))): ("Elaboration",),
    tuple(sorted(("Ref", "Ref"))): ("Reference Resolution",),
    tuple(sorted(("Constraint", "View"))): ("View Application",),
    tuple(sorted(("Elaboration", "Filler"))): ("Concretion", "Relation Concretion"),
}
ALLOWED_LABELS = {"I", "D", "S", "C", "F", "V", "=", "#", "X"}
SEEDS = {17, 29, 43}
GRAPHS_PER_SEED = 400


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def language_search(graph: dict, origin: str, pattern: tuple) -> set[str]:
    """Return endpoints accepted by one regex using epsilon-aware graph BFS."""
    reached = set()
    queue = deque([(origin, 0)])
    visited = set()
    while queue:
        node, offset = queue.popleft()
        state = (node, offset)
        if state in visited:
            continue
        visited.add(state)
        if offset == len(pattern):
            reached.add(node)
            continue
        label, inverse, star = pattern[offset]
        if star:
            queue.append((node, offset + 1))
        for edge_label, edge_inverse, target in graph.get(node, ()):
            if edge_label == label and edge_inverse == inverse:
                queue.append((target, offset if star else offset + 1))
    return reached


def independent_accepts(graph: dict, origins: dict) -> set[tuple[str, str, str]]:
    result = set()
    for marker, origin in origins.items():
        for shape, pattern in PATHS.items():
            for concept in language_search(graph, origin, pattern):
                result.add((marker, concept, shape))
    return result


def signature(row: dict) -> tuple:
    return (row["concept"], tuple(sorted((row["marker_a"], row["marker_b"]))),
            tuple(sorted((row["shape_a"], row["shape_b"]))), row["suggestion_class"])


def independent_collisions(accepted: set[tuple[str, str, str]]) -> set[tuple]:
    by_concept = defaultdict(list)
    for marker, concept, shape in accepted:
        by_concept[concept].append((marker, shape))
    proposals = set()
    for concept, entries in by_concept.items():
        for i, (marker_a, shape_a) in enumerate(entries):
            for marker_b, shape_b in entries[i + 1:]:
                if marker_a == marker_b:
                    continue
                key = tuple(sorted((shape_a, shape_b)))
                for candidate in PAIR_CLASSES.get(key, ()):
                    proposals.add((concept, tuple(sorted((marker_a, marker_b))), key, candidate))
    return proposals


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--rows-output", type=Path, required=True)
    args = ap.parse_args()
    archive = args.archive
    generation = json.loads((archive / "generation.json").read_text())
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if head != generation["registered_commit"]:
        raise SystemExit("REGISTERED_COMMIT_MISMATCH")
    checks = {
        "generation_status": generation.get("status") == "GENERATED_UNSCORED_MECHANICS_FIXTURES",
        "generation_design": generation.get("seeds") == [17, 29, 43] and generation.get("graphs_per_seed") == 400 and generation.get("graphs") == 1200,
        "generator_hash": generation["generator_sha256"] == sha(ROOT / "experiments/faustus_minimal/generate_graph_parity_fixtures.py"),
        "plan_hash": generation["plan_sha256"] == sha(ROOT / "research/R1_MARKER_GRAPH_PARITY_AUDIT_PLAN.md"),
        "input_hash": generation["graphs_sha256"] == sha(archive / "graphs.jsonl"),
        "output_absent": not args.output.exists(),
        "rows_output_absent": not args.rows_output.exists(),
    }
    rows = [json.loads(line) for line in (archive / "graphs.jsonl").read_text().splitlines() if line.strip()]
    counts = defaultdict(int)
    accepted_mismatches = collision_mismatches = 0
    total_expected_accepts = total_actual_accepts = 0
    per_graph = []
    for row in rows:
        seed = int(row["seed"])
        counts[seed] += 1
        nodes = row["nodes"]
        node_set = set(nodes)
        if len(nodes) != len(node_set) or seed not in SEEDS or not 6 <= len(nodes) <= 14:
            raise SystemExit("INVALID_GRAPH_HEADER")
        if not 2 <= len(row["origins"]) <= 4 or len(set(row["origins"].values())) != len(row["origins"]):
            raise SystemExit("INVALID_ORIGIN_FIXTURE")
        if not set(row["origins"].values()) <= node_set:
            raise SystemExit("ORIGIN_NOT_IN_GRAPH")
        graph = defaultdict(list)
        for src, label, inverse, dst in row["edges"]:
            if src not in node_set or dst not in node_set or label not in ALLOWED_LABELS or type(inverse) is not bool:
                raise SystemExit("INVALID_EDGE_FIXTURE")
            graph[src].append((label, inverse, dst))
        wanted = independent_accepts(graph, row["origins"])
        actual_raw = propagate(graph, row["origins"])
        actual = {(marker, concept, shape)
                  for concept, entries in actual_raw.items()
                  for marker, shape, _path in entries}
        graph_accepted_mismatches = len(wanted ^ actual)
        accepted_mismatches += graph_accepted_mismatches
        total_expected_accepts += len(wanted)
        total_actual_accepts += len(actual)
        expected_proposals = independent_collisions(wanted)
        actual_proposals = {signature(x) for x in propose_collisions(actual_raw)}
        graph_collision_mismatches = len(expected_proposals ^ actual_proposals)
        collision_mismatches += graph_collision_mismatches
        per_graph.append({
            "graph_id": row["graph_id"], "seed": seed,
            "nodes": len(nodes), "edges": len(row["edges"]),
            "origins": len(row["origins"]),
            "expected_accepts": len(wanted), "actual_accepts": len(actual),
            "accepted_mismatches": graph_accepted_mismatches,
            "expected_collisions": len(expected_proposals), "actual_collisions": len(actual_proposals),
            "collision_mismatches": graph_collision_mismatches,
            "status": "PASS" if graph_accepted_mismatches == graph_collision_mismatches == 0 else "FAIL",
        })
    checks["row_count"] = len(rows) == 1200 and dict(sorted(counts.items())) == {17: 400, 29: 400, 43: 400}
    status = "PASS_R1_GRAPH_LEVEL_PARITY" if all(checks.values()) and accepted_mismatches == 0 and collision_mismatches == 0 else "FAIL_R1_GRAPH_LEVEL_PARITY"
    report = {
        "status": status,
        "registered_commit": head,
        "verifier_sha256": sha(Path(__file__).resolve()),
        "input_sha256": sha(archive / "graphs.jsonl"),
        "graphs": len(rows), "graphs_by_seed": dict(sorted(counts.items())),
        "environment": {
            "python": sys.version.split()[0], "platform": platform.platform(),
            "logical_cpus": os.cpu_count(),
            "cpu_model": next((z.split(":", 1)[1].strip() for z in Path("/proc/cpuinfo").read_text().splitlines() if z.startswith("model name")), "unknown"),
            "cpu_governor": next((p.read_text().strip() for p in Path("/sys/devices/system/cpu").glob("cpu0/cpufreq/scaling_governor")), "unavailable"),
        },
        "accepted_property_mismatches": accepted_mismatches,
        "independent_accepted_records": total_expected_accepts,
        "implementation_accepted_records": total_actual_accepts,
        "collision_candidate_mismatches": collision_mismatches,
        "checks": checks,
        "per_graph_rows": len(per_graph),
        "interpretation": "Finite synthetic graph mechanics parity only; no source-fidelity, semantic, H1/H2/H3, performance, or historical-cause claim.",
    }
    if args.output.exists() or args.rows_output.exists():
        raise SystemExit("REFUSE_EXISTING_OUTPUT")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.rows_output.parent.mkdir(parents=True, exist_ok=True)
    args.rows_output.write_text("".join(json.dumps(z, sort_keys=True) + "\n" for z in per_graph))
    report["per_graph_sha256"] = sha(args.rows_output)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    if status != "PASS_R1_GRAPH_LEVEL_PARITY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
