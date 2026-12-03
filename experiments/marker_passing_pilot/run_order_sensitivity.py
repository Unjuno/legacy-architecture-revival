#!/usr/bin/env python3
"""Neighbor-order sensitivity for LIFO and FIFO state-merged search."""
import argparse,json,platform,random,statistics,time
from pathlib import Path

def search(e,s,t,p,fifo):
 q=[(s,0)];seen={(s,0)};checks=pops=0
 while q:
  u,i=q.pop(0) if fifo else q.pop();pops+=1
  if i==len(p) and u==t:return True,checks,pops
  if i==len(p):continue
  for v,r in e[u]:
   checks+=1;st=(v,i+1)
   if r==p[i] and st not in seen:seen.add(st);q.append(st)
 return False,checks,pops

def dfs(e,s,t,p):
 def f(u,i):
  if i==len(p):return u==t
  return any(r==p[i] and f(v,i+1) for v,r in e[u])
 return f(s,0)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[71,83,97]);ap.add_argument('--orders',type=int,default=10);a=ap.parse_args();rows=[]
 for seed in a.seeds:
  for n in (40,80):
   for d in (3,6):
    for L in (3,5,7):
     rng=random.Random(seed*100000+n*100+d*10+L);pat=tuple((i*3+1)%4 for i in range(L));base={u:[(rng.randrange(n),rng.randrange(4)) for _ in range(d)] for u in range(n)};qs=[]
     for yes in (True,False):
      for _ in range(10):
       if yes:
        ns=[rng.randrange(n) for _ in range(L+1)]
        for i,r in enumerate(pat):base[ns[i]].append((ns[i+1],r))
        s,t=ns[0],ns[-1]
       else:
        for __ in range(100000):
         s,t=rng.randrange(n),rng.randrange(n)
         if not dfs(base,s,t,pat):break
        else:raise RuntimeError('negative sampling exhausted')
       qs.append((s,t,yes))
     for qi,(s,t,gold) in enumerate(qs):
      if dfs(base,s,t,pat)!=gold:raise AssertionError('bad gold')
      for order in range(a.orders):
       e={u:list(vs) for u,vs in base.items()};orng=random.Random(seed*10000000+n*10000+d*100+L*10+order)
       for vs in e.values():orng.shuffle(vs)
       for name,fifo in [('fifo',True),('lifo',False)]:
        t0=time.perf_counter_ns();pred,checks,pops=search(e,s,t,pat,fifo);dt=time.perf_counter_ns()-t0
        rows.append(dict(seed=seed,nodes=n,out_degree=d,path_length=L,query_id=qi,neighbor_order=order,gold=gold,method=name,predicted=pred,correct=pred==gold,edge_checks=checks,states_popped=pops,latency_ns=dt))
 out=Path(a.out);out.mkdir(parents=True,exist_ok=False);summ=[]
 for n in (40,80):
  for d in (3,6):
   for L in (3,5,7):
    for method in ('fifo','lifo'):
     x=[r for r in rows if (r['nodes'],r['out_degree'],r['path_length'],r['method'])==(n,d,L,method)]
     checks=[r['edge_checks'] for r in x];summ.append(dict(nodes=n,out_degree=d,path_length=L,method=method,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),median_edge_checks=statistics.median(checks),p10_edge_checks=sorted(checks)[int(.1*(len(checks)-1))],p90_edge_checks=sorted(checks)[int(.9*(len(checks)-1))],median_latency_ns=statistics.median(r['latency_ns'] for r in x)))
 (out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summ,indent=2)+'\n');(out/'manifest.json').write_text(json.dumps(dict(status='SYNTHETIC_ORDER_SENSITIVITY_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,neighbor_orders_per_query=a.orders,grid={'nodes':[40,80],'out_degree':[3,6],'path_lengths':[3,5,7]},queries_per_seed_cell={'positive':10,'negative':10},limitations=['synthetic task only','FIFO and LIFO share state-merging semantics','no learned model or FAUSTUS reproduction','wall clock uncontrolled']),indent=2)+'\n');print(json.dumps([x for x in summ if x['nodes']==80 and x['out_degree']==6],indent=2))
if __name__=='__main__':main()
