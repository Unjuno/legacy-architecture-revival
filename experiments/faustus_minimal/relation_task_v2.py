#!/usr/bin/env python3
"""Synthetic Table-2/Table-3 candidate detection study (protocol v2)."""
import argparse
import hashlib
import json
import platform
import random
import statistics
from pathlib import Path

try:  # Support both direct script execution and package-style fixture import.
    from .marker_states import propagate, propose_collisions
except ImportError:
    from marker_states import propagate, propose_collisions


LINKS = ("I", "D", "S", "C", "F", "V")
DIRECTED_LABELS = tuple((link, inverse) for link in LINKS for inverse in (False, True))
SEEDS = (111, 222, 333)
BOOTSTRAP_SEED = 27182818
BOOTSTRAP_REPLICATES = 10_000


def add_path(graph, origin, endpoint, prefix_d, suffix_d, final_c_inverse=False):
    steps = [("I", False)] + [("D", False)] * prefix_d + [("S", False), ("C", final_c_inverse)] + [("D", False)] * suffix_d
    node = origin
    for i, edge in enumerate(steps):
        target = endpoint if i == len(steps) - 1 else f"{origin}_p{i}"
        graph.setdefault(node, []).append((edge[0], edge[1], target))
        node = target
    return steps


def generate_base(seed, index, label, prefix_d, suffix_d):
    rng = random.Random(seed * 1_000_000 + index)
    graph = {}
    left, right = f"e{seed}_{index}_L", f"e{seed}_{index}_R"
    j0, j1 = f"e{seed}_{index}_J0", f"e{seed}_{index}_J1"
    if label == "positive":
        target = j0
        add_path(graph, left, j0, prefix_d, suffix_d)
        add_path(graph, right, j0, prefix_d, suffix_d)
    elif label == "N1_near_miss":
        target = j0
        add_path(graph, left, j0, prefix_d, suffix_d, final_c_inverse=True)
        add_path(graph, right, j0, prefix_d, suffix_d)
    elif label == "N2_disjoint":
        target = j0
        add_path(graph, left, j0, prefix_d, suffix_d)
        add_path(graph, right, j1, prefix_d, suffix_d)
    else:
        raise ValueError(label)

    # Two graph-size-matched, unreachable DFA dead ends from marker origins.
    # Forward F has no transition from the Figure-8 start state.
    for origin in (left, right):
        graph.setdefault(origin, []).append(("F", False, f"{origin}_noise"))
    return {
        "seed": seed,
        "example_index": index,
        "label": label,
        "prefix_d": prefix_d,
        "suffix_d": suffix_d,
        "graph": graph,
        "origins": {"M_LEFT": left, "M_RIGHT": right},
        "target": target,
        "base_rng_marker": rng.randrange(1 << 30),
    }


def matches_elaboration(path):
    """Independent Table-2 pattern matcher for I D* S C D*, including direction."""
    steps = list(path)
    i = 0
    if i >= len(steps) or steps[i] != ("I", False):
        return False
    i += 1
    while i < len(steps) and steps[i] == ("D", False):
        i += 1
    if i >= len(steps) or steps[i] != ("S", False):
        return False
    i += 1
    if i >= len(steps) or steps[i] != ("C", False):
        return False
    i += 1
    while i < len(steps) and steps[i] == ("D", False):
        i += 1
    return i == len(steps)


def elaboration_endpoints(graph, origin):
    endpoints = set()
    stack = [(origin, (), frozenset((origin,)))]
    while stack:
        node, path, seen = stack.pop()
        if path and matches_elaboration(path):
            endpoints.add(node)
        for link, inverse, target in graph.get(node, ()):
            if target not in seen:
                stack.append((target, path + ((link, inverse),), seen | {target}))
    return endpoints


def independent_label(graph, origins, target):
    left, right = origins.values()
    shared = elaboration_endpoints(graph, left) & elaboration_endpoints(graph, right)
    return target in shared and len(shared) == 1


