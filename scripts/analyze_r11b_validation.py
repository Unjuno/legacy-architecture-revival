#!/usr/bin/env python3
"""Frozen validation-only story-cluster bootstrap for R11b B/C contrast."""
import argparse,json,random
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);a=p.parse_args()
 rows=[json.loads(x) for x in (a.run/'validation_queries.jsonl').read_text().splitlines()]
 methods=('B_B','B_C');seeds=(17,23,41); stories=sorted({r['story_id'] for r in rows if r['method']=='B_B'})
 # Per-story counts retain all queries and all three model seeds; resampling unit is story.
 cell={(m,s,st):[0,0] for m in methods for s in seeds for st in stories}
 for r in rows:
  if r['method'] in methods:
   q=cell[(r['method'],r['seed'],r['story_id'])];q[0]+=int(r['correct']);q[1]+=1
 rng=random.Random(2026120404);diffs=[]
 for _ in range(10000):
  draw=[rng.choice(stories) for _ in stories];vals={}
  for m in methods:
   good=total=0
   for s in seeds:
    for st in draw:
     c,n=cell[(m,s,st)];good+=c;total+=n
   vals[m]=good/total
  diffs.append(vals['B_C']-vals['B_B'])
 diffs.sort();q=lambda x:diffs[min(len(diffs)-1,int(x*len(diffs)))]
 point=sum(cell[('B_C',s,st)][0] for s in seeds for st in stories)/sum(cell[('B_C',s,st)][1] for s in seeds for st in stories)-sum(cell[('B_B',s,st)][0] for s in seeds for st in stories)/sum(cell[('B_B',s,st)][1] for s in seeds for st in stories)
 out={'analysis':'validation-only; no model selection, test access, or threshold change','bootstrap':'10,000 story-cluster resamples; query counts pooled within sampled stories; fixed 3 seeds; Python random.Random','rng_seed':2026120404,'stories':len(stories),'seeds':list(seeds),'B_accuracy':sum(cell[('B_B',s,st)][0] for s in seeds for st in stories)/sum(cell[('B_B',s,st)][1] for s in seeds for st in stories),'C_accuracy':sum(cell[('B_C',s,st)][0] for s in seeds for st in stories)/sum(cell[('B_C',s,st)][1] for s in seeds for st in stories),'C_minus_B':point,'ci95_percentile':[q(.025),q(.975)],'candidate_gate_C_ge_0_85':False,'test_generated_or_accessed':False,'scope':'Validation diagnostic conditional on the three fitted seeds; not confirmatory H1.'}
 (a.run/'analysis.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
