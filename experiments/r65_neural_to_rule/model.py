"""Small CPU R-GCN teacher and deterministic graph/query batching for R65."""
from __future__ import annotations

import math
import numpy as np
import torch
from torch import nn


BASE_RELATIONS = 4
DERIVED_RELATIONS = 4
NODE_FEATURES = 1 + 2 * BASE_RELATIONS


class RelationalConv(nn.Module):
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        self.root = nn.Linear(in_features, out_features, bias=False)
        self.rel = nn.ModuleList(nn.Linear(in_features, out_features, bias=False) for _ in range(BASE_RELATIONS))
        self.bias = nn.Parameter(torch.zeros(out_features))

    def forward(self, x, edge_src, edge_rel, edge_dst):
        result = self.root(x) + self.bias
        for relation in range(BASE_RELATIONS):
            mask = edge_rel == relation
            if not torch.any(mask):
                continue
            src = edge_src[mask]
            dst = edge_dst[mask]
            messages = self.rel[relation](x[src])
            summed = x.new_zeros((x.shape[0], result.shape[1]))
            summed.index_add_(0, dst, messages)
            degree = x.new_zeros((x.shape[0], 1))
            degree.index_add_(0, dst, x.new_ones((dst.shape[0], 1)))
            result = result + summed / degree.clamp_min(1.0)
        return torch.relu(result)


class RGCNTeacher(nn.Module):
    def __init__(self, hidden: int = 64, query_embedding: int = 32):
        super().__init__()
        self.conv1 = RelationalConv(NODE_FEATURES, hidden)
        self.conv2 = RelationalConv(hidden, hidden)
        self.query_relation = nn.Embedding(DERIVED_RELATIONS, query_embedding)
        self.query_mlp = nn.Sequential(
            nn.Linear(4 * hidden + query_embedding, hidden),
            nn.ReLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, node_features, edge_src, edge_rel, edge_dst, query_src, query_dst, query_rel):
        h = self.conv1(node_features, edge_src, edge_rel, edge_dst)
        h = self.conv2(h, edge_src, edge_rel, edge_dst)
        hs, ht = h[query_src], h[query_dst]
        qr = self.query_relation(query_rel - BASE_RELATIONS)
        z = torch.cat((hs, ht, torch.abs(hs - ht), hs * ht, qr), dim=-1)
        return self.query_mlp(z).squeeze(-1)


def cluster_arrays(row):
    """Convert one JSON cluster to degree features and local edge/query arrays."""
    entities = list(row["entities"])
    index = {entity: i for i, entity in enumerate(entities)}
    n = len(entities)
    edges = [(index[s], int(r), index[t]) for s, r, t in row["edges"]]
    features = np.ones((n, NODE_FEATURES), dtype=np.float32)
    counts = np.zeros((n, NODE_FEATURES - 1), dtype=np.float32)
    for source, relation, target in edges:
        if not 0 <= relation < BASE_RELATIONS:
            raise ValueError("R65 facts must use a base relation")
        counts[target, relation] += 1.0
        counts[source, BASE_RELATIONS + relation] += 1.0
    features[:, 1:] = np.log1p(counts)
    queries = row["queries"]
    qsrc = [index[q["source"]] for q in queries]
    qdst = [index[q["target"]] for q in queries]
    qrel = [int(q["relation"]) for q in queries]
    labels = [1.0 if q["answer"] == "TRUE" else 0.0 for q in queries]
    if any(r not in range(BASE_RELATIONS, BASE_RELATIONS + DERIVED_RELATIONS) for r in qrel):
        raise ValueError("R65 query must use a derived relation")
    return features, edges, qsrc, qdst, qrel, labels


def collate_clusters(rows, device="cpu"):
    """Batch clusters as a disjoint union while retaining global query indices."""
    feats = []
    edge_src, edge_rel, edge_dst = [], [], []
    query_src, query_dst, query_rel, labels = [], [], [], []
    offset = 0
    for row in rows:
        x, edges, qs, qd, qr, ys = cluster_arrays(row)
        feats.append(x)
        edge_src.extend(offset + s for s, _, _ in edges)
        edge_rel.extend(r for _, r, _ in edges)
        edge_dst.extend(offset + t for _, _, t in edges)
        query_src.extend(offset + i for i in qs)
        query_dst.extend(offset + i for i in qd)
        query_rel.extend(qr)
        labels.extend(ys)
        offset += x.shape[0]
    x = torch.as_tensor(np.concatenate(feats, axis=0), dtype=torch.float32, device=device)
    edge_src = torch.as_tensor(edge_src, dtype=torch.long, device=device)
    edge_rel = torch.as_tensor(edge_rel, dtype=torch.long, device=device)
    edge_dst = torch.as_tensor(edge_dst, dtype=torch.long, device=device)
    query_src = torch.as_tensor(query_src, dtype=torch.long, device=device)
    query_dst = torch.as_tensor(query_dst, dtype=torch.long, device=device)
    query_rel = torch.as_tensor(query_rel, dtype=torch.long, device=device)
    labels = torch.as_tensor(labels, dtype=torch.float32, device=device)
    return x, edge_src, edge_rel, edge_dst, query_src, query_dst, query_rel, labels


def predict_cluster(model, row):
    batch = collate_clusters([row])
    with torch.no_grad():
        return model(*batch[:-1]).detach().cpu().numpy()
