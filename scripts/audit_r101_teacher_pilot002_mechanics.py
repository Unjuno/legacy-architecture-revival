#!/usr/bin/env python3
"""Independent data-free mechanics audit for R101 pilot 002 fixtures."""
from __future__ import annotations
from collections import defaultdict
import numpy as np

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


def _seeded_relation_path(head, depth, rules):
    left,right=rules[head]
    if head==4 or depth==1:return [left,right]
    prefix=_seeded_relation_path(head-1,depth-1,rules)
    return prefix+[right] if left==head-1 else [left]+prefix


def _reconstruct_seeded_graph(program, rng, probe_pair=None):
    """Independent PCG64 replay of Amendment 003/005 graph draw consumption."""
    perm=list(map(int,rng.permutation(64)))
    rules={int(row['head']):tuple(map(int,row['body'])) for row in program['rules']}
    strata=tuple((h,d) for h,mx in zip(range(4,8),(1,2,3,4)) for d in range(1,mx+1))
    components={};endpoints={};cursor=0
    for head,depth in strata:
        if probe_pair is not None and (head,depth)==(4,1):continue
        nodes=perm[cursor:cursor+depth+2];cursor+=depth+2
        rels=_seeded_relation_path(head,depth,rules)
        edges={(nodes[i],rels[i],nodes[i+1]) for i in range(len(rels))}
        components[f'{head}:{depth}']=edges
        endpoints[f'{head}:{depth}']=(nodes[0],nodes[-1])
    witness_edges=set().union(*components.values()) if components else set()
    witness_nodes=set(perm[:cursor])
    if probe_pair is not None:
        nodes=perm[cursor:cursor+3];cursor+=3
        x,y,z=nodes
        probe={(x,int(probe_pair[0]),y),(y,int(probe_pair[1]),z)}
        witness_edges|=probe;witness_nodes.update(nodes);endpoints['probe']=(x,z)
    distractor_nodes=perm[cursor:]
    edges=set(witness_edges)
    for relation in range(8):
        added=0
        while added<2:
            source,target=map(int,rng.choice(distractor_nodes,size=2,replace=False))
            edge=(source,relation,target)
            if edge not in edges:edges.add(edge);added+=1
    graph={'nodes':64,'edges':[list(e) for e in sorted(edges)]}
    meta={'components':{key:sorted([list(e) for e in value]) for key,value in components.items()},
          'endpoints':{key:list(value) for key,value in endpoints.items()},
          'witness_nodes':sorted(witness_nodes),'distractor_nodes':distractor_nodes,'rules':rules}
    return graph,meta


def audit_seeded_graph(graph, meta, program, seed=None, *, rng=None, probe_pair=None):
    """Require exact input and sidecar equality with independent seeded reconstruction."""
    if rng is None:
        if seed is None:raise ValueError('provide a seed or sequential PCG64 stream')
        rng=np.random.Generator(np.random.PCG64(int(seed)))
    expected_graph,expected_meta=_reconstruct_seeded_graph(program,rng,probe_pair)
    actual_edges=[list(map(int,e)) for e in graph['edges']]
    if graph.get('nodes')!=64 or actual_edges!=expected_graph['edges']:
        raise AssertionError(f'graph differs from frozen PCG64 draw sequence for seed={seed}')
    actual_components={str(k):sorted([list(map(int,e)) for e in v]) for k,v in meta['components'].items()}
    actual_endpoints={str(k):list(map(int,v)) for k,v in meta['endpoints'].items()}
    actual_rules={int(k):tuple(map(int,v)) for k,v in meta['rules'].items()}
    if actual_components!=expected_meta['components'] or actual_endpoints!=expected_meta['endpoints']:
        raise AssertionError(f'audit sidecar differs from seeded reconstruction for seed={seed}')
    if list(map(int,meta['witness_nodes']))!=expected_meta['witness_nodes']:
        raise AssertionError(f'witness-node permutation differs from seeded reconstruction for seed={seed}')
    if list(map(int,meta['distractor_nodes']))!=expected_meta['distractor_nodes']:
        raise AssertionError(f'distractor-node permutation differs from seeded reconstruction for seed={seed}')
    expected_rules={int(k):tuple(map(int,v)) for k,v in expected_meta['rules'].items()}
    if actual_rules!=expected_rules:
        raise AssertionError(f'rule sidecar differs from seeded reconstruction for seed={seed}')
    return {"status":"PASS","seed":int(seed) if seed is not None else None,"probe_pair":list(probe_pair) if probe_pair is not None else None,
            "exact_pcg64_reconstruction":True}
