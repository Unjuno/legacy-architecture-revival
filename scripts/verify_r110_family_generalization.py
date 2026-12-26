#!/usr/bin/env python3
"""Independent R110 data/output audit; imports no experiment runner code."""
from __future__ import annotations
import argparse
import itertools
import json
from collections import Counter
from pathlib import Path
import numpy as np

N = 4


def bfs_canonical(transitions):
    order = [0]
    for state in order:
        for symbol in range(2):
            target = transitions[2 * state + symbol]
            if target not in order:
                order.append(target)
    if len(order) != N:
        return None
    mapping = {old: new for new, old in enumerate(order)}
    return tuple(mapping[transitions[2 * old + symbol]] for old in order for symbol in range(2))


def distinguishes(transitions, mask, a, b):
    pending = [(a, b)]
    visited = {(a, b)}
    while pending:
        x, y = pending.pop()
        if ((mask >> x) & 1) != ((mask >> y) & 1):
            return True
        for symbol in range(2):
            pair = (transitions[2 * x + symbol], transitions[2 * y + symbol])
            if pair not in visited:
                visited.add(pair)
                pending.append(pair)
    return False


def is_minimal(transitions, mask):
    return all(distinguishes(transitions, mask, a, b)
               for a in range(N) for b in range(a + 1, N))


def enumerate_grammar():
    edges = set()
    for raw in itertools.product(range(N), repeat=2 * N):
        canonical = bfs_canonical(raw)
        if canonical is not None:
            edges.add(canonical)
    grammar = []
    for transitions in sorted(edges):
        loops = sum(transitions[2 * state + symbol] == state
                    for state in range(N) for symbol in range(2))
        for mask in range(1 << N):
            if is_minimal(transitions, mask):
                grammar.append((transitions, mask, loops))
    return grammar


def accepts(transitions, mask, word):
    state = 0
    for char in word:
        state = transitions[2 * state + int(char == "b")]
    return (mask >> state) & 1


def equivalent(left, right):
    todo = [(0, 0)]
    visited = {(0, 0)}
    while todo:
        x, y = todo.pop()
        if ((left[1] >> x) & 1) != ((right[1] >> y) & 1):
            return False
        for symbol in range(2):
            pair = (left[0][2 * x + symbol], right[0][2 * y + symbol])
            if pair not in visited:
                visited.add(pair)
                todo.append(pair)
    return True


def validate_task(row, words, expected_loops):
    target = (tuple(row["target"]["transitions"]), row["target"]["accept_mask"])
    assert len(target[0]) == 8 and all(type(v) is int and 0 <= v < N for v in target[0])
    assert type(target[1]) is int and 0 <= target[1] < 16
    assert bfs_canonical(target[0]) == target[0] and is_minimal(*target)
    loops = sum(target[0][2 * s + c] == s for s in range(N) for c in range(2))
    assert (loops >= 2 if expected_loops == "train" else loops == expected_loops)
    assert row["self_loops"] == loops
    obs = row["observations"]
    assert len(obs) == 24 and len({int(q) for q, _ in obs}) == 24
    assert all(0 <= int(q) < len(words) and y in (0, 1) for q, y in obs)
    assert all(accepts(*target, words[int(q)]) == y for q, y in obs)
    return target


def make_bitsets(grammar, words):
    n = len(grammar)
    answer = np.zeros((n, len(words)), dtype=np.uint8)
    for i, (transitions, mask, _) in enumerate(grammar):
        for j, word in enumerate(words):
            answer[i, j] = accepts(transitions, mask, word)
    packed = [int.from_bytes(np.packbits(answer[:, j], bitorder="little").tobytes(), "little")
              for j in range(len(words))]
    return packed, (1 << n) - 1


def candidates_for(row, positive, full):
    bits = full
    for q, label in row["observations"]:
        bits &= positive[int(q)] if label else (full ^ positive[int(q)])
    return bits


def output_metrics(rows, arm):
    n = len(rows)
    return {
        "valid": sum(bool(r[f"{arm}_valid"]) for r in rows),
        "equivalent": sum(bool(r[f"{arm}_equivalent"]) for r in rows),
        "observed_fit": sum(bool(r.get(f"{arm}_observed_fit", arm == "A")) for r in rows),
        "n": n,
    }