def engine_label(graph, origins, target):
    accepted = propagate(graph, origins)
    return any(
        row["suggestion_class"] == "Double Elaboration" and row["concept"] == target
        for row in propose_collisions(accepted)
    )


def engine_candidates(graph, origins):
    accepted = propagate(graph, origins)
    return propose_collisions(accepted)


def corrupt(graph, seed, example_index):
    rng = random.Random(seed * 10_000 + example_index)
    out = {node: [] for node in graph}
    nodes = set(graph)
    for edges in graph.values():
        nodes.update(target for _, _, target in edges)
    for node, edges in graph.items():
        for link, inverse, target in edges:
            if rng.random() < 0.25:
                continue
            if rng.random() < 0.15:
                link, inverse = rng.choice(tuple(x for x in DIRECTED_LABELS if x != (link, inverse)))
            out[node].append((link, inverse, target))
    ordered_nodes = sorted(nodes)
    for _ in range(2):
        source = rng.choice(ordered_nodes)
        target = rng.choice(tuple(node for node in ordered_nodes if node != source))
        link, inverse = rng.choice(DIRECTED_LABELS)
        out.setdefault(source, []).append((link, inverse, target))
    return out


def check_development_fixtures():
    """Check all Table-2 D* combinations and the independent target labels."""
    checked = 0
    for prefix_d in range(3):
        for suffix_d in range(3):
            for label in ("positive", "N1_near_miss", "N2_disjoint"):
                row = generate_base(17, checked, label, prefix_d, suffix_d)
                independent = independent_label(row["graph"], row["origins"], row["target"])
                expected = label == "positive"
                actual = engine_label(row["graph"], row["origins"], row["target"])
                if independent != expected or actual != expected:
                    raise AssertionError({"fixture": (label, prefix_d, suffix_d), "gold": independent, "engine": actual})
                checked += 1
    return checked


def edge_set(graph):
    return {(src, link, inverse, dst) for src, edges in graph.items() for link, inverse, dst in edges}


def summarize_metrics(rows):
    out = {}
    for system in ("oracle", "degraded"):
        subset = [row for row in rows if row["system"] == system]
        out[system] = {
            "n": len(subset),
            "accuracy": sum(row["correct"] for row in subset) / len(subset),
            "positive_recall": sum(row["gold"] and row["predicted"] for row in subset) / sum(row["gold"] for row in subset),
            "negative_specificity": sum((not row["gold"]) and (not row["predicted"]) for row in subset) / sum(not row["gold"] for row in subset),
        }
    classes = sorted({row["class"] for row in rows})
    strata = sorted({(row["seed"], row["class"], row["prefix_d"], row["suffix_d"]) for row in rows if row["system"] == "oracle"})
    class_rows = {}
    for cls in classes:
        class_rows[cls] = {}
        for system in ("oracle", "degraded"):
            subset = [row for row in rows if row["class"] == cls and row["system"] == system]
            class_rows[cls][system] = sum(r["correct"] for r in subset) / len(subset)
    paired_by_stratum = {}
    for s, cls, p, q in strata:
        pairs = {}
        for row in rows:
            if (row["seed"], row["class"], row["prefix_d"], row["suffix_d"]) == (s, cls, p, q):
                pairs.setdefault(row["example_index"], {})[row["system"]] = int(row["correct"])
        paired_by_stratum[(s, cls, p, q)] = [v["oracle"] - v["degraded"] for v in pairs.values()]

    seed_differences = {}
    for seed in SEEDS:
        seed_differences[str(seed)] = statistics.mean(
            paired_by_stratum[(seed, cls, p, q)][i]
            for cls in classes for p in range(3) for q in range(3)
            for i in range(10)
        )

    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    keys = list(paired_by_stratum)
    for _ in range(BOOTSTRAP_REPLICATES):
        per_seed_class = []
        for seed in SEEDS:
            class_effects = []
            for cls in classes:
                strata_means = []
                for p in range(3):
                    for q in range(3):
                        values = paired_by_stratum[(seed, cls, p, q)]
                        sampled = [rng.choice(values) for _ in values]
                        strata_means.append(statistics.mean(sampled))
                class_effects.append(statistics.mean(strata_means))
            per_seed_class.append(statistics.mean(class_effects))
        boot.append(statistics.mean(per_seed_class))
    boot.sort()
    return {
        "overall": out,
        "accuracy_by_class": class_rows,
        "paired_accuracy_gain_oracle_minus_degraded": statistics.mean(seed_differences.values()),
        "paired_bootstrap": {
            "method": "resample paired base graphs within seed x class x path-shape; macro-average strata/classes/seeds",
            "replicates": BOOTSTRAP_REPLICATES,
            "seed": BOOTSTRAP_SEED,
            "ci95_low": boot[249],
            "ci95_high": boot[9749],
        },
        "per_seed_paired_gain": seed_differences,
    }


