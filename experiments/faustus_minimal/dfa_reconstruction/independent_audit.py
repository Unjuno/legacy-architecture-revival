"""Independent R109 data and output audit; deliberately does not import pilot.py."""
import itertools,json,sys
from collections import deque
from pathlib import Path


def accepts(t,mask,w):
 s=0
 for ch in w:
  if ch not in ('a','b'): raise ValueError('unknown alphabet')
  s=t[2*s+(ch=='b')]
 return bool((mask>>s)&1)

def canonical(t):
 order=[0]; seen={0}
 for s in order:
  for c in range(2):
   d=t[2*s+c]
   if d not in seen:seen.add(d);order.append(d)
 if len(order)!=3:return False
 remap={old:new for new,old in enumerate(order)}
 return tuple(remap[t[2*old+c]] for old in order for c in range(2))==tuple(t)

def equivalent(x,y):
 tx,ax=x;ty,ay=y; todo=deque([(0,0)]);seen={(0,0)}
 while todo:
  i,j=todo.popleft()
  if ((ax>>i)&1)!=((ay>>j)&1):return False
  for c in (0,1):
   p,q=tx[2*i+c],ty[2*j+c]
   if (p,q) not in seen:seen.add((p,q));todo.append((p,q))
 return True

def minimal(t,mask):
 # For each state pair, search all binary words through the finite product graph for a distinguishing suffix.
 for i in range(3):
  for j in range(i+1,3):
   q=deque([(i,j)]);seen={(i,j)};dist=False
   while q:
    u,v=q.popleft()
    if ((mask>>u)&1)!=((mask>>v)&1):dist=True;break
    for c in (0,1):
     z=(t[2*u+c],t[2*v+c])
     if z not in seen:seen.add(z);q.append(z)
   if not dist:return False
 return True

def main(data_path,metrics_path):
 data=json.loads(Path(data_path).read_text()); metrics=json.loads(Path(metrics_path).read_text()); words=[''.join(p) for n in range(6) for p in itertools.product('ab',repeat=n)]
 all_targets=[]
 for split,rows in data['splits'].items():
  for r in rows:
   t=tuple(r['target']['transitions']);a=r['target']['accept_mask']; assert len(t)==6 and all(0<=v<3 for v in t) and 0<=a<8 and canonical(t) and minimal(t,a)
   assert all(accepts(t,a,words[i])==bool(y) for i,y in r['observations'])
   all_targets.append((t,a,split))
 assert len({(x,y) for x,y,_ in all_targets})==len(all_targets)==1028
 result={'data_unique_canonical_targets':len(all_targets),'data_observations':'PASS','independent_product_bfs':'PASS','baseline_outputs':'PASS','reported_metric_crosschecks':'PASS','seeds':{}}
 gold={r['structure_id']:(tuple(r['target']['transitions']),r['target']['accept_mask'],r['observations']) for r in data['splits']['test']}
 for b in metrics['enumeration']['rows']:
  gt,ga,_=gold[b['id']]; p=b['predicted']; assert p is not None
  t=tuple(p['transitions']);a=p['accept_mask']; ok=len(t)==6 and all(type(v)==int and 0<=v<3 for v in t) and type(a)==int and 0<=a<8 and canonical(t) and minimal(t,a)
  assert bool(b['valid'])==bool(ok) and bool(b['equiv'])==equivalent((t,a),(gt,ga)) and bool(b['exact'])==(t==gt and a==ga)
 for seed,block in metrics['seeds'].items():
  valid=eq=exact=fit=0
  for r in block['rows']:
   t=tuple(r['predicted']['transitions']);a=r['predicted']['accept_mask'];gt,ga,obs=gold[r['id']]
   ok=len(t)==6 and all(type(v)==int and 0<=v<3 for v in t) and type(a)==int and 0<=a<8 and canonical(t) and minimal(t,a)
   valid+=ok;eq+=equivalent((t,a),(gt,ga));exact+=(t==gt and a==ga);fit+=all(accepts(t,a,words[i])==bool(y) for i,y in obs)
   assert bool(r['valid'])==bool(ok) and bool(r['equivalent'])==equivalent((t,a),(gt,ga)) and bool(r['exact'])==(t==gt and a==ga) and bool(r['obs_fit'])==all(accepts(t,a,words[i])==bool(y) for i,y in obs)
  result['seeds'][seed]={'valid':valid,'equivalent':eq,'exact':exact,'observed_fit':fit,'n':len(block['rows'])}
 print(json.dumps(result,indent=2))
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
