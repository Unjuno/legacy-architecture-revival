#!/usr/bin/env python3
"""Independent prediction, fold, quality and latency audit for R27 slot task."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,importlib.util,random
from collections import defaultdict
import numpy as np
SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d';BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
MODELS=('wfa_linear','mlp128')
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--run',required=True,type=pathlib.Path);ap.add_argument('--audit',required=True,type=pathlib.Path);a=ap.parse_args()
 raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h(raw)==SHA and blob==BLOB
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')));folds=json.loads(a.folds.read_text());assert len(rows)==2905
 root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('ind_parser',root/'scripts/verify_r27_zograscope_mechanics.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 ys=[]
 for r in rows:
  ast=mod.parse(r['mr'])
  for m in ast['matches']:
   for n in m['nodes']:
    for c in n['where']:c[1]='<R27_VALUE_SLOT>'
  ys.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
 idx={r['id']:i for i,r in enumerate(rows)};preds=[json.loads(x) for x in (a.run/'predictions.jsonl').read_text().splitlines()];by=defaultdict(dict)
 for x in preds:by[x['seed'],x['model']][x['row_id']]=x
 rng=random.Random(20261206);fold_aud=[];seed_metrics=[];all_ok=True;seed_groupdata={};all_quality=[];all_speed=[]
 for f in folds['seeds']:
  seed=f['seed'];tr=set(f['train_row_ids']);va=set(f['validation_row_ids']);all_ids=set(idx)
  train_i={idx[x] for x in tr};val_i={idx[x] for x in va};train_q={rows[i]['mr'] for i in train_i};val_q={rows[i]['mr'] for i in val_i};train_in={rows[i]['nl_bracketed'] for i in train_i};val_in={rows[i]['nl_bracketed'] for i in val_i};train_labels={ys[i] for i in train_i};val_labels={ys[i] for i in val_i}
  fold_good=tr.isdisjoint(va) and tr|va==all_ids and not(train_q&val_q) and not(train_in&val_in) and all(l in train_labels for l in val_labels)
  fold_aud.append({'seed':seed,'train_rows':len(tr),'validation_rows':len(va),'classes':len(val_labels),'query_group_overlap':len(train_q&val_q),'bracketed_input_overlap':len(train_in&val_in),'unsupported_labels':sum(l not in train_labels for l in val_labels),'partition_complete':tr|va==all_ids,'status':'PASS' if fold_good else 'FAIL'});all_ok &= fold_good
  bench={}
  for model in MODELS:
   p=a.run/f'{model}_seed{seed}.jsonl';bench[model]={json.loads(line)['row_id']:json.loads(line) for line in p.read_text().splitlines()}
  exact={}
  for model in MODELS:
   rec=by[seed,model];valid_recs=[rec[x] for x in f['validation_row_ids'] if x in rec];valid_ids=[x['row_id'] for x in valid_recs];bm=bench[model]
   pred_bad=sum(x['gold_skeleton_sha256']!=h(ys[idx[x['row_id']]].encode()) or x['predicted_skeleton_sha256']!=bm.get(x['row_id'],{}).get('predicted_skeleton_sha256') or x['predicted_label_id']!=bm.get(x['row_id'],{}).get('predicted_label_id') for x in valid_recs)
   acc=sum(x['gold_skeleton_sha256']==x['predicted_skeleton_sha256'] for x in valid_recs)/max(1,len(valid_recs));labs_present=sorted({ys[idx[x]] for x in valid_ids})
   macro=float(np.mean([np.mean([x['gold_skeleton_sha256']==x['predicted_skeleton_sha256'] for x in valid_recs if x['gold_skeleton_sha256']==h(l.encode())]) for l in labs_present]))
   good=len(valid_recs)==len(val_i) and pred_bad==0;all_ok &= good;exact[model]=acc
   seed_metrics.append({'seed':seed,'model':model,'n':len(valid_recs),'classes':len(labs_present),'micro_exact':acc,'macro_exact':macro,'prediction_records_checked':len(valid_recs),'prediction_or_benchmark_mismatches':pred_bad,'status':'PASS' if good else 'FAIL'})
  # Group-paired correctness and latency sufficient statistics, exact-query group is bootstrap unit.
  gd=defaultdict(lambda:{'delta':[],'wfa_ms':[],'mlp_ms':[]})
  for rid in f['validation_row_ids']:
   i=idx[rid];gh=h(rows[i]['mr'].encode());x=by[seed,'wfa_linear'][rid];y=by[seed,'mlp128'][rid]
   gd[gh]['delta'].append(int(x['gold_skeleton_sha256']==x['predicted_skeleton_sha256'])-int(y['gold_skeleton_sha256']==y['predicted_skeleton_sha256']))
   gd[gh]['wfa_ms'].append(float(bench['wfa_linear'][rid]['latency_ms']));gd[gh]['mlp_ms'].append(float(bench['mlp128'][rid]['latency_ms']))
  seed_groupdata[seed]=gd;keys=sorted(gd);qboot=[];sboot=[]
  group_speedup={k:float(np.median(gd[k]['mlp_ms'])/np.median(gd[k]['wfa_ms'])) for k in keys}
  for _ in range(10000):
   draw=[keys[rng.randrange(len(keys))] for _ in keys];ds=[v for k in draw for v in gd[k]['delta']]
   # Positive means the classical WFA implementation is faster than MLP.
   qboot.append(sum(ds)/len(ds));sboot.append(float(np.median([group_speedup[k] for k in draw])))
  qboot.sort();sboot.sort();all_quality.append({'seed':seed,'delta_wfa_minus_mlp':exact['wfa_linear']-exact['mlp128'],'ci95':[qboot[250],qboot[9749]],'query_groups':len(keys)});all_speed.append({'seed':seed,'wfa_speedup_vs_mlp':float(np.median(list(group_speedup.values()))),'ci95':[sboot[250],sboot[9749]]})
 # Stratified seed/query-group bootstrap pooled over all rows.
 qpool=[];spool=[]
 for _ in range(10000):
  deltas=[];ratios=[]
  for seed,gd in seed_groupdata.items():
   keys=sorted(gd);draw=[keys[rng.randrange(len(keys))] for _ in keys]
   for k in draw:
    deltas.extend(gd[k]['delta'])
    ratios.append(float(np.median(gd[k]['mlp_ms'])/np.median(gd[k]['wfa_ms'])))
  qpool.append(sum(deltas)/len(deltas));spool.append(float(np.median(ratios)))
 qpool.sort();spool.sort()
 manifests=json.loads((a.run/'run_manifest.json').read_text());mreports={(x['seed'],z['model']):z for x in manifests['results'] for z in x['model_reports']}
 converged=all(mreports[s,'mlp128']['converged'] for s in (17,23,29));adequate=all(next(x['macro_exact'] for x in seed_metrics if x['seed']==s and x['model']=='mlp128')>=.5 for s in (17,23,29))
 size_ok=all(mreports[s,'wfa_linear']['serialized_bytes_including_label_table']<=mreports[s,'mlp128']['serialized_bytes_including_label_table'] for s in (17,23,29));rss_ok=all(mreports[s,'wfa_linear']['full_path_fresh_process_benchmark']['fresh_process_peak_rss_kib']<=mreports[s,'mlp128']['full_path_fresh_process_benchmark']['fresh_process_peak_rss_kib'] for s in (17,23,29))
 h3='PASS_NARROW' if (all_ok and converged and adequate and qpool[250]>-.01 and spool[250]>=2 and size_ok and rss_ok) else ('UNCERTAIN' if not converged or not adequate else 'FAIL')
 pooled_group_speedups=[float(np.median(seed_groupdata[s][g]['mlp_ms'])/np.median(seed_groupdata[s][g]['wfa_ms'])) for s in seed_groupdata for g in seed_groupdata[s]]
 out={'status':'PASS_INDEPENDENT_SLOT_SCREEN_AUDIT' if all_ok else 'FAIL_INDEPENDENT_SLOT_SCREEN_AUDIT','source_sha256':h(raw),'fold_sha256':h(a.folds.read_bytes()),'folds':fold_aud,'seed_metrics':seed_metrics,'paired_quality':{'seed_results':all_quality,'pooled_delta_mean':float(np.mean([z['delta_wfa_minus_mlp'] for z in all_quality])),'pooled_bootstrap_ci95':[qpool[250],qpool[9749]],'resamples':10000,'seed':20261206},'paired_full_path_speed':{'seed_results':all_speed,'pooled_median_wfa_speedup_vs_mlp':float(np.median(pooled_group_speedups)),'pooled_bootstrap_ci95':[spool[250],spool[9749]],'serialized_size_all_seeds_wfa_le_mlp':size_ok,'fresh_process_rss_all_seeds_wfa_le_mlp':rss_ok},'mlp_adequate_macro_ge_50_all_seeds':adequate,'mlp_converged_all_seeds':converged,'H3_screen_decision':h3}
 a.audit.parent.mkdir(parents=True,exist_ok=True);a.audit.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2));return 0 if all_ok else 1
if __name__=='__main__':raise SystemExit(main())
