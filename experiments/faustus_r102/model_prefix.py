"""Training-only view exposing recurrent intermediate logits for R102 P."""
from __future__ import annotations

import torch

from experiments.faustus_r102.model import RecurrentRelationalGNN


class PrefixSupervisionView(RecurrentRelationalGNN):
    """Same parameterization/serving model as R102 E, with all-round logits."""

    def forward_steps(self, n_nodes: int, origins, edge_index_by_type, steps: int):
        if steps not in (8, 16):
            raise ValueError("R102 attempt-002 depth K must be 8 or 16")
        device = self.output.weight.device
        marker_count = int(origins.numel())
        origin_features = torch.zeros((marker_count, n_nodes, 1), device=device)
        row = torch.arange(marker_count, device=device)
        origin_features[row, origins.to(device), 0] = 1.0
        h = self.origin_embed(origin_features)
        logits = []
        for _ in range(steps):
            aggregated = torch.zeros_like(h)
            for rel_i, edge_index in enumerate(edge_index_by_type):
                if edge_index.numel() == 0:
                    continue
                src, dst = edge_index[0], edge_index[1]
                message = self.relation_maps[rel_i](h[:, src, :])
                aggregated.index_add_(1, dst, message)
            h = self.update(
                aggregated.reshape(marker_count * n_nodes, self.hidden_dim),
                h.reshape(marker_count * n_nodes, self.hidden_dim),
            ).reshape(marker_count, n_nodes, self.hidden_dim)
            logits.append(self.output(h))
        return logits

    def forward(self, n_nodes: int, origins, edge_index_by_type, steps: int):
        return self.forward_steps(n_nodes, origins, edge_index_by_type, steps)[-1]

