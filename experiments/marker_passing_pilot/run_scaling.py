#!/usr/bin/env python3
"""Synthetic state-propagation scaling diagnostic; not a FAUSTUS reproduction."""
import argparse,json,platform,random,statistics,time
from pathlib import Path

def propagate(edges,start,target,pattern):
    frontier={(start,0)}; seen={(start,0)}; checks=0; states=0
    while frontier:
        node,pos=frontier.pop(); states+=1
        if pos==len(pattern) and node==target:return True,checks,states
        if pos==len(pattern):continue
        for nxt,rel in edges[node]:
            checks+=1
            st=(nxt,pos+1)
            if rel==pattern[pos] and st not in seen:seen.add(st);frontier.add(st)
    return False,checks,states

def exact(edges,start,target,pattern):
    def rec(node,pos):
        if pos==len(pattern):return node==target
        return any(r==pattern[pos] and rec(v,pos+1) for v,r in edges[node])
    return rec(start,0)

def graph(seed,n,d):
    rng=random.Random(seed);e={u:[(rng.randrange(n),rng.randrange(4)) for _ in range(d)] for u in range(n)}
    return e

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--seeds',nargs='+',type=int,default=[7,19,31]);a=p.parse_args(); rows=[]
    for seed in a.seeds:
      for n in (80,160):
       for d in (2,6):
        e=graph(seed,n,d)
        for length in (2,4,6):
         pat=tuple((i*3+1)%4 for i in range(length));rng=random.Random(seed+n+d+length)
         pairs=[(rng.randrange(n),rng.randrange(n)) for _ in range(20)]
         for qi,(s,t) in enumerate(pairs):
          gold=exact(e,s,t,pat);t0=time.perf_counter_ns();pred,checks,states=propagate(e,s,t,pat);dt=time.perf_counter_ns()-t0
          rows.append(dict(seed=seed,nodes=n,out_degree=d,path_length=length,query_id=qi,source=s,target=t,pattern=list(pat),gold=gold,predicted=pred,correct=gold==pred,edge_checks=checks,states_popped=states,latency_ns=dt))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False);(out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
    summary=[]
    for n in (80,160):
     for d in (2,6):
      for l in (2,4,6):
       x=[r for r in rows if (r['nodes'],r['out_degree'],r['path_length'])==(n,d,l)]
       summary.append(dict(nodes=n,out_degree=d,path_length=l,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),positive_fraction=sum(r['gold'] for r in x)/len(x),median_edge_checks=statistics.median(r['edge_checks'] for r in x),median_states=statistics.median(r['states_popped'] for r in x),median_latency_ns=statistics.median(r['latency_ns'] for r in x)))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'manifest.json').write_text(json.dumps(dict(status='SYNTHETIC_SCALING_DIAGNOSTIC_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,grid={'nodes':[80,160],'out_degree':[2,6],'path_lengths':[2,4,6]},queries_per_cell=len(a.seeds)*20,limitations=['synthetic graphs and fixed generated relation patterns','one traversal implementation; not comparative architecture evidence','reference exact search shares graph/task semantics but uses recursive enumeration','uncontrolled wall-clock timing','not FAUSTUS reproduction']),indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
