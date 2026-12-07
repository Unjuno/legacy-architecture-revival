"""Data-free graph construction and reference closure for R101 pilot 002."""
from __future__ import annotations

from collections import defaultdict
import numpy as np

BASE = range(4)
DERIVED = range(4, 8)
STRATA = tuple((head, depth) for head, max_depth in zip(DERIVED, (1, 2, 3, 4))
               for depth in range(1, max_depth + 1))


def make_program(seed: int) -> dict:
    """Same explicit PCG64 program-generation recipe used in the registration."""
    rng = np.random.Generator(np.random.PCG64(seed))
    order = [int(x) for x in rng.permutation(np.arange(4))]
    ordered_distinct = [(a, b) for a in order for b in order if a != b]
    first = ordered_distinct[int(rng.integers(0, len(ordered_distinct)))]
    rules = [{"body": list(first), "head": 4}]
    for head, prior in ((5, 4), (6, 5), (7, 6)):
        base = int(rng.choice(np.arange(4)))
        body = [prior, base] if int(rng.integers(0, 2)) == 0 else [base, prior]
        rules.append({"body": body, "head": head})
    return {"program_seed": seed, "rules": rules}


def _component(head: int, depth: int, rules: dict[int, tuple[int, int]],
               nodes: list[int]) -> tuple[set[tuple[int, int, int]], tuple[int, int]]:
    """Construct one isolated chain; nodes has exactly depth+2 fresh IDs."""
    if len(nodes) != depth + 2:
        raise ValueError("wrong fresh-node count for witness")
    left, right = rules[head]
    if head == 4 or depth == 1:
        # A depth-1 derived head may consume its predecessor as an extensional fact.
        edges = {(nodes[0], left, nodes[1]), (nodes[1], right, nodes[2])}
        return edges, (nodes[0], nodes[2])
    prior_nodes = nodes[:-1] if left == head - 1 else nodes[1:]
    prior_edges, prior_endpoints = _component(head - 1, depth - 1, rules, prior_nodes)
    start, end = prior_endpoints
    if left == head - 1:
        return prior_edges | {(end, right, nodes[-1])}, (start, nodes[-1])
    return prior_edges | {(nodes[0], left, start)}, (nodes[0], end)


def build_graph(program: dict, rng: np.random.Generator, *, omit_d0_depth1=False,
                probe_pair: tuple[int,int] | None = None):
    rules = {int(row["head"]): tuple(map(int, row["body"])) for row in program["rules"]}
    if set(rules) != set(DERIVED):
        raise ValueError("program must contain exactly D0..D3 rules")
    perm = [int(x) for x in rng.permutation(64)]
    cursor, components, endpoints = 0, {}, {}
    for head, depth in STRATA:
        if omit_d0_depth1 and (head, depth) == (4, 1):
            continue
        count = depth + 2
        component, pair = _component(head, depth, rules, perm[cursor:cursor + count])
        cursor += count
        components[(head, depth)] = component
        endpoints[(head, depth)] = pair
    witness_edges = set().union(*components.values()) if components else set()
    witness_nodes = set(perm[:cursor])
    if omit_d0_depth1:
        # The probe component is three nodes/two edges and replaces (D0,1).
        probe_nodes = perm[cursor:cursor + 3]
        cursor += 3
        if probe_pair is None:
            raise ValueError('probe_pair must be supplied when omitting D0 depth-1 witness')
        a, b = map(int, probe_pair)
        if a not in range(8) or b not in range(8):raise ValueError('probe relation outside 0..7')
        probe_edges = {(probe_nodes[0], a, probe_nodes[1]),
                       (probe_nodes[1], b, probe_nodes[2])}
        witness_edges |= probe_edges
        witness_nodes.update(probe_nodes)
        endpoints["probe"] = (probe_nodes[0], probe_nodes[2])
    distractor_nodes = perm[cursor:]
    if len(distractor_nodes) != 24:
        raise ValueError(f"expected 24 distractor nodes, got {len(distractor_nodes)}")
    edges = set(witness_edges)
    for relation in range(8):
        added = 0
        while added < 2:
            i, j = map(int, rng.choice(distractor_nodes, size=2, replace=False))
            edge = (i, relation, j)
            if edge not in edges:
                edges.add(edge)
                added += 1
    return {"nodes": 64, "edges": sorted([list(edge) for edge in edges])}, {
        "components": {f"{h}:{d}": sorted([list(edge) for edge in comp])
                       for (h, d), comp in components.items()},
        "endpoints": {((f"{key[0]}:{key[1]}") if isinstance(key, tuple) else str(key)): list(pair)
                      for key, pair in endpoints.items()},
        "witness_nodes": sorted(witness_nodes),
        "distractor_nodes": list(distractor_nodes),
        "rules": rules,
    }


def closure_depth(edges, rules):
    depth = {tuple(map(int, e)): 0 for e in edges}
    while True:
        by_src_rel = defaultdict(list)
        for (src, rel, dst), d in depth.items():
            by_src_rel[(src, rel)].append((dst, d))
        new = {}
        for (left, right), head in rules.items():
            for (src, rel, mid), d1 in tuple(depth.items()):
                if rel != left:
                    continue
                for dst, d2 in by_src_rel[(mid, right)]:
                    fact = (src, head, dst)
                    candidate = max(d1, d2) + 1
                    if candidate < depth.get(fact, 10**9):
                        new[fact] = min(candidate, new.get(fact, 10**9))
        if not new:
            return depth
        depth.update(new)


def probe_graph(program: dict, pair: tuple[int, int], seed: int):
    """Probe uses the exact fixed D0-depth1 replacement from Amendment 002."""
    rng = np.random.Generator(np.random.PCG64(seed))
    graph, meta = build_graph(program, rng, omit_d0_depth1=True, probe_pair=pair)
    # Recover the seeded permutation order from the temporary probe path. Sorting
    # node IDs here would change Amendment 005's frozen draw-to-path mapping.
    edges = [tuple(e) for e in graph["edges"]]
    filler = set().union(*(set(map(tuple, v)) for k, v in meta["components"].items()))
    old_probe = [e for e in edges if e[0] in meta["witness_nodes"] and e not in filler]
    if len(old_probe) != 2:
        raise RuntimeError("probe component audit setup failed")
    destinations={e[2] for e in old_probe}
    starts={e[0] for e in old_probe}-destinations
    if len(starts)!=1:raise RuntimeError('probe path start is ambiguous')
    x=next(iter(starts));first=[e for e in old_probe if e[0]==x]
    if len(first)!=1:raise RuntimeError('probe path first edge is ambiguous')
    y=first[0][2];second=[e for e in old_probe if e[0]==y]
    if len(second)!=1:raise RuntimeError('probe path second edge is ambiguous')
    z=second[0][2]
    if len({x,y,z})!=3:raise RuntimeError('probe path nodes are not distinct')
    edges = [e for e in edges if e not in old_probe]
    edges.extend([(x, int(pair[0]), y), (y, int(pair[1]), z)])
    if len(edges) != 46 or len(set(edges)) != 46:
        raise RuntimeError("probe must contain 46 unique edges")
    graph_out = {"nodes": 64, "edges": [list(e) for e in sorted(edges)]}
    meta["endpoints"]["probe"] = [x, z]
    return graph_out, (x, z), meta
