#!/usr/bin/env python3
"""Independent R12 geometry, sentence-span and path audit."""
import argparse,json
from pathlib import Path
V={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}
TR=("The {x} is exactly one grid step {d} from the {y}.","On this grid, the {x} occupies the cell immediately {d} of the {y}.","The {x} has a map coordinate one tile {d} from the {y}.","The location of the {x} is directly {d} of the {y}.","The {x} is the neighboring location {d} of the {y}.","The {x} lies at a point one unit {d} from the {y}.","The map places the {x} on the {d} side of the {y}.","The {x} is situated one square {d} relative to the {y}.")
VA=("Coordinates place the {x} one unit {d} from the {y}.","The {x} is on the {d}-adjacent cell from the {y}.","The {x} is found one step toward the {d} from the {y}.","The {x} lies to the {d} side of the {y} on the map.")
TE=("The {x} is located one cell {d} from the {y}.","The {x} is positioned one grid unit to the {d} of the {y}.","The {x}'s grid position is immediately {d} relative to the {y}.","The {x} occupies the {d} neighboring cell adjacent to the {y}.")
def route(c,a,b):
 from collections import deque
 q=deque([a]);prev={a:None}
 while q:
  x=q.popleft()
  if x==b:
   out=[]
   while prev[x] is not None:y,d=prev[x];out.append(d);x=y
   return list(reversed(out))
  for d,(dx,dy) in V.items():
   p=c[x];t=(p[0]+dx,p[1]+dy)
   nxt=next((n for n,pos in c.items() if tuple(pos)==t),None)
   if nxt is not None and nxt not in prev:prev[nxt]=(x,d);q.append(nxt)
 raise ValueError('disconnected')
def story(s,split,seed,sid):
 e=[];c=s['coordinates'];ns=set(c)
 if (s['split'],s['seed'],s['story_id'])!=(split,seed,sid):e.append('metadata')
 if not 5<=len(ns)<=7 or len({tuple(x) for x in c.values()})!=len(c):e.append('coordinate_count')
 edges={(a,b) for a,pa in c.items() for b,pb in c.items() if a<b and abs(pa[0]-pb[0])+abs(pa[1]-pb[1])==1}
 if len(edges)!=len(ns)-1:e.append('not_tree')
 family=None if split=='train' else (VA if split=='validation' else TE)
 seen=set()
 for f in s['facts']:
  a,b,d=f['subject'],f['object'],f['direction']
  key=(a,b,f.get('template_id'))
  if a not in ns or b not in ns or d not in V or key in seen:e.append('fact_identity');continue
  seen.add(key)
  pa,pb=c[a],c[b]
  if (pa[0]-pb[0],pa[1]-pb[1])!=V[d]:e.append('fact_direction')
  tid=f['template_id']
  if split=='train':
   if tid==-1:expected=f'The {a} is {d} of the {b}.'
   elif tid in range(8):expected=TR[tid].format(x=a,d=d,y=b)
   else:e.append('train_template');continue
   if f['training_group']!=('B_and_C' if tid==-1 else 'C_only'):e.append('training_group')
  else:
   if tid!=sid%4:e.append('validation_template')
   expected=family[sid%4].format(x=a,d=d,y=b)
  if f['text']!=expected:e.append('surface')
  xs,xe=f['subject_span'];ys,ye=f['object_span'];cs,ce=f['cue_span'];t=f['text']
  if (t[xs:xe],t[ys:ye],t[cs:ce])!=(a,b,t[cs:ce]):e.append('span_identity')
  if not (0<=xs<xe<=cs<ce<=ys<ye<=len(t)):e.append('span_order')
  if d not in t[cs:ce]:e.append('direction_outside_cue_span')
 if len({(a,b) for a,b,_ in seen})!=2*len(edges):e.append('edge_coverage')
 expected_facts=(len(ns)-1)*2*(9 if split=='train' else 1)
 if len(s['facts'])!=expected_facts:e.append('fact_count')
 qseen=set()
 for q in s['queries']:
  a,b=q['source'],q['target']
  if a not in ns or b not in ns or a==b or (a,b) in qseen:e.append('query_identity');continue
  qseen.add((a,b))
  if q['gold']!=route(c,a,b):e.append('query_gold')
 if len(qseen)!=len(ns)*(len(ns)-1):e.append('query_coverage')
 return e
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);a=p.parse_args();errs=[];tot={}
 for split,seed,count in [('train',2026120410,200),('validation',2026120411,400)]:
  rows=[json.loads(x) for x in (a.run/f'{split}.jsonl').read_text().splitlines()]
  if len(rows)!=count:errs.append(split+'_count')
  for i,r in enumerate(rows):errs.extend(f'{split}:{i}:{x}' for x in story(r,split,seed,i))
  tot[split]={'stories':len(rows),'facts':sum(len(x['facts']) for x in rows),'queries':sum(len(x['queries']) for x in rows)}
 test=(a.run/'test.jsonl').exists()
 if test:errs.append('unexpected_test_file')
 out={'status':'PASS' if not errs else 'FAIL','error_count':len(errs),'errors':errs[:100],'totals':tot,'test_member_present':test}
 (a.run/'mechanics_verification.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True));raise SystemExit(bool(errs))
if __name__=='__main__':main()
