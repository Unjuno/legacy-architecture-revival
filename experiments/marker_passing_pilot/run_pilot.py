#!/usr/bin/env python3
"""Synthetic graph reachability pilot; deliberately NOT a FAUSTUS reproduction."""
import argparse, json, platform, random, statistics, time
from pathlib import Path


def build(seed, n=500, out_degree=4):
    rng = random.Random(seed)
    # Directed labeled graph with a guaranteed relation-labeled chain per query.
    edges = {i: [] for i in range(n)}
    for u in range(n):
        choices = set()
        while len(choices) < out_degree:
            v = rng.randrange(n)
            if v != u:
                choices.add(v)
        edges[u] = [(v, f"r{rng.randrange(4)}") for v in sorted(choices)]
    queries = []
    for q in range(100):
        start = rng.randrange(n)
        path = [start]
        labels = []
        for _ in range(3):
            v = rng.randrange(n)
            while v == path[-1]: v = rng.randrange(n)
            label = f"q{q}_step{len(labels)}"
            edges[path[-1]].append((v, label))
            labels.append(label); path.append(v)
        queries.append((start, path[-1], tuple(labels), tuple(path)))
    return edges, queries


def marker_pass(edges, start, target, labels):
    # Markers keyed by (node, next required label); collisions at the target
    # indicate a path matching the full query label sequence.
    frontier = {(start, 0)}
    visited = set(frontier)
    examined = 0
    while frontier:
        node, i = frontier.pop()
        if node == target and i == len(labels):
            return True, examined
        if i >= len(labels):
            continue
        for nxt, rel in edges[node]:
            examined += 1
            state = (nxt, i + 1) if rel == labels[i] else None
            if state is not None and state not in visited:
                visited.add(state); frontier.add(state)
    return False, examined


def exact_path(edges, start, target, labels):
    # Conventional layered BFS baseline over the same labeled graph.
    frontier = [(start, 0)]
    examined = 0
    while frontier:
        node, i = frontier.pop(0)
        if node == target and i == len(labels): return True, examined
        if i >= len(labels): continue
        for nxt, rel in edges[node]:
            examined += 1
            if rel == labels[i]: frontier.append((nxt, i + 1))
    return False, examined


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--seeds', nargs='+', type=int, default=[17,29,43]); a=ap.parse_args()
    rows=[]
    for seed in a.seeds:
        edges, queries=build(seed)
        for idx,(s,t,labs,path) in enumerate(queries):
            gold=True # guaranteed chain inserted by generator
            for method,fn in [('marker_state_bfs',marker_pass),('layered_bfs',exact_path)]:
                t0=time.perf_counter_ns(); pred,examined=fn(edges,s,t,labs); elapsed=time.perf_counter_ns()-t0
                rows.append(dict(seed=seed,query_id=idx,method=method,gold=gold,predicted=pred,correct=pred==gold,edge_examinations=examined,latency_ns=elapsed))
    out=Path(a.out); out.mkdir(parents=True,exist_ok=False)
    meta=dict(status='PILOT_NOT_CONFIRMATORY',label='synthetic',python=platform.python_version(),seeds=a.seeds,graph_nodes=500,queries_per_seed=100,path_length=3,base_out_degree=4,task='exact relation-label path existence',limitations=['Not a FAUSTUS/Marker Passing reproduction','Only positive queries; no negative or ambiguous cases','Synthetic relation labels are query-specific','Same graph traversal work expressed as two formulations; no expected architecture advantage','Python wall-clock timing is not controlled benchmarking'])
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    (out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
    summary={}
    for method in ('marker_state_bfs','layered_bfs'):
        m=[r for r in rows if r['method']==method]
        summary[method]={'accuracy':sum(r['correct'] for r in m)/len(m),'median_edge_examinations':statistics.median(r['edge_examinations'] for r in m),'median_latency_ns':statistics.median(r['latency_ns'] for r in m)}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