def paired_bootstrap(deltas):
    rng = np.random.Generator(np.random.PCG64(20261226))
    values = np.asarray(deltas, dtype=np.float64)
    draws = rng.integers(0, len(values), size=(10000, len(values)))
    means = values[draws].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def audit_results(metric_path, data_rows, words, grammar, positive, full):
    metrics = json.loads(Path(metric_path).read_text())
    assert metrics["catalog_size"] == len(grammar) == 56014
    by_id = {row["id"]: row for row in data_rows}
    audit = {"status": "PASS_R110_OUTPUT_AUDIT", "arms": {}, "n": len(data_rows), "seeds": {}}
    for seed, block in metrics["per_seed"].items():
        saved_rows = block["rows"]
        assert len(saved_rows) == len(data_rows) and len({r["id"] for r in saved_rows}) == len(data_rows)
        checked = []
        for result in saved_rows:
            source = by_id[result["id"]]
            target = (tuple(source["target"]["transitions"]), source["target"]["accept_mask"])
            expected_candidates = candidates_for(source, positive, full)
            candidate_count = expected_candidates.bit_count()
            assert candidate_count == result["candidate_count"] > 0
            first_idx = (expected_candidates & -expected_candidates).bit_length() - 1
            a = (tuple(result["A"]["transitions"]), result["A"]["accept_mask"])
            b = (tuple(result["B"]["transitions"]), result["B"]["accept_mask"])
            c = (tuple(result["C"]["transitions"]), result["C"]["accept_mask"])
            assert a == grammar[first_idx][:2]
            for arm, pred in (("A", a), ("B", b), ("C", c)):
                valid = bfs_canonical(pred[0]) == pred[0] and is_minimal(*pred)
                fit = all(accepts(*pred, words[int(q)]) == y for q, y in source["observations"])
                eq = equivalent(pred, target)
                assert result[f"{arm}_valid"] == valid
                assert result[f"{arm}_equivalent"] == eq
                if arm in ("B", "C"):
                    assert result[f"{arm}_observed_fit"] == fit
                else:
                    assert fit
            ids = [i for i in range(len(grammar)) if expected_candidates & (1 << i)]
            distances = [sum(grammar[i][0][j] != b[0][j] for j in range(8)) +
                         sum(((grammar[i][1] >> s) & 1) != ((b[1] >> s) & 1) for s in range(N))
                         for i in ids]
            c_expected = grammar[ids[int(np.argmin(distances))]][:2]
            assert c == c_expected
            assert result["target_in_candidates"] is True
            checked.append(result)
        for arm in ("A", "B", "C"):
            obs = output_metrics(checked, arm)
            for key in ("valid", "equivalent", "observed_fit"):
                assert obs[key] == block[arm][key], (seed, arm, key, obs[key], block[arm][key])
            if arm != "A":
                deltas = [float(r[f"{arm}_equivalent"]) - float(r["A_equivalent"]) for r in checked]
                assert abs(block[arm]["paired_delta_vs_A"] - sum(deltas) / len(deltas)) < 1e-12
                ci = paired_bootstrap(deltas)
                assert all(abs(x - y) < 1e-12 for x, y in zip(ci, block[arm]["paired_delta_ci95_vs_A"]))
        audit["seeds"][seed] = {arm: output_metrics(checked, arm) for arm in ("A", "B", "C")}
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dev", type=Path)
    parser.add_argument("--dev-results", type=Path)
    parser.add_argument("--test-data", type=Path)
    parser.add_argument("--test-results", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    grammar = enumerate_grammar()
    assert len(grammar) == 56014
    report = {"grammar_size": len(grammar), "by_self_loop_count": {
        str(k): sum(item[2] == k for item in grammar) for k in range(9)}, "train_dev": None, "test": None}
    if args.train_dev:
        data = json.loads(args.train_dev.read_text())
        assert data["status"] == "R110_TRAIN_DEV_ONLY" and data["catalog_size"] == len(grammar)
        words = data["words"]
        structures = []
        for split in ("train", "dev"):
            expected = "train" if split == "train" else 1
            rows = data[split]
            assert len(rows) == (4096 if split == "train" else 512)
            for row in rows:
                structures.append(validate_task(row, words, expected))
        assert len({(t, m) for t, m in structures}) == len(structures)
        report["train_dev"] = {"status": "PASS_R110_DATA_AUDIT", "train": len(data["train"]), "dev": len(data["dev"]), "disjoint_targets": True}
        if args.dev_results:
            positive, full = make_bitsets(grammar, words)
            report["train_dev"]["model_output_audit"] = audit_results(args.dev_results, data["dev"], words, grammar, positive, full)
    if args.test_data:
        data = json.loads(args.test_data.read_text())
        assert data["status"] == "R110_TEST_GENERATED_AFTER_DEV_GATE" and data["catalog_size"] == len(grammar)
        words = data["words"]
        for row in data["rows"]:
            validate_task(row, words, 0)
        report["test"] = {"status": "PASS_R110_TEST_DATA_AUDIT", "n": len(data["rows"])}
        if args.test_results:
            positive, full = make_bitsets(grammar, words)
            report["test"]["model_output_audit"] = audit_results(args.test_results, data["rows"], words, grammar, positive, full)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
