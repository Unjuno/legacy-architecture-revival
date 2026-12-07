#!/usr/bin/env python3
"""Data-free R85 model mechanics and CPU cost fixture; generates no study rows."""
from __future__ import annotations

import argparse
import json
import platform
import resource
import time

import torch
from torch.nn import functional as F

try:
    from .model import QueryReachabilityGNN
except ImportError:
    from model import QueryReachabilityGNN


def make_case(edges: list[tuple[int, int]], facts: list[int], target: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    incoming = torch.zeros((1, 16, 16), dtype=torch.float32)
    outgoing = torch.zeros_like(incoming)
    if edges:
        source = torch.tensor([x[0] for x in edges], dtype=torch.long)
        target_nodes = torch.tensor([x[1] for x in edges], dtype=torch.long)
        incoming[0, target_nodes, source] = 1.0
        outgoing[0, source, target_nodes] = 1.0
    fact_mask = torch.zeros((1, 16), dtype=torch.float32)
    fact_mask[0, facts] = 1.0
    target_mask = torch.zeros((1, 16), dtype=torch.float32)
    target_mask[0, target] = 1.0
    return incoming, outgoing, fact_mask, target_mask


def predict(model: QueryReachabilityGNN, case) -> int:
    with torch.no_grad():
        return int(model(*case).item() >= 0.0)


def permute_case(case, permutation: list[int]):
    inverse = [0] * 16
    for old, new in enumerate(permutation):
        inverse[old] = new
    incoming, outgoing, facts, target = case
    remapped_in = torch.zeros_like(incoming)
    remapped_out = torch.zeros_like(outgoing)
    for source in range(16):
        for destination in range(16):
            remapped_in[0, inverse[destination], inverse[source]] = incoming[0, destination, source]
            remapped_out[0, inverse[source], inverse[destination]] = outgoing[0, source, destination]
    fact_out = torch.zeros_like(facts)
    target_out = torch.zeros_like(target)
    for old, new in enumerate(inverse):
        fact_out[0, new] = facts[0, old]
        target_out[0, new] = target[0, old]
    return remapped_in, remapped_out, fact_out, target_out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=25)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.steps < 1 or args.warmup < 0:
        raise SystemExit("steps must be positive and warmup nonnegative")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(85017)
    model = QueryReachabilityGNN()
    opt = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=0.0001)

    # Oracle cases are hand-authored fixtures, not generated corpus records.
    path = [(i, i + 1) for i in range(8)]
    cases = [
        (make_case(path, [0], 1), 1, "reachable_depth1"),
        (make_case(path, [0], 4), 1, "reachable_depth4"),
        (make_case(path, [0], 8), 1, "reachable_depth8"),
        (make_case(path, [12], 4), 0, "unreachable"),
    ]
    fixture = {"hand_authored_cases": []}
    for case, expected, name in cases:
        fixture["hand_authored_cases"].append({"id": name, "expected": expected, "initial_prediction": predict(model, case)})
    permutation = list(reversed(range(16)))
    symmetry = []
    for case, _, name in cases:
        original = model(*case).detach().item()
        permuted = model(*permute_case(case, permutation)).detach().item()
        symmetry.append({"id": name, "logit_original": original, "logit_permuted": permuted, "absolute_difference": abs(original - permuted)})
    fixture["permutation_equivariance_max_abs_logit_error"] = max(row["absolute_difference"] for row in symmetry)
    fixture["permutation_equivariance_rows"] = symmetry

    # Cost fixture: 16 graphs × 32 fixed queries, batched as 16 theories (512 query rows).
    batch_size, queries_per_graph, n_nodes = 16, 32, 16
    # Load-shaping graph has 60 directed edges, close to the preregistered family's
    # expected edge count (about 53); these are fixture edges, not study data.
    edge_rows = path + [(9 + i, 9 + ((i + 1) % 7)) for i in range(7)]
    for source in range(9):
        for side in range(9, 16):
            if len(edge_rows) < 53:
                edge_rows.append((source, side))
    for source in range(9, 16):
        for target_node in range(9, 16):
            if source != target_node and (source, target_node) not in edge_rows and len(edge_rows) < 60:
                edge_rows.append((source, target_node))
    incoming_adj = torch.zeros((batch_size * queries_per_graph, n_nodes, n_nodes), dtype=torch.float32)
    outgoing_adj = torch.zeros_like(incoming_adj)
    src = torch.tensor([x[0] for x in edge_rows], dtype=torch.long)
    dst = torch.tensor([x[1] for x in edge_rows], dtype=torch.long)
    incoming_adj[:, dst, src] = 1.0
    outgoing_adj[:, src, dst] = 1.0
    facts = torch.zeros((batch_size * queries_per_graph, n_nodes), dtype=torch.float32)
    targets = torch.zeros_like(facts)
    for i in range(len(facts)):
        facts[i, i % 8] = 1.0
        targets[i, (i % 8) + 1] = 1.0
    labels = torch.tensor([float(i % 2 == 0) for i in range(len(facts))], dtype=torch.float32)
    model.train()

    def step():
        opt.zero_grad(set_to_none=True)
        logits = model(incoming_adj, outgoing_adj, facts, targets)
        loss = F.binary_cross_entropy_with_logits(logits, labels)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        return float(loss.detach())

    for _ in range(args.warmup):
        step()
    started = time.perf_counter()
    losses = [step() for _ in range(args.steps)]
    elapsed = time.perf_counter() - started
    fixture["cost_fixture"] = {
        "status": "MECHANICS_ONLY_NO_STUDY_DATA",
        "steps": args.steps,
        "warmup_steps": args.warmup,
        "batch_theories": batch_size,
        "queries_per_theory": queries_per_graph,
        "queries_per_optimizer_step": batch_size * queries_per_graph,
        "node_count": n_nodes,
        "edge_count_per_graph": len(edge_rows),
        "seconds": elapsed,
        "seconds_per_step": elapsed / args.steps,
        "maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "last_loss": losses[-1],
        "projection_18_900_steps_hours": (elapsed / args.steps * 18900) / 3600.0,
    }
    fixture["environment"] = {"python": platform.python_version(), "torch": torch.__version__, "platform": platform.platform(), "threads": torch.get_num_threads(), "cuda": torch.cuda.is_available()}
    fixture["parameter_count"] = sum(parameter.numel() for parameter in model.parameters())
    fixture["fixture_contract"] = "No R84 rows read; no R85 fit/dev/confirmation examples generated; synthetic labels in cost path are only load-shaping placeholders."
    with open(args.output, "x", encoding="utf-8") as stream:
        json.dump(fixture, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(fixture, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
