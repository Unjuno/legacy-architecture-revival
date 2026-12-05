#!/usr/bin/env python3
"""Train-only story-grouped tree/forest comparator adequacy screen."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,subprocess,sys,time,tarfile,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import numpy as np, scipy, sklearn
from joblib import dump
from sklearn.feature_extraction import DictVectorizer
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits
from experiments.babi_task19.feasibility import ARCHIVE,EXPECTED_ARCHIVE_SHA256,TRAIN_MEMBER,read_member,parse_split,cpu_model,cluster_ci
threadpool_limits(limits=1)
def feature_dict(ex):
 d={f"edge:{s}:{direction}:{o}":1 for s,direction,o in ex['facts']}
 d[f"source:{ex['source']}"]=1;d[f"target:{ex['target']}"]=1;return d
def target_label(ex):return ','.join(ex['gold'])
SEEDS=(11,22,33); FOLDS=5
CANDIDATES=(('decision_tree_d16','tree',{'max_depth':16}),('decision_tree_unlimited','tree',{'max_depth':None}),('extra_trees_64_leaf64','extra',{'n_estimators':64,'max_features':'sqrt','min_samples_leaf':1,'max_leaf_nodes':64}),('random_forest_64_leaf64','forest',{'n_estimators':64,'max_features':'sqrt','min_samples_leaf':1,'max_leaf_nodes':64}))
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def build_model(kind,params,seed):
 if kind=='tree':return DecisionTreeClassifier(random_state=seed,**params)
 if kind=='extra':return ExtraTreesClassifier(random_state=seed,n_jobs=1,**params)
 return RandomForestClassifier(random_state=seed,n_jobs=1,**params)
def run(out:Path,registered_commit:str):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(); dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=registered_commit or dirty:raise RuntimeError(f'clean frozen commit required: expected {registered_commit}, got {head}; dirty={bool(dirty)}')
 if sha(ARCHIVE)!=EXPECTED_ARCHIVE_SHA256:raise ValueError('pinned archive digest mismatch')
 if out.exists() and any(out.iterdir()):raise FileExistsError(out)
 out.mkdir(parents=True,exist_ok=True); start=time.perf_counter()
 with tarfile.open(ARCHIVE,'r:gz') as tf: raw=read_member(tf,TRAIN_MEMBER)
 examples,meta=parse_split(raw,'train'); labels=[target_label(x) for x in examples]; groups=np.asarray([x['story_id'] for x in examples]); features=[feature_dict(x) for x in examples]
 splitter=GroupKFold(n_splits=FOLDS); fold_specs=list(splitter.split(np.zeros(len(examples)),labels,groups))
 records=[]; candidates=[]; models_dir=out/'models';models_dir.mkdir()
 for name,kind,params in CANDIDATES:
  seeds=(None,) if kind=='tree' else SEEDS
  for seed in seeds:
   fold_metrics=[]
   for fold,(tr,va) in enumerate(fold_specs):
    vec=DictVectorizer(dtype=np.float32,sparse=True,sort=True)
    xtr=vec.fit_transform([features[i] for i in tr]);xva=vec.transform([features[i] for i in va])
    clf=build_model(kind,params,seed if seed is not None else 0)
    t0=time.perf_counter();clf.fit(xtr,[labels[i] for i in tr]);fit_s=time.perf_counter()-t0
    t0=time.perf_counter();pred=clf.predict(xva).tolist();predict_s=time.perf_counter()-t0
    correct=sum(p==labels[i] for p,i in zip(pred,va));acc=correct/len(va);fold_metrics.append({'fold':fold,'train_rows':len(tr),'oof_rows':len(va),'train_stories':len(set(groups[tr])),'oof_stories':len(set(groups[va])),'exact_accuracy':acc,'fit_seconds':fit_s,'predict_seconds':predict_s,'n_features':len(vec.vocabulary_)})
    model_path=models_dir/f'{name}_seed{seed if seed is not None else "det"}_fold{fold}.joblib'
    dump({'vectorizer':vec,'classifier':clf},model_path,compress=0)
    for idx,p in zip(va,pred):records.append({'candidate':name,'seed':seed,'fold':fold,'story_id':int(examples[idx]['story_id']),'question_index':int(examples[idx]['question_index']),'row_index':int(idx),'gold':labels[idx],'prediction':p,'correct':p==labels[idx]})
    # Durable per-fold checkpoint: interrupted/resource-limited runs retain predictions and metrics.
    with (out/'oof_predictions.jsonl').open('a') as f:
     for idx,p in zip(va,pred):f.write(json.dumps({'candidate':name,'seed':seed,'fold':fold,'story_id':int(examples[idx]['story_id']),'question_index':int(examples[idx]['question_index']),'row_index':int(idx),'gold':labels[idx],'prediction':p,'correct':p==labels[idx]},separators=(',',':'))+'\n')
    with (out/'fold_checkpoints.jsonl').open('a') as f:f.write(json.dumps({'candidate':name,'seed':seed,'fold':fold,**fold_metrics[-1],'model_bytes':model_path.stat().st_size},separators=(',',':'))+'\n')
   pred_rows=[r for r in records if r['candidate']==name and r['seed']==seed]
   pooled=sum(r['correct'] for r in pred_rows)/len(pred_rows)
   candidates.append({'candidate':name,'kind':kind,'params':params,'seed':seed,'mean_fold_accuracy':float(np.mean([x['exact_accuracy'] for x in fold_metrics])),'pooled_oof_accuracy':pooled,'story_cluster_bootstrap_95_ci':cluster_ci(pred_rows,'prediction',seed=1900+(seed or 0),reps=2000),'fold_metrics':fold_metrics,'serialized_model_bytes':[{'fold':i,'bytes':(models_dir/f'{name}_seed{seed if seed is not None else "det"}_fold{i}.joblib').stat().st_size} for i in range(FOLDS)]})
  model_records=[x for x in candidates if isinstance(x,dict) and x.get('candidate')==name]
  candidates.append({'candidate_summary':name,'mean_across_seed_oof_accuracy':float(np.mean([x['pooled_oof_accuracy'] for x in model_records]))})
 # Candidate-level mean is pooled over each seed's OOF predictions; each training row is OOF once per seed.
 scores={}
 for name,kind,params in CANDIDATES:
  cs=[x['pooled_oof_accuracy'] for x in candidates if isinstance(x,dict) and x.get('candidate')==name]
  scores[name]=float(np.mean(cs))
 best=max(scores,key=scores.get);adequate=scores[best]>=.95
 summary={'status':'COMPARATOR_ADEQUACY_PASS' if adequate else 'COMPARATOR_ADEQUACY_FAIL','confirmatory_h3':False,'validation_or_test_member_accessed':False,'train_member':TRAIN_MEMBER,'train_meta':meta,'groups':'GroupKFold by story_id, 5 folds','seeds':list(SEEDS),'candidates':[{'name':n,'kind':k,'params':p} for n,k,p in CANDIDATES],'accuracy_by_candidate':scores,'best_candidate':best,'adequacy_threshold':.95,'candidate_details':[x for x in candidates if 'fold_metrics' in x],'theory_file_bytes':len(raw),'total_wall_seconds':time.perf_counter()-start,'whole_process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'scikit_learn':sklearn.__version__,'platform':platform.platform(),'cpu_model':cpu_model(),'threads':1}}
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 env={'registered_commit':head,'runner':'experiments/babi_task19/tree_adequacy.py','archive_sha256':sha(ARCHIVE),'train_member_sha256':hashlib.sha256(raw).hexdigest(),'only_train_member_extracted':True,'validation_member_extracted':False,'test_member_extracted':False}
 (out/'environment.json').write_text(json.dumps(env,indent=2)+'\n')
 checks=[]
 for p in sorted(out.rglob('*')):
  if p.is_file() and p.name!='SHA256SUMS':checks.append(f'{sha(p)}  {p.relative_to(out).as_posix()}')
 (out/'SHA256SUMS').write_text('\n'.join(checks)+'\n');print(json.dumps(summary,indent=2))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('registered_commit');a=ap.parse_args();run(a.run,a.registered_commit)
if __name__=='__main__':main()
