#!/usr/bin/env python3
"""Small data-free cross-engine R102 mechanics smoke."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments.faustus_r102.common import m0_accepted, validate_request
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor, permute_validated
from scripts.verify_faustus_r102 import regex_oracle, verify_fixture


def main():
    n = 256
    edges = [[0, "I", False, 1]]
    edges.extend([[i, "D", False, i + 1] for i in range(1, 21)])
    edges.extend([[21, "S", False, 22], [21, "S", False, 22], [22, "C", False, 23]])
    req = {"nodes": n, "edges": edges, "origins": {"m0": 0, "m1": 24}}
    validated = validate_request(req)
    classical = m0_accepted(validated)
    independent = regex_oracle(validated)
    assert classical == independent
    assert ("m0", 22, "Constraint") in classical
    assert ("m0", 23, "Elaboration") in classical

    # The duplicate S fact is set-normalized in the route and does not change closure.
    no_duplicate = {**req, "edges": edges[:22] + edges[23:]}
    assert m0_accepted(validate_request(no_duplicate)) == classical

    # Verify model equivariance to both node relabeling and marker row order.
    torch = __import__("torch")
    torch.manual_seed(20261207)
    torch.set_num_threads(1)
    model = RecurrentRelationalGNN().eval()
    with torch.inference_mode():
        base_logits = model(n, origin_tensor(validated), edge_indices(validated), 8)
        node_map = {i: n - i - 1 for i in range(n)}
        relabeled = permute_validated(validated, node_map)
        relabeled_logits = model(n, origin_tensor(relabeled), edge_indices(relabeled), 8)
        assert torch.allclose(relabeled_logits, base_logits[:, torch.tensor([node_map[i] for i in range(n)])], atol=1e-6, rtol=1e-6)
        reordered_logits = model(n, origin_tensor(validated).flip(0), edge_indices(validated), 8)
        assert torch.allclose(reordered_logits, base_logits.flip(0), atol=1e-6, rtol=1e-6)
    assert verify_fixture()["status"] == "PASS"
    print(json.dumps({"status": "PASS", "long_d_chain_edges": 20,
                      "duplicate_edge_invariant": True,
                      "node_relabeling_equivariant": True,
                      "marker_row_permutation_equivariant": True,
                      "m0_regex_parity": True,
                      "scope": "hand-authored data-free mechanics smoke only"}, indent=2))


if __name__ == "__main__":
    main()
