#!/usr/bin/env python3
"""Data-free R85 model mechanics and CPU cost fixture; generates no study rows."""
from __future__ import annotations

import argparse
import json
import platform
import random
import resource
import time

import numpy as np
import torch
from torch.nn import functional as F

try:
    from .model import QueryReachabilityGNN
    from .verify_dev import numpy_logit
    from .generate_fit_dev import make_graph, make_queries
    from .train import collate
except ImportError:
    from model import QueryReachabilityGNN
    from verify_dev import numpy_logit
    from generate_fit_dev import make_graph, make_queries
    from train import collate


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
    state = {name: value.detach().cpu().numpy().astype(np.float32, copy=True) for name, value in model.state_dict().items()}
    numpy_errors = []
    for case, _, name in cases:
        expected = model(*case).detach().item()
        adjacency_in, adjacency_out, fact_mask, target_mask = case
        facts_index = torch.where(fact_mask[0] > 0)[0].tolist()
        target_index = int(torch.where(target_mask[0] > 0)[0][0])
        # NumPy replay accepts edge lists; reconstruct them from the fixed adjacency fixture.
        observed_edges = [[source, target] for source in range(16) for target in range(16) if adjacency_out[0, source, target].item()]
        observed = numpy_logit(observed_edges, facts_index, target_index, state)
        numpy_errors.append({"id": name, "abs_logit_difference": abs(expected - observed)})
    fixture["numpy_replay_max_abs_logit_error"] = max(row["abs_logit_difference"] for row in numpy_errors)
    fixture["numpy_replay_rows"] = numpy_errors

    # Exercise the actual fit collator on a valid fixture-only generated graph.
    fixture_edges, fixture_permutation = make_graph(random.Random(98_500_019))
    fixture_groups = make_queries("fixture_only_collator", fixture_edges, fixture_permutation)
    fixture_theory = {"theory_id": "fixture_only_collator", "edges": fixture_edges, "queries_by_stratum": fixture_groups}
    collated = collate([fixture_theory] * 16)
    model.zero_grad(set_to_none=True)
    integration_logits = model(*collated[:4])
    integration_loss = torch.nn.functional.binary_cross_entropy_with_logits(integration_logits, collated[4])
    integration_loss.backward()
    fixture["fit_collator_fixture"] = {
        "status": "MECHANICS_ONLY_NO_FIT",
        "fixture_theories": 16,
        "queries_per_theory": 32,
        "edge_count_per_graph": len(fixture_edges),
        "tensor_shapes": [list(tensor.shape) for tensor in collated],
        "logit_shape": list(integration_logits.shape),
        "finite_loss": bool(torch.isfinite(integration_loss)),
        "parameter_gradients_finite": all(parameter.grad is not None and bool(torch.isfinite(parameter.grad).all()) for parameter in model.parameters()),
    }
    if (fixture["fit_collator_fixture"]["tensor_shapes"] != [[512, 16, 16], [512, 16, 16], [512, 16], [512, 16], [512]]
            or fixture["fit_collator_fixture"]["logit_shape"] != [512]
            or not fixture["fit_collator_fixture"]["finite_loss"]
            or not fixture["fit_collator_fixture"]["parameter_gradients_finite"]):
        raise RuntimeError("fit collator/model mechanics fixture failed")

    # Cost fixture executes the same collator + forward/backward/update path as training.
    batch_size, queries_per_graph = 16, 32
    model.train()

    def step():
        inputs = collate([fixture_theory] * batch_size)
        opt.zero_grad(set_to_none=True)
        logits = model(*inputs[:4])
        loss = F.binary_cross_entropy_with_logits(logits, inputs[4])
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
        "node_count": 16,
        "edge_count_per_graph": len(fixture_edges),
        "collator_included": True,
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
