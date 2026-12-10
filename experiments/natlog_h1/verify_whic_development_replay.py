"""Compare frozen-code replay artifacts with WHiC development attempt001."""
from __future__ import annotations
import json,os
from pathlib import Path
import numpy as np
BASE=Path('/tmp/legacy-whic-train-dev'); A=BASE/'fit_attempt001'; B=BASE/os.environ.get('WHIC_FIT_RUN_TAG','fit_attempt002')
def norm_splits(splits):
 out={}
 for name,rec in splits.items():
  out[name]={k:rec[k] for k in ('bytes','git_blob','sha256','rows','post_pair_exclusion','parser_locatable_rows','eligible_noun_rows','label_counts')}
 return out
def main():
 a=json.loads((A/'aggregate.json').read_text());b=json.loads((B/'aggregate.json').read_text())
 pa=(A/'dev_predictions.tsv').read_bytes();pb=(B/'dev_predictions.tsv').read_bytes()
 checks=[{'name':'prediction_file_bytes','match':pa==pb}, {'name':'splits','match':norm_splits(a['splits'])==norm_splits(b['splits'])},
  {'name':'fit_records','match':a['fit_records']==b['fit_records']}, {'name':'dev_metrics','match':a['dev_metrics']==b['dev_metrics']},
  {'name':'bootstrap','match':a['B_minus_C_cluster_bootstrap']==b['B_minus_C_cluster_bootstrap']},
  {'name':'convergence_all_ten','match':all(x['converged'] for arm in b['fit_records'].values() for x in arm)},
  {'name':'coefficient_hashes','match':{arm:[x['coefficient_sha256'] for x in xs] for arm,xs in a['fit_records'].items()}=={arm:[x['coefficient_sha256'] for x in xs] for arm,xs in b['fit_records'].items()}}]
 out={'status':'PASS_FROZEN_CODE_LOCAL_REPLAY' if all(x['match'] for x in checks) else 'FAIL_FROZEN_CODE_LOCAL_REPLAY','checks':checks,'test_accessed':False,'row_text_emitted':False}
 print(json.dumps(out,indent=2,sort_keys=True))
 if out['status'].startswith('FAIL'):raise SystemExit(1)
if __name__=='__main__':main()
