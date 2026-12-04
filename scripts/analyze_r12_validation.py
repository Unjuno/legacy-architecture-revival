#!/usr/bin/env python3
"""Registered R12 validation-only story-cluster bootstrap (not test confirmation)."""
import argparse,json,random
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);a=p.parse_args();rows=[json.loads(x) for x in (a.run/'validation_queries.jsonl').read_text().splitlines()]
 methods=('CLS','SPAN');seeds=(17,23,41);stories=sorted({r['story_id'] for r in rows if r['method']=='CLS'});cells={(m,s,t):[0,0] for m in methods for s in seeds for t in stories}
 for r in rows:
  if r['method'] in methods:q=cells[(r['method'],r['seed'],r['story_id'])];q[0]+=int(r['correct']);q[1]+=1
 rng=random.Random(2026120413);ds=[]
 for _ in range(10000):
  draw=[rng.choice(stories) for _ in stories];acc={}
  for m in methods:
   good=total=0
   for sd in seeds:
    for story in draw:c,n=cells[(m,sd,story)];good+=c;total+=n
   acc[m]=good/total
  ds.append(acc['SPAN']-acc['CLS'])
 ds.sort();q=lambda x:ds[min(len(ds)-1,int(x*len(ds)))];accs={}
 for m in methods:
  c=sum(cells[(m,s,t)][0] for s in seeds for t in stories);n=sum(cells[(m,s,t)][1] for s in seeds for t in stories);accs[m]=c/n
 out={'analysis':'validation-only, conditional on the three fitted seeds; not confirmatory H1','bootstrap':'10,000 story-cluster resamples, pooling all questions per sampled story','rng_seed':2026120413,'story_count':len(stories),'seed_count':len(seeds),'accuracy':accs,'SPAN_minus_CLS':accs['SPAN']-accs['CLS'],'ci95_percentile':[q(.025),q(.975)],'candidate_gate_SPAN_ge_0_85':accs['SPAN']>=.85,'test_generated_or_accessed':False}
 (a.run/'analysis.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
