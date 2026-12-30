"""Eight-round query-conditioned directed message-passing model for R85."""
from __future__ import annotations

import torch
from torch import nn


class QueryReachabilityGNN(nn.Module):
    def __init__(self, width: int = 64):
        super().__init__()
        if width != 64:
            raise ValueError("R85 registered hidden width is 64")
        self.self_layers = nn.ModuleList([nn.Linear(3 if layer == 0 else width, width) for layer in range(8)])
        self.in_layers = nn.ModuleList([nn.Linear(3 if layer == 0 else width, width, bias=False) for layer in range(8)])
        self.out_layers = nn.ModuleList([nn.Linear(3 if layer == 0 else width, width, bias=False) for layer in range(8)])
        self.classifier = nn.Linear(width, 1)

    def forward(self, incoming_adj: torch.Tensor, outgoing_adj: torch.Tensor,
                fact_mask: torch.Tensor, target_mask: torch.Tensor) -> torch.Tensor:
        """Inputs: adjacency [B,16,16], fact/target masks [B,16]; logits [B]."""
        batch, n_nodes = fact_mask.shape
        if (n_nodes != 16 or target_mask.shape != fact_mask.shape or
                incoming_adj.shape != (batch, n_nodes, n_nodes) or
                outgoing_adj.shape != incoming_adj.shape):
            raise ValueError("R85 requires batch-aligned 16-node graph/query tensors")
        constants = torch.ones((batch, n_nodes, 1), dtype=fact_mask.dtype, device=fact_mask.device)
        h = torch.cat((constants, fact_mask.unsqueeze(-1), target_mask.unsqueeze(-1)), dim=-1)
        for self_layer, in_layer, out_layer in zip(self.self_layers, self.in_layers, self.out_layers):
            a_in = torch.bmm(incoming_adj, h)
            a_out = torch.bmm(outgoing_adj, h)
            h = torch.relu(self_layer(h) + in_layer(a_in) + out_layer(a_out))
        pooled_facts = (h * fact_mask.unsqueeze(-1)).sum(dim=1)
        return self.classifier(pooled_facts).squeeze(-1)
