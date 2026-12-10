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
 input_manifest=json.loads((data_root/'input_manifest.json').read_text())
 label_manifest=json.loads((data_root/'label_manifest.json').read_text())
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
  pdir=data_root/f'program_{ps}'
  input_entry=next((x for x in input_manifest['splits']
                    if int(x['program_seed'])==ps and x['split']=='development'),None)
  label_entry=next((x for x in label_manifest['splits']
                    if int(x['program_seed'])==ps and x['split']=='development'),None)
  program_entry=next((x for x in input_manifest['programs'] if int(x['seed'])==ps),None)
  if input_entry is None or label_entry is None or program_entry is None:
   errors.append(f'{ps} source manifest entry missing');continue
  source_paths=[(input_entry['inputs'],input_entry['inputs_sha256']),
                (input_entry['audit'],input_entry['audit_sha256']),
                (program_entry['path'],program_entry['sha256'])]
  source_paths.extend((item['path'],item['sha256']) for item in label_entry['files'].values())
  for rel,expected_sha in source_paths:
   source_path=data_root/rel
   if not source_path.is_file() or sha(source_path)!=expected_sha:
    errors.append(f'{ps} source artifact hash mismatch: {rel}')
  request_rows=list(rows(data_root/label_entry['files']['requests']['path']))
  target_rows=list(rows(data_root/label_entry['files']['targets']['path']))
  stratum_rows=list(rows(data_root/label_entry['files']['query_audit']['path']))
  expected_requests={r['graph_id']:r for r in request_rows}
  expected_targets={r['graph_id']:{q['query_id']:q['answer'] for q in r['targets']}
                    for r in target_rows}
  expected_strata={r['graph_id']:{q['query_id']:list(q['stratum']) for q in r['strata']}
                   for r in stratum_rows}
  if (len(request_rows)!=800 or len(target_rows)!=800 or len(stratum_rows)!=800
      or len(expected_requests)!=800 or len(expected_targets)!=800 or len(expected_strata)!=800):
   errors.append(f'{ps} development source graph row/ID coverage mismatch')
  if set(expected_requests)!=set(expected_targets) or set(expected_requests)!=set(expected_strata):
   errors.append(f'{ps} development input/target/audit inventory mismatch')
  pred_by_id={}
  for graph in preds:
   gid=graph.get('graph_id')
   if gid in pred_by_id:errors.append(f'{ps}/{seed} duplicate prediction graph {gid}')
   pred_by_id[gid]=graph
  if set(pred_by_id)!=set(expected_requests):errors.append(f'{ps}/{seed} prediction graph inventory mismatch')
  for gid,graph in pred_by_id.items():
   if gid not in expected_requests or gid not in expected_targets or gid not in expected_strata:continue
   vals=graph.get('predictions',[]);cell_map={};got={}
   for q in vals:
    qid=q.get('query_id')
    if qid in got:errors.append(f'{ps}/{seed}/{gid} duplicate query {qid}')
    got[qid]=q
   if set(got)!=set(expected_targets[gid]) or set(got)!=set(expected_strata[gid]):
    errors.append(f'{ps}/{seed}/{gid} query inventory mismatch')
   expected_queries={q['query_id']:q for q in expected_requests[gid]['queries']}
   if len(expected_queries)!=20 or len(expected_targets[gid])!=20 or len(expected_strata[gid])!=20:
    errors.append(f'{ps}/{gid} development source query row/ID coverage mismatch')
   for qid,q in got.items():
    if qid not in expected_queries or qid not in expected_targets[gid] or qid not in expected_strata[gid]:
     continue
    base=expected_queries[qid]
    if (q.get('source')!=base['source'] or q.get('relation')!=base['relation']
            or q.get('target')!=base['target']):errors.append(f'{ps}/{seed}/{gid}/{qid} input identity mismatch')
    if type(q.get('answer')) is not bool or q['answer']!=expected_targets[gid][qid]:
     errors.append(f'{ps}/{seed}/{gid}/{qid} answer differs from audited target')
    if q.get('stratum')!=expected_strata[gid][qid]:errors.append(f'{ps}/{seed}/{gid}/{qid} stratum mismatch')
    logit=float(q['logit'])
    if not np.isfinite(logit):errors.append(f'{ps}/{seed}/{gid}/{qid} non-finite logit')
    if type(q.get('prediction')) is not bool or bool(logit>=0)!=q['prediction']:
     errors.append(f'{ps}/{seed}/{gid}/{qid} threshold/prediction mismatch')
    cell=tuple(map(int,expected_strata[gid][qid]))
    if cell in bycell:cell_map.setdefault(cell,[]).append(q['prediction']==expected_targets[gid][qid])
    else:errors.append('unexpected stratum')
   for cell in STRATA:
    if len(cell_map.get(cell,[]))!=2:errors.append(f'{ps}/{seed}/{gid}/{cell} query count mismatch')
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
   stored_rate=float(stored['exact_query_accuracy']);stored_lower=float(stored['simultaneous_lower_95'])
   if (not np.isfinite([stored_rate,stored_lower]).all()
       or not 0.0<=stored_rate<=1.0 or not 0.0<=stored_lower<=1.0):
    errors.append(f'{ps}/{seed}/{cell} non-finite or out-of-range stored cell metric')
   elif abs(stored_rate-rate)>1e-12 or abs(stored_lower-lower)>1e-12:
    errors.append(f'{ps}/{seed}/{cell} bootstrap replay mismatch')
  table=rec['probe_rows']
  if len(table)!=64:errors.append(f'{ps}/{seed} probe pair count mismatch')
  program=json.loads((data_root/program_entry['path']).read_text())
  bodymap={tuple(map(int,r['body'])):int(r['head']) for r in program['rules']}
  correct=0
  for i,row in enumerate(table):
   a,b=divmod(i,8)
   logits=list(map(float,row['logits']))
   if len(logits)!=4 or not np.isfinite(logits).all():errors.append('probe logits length/non-finite')
   bits=[int(x>=0) for x in logits]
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