def run(outdir):
    fixture_count = check_development_fixtures()
    rows = []
    example_index_by_seed = {seed: 0 for seed in SEEDS}
    classes = ("positive", "N1_near_miss", "N2_disjoint")
    for seed in SEEDS:
        for cls in classes:
            for prefix_d in range(3):
                for suffix_d in range(3):
                    for _ in range(10):
                        index = example_index_by_seed[seed]
                        example_index_by_seed[seed] += 1
                        base = generate_base(seed, index, cls, prefix_d, suffix_d)
                        gold = cls == "positive"
                        independent = independent_label(base["graph"], base["origins"], base["target"])
                        if independent != gold:
                            raise AssertionError("Independent gold label mismatch on evaluation base graph")
                        degraded = corrupt(base["graph"], seed, index)
                        for system, graph in (("oracle", base["graph"]), ("degraded", degraded)):
                            candidates = engine_candidates(graph, base["origins"])
                            predicted = any(row["suggestion_class"] == "Double Elaboration" and row["concept"] == base["target"] for row in candidates)
                            rows.append({
                                "seed": seed,
                                "example_index": index,
                                "class": cls,
                                "prefix_d": prefix_d,
                                "suffix_d": suffix_d,
                                "system": system,
                                "gold": gold,
                                "independent_gold": independent_label(base["graph"], base["origins"], base["target"]),
                                "predicted": predicted,
                                "correct": predicted == gold,
                                "target": base["target"],
                                "origins": base["origins"],
                                "graph_edges": sorted([list(edge) for edge in edge_set(graph)]),
                                "candidate_suggestions": candidates,
                                "edge_count": len(edge_set(graph)),
                                "graph_bytes_json": len(json.dumps(graph, sort_keys=True).encode()),
                                "edge_precision": len(edge_set(graph) & edge_set(base["graph"])) / max(1, len(edge_set(graph))),
                                "edge_recall": len(edge_set(graph) & edge_set(base["graph"])) / len(edge_set(base["graph"])),
                            })
    summary = summarize_metrics(rows)
    outdir.mkdir(parents=True, exist_ok=False)
    (outdir / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    manifest = {
        "status": "SYNTHETIC_H1_SCREEN",
        "protocol": "research/R1_SYNTHETIC_RELATION_TASK_PLAN.md v2",
        "preregistration_commit": "82dd595361cb70c3a10cabc1108f0f8d71308720",
        "seeds": list(SEEDS),
        "base_graphs": len(rows) // 2,
        "paired_predictions": len(rows),
        "classes": {cls: 270 for cls in classes},
        "per_seed_class_shape_count": 10,
        "development_fixtures_checked": fixture_count,
        "degradation": {"drop_probability": 0.25, "relabel_probability_survivors": 0.15, "spurious_edges": 2},
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "script_sha256": script_hash,
        "limits": ["project-authored synthetic graph inputs", "no language parsing or learned extractor", "partial Figure-8/Table-3 mechanism only", "no H2/H3 test", "timings and power not measured"],
    }
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run(Path(args.out))


if __name__ == "__main__":
    main()
