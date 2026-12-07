#!/usr/bin/env python3
"""Independent data-free mechanics audit for R101 pilot 002 fixtures."""
from __future__ import annotations
from collections import defaultdict

STRATA = tuple((h, d) for h, mx in zip(range(4, 8), (1, 2, 3, 4))
               for d in range(1, mx + 1))


def closure(edges, program):
    facts = {tuple(map(int, e)): 0 for e in edges}
    while True:
        by_pair = defaultdict(list)
        for (s, r, t), depth in facts.items():
            by_pair[(s, r)].append((t, depth))
        additions = {}
        for rule in program["rules"]:
            a, b = map(int, rule["body"])
            head = int(rule["head"])
            for (s, r, m), da in list(facts.items()):
                if r != a:
                    continue
                for t, db in by_pair[(m, b)]:
                    f = (s, head, t)
                    d = max(da, db) + 1
                    if d < facts.get(f, 999):
                        additions[f] = min(d, additions.get(f, 999))
        if not additions:
            return facts
        facts.update(additions)


def audit_graph(graph, meta, program, *, probe=False):
    edges = [tuple(map(int, e)) for e in graph["edges"]]
    if graph.get("nodes") != 64 or len(edges) != 46 or len(set(edges)) != 46:
        raise AssertionError("expected 64 nodes and 46 distinct edges")
    if any(len(e)!=3 or e[0] not in range(64) or e[2] not in range(64)
           or e[1] not in range(8) or e[0]==e[2] for e in edges):
        raise AssertionError("invalid edge tuple")
    rules = {int(x["head"]): tuple(map(int, x["body"])) for x in program["rules"]}
    if set(rules) != set(range(4, 8)):
        raise AssertionError("rule heads are not D0..D3")
    observed_meta_rules={int(h):tuple(map(int,b)) for h,b in meta.get('rules',{}).items()}
    if observed_meta_rules!=rules:raise AssertionError('audit-sidecar rule table differs from program')
    component_edges = {k: {tuple(map(int, e)) for e in v}
                       for k, v in meta["components"].items()}
    all_witness = set().union(*component_edges.values()) if component_edges else set()
    component_nodes={k:set(n for e in es for n in (e[0],e[2])) for k,es in component_edges.items()}
    for k,es in component_edges.items():
        _,depth=map(int,k.split(':'))
        if len(es)!=depth+1 or len(component_nodes[k])!=depth+2:
            raise AssertionError(f"witness component size mismatch: {k}")
    keys=list(component_nodes)
    for i,k in enumerate(keys):
        for other in keys[i+1:]:
            if component_nodes[k]&component_nodes[other]:raise AssertionError('witness components share nodes')
    witness_nodes = set(map(int, meta["witness_nodes"]))
    distractor_nodes = set(map(int, meta["distractor_nodes"]))
    if len(witness_nodes) != 40 or len(distractor_nodes) != 24:
        raise AssertionError("witness/distractor node cardinality mismatch")
    if witness_nodes & distractor_nodes or witness_nodes | distractor_nodes != set(range(64)):
        raise AssertionError("node partition is not disjoint and complete")
    if probe:
        if set(component_edges) != {f"{h}:{d}" for h, d in STRATA} - {"4:1"}:
            raise AssertionError("probe must retain the nine non-D0-depth1 witnesses")
        candidates = set(edges) - all_witness
        probe_edges = {e for e in candidates
                       if not (e[0] in distractor_nodes and e[2] in distractor_nodes)}
        if len(probe_edges) != 2:
            raise AssertionError("probe component must contain two edges")
        probe_nodes = set(n for e in probe_edges for n in (e[0], e[2]))
        if len(probe_nodes) != 3 or probe_nodes & set(n for e in all_witness for n in (e[0], e[2])):
            raise AssertionError("probe nodes must be three and disjoint from filler")
    else:
        if set(component_edges) != {f"{h}:{d}" for h, d in STRATA}:
            raise AssertionError("training graph must contain all ten witnesses")
        if len(all_witness) != 30:
            raise AssertionError("witness edge count mismatch")
    distractors = set(edges) - all_witness
    if probe:
        candidates = set(edges) - all_witness
        # Identify distractors by both endpoints belonging to the declared distractor partition.
        distractors = {e for e in candidates if e[0] in distractor_nodes and e[2] in distractor_nodes}
        if len(probe_edges - distractors) != 2:
            raise AssertionError("probe edges are not separable from distractors")
    if len(distractors) != 16 or any(e[0] not in distractor_nodes or e[2] not in distractor_nodes
                                     for e in distractors):
        raise AssertionError("distractor edges must be 16 and isolated")
    actual_nodes=set(n for e in all_witness for n in (e[0],e[2]))
    if probe:actual_nodes|=set(n for e in probe_edges for n in (e[0],e[2]))
    if actual_nodes!=witness_nodes:raise AssertionError('witness node manifest mismatch')
    rel_counts = defaultdict(int)
    for e in distractors:
        rel_counts[e[1]] += 1
    if any(rel_counts[r] != 2 for r in range(8)):
        raise AssertionError("need exactly two distractor edges per relation")
    # Independently reconstruct proof depth per isolated planted component.
    for key, comp in component_edges.items():
        head, depth = map(int, key.split(":"))
        left,right=rules[head]
        if head==4 or depth==1:
            expected_relations=[left,right]
        else:
            # Reconstruct relation order recursively from the registered rule table.
            def relation_path(h,d):
                l,r=rules[h]
                if h==4 or d==1:return [l,r]
                seq=relation_path(h-1,d-1)
                return seq+[r] if l==h-1 else [l]+seq
            expected_relations=relation_path(head,depth)
        src,dst=map(int,meta['endpoints'][key]);
        outgoing=defaultdict(list);indegree=defaultdict(int)
        for s,r,t in comp:outgoing[s].append((r,t));indegree[t]+=1
        walked=[];node=src;visited={src}
        for _ in range(len(comp)):
            choices=outgoing[node]
            if len(choices)!=1:raise AssertionError(f'witness is not a single directed path: {key}')
            rel,nxt=choices[0];walked.append(rel)
            if nxt in visited:raise AssertionError(f'witness path cycles: {key}')
            visited.add(nxt);node=nxt
        if node!=dst or walked!=expected_relations or len(visited)!=depth+2:
            raise AssertionError(f'witness relation path differs from registered proof: {key}')
        if any(len(outgoing[n])>1 or indegree[n]>1 for n in component_nodes[key]):
            raise AssertionError(f'witness branches instead of forming a path: {key}')
        facts = closure(comp, program)
        if facts.get((src, head, dst)) != depth:
            raise AssertionError(f"isolated witness {key} has wrong shortest depth")
        all_facts = closure(edges, program)
        if all_facts.get((src, head, dst)) != depth:
            raise AssertionError(f"full graph witness {key} has wrong shortest depth")
    return {"status": "PASS", "edge_count": 46, "witness_components": len(component_edges),
            "distractor_edges": len(distractors), "independent_closure": True}
