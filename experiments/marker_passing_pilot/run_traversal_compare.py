#!/usr/bin/env python3
"""Compare state merging with path enumeration on matched synthetic graph queries."""
import argparse,json,platform,random,statistics,time
from pathlib import Path

def dfs(edges,s,t,pat):
 checks=0
 def rec(u,i):
  nonlocal checks
  if i==len(pat):return u==t
  found=False
  for v,r in edges[u]:
   checks+=1
   if r==pat[i] and rec(v,i+1):found=True
  return found
 ans=rec(s,0);return ans,checks

def marker(edges,s,t,pat):
 todo=[(s,0)];seen={(s,0)};checks=0;pops=0
 while todo:
  u,i=todo.pop();pops+=1
  if i==len(pat) and u==t:return True,checks,pops
  if i==len(pat):continue
  for v,r in edges[u]:
   checks+=1;st=(v,i+1)
   if r==pat[i] and st not in seen:seen.add(st);todo.append(st)
 return False,checks,pops

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[71,83,97]);a=ap.parse_args();rows=[]
 for seed in a.seeds:
  for n in (40,80):
   for d in (3,6):
    for L in (3,5,7):
     rng=random.Random(seed*100000+n*100+d*10+L);pat=tuple((i*3+1)%4 for i in range(L));e={u:[(rng.randrange(n),rng.randrange(4)) for _ in range(d)] for u in range(n)}
     qs=[]
     for gold in (True,False):
      for _ in range(10):
       if gold:
        ns=[rng.randrange(n) for _ in range(L+1)]
        for i,r in enumerate(pat):e[ns[i]].append((ns[i+1],r))
        s,t=ns[0],ns[-1]
       else:
        for __ in range(50000):
         s,t=rng.randrange(n),rng.randrange(n)
         if not dfs(e,s,t,pat)[0]:break
        else:raise RuntimeError('negative sampling failed')
       qs.append((s,t,gold))
     rng.shuffle(qs)
     for qi,(s,t,gold) in enumerate(qs):
      for name,fn in [('path_enumeration_dfs',dfs),('marker_state_merge',marker)]:
       t0=time.perf_counter_ns();res=fn(e,s,t,pat);dt=time.perf_counter_ns()-t0
       pred,checks=res[:2];pops=res[2] if len(res)>2 else None
       rows.append(dict(seed=seed,nodes=n,out_degree=d,path_length=L,query_id=qi,source=s,target=t,gold=gold,method=name,predicted=pred,correct=pred==gold,edge_checks=checks,states_popped=pops,latency_ns=dt))
 out=Path(a.out);out.mkdir(parents=True,exist_ok=False);summ=[]
 for n in (40,80):
  for d in (3,6):
   for L in (3,5,7):
    for method in ('path_enumeration_dfs','marker_state_merge'):
     x=[r for r in rows if (r['nodes'],r['out_degree'],r['path_length'],r['method'])==(n,d,L,method)]
     summ.append(dict(nodes=n,out_degree=d,path_length=L,method=method,n=len(x),positive_n=sum(r['gold'] for r in x),accuracy=sum(r['correct'] for r in x)/len(x),median_edge_checks=statistics.median(r['edge_checks'] for r in x),median_latency_ns=statistics.median(r['latency_ns'] for r in x)))
 (out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summ,indent=2)+'\n');(out/'manifest.json').write_text(json.dumps(dict(status='SYNTHETIC_MECHANISM_COMPARISON_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,grid={'nodes':[40,80],'out_degree':[3,6],'path_lengths':[3,5,7]},per_seed_cell={'positives':10,'negatives':10},methods=['recursive path enumeration DFS','state-merged traversal over (node, pattern-position)'],negative_generation='rejected only when DFS found a matching path',limitations=['not a FAUSTUS reproduction','no learned or language representations','same exact task semantics; not a contemporary model comparison','timing uncontrolled; algorithmic operation counts are primary','synthetic fixed relation-pattern task']),indent=2)+'\n');print(json.dumps(summ,indent=2))
if __name__=='__main__':main()
