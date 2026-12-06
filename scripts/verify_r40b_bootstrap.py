#!/usr/bin/env python3
"""Independent recomputation of the R40b paired story-cluster bootstrap draws."""
import argparse,hashlib,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DEFAULT=ROOT/'results/r40b_h2_test_confirmation_20261206_r1';SEEDS=(4101,4102,4103);DRAWS=10000;RNG_SEED=401041
def load(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x]
def draws(pairs,kind):
 n=len(pairs);rng=random.Random(RNG_SEED);out=[]
 for _ in range(DRAWS):
  sample=[pairs[rng.randrange(n)] for __ in range(n)]
  if kind=='quality':out.append(sum(x[0] for x in sample)/n*100)
  else:out.append(sum(x[1] for x in sample)/sum(x[2] for x in sample))
 out.sort();return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=DEFAULT);a=ap.parse_args();dest=a.output/'bootstrap_audit.json'
 if dest.exists():raise SystemExit('preserve existing R40b bootstrap audit')
 analysis=json.loads((a.output/'analysis.json').read_text());d={(r['story_id'],r['line_id']):r for r in load(a.output/'predictions_D.jsonl')};errors=[];checked={}
 for seed in SEEDS:
  name=f'C_seed{seed}';c={(r['story_id'],r['line_id']):r for r in load(a.output/f'predictions_{name}.jsonl')};pairs=[]
  for story in sorted({k[0] for k in d if k in c}):
   keys=[k for k in d if k[0]==story and k in c]
   if not keys:continue
   dd=sum(int(d[k]['correct']) for k in keys)/len(keys);cc=sum(int(c[k]['correct']) for k in keys)/len(keys)
   dt=sum(int(d[k]['latency_ns']) for k in keys)/len(keys);ct=sum(int(c[k]['latency_ns']) for k in keys)/len(keys);pairs.append((dd-cc,dt,ct))
  q=draws(pairs,'quality');s=draws(pairs,'speed');saved=analysis['per_seed'][str(seed)]
  for label,actual,key in (('quality',q,'quality_ci95_pp'),('speed',s,'speedup_ci95')):
   report=saved[key]
   if len(report['draw_values'])!=DRAWS or report['draw_values']!=actual:errors.append(f'draw_mismatch:{seed}:{label}')
   if report['lower']!=actual[int(.025*DRAWS)] or report['upper']!=actual[int(.975*DRAWS)]:errors.append(f'interval_mismatch:{seed}:{label}')
  checked[str(seed)]={'clusters':len(pairs),'quality_draws':len(q),'speed_draws':len(s)}
 out={'study_id':'R40b','status':'PASS' if not errors else 'FAIL','errors':errors,'per_seed':checked,'analysis_sha256':hashlib.sha256((a.output/'analysis.json').read_bytes()).hexdigest()};dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R40b','status':out['status'],'errors':len(errors)},sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
