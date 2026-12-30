"""Registered attention-free recurrent relational GNN for R102."""
from __future__ import annotations

import torch
from torch import nn

from experiments.faustus_r102.common import EDGE_TYPES, EDGE_TYPE_INDEX


class RecurrentRelationalGNN(nn.Module):
    def __init__(self, hidden_dim: int = 16):
        super().__init__()
        if hidden_dim != 16:
            raise ValueError("R102 protocol freezes hidden_dim=16")
        self.hidden_dim = hidden_dim
        self.origin_embed = nn.Linear(1, hidden_dim, bias=False)
        self.relation_maps = nn.ModuleList(
            nn.Linear(hidden_dim, hidden_dim, bias=False) for _ in EDGE_TYPES
        )
        self.update = nn.GRUCell(hidden_dim, hidden_dim)
        self.output = nn.Linear(hidden_dim, 5)

    def forward(self, n_nodes: int, origins, edge_index_by_type, steps: int):
        """Return logits [marker, node, property] using only origins and typed edges."""
        if steps not in (8, 16):
            raise ValueError("R102 depth K must be 8 or 16")
        device = self.output.weight.device
        marker_count = int(origins.numel())
        origin_features = torch.zeros((marker_count, n_nodes, 1), device=device)
        row = torch.arange(marker_count, device=device)
        origin_features[row, origins.to(device), 0] = 1.0
        h = self.origin_embed(origin_features)
        for _ in range(steps):
            aggregated = torch.zeros_like(h)
            for rel_i in range(len(EDGE_TYPES)):
                edge_index = edge_index_by_type[rel_i]
                if edge_index.numel() == 0:
                    continue
                src, dst = edge_index[0], edge_index[1]
                message = self.relation_maps[rel_i](h[:, src, :])
                aggregated.index_add_(1, dst, message)
            h = self.update(
                aggregated.reshape(marker_count * n_nodes, self.hidden_dim),
                h.reshape(marker_count * n_nodes, self.hidden_dim),
            ).reshape(marker_count, n_nodes, self.hidden_dim)
        return self.output(h)


def edge_indices(validated, device="cpu"):
    """Construct deduplicated directed edge-index tensors by registered relation."""
    _, edges, _ = validated
    by_type = [[] for _ in EDGE_TYPES]
    for u, link, inverse, v in edges:
        by_type[EDGE_TYPE_INDEX[(link, inverse)]].append((u, v))
    result = []
    for pairs in by_type:
        if pairs:
            result.append(torch.tensor(pairs, dtype=torch.long, device=device).T.contiguous())
        else:
            result.append(torch.empty((2, 0), dtype=torch.long, device=device))
    return result


def origin_tensor(validated, device="cpu"):
    return torch.tensor(list(validated[2].values()), dtype=torch.long, device=device)


def permute_validated(validated, node_mapping, marker_order=None):
    """Return a relabeled validated graph for data-free equivariance checks."""
    n, edges, origins = validated
    if set(node_mapping) != set(range(n)) or set(node_mapping.values()) != set(range(n)):
        raise ValueError("node_mapping must be a permutation of [0,N)")
    order = list(origins) if marker_order is None else list(marker_order)
    if set(order) != set(origins) or len(order) != len(origins):
        raise ValueError("marker_order must be a permutation of origin keys")
    raw = {"nodes": n,
           "edges": [[node_mapping[u], link, inverse, node_mapping[v]]
                     for u, link, inverse, v in edges],
           "origins": {marker: node_mapping[origins[marker]] for marker in order}}
    from experiments.faustus_r102.common import validate_request
    return validate_request(raw)

