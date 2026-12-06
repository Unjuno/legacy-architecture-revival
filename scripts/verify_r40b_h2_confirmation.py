#!/usr/bin/env python3
"""Independent replay of R40b test predictions and source/artifact identity."""
import argparse,hashlib,json,pickle,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts import verify_r40_babi_task03 as v
ORIGINAL=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1';OUT=ROOT/'results/r40b_h2_test_confirmation_20261206_r1';SEEDS=(4101,4102,4103)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(Path(p).read_bytes())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT);a=ap.parse_args();errs=[]
 if (a.output/'replay.json').exists():raise SystemExit('preserve existing replay; do not overwrite')
 m=json.loads((a.output/'input_manifest.json').read_text());raw=(a.output/'test_source.txt').read_bytes()
 if m.get('member_sha256')!=sha(raw) or m.get('decoded_or_parsed') is not False:errs.append('test_source_identity')
 profile=json.loads((a.output/'profile.json').read_text())
 stories,source_errors=v.scan(raw.decode('utf-8'))
 if source_errors:errs.append(f'source_parse_errors:{len(source_errors)}')
 drows=[json.loads(x) for x in (a.output/'predictions_D.jsonl').read_text().splitlines() if x]
 methods={'D':drows}
 for seed in SEEDS:methods[f'C_seed{seed}']=[json.loads(x) for x in (a.output/f'predictions_C_seed{seed}.jsonl').read_text().splitlines() if x]
 storymap={s.story_id:s for s in stories};expected={(s.story_id,q.line_id,q.answer) for s in stories for q in s.queries};summary={}
 dparser=v.IndependentSpacy().parse
 models={f'C_seed{s}':pickle.loads((ORIGINAL/f'C_seed{s}.pkl').read_bytes()) for s in SEEDS}
 for method,rows in methods.items():
  observed={(r.get('story_id'),r.get('line_id'),r.get('gold')) for r in rows}
  if len(rows)!=len(expected) or observed!=expected:errs.append(f'row_coverage:{method}')
  predmap={(r['story_id'],r['line_id']):r for r in rows};correct=0
  for st in stories:
   for q in st.queries:
    rec=predmap.get((st.story_id,q.line_id))
    if rec is None:continue
    events=[]
    if method=='D':parser=dparser
    else:parser=models[method].parse
    for line,text in st.facts:
     if line>=q.line_id:continue
     ev=parser(text,line)
     if ev is not None:events.append(ev)
    pred=v.q_run(events,q)
    if pred!=rec.get('predicted') or (pred==q.answer)!=rec.get('correct'):errs.append(f'prediction_mismatch:{method}:{st.story_id}:{q.line_id}')
    correct+=int(pred==q.answer)
  acc=correct/len(expected) if expected else None
  if acc is None or abs(float(profile['route_results'][method]['metrics']['accuracy'])-acc)>1e-12:errs.append(f'accuracy_recompute:{method}')
  lat=sorted(int(r['latency_ns']) for r in rows)
  p50=lat[min(len(lat)-1,max(0,int(round(.5*(len(lat)-1)))))] if lat else None
  p95=lat[min(len(lat)-1,max(0,int(round(.95*(len(lat)-1)))))] if lat else None
  throughput=(1e9*len(lat)/sum(lat)) if lat and sum(lat)>0 else None
  prof=profile['route_results'][method]['metrics']
  if not lat or min(lat)<=0 or prof.get('latency_p50_ns')!=p50 or prof.get('latency_p95_ns')!=p95 or abs(float(prof.get('throughput_per_second',-1))-throughput)>1e-9:errs.append(f'timing_recompute:{method}')
  expected_spacy=(method=='D')
  runtime=profile['route_results'][method].get('runtime_modules',{})
  if runtime.get('spacy') is not expected_spacy or runtime.get('torch') or runtime.get('transformers'):errs.append(f'runtime_module_audit:{method}')
  summary[method]={'rows':len(rows),'correct':correct,'accuracy':acc,'latency_p50_ns':p50,'latency_p95_ns':p95,'throughput_per_second':throughput,'prediction_file_sha256':file_sha(a.output/f'predictions_{method}.jsonl')}
 if profile.get('member_sha256')!=m.get('member_sha256'):errs.append('profile_input_identity')
 for method,obj in methods.items():
  wr=profile['route_results'][method]
  if wr.get('predictions')!=len(obj) or wr.get('predictions_sha256')!=summary[method]['prediction_file_sha256']:errs.append(f'profile_prediction_identity:{method}')
 out={'study_id':'R40b','status':'PASS' if not errs else 'FAIL','errors':errs[:100],'error_count':len(errs),'split':'test','stories':len(stories),'expected_route_predictions':len(expected),'per_route':summary,'input_manifest_sha256':file_sha(a.output/'input_manifest.json'),'profile_sha256':file_sha(a.output/'profile.json')}
 (a.output/'replay.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R40b','status':out['status'],'errors':len(errs),'stories':len(stories)},sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
