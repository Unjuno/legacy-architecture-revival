#!/usr/bin/env python3
"""Synthetic fixed-relation path query benchmark; not a FAUSTUS reproduction."""
import argparse, json, platform, random, statistics, time
from pathlib import Path

PATTERN=(0,1,2)

def reachable(edges,s,t,pattern):
    # Independent recursive reference enumerator, no visited-state merging.
    def visit(node,depth):
        if depth==len(pattern): return node==t
        return any(rel==pattern[depth] and visit(v,depth+1) for v,rel in edges[node])
    return visit(s,0)

def marker_states(edges,s,t,pattern):
    # Dynamic marker propagation: markers carry automaton state and merge at (node,state).
    frontier={(s,0)}; seen={(s,0)}; edge_checks=0
    while frontier:
        node,depth=frontier.pop()
        if depth==len(pattern) and node==t: return True,edge_checks
        if depth==len(pattern): continue
        for v,rel in edges[node]:
            edge_checks+=1
            state=(v,depth+1)
            if rel==pattern[depth] and state not in seen:
                seen.add(state);frontier.add(state)
    return False,edge_checks

def make(seed,n=120,degree=5):
    rng=random.Random(seed); edges={i:[] for i in range(n)}
    for u in range(n):
        for _ in range(degree): edges[u].append((rng.randrange(n),rng.randrange(4)))
    # Add a set of positive paths using a shared four-relation vocabulary/pattern.
    positives=[]
    for _ in range(40):
        nodes=[rng.randrange(n) for _ in range(4)]
        for i,r in enumerate(PATTERN): edges[nodes[i]].append((nodes[i+1],r))
        positives.append((nodes[0],nodes[-1],True))
    # Candidate negatives selected and labelled by the reference semantics.
    negatives=[]
    attempts=0
    while len(negatives)<40 and attempts<20000:
        s,t=rng.randrange(n),rng.randrange(n); attempts+=1
        if not reachable(edges,s,t,PATTERN): negatives.append((s,t,False))
    if len(negatives)<40: raise RuntimeError('could not sample enough negatives')
    queries=positives+negatives; rng.shuffle(queries)
    return edges,queries

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--seeds',nargs='+',type=int,default=[101,202,303]);a=p.parse_args()
    rows=[]
    for seed in a.seeds:
        edges,queries=make(seed)
        for qi,(s,t,gold) in enumerate(queries):
            ref=reachable(edges,s,t,PATTERN)
            if ref!=gold: raise AssertionError('generator label mismatch')
            t0=time.perf_counter_ns();pred,ops=marker_states(edges,s,t,PATTERN);elapsed=time.perf_counter_ns()-t0
            rows.append(dict(seed=seed,query_id=qi,source=s,target=t,pattern=list(PATTERN),gold=gold,predicted=pred,correct=pred==gold,edge_checks=ops,latency_ns=elapsed))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    summary={}
    for label in (True,False):
        part=[r for r in rows if r['gold']==label]
        summary['positive' if label else 'negative']={'n':len(part),'accuracy':sum(x['correct'] for x in part)/len(part),'median_edge_checks':statistics.median(x['edge_checks'] for x in part),'median_latency_ns':statistics.median(x['latency_ns'] for x in part)}
    summary['overall']={'n':len(rows),'accuracy':sum(x['correct'] for x in rows)/len(rows)}
    manifest=dict(status='SYNTHETIC_PILOT_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,nodes=120,base_out_degree=5,pattern=list(PATTERN),queries_per_seed=80,positive_negative_per_seed=[40,40],generation='positive witness paths inserted; negatives filtered using recursive reference reachability',limitations=['Not FAUSTUS reproduction','Only one fixed relation sequence and path length','Synthetic entities and graph','No learned representation or teacher','No separate trained baseline','Single-process uncontrolled timing'])
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
