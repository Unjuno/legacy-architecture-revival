#!/usr/bin/env python3
"""Preregistered paired story-bootstrap and separate H2 decision for R40b."""
import argparse,hashlib,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/r40b_h2_test_confirmation_20261206_r1';SEEDS=(4101,4102,4103);DRAWS=10_000;RNG_SEED=401041
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_rows(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x]
def bootstrap(data,fn):
 n=len(data)
 if n<2:return {'lower':None,'upper':None,'draws':DRAWS,'clusters':n,'seed':RNG_SEED}
 rng=random.Random(RNG_SEED);vals=[]
 for _ in range(DRAWS): vals.append(fn([data[rng.randrange(n)] for __ in range(n)]))
 vals.sort();return {'lower':vals[int(.025*DRAWS)],'upper':vals[int(.975*DRAWS)],'draw_values':vals,'draws':DRAWS,'clusters':n,'seed':RNG_SEED}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT);a=ap.parse_args();dest=a.output/'analysis.json'
 if dest.exists():raise SystemExit('preserve existing R40b analysis')
 profile=json.loads((a.output/'profile.json').read_text());replay=json.loads((a.output/'replay.json').read_text());errs=[]
 if profile.get('status')!='CONFIRMATION_SCORED' or profile.get('split')!='test' or replay.get('status')!='PASS':errs.append('run_or_replay_gate')
 d={ (r['story_id'],r['line_id']):r for r in load_rows(a.output/'predictions_D.jsonl') }
 per_seed={};family=[]
 for seed in SEEDS:
  label=f'C_seed{seed}';rows=load_rows(a.output/f'predictions_{label}.jsonl');c={(r['story_id'],r['line_id']):r for r in rows}
  if set(c)!=set(d):errs.append(f'route_coverage:{label}')
  stories=sorted({k[0] for k in d if k in c});pairs=[]
  for story in stories:
   keys=[k for k in d if k[0]==story and k in c]
   if not keys:continue
   # D minus C is the quality-loss direction; latency speedup is D/C.
   dd=sum(int(d[k]['correct']) for k in keys)/len(keys);cc=sum(int(c[k]['correct']) for k in keys)/len(keys)
   dt=sum(int(d[k]['latency_ns']) for k in keys)/len(keys);ct=sum(int(c[k]['latency_ns']) for k in keys)/len(keys)
   pairs.append((dd-cc,dt,ct))
  qci=bootstrap(pairs,lambda xs:sum(x[0] for x in xs)/len(xs)*100)
  sci=bootstrap(pairs,lambda xs:sum(x[1] for x in xs)/sum(x[2] for x in xs))
  dr=profile['route_results']['D'];cr=profile['route_results'][label]
  quality=dr['metrics']['accuracy']>=.95 and qci['upper'] is not None and qci['upper']<=1.0
  speed=sci['lower'] is not None and sci['lower']>=2.0
  resources=cr['model_bytes']<=dr['model_bytes'] and cr['process_peak_rss_bytes']<=dr['process_peak_rss_bytes']
  no_large_runtime=all(not cr['runtime_modules'].get(k,False) for k in ('spacy','torch','transformers'))
  if not resources or not no_large_runtime or dr['metrics']['accuracy']<.95:status='FAIL'
  elif quality and speed and replay['status']=='PASS':status='PASS'
  elif qci['lower'] is not None and qci['lower']>1.0 or sci['upper'] is not None and sci['upper']<2.0:status='FAIL'
  else:status='UNCERTAIN'
  per_seed[str(seed)]={'status':status,'quality':quality,'quality_loss_D_minus_C_pp':sum(x[0] for x in pairs)/len(pairs)*100 if pairs else None,'quality_ci95_pp':qci,'speedup_D_over_C':sum(x[1] for x in pairs)/sum(x[2] for x in pairs) if pairs else None,'speedup_ci95':sci,'speed':speed,'resources':resources,'model_bytes':{'D':dr['model_bytes'],'C':cr['model_bytes']},'peak_rss_bytes':{'D':dr['process_peak_rss_bytes'],'C':cr['process_peak_rss_bytes']},'runtime_modules_C':cr['runtime_modules'],'attention_and_spacy_free':no_large_runtime,'clusters':len(pairs)}
  family.append(status)
 family_status='FAIL' if any(x=='FAIL' for x in family) else ('PASS' if family and all(x=='PASS' for x in family) else 'UNCERTAIN')
 out={'study_id':'R40b','status':'PASS' if not errs else 'FAIL','H2':'NOT_RUN' if errs else family_status,'errors':errs,'split':'test','draws':DRAWS,'bootstrap_seed':RNG_SEED,'quality_loss_direction':'teacher D accuracy minus student C accuracy; upper 95% CI ≤1 percentage point','latency_ratio_direction':'teacher D per-query latency divided by student C per-query latency; lower 95% CI ≥2','per_seed':per_seed,'profile_sha256':sha(a.output/'profile.json'),'replay_sha256':sha(a.output/'replay.json')}
 dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R40b','status':out['status'],'H2':out['H2'],'errors':len(errs)},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
