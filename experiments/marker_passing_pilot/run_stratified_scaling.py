#!/usr/bin/env python3
"""Balanced synthetic fixed-pattern path scaling diagnostic; not FAUSTUS."""
import argparse,json,platform,random,statistics,time
from pathlib import Path

def exact(edges,s,t,pat):
 def rec(u,i):
  if i==len(pat):return u==t
  return any(r==pat[i] and rec(v,i+1) for v,r in edges[u])
 return rec(s,0)
def propagate(edges,s,t,pat):
 todo=[(s,0)];seen={(s,0)};checks=0;popped=0
 while todo:
  u,i=todo.pop();popped+=1
  if i==len(pat) and u==t:return True,checks,popped
  if i==len(pat):continue
  for v,r in edges[u]:
   checks+=1
   st=(v,i+1)
   if r==pat[i] and st not in seen:seen.add(st);todo.append(st)
 return False,checks,popped

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[41,53,67]);a=ap.parse_args();rows=[]
 for seed in a.seeds:
  for n in (80,160):
   for d in (2,6):
    for length in (2,4,6):
     rng=random.Random(seed*100000+n*100+d*10+length);pat=tuple((i*3+1)%4 for i in range(length));e={u:[(rng.randrange(n),rng.randrange(4)) for _ in range(d)] for u in range(n)}
     qs=[]
     for cls in (True,False):
      for qi in range(20):
       if cls:
        nodes=[rng.randrange(n) for _ in range(length+1)]
        for i,r in enumerate(pat):e[nodes[i]].append((nodes[i+1],r))
        s,t=nodes[0],nodes[-1]
        if not exact(e,s,t,pat):raise AssertionError('inserted witness missing')
       else:
        for _ in range(50000):
         s,t=rng.randrange(n),rng.randrange(n)
         if not exact(e,s,t,pat):break
        else:raise RuntimeError('negative sampling exhausted')
       qs.append((s,t,cls))
     rng.shuffle(qs)
     for qi,(s,t,gold) in enumerate(qs):
      if exact(e,s,t,pat)!=gold:raise AssertionError('class/gold mismatch')
      t0=time.perf_counter_ns();pred,checks,popped=propagate(e,s,t,pat);dt=time.perf_counter_ns()-t0
      rows.append(dict(seed=seed,nodes=n,out_degree=d,path_length=length,query_id=qi,source=s,target=t,pattern=list(pat),gold=gold,predicted=pred,correct=gold==pred,edge_checks=checks,states_popped=popped,latency_ns=dt))
 out=Path(a.out);out.mkdir(parents=True,exist_ok=False);summary=[]
 for n in (80,160):
  for d in (2,6):
   for length in (2,4,6):
    x=[r for r in rows if (r['nodes'],r['out_degree'],r['path_length'])==(n,d,length)]
    entry={'nodes':n,'out_degree':d,'path_length':length,'n':len(x),'positive_n':sum(r['gold'] for r in x),'negative_n':sum(not r['gold'] for r in x),'accuracy':sum(r['correct'] for r in x)/len(x),'median_edge_checks':statistics.median(r['edge_checks'] for r in x),'median_states_popped':statistics.median(r['states_popped'] for r in x),'median_latency_ns':statistics.median(r['latency_ns'] for r in x)};summary.append(entry)
 (out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'manifest.json').write_text(json.dumps({'status':'SYNTHETIC_STRATIFIED_DIAGNOSTIC_NOT_CONFIRMATORY','python':platform.python_version(),'seeds':a.seeds,'grid':{'nodes':[80,160],'out_degree':[2,6],'path_lengths':[2,4,6]},'per_cell_per_seed':{'positive':20,'negative':20},'pattern_rule':'relation ids cycle by (position*3+1) mod 4','negative_labeling':'sampled only after exact recursive non-reachability check','limitations':['not FAUSTUS reproduction','synthetic graph only','same task mechanism and recursive oracle; not an architecture baseline','fixed relation patterns per path length','uncontrolled wall-clock timing']},indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
