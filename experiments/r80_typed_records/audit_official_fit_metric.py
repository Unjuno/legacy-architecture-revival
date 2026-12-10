#!/usr/bin/env python3
"""Re-score saved R80 fit predictions using pinned QUITE NumericEvaluator semantics."""
from __future__ import annotations
import argparse,hashlib,json,math,urllib.request
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; COMMIT='2d5197b867452da937ab9cd44091ec962da8a0b4'
BASE=f'https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus/data/'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl');ap.add_argument('--run-dir',type=Path,default=ROOT/'results/r80_fit_ast_ir_roundtrip_20261208_attempt003');ap.add_argument('--source-manifest',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/data_manifest.json');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 sm=json.loads(a.source_manifest.read_text()); rows=[json.loads(x) for x in a.train_jsonl.read_text().splitlines() if x]
 pred=json.loads((a.run_dir/'verification.json').read_text())['query_results']; pred={(x['group'],x['subnetwork'],x['record_index']):x['original'] for x in pred}
 answers={}; hashes={}
 for info in sm['subnetworks'].values():
  if info['group'] not in {'ALARM','ASIA','CHILD','INSURANCE','MUNIN'}:continue
  fname=info['file']
  if fname in hashes:continue
  req=urllib.request.Request(BASE+fname+'.json',headers={'User-Agent':'lav-fit-official-metric-audit'})
  raw=urllib.request.urlopen(req,timeout=60).read(); actual=sha(raw); expected=sm['source_file_sha256'][fname+'.json']
  if actual!=expected:raise ValueError(f'JSON hash mismatch {fname}')
  hashes[fname+'.json']=actual; answers[fname]=json.loads(raw)['evidence_query_pairs']
 rows=[r for r in rows if r['kind']=='qe']
 if len(rows)!=len(pred):raise ValueError('prediction count mismatch')
 out=[]; counts=Counter(); abs_tol_match=0; official_acc=0; wrong=0; errors=0; invalid_num=0; inv_total=0; deltas=[]
 for r in rows:
  key=(r['group'],r['subnetwork'],r['record_index']); source_ans=answers[r['subnetwork']][r['record_index']]['answer']; gold=float(source_ans); p=pred[key]
  if gold<0:
   inv_total+=1; ok=p['status']=='inconsistent_evidence'; inv=ok
   counts['undefined_correct' if inv else 'undefined_missed']+=1
  elif p['status']=='numeric':
   value=p['probability']; delta=abs(value-gold); deltas.append({'group':r['group'],'subnetwork':r['subnetwork'],'record_index':r['record_index'],'gold':gold,'prediction':value,'absolute_error':delta,'official_isclose':math.isclose(value,gold,rel_tol=1e-4)})
   close=math.isclose(value,gold,rel_tol=1e-4)
   if close:official_acc+=1;counts['official_numeric_close']+=1
   else:wrong+=1;counts['official_numeric_wrong']+=1
   if delta<=1e-6:abs_tol_match+=1
  else:
   errors+=1;counts['official_numeric_error']+=1
   deltas.append({'group':r['group'],'subnetwork':r['subnetwork'],'record_index':r['record_index'],'gold':gold,'prediction_status':p['status'],'official_isclose':False})
 report={'study':'R80 saved fit outputs scored with official QUITE NumericEvaluator conventions','status':'OFFICIAL_METRIC_REPLAY_COMPLETE','source_commit':COMMIT,'numeric_comparison':'math.isclose(prediction, answer, rel_tol=1e-4, abs_tol=0.0), copied from src/experiments/src/numeric_evaluator.py','numeric_answer_count':len(rows)-inv_total,'official_accuracy_count':official_acc,'official_accuracy':official_acc/(len(rows)-inv_total),'official_wrong_count':wrong,'official_error_count':errors,'official_invalid_answer_count':inv_total,'invalid_answer_correctly_detected':counts['undefined_correct'],'abs_1e-6_numeric_match_count_diagnostic_only':abs_tol_match,'all_153_rows_classification_counts':dict(counts),'numeric_deltas_and_statuses':deltas,'source_json_sha256':hashes,'prediction_artifact_sha256':sha((a.run_dir/'verification.json').read_bytes()),'source_run':'R80 fit-only attempt003; no new model or solver run','development_confirmation_test_accessed':False,'efficiency_claim':False}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('status','numeric_answer_count','official_accuracy_count','official_accuracy','official_wrong_count','official_error_count','invalid_answer_count' if 'invalid_answer_count' in report else 'official_invalid_answer_count','invalid_answer_correctly_detected','abs_1e-6_numeric_match_count_diagnostic_only')},sort_keys=True))
if __name__=='__main__':main()
