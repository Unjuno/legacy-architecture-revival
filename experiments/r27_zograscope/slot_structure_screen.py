#!/usr/bin/env python3
"""R27 train-only slot-annotated AST-skeleton screen (H3 feasibility)."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,os,pathlib,platform,subprocess,sys,time,tempfile,warnings
from collections import Counter
import joblib,numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import SGDClassifier
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits

SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d';BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
SEEDS=(17,23,29);SENTINEL='<R27_VALUE_SLOT>'
def h(b):return hashlib.sha256(b).hexdigest()
def get_vec():
 return FeatureUnion([
  ('word',HashingVectorizer(ngram_range=(1,2),analyzer='word',n_features=2**15,alternate_sign=False,norm='l2',lowercase=True,token_pattern=r'(?u)\b\w+\b')),
  ('char',HashingVectorizer(ngram_range=(3,5),analyzer='char_wb',n_features=2**15,alternate_sign=False,norm='l2',lowercase=True)),
 ],n_jobs=1)
def target(r):
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from cypher_ast import parse
 a=parse(r['mr'])
 for m in a['matches']:
  for n in m['nodes']:
   for c in n['where']:c[1]=SENTINEL
 return json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def macro(y,p):
 return float(np.mean([np.mean(np.asarray(p)[np.asarray(y)==c]==c) for c in sorted(set(y))])) if y else 0.0
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 repo=pathlib.Path(__file__).resolve().parents[2];head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
 if head!=a.registered_commit:raise SystemExit('COMMIT_MISMATCH '+head)
 if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip():raise SystemExit('DIRTY_CHECKOUT')
 if a.out.exists() and any(a.out.iterdir()):raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
 raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if h(raw)!=SHA or blob!=BLOB:raise SystemExit('SOURCE_PIN_MISMATCH')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')));folds=json.loads(a.folds.read_text())
 if len(rows)!=2905 or folds.get('status')!='FROZEN_TRAIN_ONLY_SLOT_FOLDS' or folds.get('input_column')!='nl_bracketed':raise SystemExit('FOLD_OR_SCHEMA_MISMATCH')
 rowix={r['id']:i for i,r in enumerate(rows)};ys=[target(r) for r in rows];a.out.mkdir(parents=True,exist_ok=True)
 allpred=[];reports=[];foldreports=[]
 for f in folds['seeds']:
  seed=f['seed'];tri=[rowix[x] for x in f['train_row_ids']];vai=[rowix[x] for x in f['validation_row_ids']]
  labs=sorted({ys[i] for i in tri});li={s:k for k,s in enumerate(labs)};yt=np.array([li[ys[i]] for i in tri]);yv=np.array([li[ys[i]] for i in vai]);texts_tr=[rows[i]['nl_bracketed'] for i in tri];texts_va=[rows[i]['nl_bracketed'] for i in vai]
  vec=get_vec()
  with threadpool_limits(limits=1):
   t=time.perf_counter();Xtr=vec.transform(texts_tr);Xv=vec.transform(texts_va);feature_seconds=time.perf_counter()-t
   linear=SGDClassifier(loss='log_loss',alpha=1e-5,max_iter=1000,tol=1e-4,random_state=seed,early_stopping=False)
   print(json.dumps({'event':'fit_start','seed':seed,'model':'wfa_linear'}),flush=True)
   t=time.perf_counter();linear.fit(Xtr,yt);linfit=time.perf_counter()-t;lp=linear.predict(Xv)
   mlp=MLPClassifier(hidden_layer_sizes=(128,),activation='relu',solver='adam',alpha=1e-4,batch_size=128,learning_rate_init=1e-3,max_iter=150,early_stopping=True,validation_fraction=.1,n_iter_no_change=12,random_state=seed,shuffle=True)
   print(json.dumps({'event':'fit_start','seed':seed,'model':'mlp128'}),flush=True)
   t=time.perf_counter();mlp.fit(Xtr,yt);mlpfit=time.perf_counter()-t;mp=mlp.predict(Xv)
  mreports=[]
  for name,model,pred,fit_s in [('wfa_linear',linear,lp,linfit),('mlp128',mlp,mp,mlpfit)]:
   coefs=getattr(model,'coefs_',None)
   param_bytes=(sum(x.nbytes for x in model.coef_)+model.intercept_.nbytes) if hasattr(model,'coef_') else sum(x.nbytes for x in model.coefs_+model.intercepts_)
   with tempfile.TemporaryDirectory(prefix='r27slot_') as td:
    bundle=pathlib.Path(td)/'model.joblib';joblib.dump({'model':model,'labels':labs},bundle);serialized=bundle.stat().st_size
    cmd=[sys.executable,str(pathlib.Path(__file__).with_name('benchmark_slot_structure_child.py')),'--input',str(a.input),'--folds',str(a.folds),'--bundle',str(bundle),'--seed',str(seed),'--out',str(a.out/f'{name}_seed{seed}.jsonl')]
    env=os.environ.copy();env.update({'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1'})
    res=subprocess.run(cmd,cwd=repo,env=env,text=True,capture_output=True,check=True)
    bench=json.loads(res.stdout.strip().splitlines()[-1])
   cor=float(np.mean(pred==yv));mac=macro(yv.tolist(),pred.tolist())
   mreports.append({'model':name,'micro_exact':cor,'macro_exact':mac,'fit_seconds':fit_s,'feature_build_seconds_train_plus_validation':feature_seconds,'serialized_bytes_including_label_table':serialized,'parameter_bytes':int(param_bytes),'converged':(getattr(model,'n_iter_',0)<model.max_iter),'epochs':int(getattr(model,'n_iter_',0)),'full_path_fresh_process_benchmark':bench})
   for i,ytid,pid in zip(vai,yv,pred):allpred.append({'seed':seed,'model':name,'row_id':rows[i]['id'],'gold_label_id':int(ytid),'predicted_label_id':int(pid),'gold_skeleton_sha256':h(ys[i].encode()),'predicted_skeleton_sha256':h(labs[int(pid)].encode()),'query_group_sha256':h(rows[i]['mr'].encode())})
  reports.append({'seed':seed,'train_rows':len(tri),'validation_rows':len(vai),'eligible_validation_labels':len(set(yv)),'feature_dimensions':65536,'model_reports':mreports})
  foldreports.append({'seed':seed,'train_ids_sha256':f['train_ids_sha256'],'validation_ids_sha256':f['validation_ids_sha256']})
  print(json.dumps({'event':'seed_complete','seed':seed,'reports':mreports},sort_keys=True),flush=True)
 (a.out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in allpred))
 manifest={'status':'TRAIN_ONLY_SLOT_STRUCTURE_SCREEN','registered_commit':head,'source':{'sha256':h(raw),'git_blob':blob,'bytes':len(raw)},'fold_file_sha256':h(a.folds.read_bytes()),'input_column':'nl_bracketed','target':'value-stripped full Cypher AST skeleton','seeds':foldreports,'results':reports,'environment':{'python':sys.version.split()[0],'platform':platform.platform(),'cpu_model':next((x.split(':',1)[1].strip() for x in pathlib.Path('/proc/cpuinfo').read_text(errors='ignore').splitlines() if x.startswith('model name')),'UNKNOWN'),'cpu_count':os.cpu_count(),'threads':1,'numpy':np.__version__,'scikit_learn':__import__('sklearn').__version__,'scipy':__import__('scipy').__version__,'backend':'scikit-learn/SciPy CPU'},'access_boundary':{'official_eval_members':False,'graph_dump':False,'raw_examples_archived':False},'H1':'NOT_RUN in this experiment','H2':'NOT_RUN','H3':'SCREEN_ONLY; final gate requires independent paired bootstrap audit and all registered resource checks'}
 (a.out/'run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'event':'run_complete','status':manifest['status'],'seed_results':[{ 'seed':x['seed'],'models':[{k:y[k] for k in ('model','micro_exact','macro_exact','converged','epochs')} for y in x['model_reports']]} for x in reports]},indent=2),flush=True)
if __name__=='__main__':main()
