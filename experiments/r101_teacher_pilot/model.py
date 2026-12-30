"""Frozen five-round query-conditioned relational teacher for R101 pilot 001."""
from __future__ import annotations

import numpy as np
import torch
from torch import nn

RELATION_COUNT = 8
NODE_FEATURES = 19
HIDDEN = 64
DERIVED_HEADS = 4


class RelationalLayer(nn.Module):
    def __init__(self, input_dim: int, output_dim: int):
        super().__init__()
        self.root = nn.Linear(input_dim, output_dim, bias=False)
        self.relation = nn.ModuleList(
            nn.Linear(input_dim, output_dim, bias=False) for _ in range(RELATION_COUNT)
        )
        self.bias = nn.Parameter(torch.zeros(output_dim))

    def forward(self, x: torch.Tensor, edge_src: torch.Tensor,
                edge_rel: torch.Tensor, edge_dst: torch.Tensor) -> torch.Tensor:
        result = self.root(x)
        for relation in range(RELATION_COUNT):
            mask = edge_rel == relation
            if not torch.any(mask):
                continue
            src = edge_src[mask]
            dst = edge_dst[mask]
            message = self.relation[relation](x[src])
            summed = x.new_zeros((x.shape[0], message.shape[-1]))
            summed.index_add_(0, dst, message)
            degree = x.new_zeros((x.shape[0], 1))
            degree.index_add_(0, dst, x.new_ones((dst.shape[0], 1)))
            result = result + summed / degree.clamp_min(1.0)
        return torch.relu(result + self.bias)


class QueryRelationalTeacher(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.ModuleList([
            RelationalLayer(NODE_FEATURES, HIDDEN),
            *(RelationalLayer(HIDDEN, HIDDEN) for _ in range(4)),
        ])
        self.head_embedding = nn.Embedding(DERIVED_HEADS, 4)
        self.query_hidden = nn.Linear(4 * HIDDEN + 4, HIDDEN)
        self.query_output = nn.Linear(HIDDEN, 1)

    def forward(self, node_features, edge_src, edge_rel, edge_dst,
                query_src, query_dst, query_head):
        h = node_features
        for layer in self.layers:
            h = layer(h, edge_src, edge_rel, edge_dst)
        source = h[query_src]
        target = h[query_dst]
        relation = self.head_embedding(query_head - 4)
        combined = torch.cat((source, target, torch.abs(source - target),
                              source * target, relation), dim=-1)
        return self.query_output(torch.relu(self.query_hidden(combined))).squeeze(-1)


def collate_clusters(rows, labels_by_graph=None):
    """Replicate each graph per query so source/target markers are query-specific."""
    features, edge_sources, edge_relations, edge_targets = [], [], [], []
    query_sources, query_targets, query_heads, labels = [], [], [], []
    offset = 0
    for row in rows:
        n = int(row["nodes"])
        edges = [tuple(map(int, edge)) for edge in row["edges"]]
        for qi, query in enumerate(row["queries"]):
            counts = np.zeros((n, 2 * RELATION_COUNT), dtype=np.float32)
            for source, relation, target in edges:
                counts[target, relation] += 1.0
                counts[source, RELATION_COUNT + relation] += 1.0
            base = np.concatenate((np.ones((n, 1), dtype=np.float32),
                                   np.log1p(counts)), axis=1)
            feat = np.concatenate((base, np.zeros((n, 2), dtype=np.float32)), axis=1)
            source, target = int(query["source"]), int(query["target"])
            feat[source, -2] = 1.0
            feat[target, -1] = 1.0
            features.append(feat)
            edge_sources.extend(offset + s for s, _, _ in edges)
            edge_relations.extend(r for _, r, _ in edges)
            edge_targets.extend(offset + t for _, _, t in edges)
            query_sources.append(offset + source)
            query_targets.append(offset + target)
            query_heads.append(int(query["relation"]))
            if labels_by_graph is not None:
                labels.append(float(labels_by_graph[row["graph_id"]][qi]))
            offset += n
    as_long = lambda values: torch.as_tensor(values, dtype=torch.long)
    x = torch.as_tensor(np.concatenate(features, axis=0), dtype=torch.float32)
    return (x, as_long(edge_sources), as_long(edge_relations), as_long(edge_targets),
            as_long(query_sources), as_long(query_targets), as_long(query_heads),
            torch.as_tensor(labels, dtype=torch.float32) if labels_by_graph is not None else None)


@torch.inference_mode()
def predict_clusters(model, rows, batch_size=8):
    model.eval()
    predictions = {}
    for start in range(0, len(rows), batch_size):
        chunk = rows[start:start + batch_size]
        batch = collate_clusters(chunk)
        logits = model(*batch[:-1])
        cursor = 0
        for row in chunk:
            count = len(row["queries"])
            predictions[row["graph_id"]] = logits[cursor:cursor + count].cpu().numpy().tolist()
            cursor += count
    return predictions
