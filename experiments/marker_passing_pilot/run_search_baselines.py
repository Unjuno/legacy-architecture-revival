#!/usr/bin/env python3
"""Compare DFS, FIFO layered BFS, and LIFO state propagation on matched graphs."""
import argparse,json,platform,random,statistics,time
from pathlib import Path

def dfs(e,s,t,p):
 checks=0
 def f(u,i):
  nonlocal checks
  if i==len(p):return u==t
  found=False
  for v,r in e[u]:
   checks+=1
   if r==p[i] and f(v,i+1):found=True
  return found
 return f(s,0),checks,None

def search(e,s,t,p,fifo):
 todo=[(s,0)];seen={(s,0)};checks=pops=0
 while todo:
  u,i=todo.pop(0) if fifo else todo.pop();pops+=1
  if i==len(p) and u==t:return True,checks,pops
  if i==len(p):continue
  for v,r in e[u]:
   checks+=1;st=(v,i+1)
   if r==p[i] and st not in seen:seen.add(st);todo.append(st)
 return False,checks,pops

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[71,83,97]);a=ap.parse_args();rows=[]
 for seed in a.seeds:
  for n in (40,80):
   for d in (3,6):
    for L in (3,5,7):
     rng=random.Random(seed*100000+n*100+d*10+L);p=tuple((i*3+1)%4 for i in range(L));e={u:[(rng.randrange(n),rng.randrange(4)) for _ in range(d)] for u in range(n)};qs=[]
     for positive in (True,False):
      for _ in range(10):
       if positive:
        ns=[rng.randrange(n) for _ in range(L+1)]
        for i,r in enumerate(p):e[ns[i]].append((ns[i+1],r))
        s,t=ns[0],ns[-1]
       else:
        for __ in range(100000):
         s,t=rng.randrange(n),rng.randrange(n)
         if not dfs(e,s,t,p)[0]:break
        else:raise RuntimeError('negative sampling exhausted')
       qs.append((s,t,positive))
     rng.shuffle(qs)
     for qi,(s,t,gold) in enumerate(qs):
      methods=[('exhaustive_dfs',lambda:dfs(e,s,t,p)),('fifo_layered_bfs',lambda:search(e,s,t,p,True)),('lifo_marker_states',lambda:search(e,s,t,p,False))]
      for name,fn in methods:
       st=time.perf_counter_ns();pred,checks,pops=fn();dt=time.perf_counter_ns()-st
       rows.append(dict(seed=seed,nodes=n,out_degree=d,path_length=L,query_id=qi,gold=gold,method=name,predicted=pred,correct=pred==gold,edge_checks=checks,states_popped=pops,latency_ns=dt))
 out=Path(a.out);out.mkdir(parents=True,exist_ok=False);summary=[]
 for n in (40,80):
  for d in (3,6):
   for L in (3,5,7):
    for method in ('exhaustive_dfs','fifo_layered_bfs','lifo_marker_states'):
     x=[r for r in rows if (r['nodes'],r['out_degree'],r['path_length'],r['method'])==(n,d,L,method)]
     summary.append(dict(nodes=n,out_degree=d,path_length=L,method=method,n=len(x),positive_n=sum(r['gold'] for r in x),accuracy=sum(r['correct'] for r in x)/len(x),median_edge_checks=statistics.median(r['edge_checks'] for r in x),median_states_popped=statistics.median(r['states_popped'] for r in x if r['states_popped'] is not None) if any(r['states_popped'] is not None for r in x) else None,median_latency_ns=statistics.median(r['latency_ns'] for r in x)))
 (out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'manifest.json').write_text(json.dumps(dict(status='SYNTHETIC_SEARCH_BASELINE_COMPARISON_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,grid={'nodes':[40,80],'out_degree':[3,6],'path_lengths':[3,5,7]},per_seed_cell={'positive':10,'negative':10},methods=['exhaustive recursive DFS','FIFO layered BFS with visited state merge and early target exit','LIFO state propagation with visited state merge and early target exit'],limitations=['not FAUSTUS reproduction','synthetic fixed-pattern reachability only','no learned model baseline','uncontrolled Python timing','FIFO/LIFO share same state-merging semantics']),indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
