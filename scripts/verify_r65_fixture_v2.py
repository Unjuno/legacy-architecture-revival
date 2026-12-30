#!/usr/bin/env python3
"""Check R65 compilation and marker execution against hand-enumerated closure."""
from pathlib import Path
import json
import platform
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/r65_neural_to_rule"))
from runtime import answer_queries, compile_table
from model import RGCNTeacher, collate_clusters
from generate_data_v2 import make_rule_table, sample_cluster
import torch
import numpy as np


def main():
    # Construct logits for the hand-known table (r1, r2) -> 4 + ((r1+r2) mod 4).
    logits = [[[0.0] * 4 for _ in range(4)] for _ in range(4)]
    expected_rules = {}
    for r1 in range(4):
        for r2 in range(4):
            head = (r1 + r2) % 4
            logits[r1][r2][head] = 1.0
            expected_rules[(r1, r2)] = 4 + head
    rules = compile_table(logits)
    compiled = {(r1, r2): head for r1, r2, head in rules}
    if compiled != expected_rules:
        raise AssertionError(f"compiled rule table mismatch: {compiled}")

    edges = [("a", 0, "b"), ("b", 1, "c"), ("b", 0, "d")]
    # Independent, literal two-edge join; no call to the runtime closure helper.
    reference = set()
    for source, r1, middle in edges:
        for middle2, r2, target in edges:
            if middle == middle2:
                reference.add((source, expected_rules[(r1, r2)], target))
    hand_answer = {("a", 5, "c"), ("a", 4, "d")}
    if reference != hand_answer:
        raise AssertionError(f"fixture construction wrong: {reference}")
    queries = [("a", 5, "c"), ("a", 5, "d"), ("a", 4, "d"), ("c", 5, "a")]
    got = answer_queries(edges, rules, queries)
    expected = [True, False, True, False]
    if got != expected:
        raise AssertionError(f"runtime answers {got} != {expected}")
    torch.set_num_threads(1)
    row = {
        "entities": ["a", "b", "c", "d"],
        "edges": [["a", 0, "b"], ["b", 1, "c"], ["b", 0, "d"]],
        "queries": [
            {"source": "a", "relation": 5, "target": "c", "answer": "TRUE"},
            {"source": "a", "relation": 5, "target": "d", "answer": "FALSE"},
            {"source": "a", "relation": 4, "target": "d", "answer": "TRUE"},
            {"source": "c", "relation": 5, "target": "a", "answer": "FALSE"},
        ],
    }
    batch = collate_clusters([row])
    model = RGCNTeacher()
    logits = model(*batch[:-1])
    if logits.shape != (4,) or not torch.isfinite(logits).all():
        raise AssertionError(f"unexpected R-GCN fixture output: {logits}")
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, batch[-1])
    loss.backward()
    if not all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters()):
        raise AssertionError("non-finite R-GCN gradients")
    config_v2 = json.loads((ROOT / "experiments/r65_neural_to_rule/configuration_v2.json").read_text())
    generated_rules = make_rule_table(config_v2["oracle_program"]["seed"])
    generated_row = sample_cluster("fixture", "r65fx", 0, 16, np.random.default_rng(18), generated_rules)
    if len(generated_row["edges"]) != 40 or len(generated_row["queries"]) != 8:
        raise AssertionError("generator fixture has unexpected graph/query size")
    generated_closure = set()
    for s, r1, middle in generated_row["edges"]:
        for m, r2, t in generated_row["edges"]:
            if middle == m:
                generated_closure.add((s, generated_rules[(int(r1), int(r2))], t))
    for query in generated_row["queries"]:
        actual = (query["source"], int(query["relation"]), query["target"]) in generated_closure
        if actual != (query["answer"] == "TRUE"):
            raise AssertionError("generated fixture query disagrees with independent closure")
    hashed = [ROOT / "experiments/r65_neural_to_rule/configuration_v2.json", ROOT / "experiments/r65_neural_to_rule/model.py", ROOT / "experiments/r65_neural_to_rule/runtime.py", ROOT / "experiments/r65_neural_to_rule/train_teacher.py", ROOT / "experiments/r65_neural_to_rule/generate_data_v2.py", ROOT / "scripts/verify_r65_data_v2.py", ROOT / "research/R65_NEURAL_TO_RULE_KNOWLEDGE_TRANSFER_PLAN.md", Path(__file__)]
    hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in hashed}
    print(json.dumps({"status": "PASS", "scope": "implementation_fixture_only", "rules": len(rules), "queries": len(queries), "answers": got, "rgcn_output_shape": list(logits.shape), "python": sys.version, "platform": platform.platform(), "torch": torch.__version__, "source_sha256": hashes}, sort_keys=True))


if __name__ == "__main__":
    main()
