"""Post-hoc R109 candidate-set ambiguity audit; never fits or changes a model."""
from __future__ import annotations
import argparse
import itertools
import json
from collections import Counter
from pathlib import Path

N = 3
K_VALUES = (0, 1, 2, 4, 8, 12)


def canonicalize(raw):
    order = [0]
    for state in order:
        for symbol in range(2):
            dest = raw[2 * state + symbol]
            if dest not in order:
                order.append(dest)
    if len(order) != N:
        return None
    remap = {old: new for new, old in enumerate(order)}
    return tuple(remap[raw[2 * old + symbol]] for old in order for symbol in range(2))


def minimal(transitions, accept_mask):
    marked = {(i, j) for i in range(N) for j in range(i + 1, N)
              if ((accept_mask >> i) & 1) != ((accept_mask >> j) & 1)}
    while True:
        add = set()
        for i in range(N):
            for j in range(i + 1, N):
                if (i, j) not in marked and any(
                    tuple(sorted((transitions[2*i+s], transitions[2*j+s]))) in marked
                    for s in range(2)
                ):
                    add.add((i, j))
        if not add:
            return len(marked) == 3
        marked |= add


def accepts(dfa, word):
    transitions, accept_mask = dfa
    state = 0
    for char in word:
        state = transitions[2 * state + (char == "b")]
    return (accept_mask >> state) & 1


def equivalent(left, right):
    todo = [(0, 0)]
    seen = {(0, 0)}
    while todo:
        a, b = todo.pop()
        if ((left[1] >> a) & 1) != ((right[1] >> b) & 1):
            return False
        for symbol in range(2):
            pair = (left[0][2*a+symbol], right[0][2*b+symbol])
            if pair not in seen:
                seen.add(pair)
                todo.append(pair)
    return True


def catalog():
    structures = set()
    for raw in itertools.product(range(N), repeat=N * 2):
        transitions = canonicalize(raw)
        if transitions is None:
            continue
        for accept_mask in range(1 << N):
            if minimal(transitions, accept_mask):
                structures.add((transitions, accept_mask))
    return sorted(structures)


def summarize(rows):
    counts = [r["candidate_count"] for r in rows]
    ordered = sorted(counts)
    return {
        "tasks": len(rows),
        "target_coverage": sum(r["target_in_candidates"] for r in rows),
        "uniquely_identifiable": sum(r["candidate_count"] == 1 for r in rows),
        "first_candidate_equivalent": sum(r["first_candidate_equivalent"] for r in rows),
        "candidate_count_min": min(counts),
        "candidate_count_median": ordered[len(ordered)//2],
        "candidate_count_mean": sum(counts) / len(counts),
        "candidate_count_max": max(counts),
        "candidate_count_histogram": {str(k): v for k, v in sorted(Counter(counts).items())},
    }


def run(data_path, metrics_path):
    data = json.loads(Path(data_path).read_text())
    metrics = json.loads(Path(metrics_path).read_text())
    words = data["words"]
    structures = catalog()
    assert len(structures) == metrics["catalog_size"] == 1028
    metric_rows = {s: {r["id"]: r for r in block["rows"]}
                   for s, block in metrics["seeds"].items()}
    result = {
        "status": "EXPLORATORY_POSTHOC_DIAGNOSTIC",
        "test_already_opened": True,
        "model_refit": False,
        "catalog_size": len(structures),
        "k_values": list(K_VALUES),
        "summary_by_k": {},
        "seed_cross_tabs": {},
        "per_task": [],
    }
    test_rows = data["splits"]["test"]
    for task in test_rows:
        gold = (tuple(task["target"]["transitions"]), task["target"]["accept_mask"])
        observations = [(words[i], y) for i, y in task["observations"]]
        task_result = {"id": task["structure_id"], "by_k": {}}
        for k in K_VALUES:
            prefix = observations[:k]
            candidates = [dfa for dfa in structures
                          if all(accepts(dfa, word) == y for word, y in prefix)]
            coverage = gold in candidates
            assert coverage, f"gold target missing from candidate set: {task['structure_id']} k={k}"
            first = candidates[0]
            task_result["by_k"][str(k)] = {
                "candidate_count": len(candidates),
                "target_in_candidates": coverage,
                "uniquely_identifiable": len(candidates) == 1,
                "first_candidate_equivalent": equivalent(first, gold),
            }
        result["per_task"].append(task_result)
    for k in K_VALUES:
        rows = [t["by_k"][str(k)] for t in result["per_task"]]
        result["summary_by_k"][str(k)] = summarize(rows)
        result["seed_cross_tabs"][str(k)] = {}
        for seed, saved in metric_rows.items():
            id_to_k = {t["id"]: t["by_k"][str(k)] for t in result["per_task"]}
            counts = Counter()
            for task_id, model_row in saved.items():
                ambiguity = "unique" if id_to_k[task_id]["uniquely_identifiable"] else "ambiguous"
                fit = "fit" if model_row["obs_fit"] else "not_fit"
                eq = "equivalent" if model_row["equivalent"] else "not_equivalent"
                counts[f"{ambiguity}|{fit}|{eq}"] += 1
            result["seed_cross_tabs"][str(k)][seed] = dict(sorted(counts.items()))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("metrics", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    output = run(args.data, args.metrics)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"status": output["status"], "catalog_size": output["catalog_size"],
                      "summary_by_k": output["summary_by_k"],
                      "seed_cross_tabs_at_12": output["seed_cross_tabs"]["12"]}, indent=2))


if __name__ == "__main__":
    main()
