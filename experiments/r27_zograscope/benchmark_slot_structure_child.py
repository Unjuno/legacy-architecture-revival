#!/usr/bin/env python3
"""Fresh-process full-path inference and RSS for one R27 slot-structure model."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,resource,time
import joblib,numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import FeatureUnion
from threadpoolctl import threadpool_limits

def h(b):return hashlib.sha256(b).hexdigest()
def get_vec():
 return FeatureUnion([
  ('word',HashingVectorizer(ngram_range=(1,2),analyzer='word',n_features=2**15,alternate_sign=False,norm='l2',lowercase=True,token_pattern=r'(?u)\b\w+\b')),
  ('char',HashingVectorizer(ngram_range=(3,5),analyzer='char_wb',n_features=2**15,alternate_sign=False,norm='l2',lowercase=True)),
 ],n_jobs=1)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--bundle',required=True,type=pathlib.Path);ap.add_argument('--seed',required=True,type=int);ap.add_argument('--out',required=True,type=pathlib.Path);a=ap.parse_args()
 with open(a.input,encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
 folds=json.loads(a.folds.read_text());f=next(x for x in folds['seeds'] if x['seed']==a.seed);idx={r['id']:r for r in rows};val=[idx[x] for x in f['validation_row_ids']]
 package=joblib.load(a.bundle);model=package['model'];labels=package['labels'];vec=get_vec()
 with threadpool_limits(limits=1):
  # Warmup the complete feature → model → output-label decode path.
  for r in val[:min(10,len(val))]*3:
   x=vec.transform([r['nl_bracketed']]);p=int(model.predict(x)[0]);_out=labels[p]
  times=[];outs=[];correct=0;tpass=time.perf_counter()
  for r in val:
   t=time.perf_counter_ns();x=vec.transform([r['nl_bracketed']]);p=int(model.predict(x)[0]);out=labels[p];lat=(time.perf_counter_ns()-t)/1e6;times.append(lat);outs.append({'row_id':r['id'],'predicted_label_id':p,'predicted_skeleton_sha256':h(out.encode()),'latency_ms':lat})
  total=time.perf_counter()-tpass
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in outs))
 q=np.percentile(times,[50,95,99])
 rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 print(json.dumps({'seed':a.seed,'model':'mlp128' if model.__class__.__name__=='MLPClassifier' else 'wfa_linear','n':len(val),'batch1_latency_ms':{'p50':float(q[0]),'p95':float(q[1]),'p99':float(q[2])},'full_path_seconds':total,'throughput_rows_per_second':len(val)/total,'fresh_process_peak_rss_kib':int(rss),'warmup_calls':3*min(10,len(val)),'timed_rows':len(val)}))
if __name__=='__main__':main()
