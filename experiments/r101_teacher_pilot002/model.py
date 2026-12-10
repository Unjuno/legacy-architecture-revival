"""Attention-free R101 pilot-002 teacher with explicit query-head input."""
from __future__ import annotations
import numpy as np
import torch
from torch import nn

RELATIONS, NODE_FEATURES, HIDDEN = 8, 19, 64


class RelationalLayer(nn.Module):
    def __init__(self, in_dim, out_dim):
        super().__init__()
        self.root = nn.Linear(in_dim, out_dim, bias=False)
        self.relation = nn.ModuleList(nn.Linear(in_dim, out_dim, bias=False)
                                      for _ in range(RELATIONS))
        self.bias = nn.Parameter(torch.zeros(out_dim))

    def forward(self, x, src, rel, dst):
        out = self.root(x)
        for rid in range(RELATIONS):
            mask = rel == rid
            if torch.any(mask):
                s, d = src[mask], dst[mask]
                msg = self.relation[rid](x[s])
                sums = x.new_zeros((x.shape[0], msg.shape[-1]))
                sums.index_add_(0, d, msg)
                deg = x.new_zeros((x.shape[0], 1))
                deg.index_add_(0, d, x.new_ones((d.shape[0], 1)))
                out = out + sums / deg.clamp_min(1.0)
        return torch.relu(out + self.bias)


class QueryRelationalTeacher(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.ModuleList([RelationalLayer(NODE_FEATURES, HIDDEN)] +
                                    [RelationalLayer(HIDDEN, HIDDEN) for _ in range(4)])
        self.head_embedding = nn.Embedding(4, 4)
        self.query_hidden = nn.Linear(4 * HIDDEN + 4, HIDDEN)
        self.query_output = nn.Linear(HIDDEN, 1)

    def forward(self, x, edge_src, edge_rel, edge_dst,
                query_src, query_dst, query_head):
        h = x
        for layer in self.layers:
            h = layer(h, edge_src, edge_rel, edge_dst)
        hs, ht = h[query_src], h[query_dst]
        eh = self.head_embedding(query_head)
        q = torch.cat((hs, ht, torch.abs(hs - ht), hs * ht, eh), dim=-1)
        return self.query_output(torch.relu(self.query_hidden(q))).squeeze(-1)


def collate(graphs, queries):
    """Graphs is a list of {nodes, edges}; queries contains graph index and IDs."""
    xs, srcs, rels, dsts, qsrc, qdst, qhead = [], [], [], [], [], [], []
    offset = 0
    base_features=[]; edge_rows=[]
    for graph in graphs:
        n=int(graph['nodes']); edges=[tuple(map(int,e)) for e in graph['edges']]
        counts=np.zeros((n,16),dtype=np.float32)
        for s,r,d in edges:
            counts[d,r]+=1;counts[s,8+r]+=1
        base=np.concatenate((np.ones((n,1),np.float32),np.log1p(counts)),axis=1)
        base_features.append(base);edge_rows.append(edges)
    for graph_index, source, relation, target in queries:
        graph = graphs[graph_index]
        n = int(graph["nodes"])
        edges=edge_rows[graph_index]
        feat = np.concatenate((base_features[graph_index], np.zeros((n, 2), np.float32)), axis=1)
        feat[int(source), -2] = 1
        feat[int(target), -1] = 1
        xs.append(feat)
        srcs.extend(offset + s for s, _, _ in edges)
        rels.extend(r for _, r, _ in edges)
        dsts.extend(offset + d for _, _, d in edges)
        qsrc.append(offset + int(source))
        qdst.append(offset + int(target))
        if int(relation) not in range(4, 8):
            raise ValueError("query head must be one of D0..D3")
        qhead.append(int(relation) - 4)
        offset += n
    x = torch.as_tensor(np.concatenate(xs), dtype=torch.float32)
    longs = lambda v: torch.as_tensor(v, dtype=torch.long)
    return x, longs(srcs), longs(rels), longs(dsts), longs(qsrc), longs(qdst), longs(qhead)
