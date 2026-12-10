#!/usr/bin/env python3
"""Independent OOF/model/archive audit for the bAbI tree adequacy screen."""
import argparse,hashlib,json,sys,tarfile
from pathlib import Path
import numpy as np
from joblib import load
from sklearn.feature_extraction import DictVectorizer
from sklearn.model_selection import GroupKFold
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from experiments.babi_task19.feasibility import ARCHIVE,TRAIN_MEMBER,read_member,parse_split
def feature_dict(ex):
 d={f"edge:{s}:{direction}:{o}":1 for s,direction,o in ex['facts']}
 d[f"source:{ex['source']}"]=1;d[f"target:{ex['target']}"]=1;return d
def target_label(ex):return ','.join(ex['gold'])
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);a=ap.parse_args();arc=ROOT/a.run
 with tarfile.open(ARCHIVE,'r:gz') as tf:raw=read_member(tf,TRAIN_MEMBER)
 ex,meta=parse_split(raw,'train');y=[target_label(x) for x in ex];groups=np.asarray([x['story_id'] for x in ex]);features=[feature_dict(x) for x in ex]
 splits=list(GroupKFold(n_splits=5).split(np.zeros(len(ex)),y,groups));preds=[json.loads(x) for x in (arc/'oof_predictions.jsonl').read_text().splitlines()];summary=json.loads((arc/'summary.json').read_text());env=json.loads((arc/'environment.json').read_text())
 sums={}
 for line in (arc/'SHA256SUMS').read_text().splitlines():h,n=line.split('  ',1);sums[n]=digest(arc/n)==h
 failures=[];by={(r['candidate'],r['seed'],r['row_index']):r for r in preds}
 candidates=summary['candidates']; expected_keys=set()
 for cand in candidates:
  name,kind,params=cand['name'],cand['kind'],cand['params'];seeds=(None,) if kind=='tree' else tuple(summary['seeds'])
  for seed in seeds:
   for fold,(tr,va) in enumerate(splits):
    model_name=f"{name}_seed{seed if seed is not None else 'det'}_fold{fold}.joblib";model=load(arc/'models'/model_name)
    vec=model['vectorizer'];clf=model['classifier'];xtr=vec.transform([features[i] for i in tr]);xva=vec.transform([features[i] for i in va])
    # Refit-only rows determine vectorizer vocabulary; no OOF story may occur in its fitting fold.
    if set(groups[tr]) & set(groups[va]):failures.append((model_name,'group_leakage'))
    if any(i not in va for i in range(len(ex)) if (name,seed,i) in by and by[(name,seed,i)]['fold']==fold):failures.append((model_name,'fold_row_leakage'))
    pred=clf.predict(xva).tolist()
    for i,p in zip(va,pred):
     key=(name,seed,int(i));expected_keys.add(key);row=by.get(key)
     if row is None or row['fold']!=fold or row['story_id']!=ex[i]['story_id'] or row['gold']!=y[i] or row['prediction']!=p or row['correct']!=(p==y[i]):failures.append((key,'prediction_mismatch'))
   oof=[r for r in preds if r['candidate']==name and r['seed']==seed]
   score=sum(r['correct'] for r in oof)/len(oof)
   cand_row=next((x for x in summary['candidate_details'] if x['candidate']==name and x['seed']==seed),None)
   for fold,(tr,va) in enumerate(splits):
    fr=[r for r in oof if r['fold']==fold];fa=sum(r['correct'] for r in fr)/len(fr)
    if abs(cand_row['fold_metrics'][fold]['exact_accuracy']-fa)>1e-12:failures.append(((name,seed,fold),'fold_accuracy_mismatch')) if cand_row else None
   for m in range(5):
    expected_path=arc/'models'/f"{name}_seed{seed if seed is not None else 'det'}_fold{m}.joblib"
    recorded=next((x['bytes'] for x in cand_row['serialized_model_bytes'] if x['fold']==m),None) if cand_row else None
    if recorded!=expected_path.stat().st_size:failures.append(((name,seed,m),'model_size_mismatch'))
   if cand_row is None or abs(cand_row['pooled_oof_accuracy']-score)>1e-12:failures.append(((name,seed),'accuracy_mismatch'))
 if len(by)!=len(expected_keys) or len(preds)!=len(expected_keys):failures.append(('row_coverage',len(preds),len(expected_keys)))
 if env.get('validation_member_extracted') or env.get('test_member_extracted') or not env.get('only_train_member_extracted'):failures.append(('split_access_flag',env))
 if meta['sha256']!=env.get('train_member_sha256') or not all(sums.values()):failures.append(('data_hash_or_manifest',sums))
 print(json.dumps({'status':'TREE_AUDIT_PASS' if not failures else 'TREE_AUDIT_FAIL','train_examples':len(ex),'stories':len(set(groups)),'prediction_rows':len(preds),'checksum_checks':sums,'failure_count':len(failures),'first_failures':failures[:20]},indent=2));return 0 if not failures else 1
if __name__=='__main__':sys.exit(main())
