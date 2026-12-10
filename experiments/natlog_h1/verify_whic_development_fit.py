"""Independent aggregate replay for a frozen local WHiC development fit."""
from __future__ import annotations
import hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from sklearn.metrics import accuracy_score,balanced_accuracy_score,confusion_matrix,f1_score,precision_recall_fscore_support
BASE=Path('/tmp/legacy-whic-train-dev'); RUN=BASE/__import__('os').environ.get('WHIC_FIT_RUN_TAG','fit_attempt001')

def sha(b):return hashlib.sha256(b).hexdigest()
def metric(y,p):
 cm=confusion_matrix(y,p,labels=[0,1]);pr,rc,_,_=precision_recall_fscore_support(y,p,labels=[0,1],zero_division=0)
 return {'n':len(y),'accuracy':float(accuracy_score(y,p)),'macro_f1':float(f1_score(y,p,average='macro',labels=[0,1],zero_division=0)),'balanced_accuracy':float(balanced_accuracy_score(y,p)),'precision_0_1':[float(x) for x in pr],'recall_0_1':[float(x) for x in rc],'confusion_rows_gold0_gold1_cols_pred0_pred1':cm.tolist(),'predicted_counts':{str(i):int(sum(np.asarray(p)==i)) for i in (0,1)}}
def main():
 report=json.loads((RUN/'aggregate.json').read_text()); rows=(RUN/'dev_predictions.tsv').read_text().splitlines(); head=rows[0].split('\t'); vals=[x.split('\t') for x in rows[1:]]
 assert all(len(x)==len(head)==14 for x in vals)
 ix={k:i for i,k in enumerate(head)}; y=np.array([int(r[ix['gold']]) for r in vals]); keys=[r[ix['pair_key_sha256']] for r in vals]
 checks=[]; expected=report['dev_metrics']['A']; observed=metric(y,[int(r[ix['A']]) for r in vals]);checks.append({'name':'A_metrics','match':expected==observed})
 reconstructed={}
 for arm in ('B','C'):
  ss=[]
  for seed in (7301,7302,7303,7304,7305):
   pred=np.array([int(r[ix[f'{arm}{seed}']]) for r in vals]); m=metric(y,pred); ss.append(m)
   registered=next(x for x in report['fit_records'][arm] if x['seed']==seed)['metrics'];checks.append({'name':f'{arm}{seed}_metrics','match':m==registered})
  reconstructed[arm]={k:float(np.mean([x[k] for x in ss])) for k in ('accuracy','macro_f1','balanced_accuracy')}
  checks.append({'name':f'{arm}_mean','match':reconstructed[arm]==report['dev_metrics'][arm+'_seed_mean']})
 # Reproduce frozen paired case-cluster bootstrap from seed7301 prediction columns.
 unique=sorted(set(keys));by={k:np.flatnonzero(np.asarray(keys)==k) for k in unique};rng=np.random.Generator(np.random.PCG64(20261210));ds=[]
 bp=np.array([int(r[ix['B7301']]) for r in vals]);cp=np.array([int(r[ix['C7301']]) for r in vals])
 for _ in range(2000):
  sampled=rng.choice(len(unique),size=len(unique),replace=True); ii=np.concatenate([by[unique[j]] for j in sampled]);ds.append(float(np.mean(bp[ii]==y[ii])-np.mean(cp[ii]==y[ii])))
 boot={'B_minus_C_accuracy_mean':float(np.mean(ds)),'percentile_95_interval':[float(np.quantile(ds,.025)),float(np.quantile(ds,.975))]}
 reg=report['B_minus_C_cluster_bootstrap'];checks.append({'name':'cluster_bootstrap','match':boot=={k:reg[k] for k in boot}})
 predbytes=(RUN/'dev_predictions.tsv').read_bytes();checks.append({'name':'prediction_file_hash','match':sha(predbytes)==report['dev_prediction_sha256']})
 artifacts={rel:sha((RUN/rel).read_bytes()) for rel in report['artifact_sha256']};checks.append({'name':'artifact_hashes','match':artifacts==report['artifact_sha256']})
 out={'status':'PASS_INDEPENDENT_DEVELOPMENT_REPLAY' if all(c['match'] for c in checks) else 'FAIL_INDEPENDENT_DEVELOPMENT_REPLAY','checks':checks,'n_dev':len(y),'test_accessed':False,'row_text_emitted':False}
 print(json.dumps(out,indent=2,sort_keys=True))
 if out['status'].startswith('FAIL'):raise SystemExit(1)
if __name__=='__main__':main()
