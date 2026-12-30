"""Timed full-route M0 and GNN inference wrappers for R102."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch

from experiments.faustus_r102.common import load_request, m0_accepted, output_object, PROPERTIES
from experiments.faustus_r102.model import RecurrentRelationalGNN, edge_indices, origin_tensor


def run_m0_file(path: str | Path):
    started = time.perf_counter_ns()
    raw, validated = load_request(path)
    loaded = time.perf_counter_ns()
    accepted = m0_accepted(validated)
    executed = time.perf_counter_ns()
    output = output_object(accepted)
    serialized = (json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    ended = time.perf_counter_ns()
    return output, {
        "read_validate_ns": loaded - started,
        "execution_ns": executed - loaded,
        "projection_serialize_ns": ended - executed,
        "full_ns": ended - started,
        "input_bytes": Path(path).stat().st_size,
        "output_bytes": len(serialized),
    }


@torch.inference_mode()
def run_gnn_file(path: str | Path, model: RecurrentRelationalGNN, steps: int,
                 thresholds, device="cpu"):
    started = time.perf_counter_ns()
    _raw, validated = load_request(path)
    loaded = time.perf_counter_ns()
    n_nodes, _, origins = validated
    edges = edge_indices(validated, device=device)
    origin_ids = origin_tensor(validated, device=device)
    tensorized = time.perf_counter_ns()
    logits = model(n_nodes, origin_ids, edges, steps)
    probs = logits.sigmoid()
    threshold_tensor = torch.tensor(thresholds, dtype=probs.dtype, device=probs.device)
    predicted = probs >= threshold_tensor.view(1, 1, len(PROPERTIES))
    modeled = time.perf_counter_ns()

    marker_names = list(origins)
    accepted = set()
    positions = torch.nonzero(predicted, as_tuple=False).cpu().tolist()
    for marker_i, node, prop_i in positions:
        accepted.add((marker_names[marker_i], int(node), PROPERTIES[prop_i]))
    output = output_object(accepted)
    serialized = (json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    ended = time.perf_counter_ns()
    return output, {
        "read_validate_ns": loaded - started,
        "tensorize_ns": tensorized - loaded,
        "model_threshold_ns": modeled - tensorized,
        "projection_serialize_ns": ended - modeled,
        "full_ns": ended - started,
        "input_bytes": Path(path).stat().st_size,
        "output_bytes": len(serialized),
    }


@torch.inference_mode()
def probabilities_file(path: str | Path, model: RecurrentRelationalGNN,
                       steps: int, device="cpu"):
    """Offline development helper; consumes serving input only, never gold sidecars."""
    _raw, validated = load_request(path)
    n_nodes = validated[0]
    edges = edge_indices(validated, device=device)
    origins = origin_tensor(validated, device=device)
    probs = model(n_nodes, origins, edges, steps).sigmoid()
    return probs.cpu().numpy()


def load_model(path: str | Path, device="cpu"):
    checkpoint = torch.load(path, map_location=device, weights_only=True)
    model = RecurrentRelationalGNN(hidden_dim=16).to(device)
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    model.eval()
    return model


def save_model(path: str | Path, model, model_seed: int, epochs: int):
    torch.save({
        "state_dict": model.cpu().state_dict(),
        "model_seed": model_seed,
        "epochs": epochs,
        "hidden_dim": 16,
        "protocol": "R102_PREREGISTRATION_001",
    }, path)

