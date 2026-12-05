"""Compare Figure 8's combined DFA with five disjoint Table 2 machines."""
import argparse
import hashlib
import json
import platform
import random
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.marker_states import PATTERNS, collision_pair_counts, propose_collisions, propagate_with_stats

SEEDS = (401, 409, 419)
NODE_COUNTS = (300, 600)
BASE_DEGREES = (4, 12)
MARKER_COUNTS = (10, 30)
LINK_TYPES = (("I", False), ("D", False), ("S", False), ("C", False),
              ("F", True), ("S", True), ("V", False), ("C", True))


def compile_disjoint_machines():
    machines = {
        "Elaboration": {(0, ("I", False)): 1, (1, ("D", False)): 1, (1, ("S", False)): 2,
                         (2, ("C", False)): 3, (3, ("D", False)): 3},
        "Ref": {(0, ("I", False)): 1, (1, ("D", False)): 1},
        "Filler": {(0, ("F", True)): 1, (1, ("S", True)): 2, (2, ("I", False)): 3,
                   (3, ("D", False)): 3},
        "View": {(0, ("I", False)): 1, (1, ("D", False)): 1, (1, ("V", False)): 2,
                 (2, ("D", False)): 2, (2, ("C", True)): 3},
        "Constraint": {(0, ("I", False)): 1, (1, ("D", False)): 1, (1, ("S", False)): 2},
    }
    accepts = {"Elaboration": 3, "Ref": 1, "Filler": 3, "View": 3, "Constraint": 2}
    return machines, accepts


def disjoint_propagate(graph, origins):
    machines, accepts = compile_disjoint_machines()
    accepted = defaultdict(list)
    queue = deque((marker, concept, name, 0, (concept,))
                  for marker, concept in origins.items() for name in PATTERNS)
    visited = set()
    stats = {"state_expansions": 0, "edge_transition_attempts": 0}
    while queue:
        marker, concept, name, state, path = queue.popleft()
        key = (marker, concept, name, state)
        if key in visited:
            continue
        visited.add(key)
        stats["state_expansions"] += 1
        if state == accepts[name]:
            accepted[concept].append((marker, name, path))
        outgoing = graph.get(concept, ())
        stats["edge_transition_attempts"] += len(outgoing)
        for label, inverse, target in outgoing:
            next_state = machines[name].get((state, (label, inverse)))
            if next_state is not None:
                queue.append((marker, target, name, next_state, path + (target,)))
    return accepted, stats


def expand_pattern(rng, pattern):
    word = []
    for label, inverse in pattern:
        if label.endswith("*"):
            word.extend([(label[:-1], inverse)] * rng.randrange(3))
        else:
            word.append((label, inverse))
    return word


def make_graph(seed, node_count, base_degree, marker_count):
    rng = random.Random(seed * 1_000_000 + node_count * 1_000 + base_degree * 100 + marker_count)
    graph = {node: [(label, inverse, rng.randrange(node_count))
                    for _ in range(base_degree)
                    for label, inverse in (rng.choice(LINK_TYPES),)]
             for node in range(node_count)}
    origins = {}
    marker_properties = {}
    next_node = marker_count
    hub = node_count - 1
    properties = tuple(PATTERNS)
    for i in range(marker_count):
        marker = f"m{i:03d}"
        name = properties[i % len(properties)]
        word = expand_pattern(rng, PATTERNS[name])
        origins[marker] = i
        marker_properties[marker] = name
        current = i
        for edge_index, (label, inverse) in enumerate(word):
            if edge_index == len(word) - 1:
                target = hub
            else:
                target = next_node
                next_node += 1
            graph[current].append((label, inverse, target))
            current = target
    assert next_node < hub, (seed, node_count, marker_count, next_node)
    return graph, origins, marker_properties


def accepted_triples(accepted):
    return {(marker, concept, shape) for concept, rows in accepted.items() for marker, shape, _ in rows}


def candidate_triples(accepted):
    return {(row["concept"], *sorted((row["marker_a"], row["marker_b"])), row["suggestion_class"])
            for row in propose_collisions(accepted)}


def run_once(function, graph, origins):
    start = time.perf_counter_ns()
    result = function(graph, origins)
    return result, time.perf_counter_ns() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rows = []
    configurations = []
    for seed in SEEDS:
        for node_count in NODE_COUNTS:
            for degree in BASE_DEGREES:
                for marker_count in MARKER_COUNTS:
                    graph, origins, marker_properties = make_graph(seed, node_count, degree, marker_count)
                    (combined, combined_stats), combined_ns = run_once(propagate_with_stats, graph, origins)
                    (separate, separate_stats), separate_ns = run_once(disjoint_propagate, graph, origins)
                    combined_hits = accepted_triples(combined)
                    separate_hits = accepted_triples(separate)
                    combined_candidates = candidate_triples(combined)
                    separate_candidates = candidate_triples(separate)
                    assert combined_hits == separate_hits, (seed, node_count, degree, marker_count, "accepted mismatch")
                    assert combined_candidates == separate_candidates, (seed, node_count, degree, marker_count, "candidate mismatch")
                    row = dict(seed=seed, nodes=node_count, base_out_degree=degree, marker_count=marker_count,
                               total_graph_edges=sum(map(len, graph.values())),
                               marker_property_counts={name: sum(p == name for p in marker_properties.values()) for name in PATTERNS},
                               accepted_record_count=len(combined_hits), candidate_count=len(combined_candidates),
                               combined_state_expansions=combined_stats["state_expansions"],
                               disjoint_state_expansions=separate_stats["state_expansions"],
                               combined_edge_attempts=combined_stats["edge_transition_attempts"],
                               disjoint_edge_attempts=separate_stats["edge_transition_attempts"],
                               combined_recognition_time_ns=combined_ns, disjoint_recognition_time_ns=separate_ns,
                               accepted_records_match=True, candidates_match=True,
                               table3_pair_counts=collision_pair_counts(combined))
                    rows.append(row)
                    configurations.append({k: row[k] for k in ("seed", "nodes", "base_out_degree", "marker_count", "total_graph_edges", "marker_property_counts")})
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    manifest = dict(status="SYNTHETIC_COMBINED_VS_DISJOINT_DFA_NOT_CONFIRMATORY", python=platform.python_version(),
                    platform=platform.platform(), seeds=SEEDS, nodes=NODE_COUNTS, base_out_degrees=BASE_DEGREES,
                    marker_counts=MARKER_COUNTS, configurations=configurations,
                    construction="random background edges, then one path-per-marker witness to shared hub; each D* in {0,1,2}",
                    methods=["combined Figure 8 nine-state DFA", "five disjoint Table 2 path DFAs"],
                    costs=["unique marker/concept/state expansions", "outgoing edge transition attempts", "recognition wall time"],
                    limitations=["synthetic planted paths", "no KODIAK semantics, parser, or dynamic antipromiscuity",
                                 "same BFS scheduler; not generic graph-search or neural baseline",
                                 "timing uncontrolled; no memory/energy comparison", "not an H1/H2/H3 test"])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name in ("manifest.json", "metrics.json"):
        digest = hashlib.sha256((out / name).read_bytes()).hexdigest()
        with (out / "SHA256SUMS").open("a") as sums:
            sums.write(f"{digest}  {name}\n")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
