#!/usr/bin/env python3
"""Independent replay of frozen pilot-002 development logits and table outputs."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from experiments.r101_teacher_pilot002.source_guard import verify_frozen_source

MODEL_SEEDS=(52001,52003,52007)
STRATA=tuple((h,d) for h,mx in zip(range(4,8),(1,2,3,4)) for d in range(1,mx+1))

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def rows(path):
 with Path(path).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)

def replay(data_root:Path,models:Path,score_dir:Path, out:Path):
 verify_frozen_source(data_root)
 report=json.loads((score_dir/'development_score.json').read_text());rng=np.random.Generator(np.random.PCG64(101902));errors=[];summ=[]
 if report.get('input_manifest_sha256')!=sha(data_root/'input_manifest.json') or report.get('label_manifest_sha256')!=sha(data_root/'label_manifest.json'):
  errors.append('score data manifest hash mismatch')
 if report.get('training_report_sha256')!=sha(models/'training_report.json'):
  errors.append('score training report hash mismatch')
 if report.get('bootstrap_draws')!=20000 or report.get('bootstrap_seed')!=101902:errors.append('bootstrap metadata mismatch')
 expected_order=[]
 for ps in (404,505,606):
  for seed in MODEL_SEEDS:expected_order.append((ps,seed))
 if [(int(x['program_seed']),int(x['model_seed'])) for x in report['cells']]!=expected_order:errors.append('model order mismatch')
 for rec in report['cells']:
  ps,seed=int(rec['program_seed']),int(rec['model_seed'])
  pred_path=score_dir/rec['development_logits_path']
  if sha(pred_path)!=rec['development_logits_sha256']:errors.append(f'{ps}/{seed} prediction hash mismatch')
  preds=list(rows(pred_path));bycell={c:[] for c in STRATA}
  for graph in preds:
   vals=graph['predictions'];cell_map={}
   for q in vals:
    cell=tuple(map(int,q['stratum']))
    if cell not in bycell:errors.append('unexpected stratum');continue
    if bool(float(q['logit'])>=0)!=bool(q['prediction']):errors.append('threshold mismatch')
    cell_map.setdefault(cell,[]).append(bool(q['prediction'])==bool(q['answer']))
   for cell in STRATA:
    if len(cell_map.get(cell,[]))!=2:errors.append(f'{ps}/{seed}/{cell} query count mismatch')
    bycell[cell].append(sum(cell_map.get(cell,[]))/2.0)
  if len(preds)!=800:errors.append(f'{ps}/{seed} graph count mismatch')
  if len(rec['development_cells'])!=10:errors.append('cell metric count mismatch')
  for cell,stored in zip(STRATA,rec['development_cells']):
   v=np.asarray(bycell[cell],dtype=np.float64);rate=float(v.mean())
   probs=np.asarray([np.mean(v==0),np.mean(v==0.5),np.mean(v==1)],dtype=float)
   counts=rng.multinomial(n=len(v),pvals=probs,size=20000)
   draws=(0.5*counts[:,1]+counts[:,2])/len(v)
   lower=float(np.quantile(draws,0.05/90,method='linear'))
   if stored['head']!=cell[0] or stored['depth']!=cell[1] or stored['clusters']!=len(v):errors.append('cell identity mismatch')
   if abs(float(stored['exact_query_accuracy'])-rate)>1e-12 or abs(float(stored['simultaneous_lower_95'])-lower)>1e-12:
    errors.append(f'{ps}/{seed}/{cell} bootstrap replay mismatch')
  table=rec['probe_rows']
  if len(table)!=64:errors.append(f'{ps}/{seed} probe pair count mismatch')
  program=json.loads((data_root/f'program_{ps}'/'program.json').read_text())
  bodymap={tuple(map(int,r['body'])):int(r['head']) for r in program['rules']}
  correct=0
  for i,row in enumerate(table):
   a,b=divmod(i,8)
   logits=list(map(float,row['logits']));bits=[int(x>=0) for x in logits]
   want=[int(h==bodymap.get((a,b))) for h in range(4,8)]
   if row['pair']!=[a,b] or len(logits)!=4 or row['bits']!=bits:errors.append('probe order/threshold mismatch')
   if row['expected']!=want:errors.append('probe target differs from frozen program table')
   correct+=int(bits==want)
  if correct!=rec['table_correct_pairs'] or (correct==64)!=bool(rec['table_exact']):errors.append('table summary mismatch')
  summ.append({'program_seed':ps,'model_seed':seed,'clusters':len(preds),'cells_replayed':len(bycell),'probe_pairs':len(table),'correct_probe_pairs':correct})
 flat_cells=[c for m in report['cells'] for c in m['development_cells']]
 adequate=(len(flat_cells)==90 and all(float(c['simultaneous_lower_95'])>=0.99 for c in flat_cells)
           and len(report['cells'])==9 and all(bool(m['table_exact']) for m in report['cells']))
 expected_status='PASS_ADEQUACY' if adequate else 'FAIL_ADEQUACY'
 if report.get('screen_status')!=expected_status:errors.append('screen status does not match frozen gate')
 status='PASS' if not errors else 'FAIL'
 result={'status':status,'errors':errors,'models':summ,'development_score_sha256':sha(score_dir/'development_score.json')}
 out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':status,'errors':len(errors),'models':len(summ)}))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--models',required=True);ap.add_argument('--score',required=True);ap.add_argument('--out',required=True);a=ap.parse_args();replay(Path(a.data),Path(a.models),Path(a.score),Path(a.out))
