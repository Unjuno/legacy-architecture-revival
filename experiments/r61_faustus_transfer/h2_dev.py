#!/usr/bin/env python3
"""R61 H1/H2 development screen: MiniLM teacher, sparse student, controls."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, subprocess, sys, time, warnings
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib, numpy as np, onnxruntime as ort
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax
from scipy.sparse import hstack, save_npz, load_npz
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits
from tokenizers import Tokenizer
ROOT=Path(__file__).resolve().parents[2];REL=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41)
MODEL_MANIFEST=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';TEMPLATE=ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json';SCRIPT=Path(__file__).resolve()
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(Path(p).read_bytes())
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def embed(texts, model_dir):
 m=json.loads(MODEL_MANIFEST.read_text());
 for a in m['artifacts']:
  p=model_dir/a['path']
  if p.stat().st_size!=a['size_bytes'] or sha(p)!=a['sha256']:raise RuntimeError('pinned MiniLM artifact mismatch: '+a['path'])
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 session=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));tok.enable_truncation(max_length=128)
 inp={x.name:x.type for x in session.get_inputs()};out=session.get_outputs()[0].name;allx=[];tt=tm=0.
 for st in range(0,len(texts),32):
  batch=texts[st:st+32];t=time.perf_counter();enc=tok.encode_batch(batch);n=max(len(x.ids) for x in enc);ids=np.zeros((len(enc),n),np.int64);mask=np.zeros_like(ids);types=np.zeros_like(ids)
  for i,e in enumerate(enc):ids[i,:len(e.ids)]=e.ids;mask[i,:len(e.ids)]=e.attention_mask;types[i,:len(e.ids)]=e.type_ids
  tt+=time.perf_counter()-t;feed={}
  for key,arr in [('input_ids',ids),('attention_mask',mask),('token_type_ids',types)]:
   if key in inp:feed[key]=arr if 'int64' in inp[key] else arr.astype(np.int32)
  t=time.perf_counter();z=session.run([out],feed)[0]
  if z.ndim==3:
   mk=mask[:,:,None].astype(z.dtype);z=(z*mk).sum(1)/np.maximum(mk.sum(1),1e-9)
  z=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12);allx.append(z.astype(np.float32));tm+=time.perf_counter()-t
 return np.concatenate(allx),tt,tm,session,tok

def sparse(texts):
 w=HashingVectorizer(analyzer='word',ngram_range=(1,2),n_features=2**17,alternate_sign=False,norm='l2',lowercase=True,token_pattern=r'(?u)\b\w+\b')
 c=HashingVectorizer(analyzer='char',ngram_range=(3,5),n_features=2**17,alternate_sign=False,norm='l2',lowercase=True,token_pattern=None)
 x=hstack((w.transform(texts),c.transform(texts)),format='csr');from sklearn.preprocessing import normalize
 return normalize(x,norm='l2',copy=False)
def path_answer(story,query,pred):
 active={query['start']}
 for rel in query['relations']:
  nxt=set()
  for f in story['facts']:
   if pred.get(f['fact_id'])==rel and f['head'] in active:nxt.add(f['tail'])
  active=nxt
  if not active:return False
 return query['target'] in active
def answer_scores(stories,rel_pred):
 out=[]
 for si,s in enumerate(stories):
  pl=rel_pred[si]
  for q in s['queries']:
   y=path_answer(s,q,pl);out.append({'story_id':s['story_id'],'query_id':q['query_id'],'gold':int(q['answer']),'predicted':int(y)})
 return out
def metrics(rs):return sum(x['gold']==x['predicted'] for x in rs)/len(rs)
def softfit(X,T,alpha=1e-4,maxiter=200):
 from scipy.optimize import minimize
 n,d=X.shape;k=T.shape[1];init=np.zeros(d*k+k,dtype=np.float64)
 def fun(theta):
  W=theta[:d*k].reshape(d,k);b=theta[d*k:];z=np.asarray(X@W)+b;lp=z-logsumexp(z,axis=1,keepdims=True);prob=np.exp(lp);loss=-np.sum(T*lp)/n+.5*alpha*np.sum(W*W);g=(prob-T)/n;gw=np.asarray(X.T@g)+alpha*W;gb=g.sum(0);return loss,np.concatenate((gw.ravel(),gb))
 res=minimize(fun,init,jac=True,method='L-BFGS-B',options={'maxiter':maxiter,'gtol':1e-5,'ftol':1e-9,'maxls':20})
 return res.x[:d*k].reshape(d,k).astype(np.float32),res.x[d*k:].astype(np.float32),{'success':bool(res.success),'message':str(res.message),'iterations':int(res.nit),'final_gradient_inf_norm':float(np.max(np.abs(res.jac))),'objective':float(res.fun)}
def sm_predict(X,W,b):return np.asarray((X@W)+b).argmax(1)
def exact_cue(stories,templates,ids):
 rows=[]
 for s in stories:
  pred={}
  for f in s['facts']:
   found=None
   for rel in REL:
    for tid in ids:
     if f['text']==templates[rel][tid].format(head=f['head'],tail=f['tail']):found=rel
   pred[f['fact_id']]=found
  rows.append(pred)
 return rows
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--feature-cache',type=Path,required=True);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit('CLEAN_REGISTERED_COMMIT_REQUIRED')
 if a.out.exists() and any(a.out.iterdir()):raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
 dm=json.loads((a.data_dir/'data_manifest.json').read_text())
 if dm.get('stage')!='DEVELOPMENT_ONLY' or dm.get('confirmation_created'):raise SystemExit('DEV_ONLY_RUNNER_REFUSES_CONFIRMATION')
 if dm.get('generator_sha256')!=sha(ROOT/'experiments/r61_faustus_transfer/generate_data.py'):raise SystemExit('GENERATOR_HASH_MISMATCH')
 for n in ('train','development'):
  if sha(a.data_dir/f'{n}.jsonl')!=dm['splits'][f'{n}.jsonl']['sha256']:raise SystemExit('DATA_HASH_MISMATCH')
 train,dev=read(a.data_dir/'train.jsonl'),read(a.data_dir/'development.jsonl');tmp=json.loads(TEMPLATE.read_text())['templates']
 flat_train=[f for s in train for f in s['facts']];flat_dev=[f for s in dev for f in s['facts']];texts=[f['text'] for f in flat_train+flat_dev];labels=np.array([REL.index(f['relation']) for f in flat_train]);ntr=len(flat_train)
 cache_meta={'train_sha256':sha(a.data_dir/'train.jsonl'),'development_sha256':sha(a.data_dir/'development.jsonl'),'template_manifest_sha256':sha(TEMPLATE),'model_manifest_sha256':sha(MODEL_MANIFEST),'model_artifacts':{z['path']:z['sha256'] for z in json.loads(MODEL_MANIFEST.read_text())['artifacts']},'runner_sha256':sha(SCRIPT),'feature_spec':'minilm-v1+word-char-hashing-v1'}
 if a.feature_cache.exists():
  cm=json.loads((a.feature_cache/'metadata.json').read_text())
  if {k:v for k,v in cm.items() if k not in ('encoder_total_seconds','tokenization_seconds','encoder_forward_seconds')}!=cache_meta:raise SystemExit('FEATURE_CACHE_METADATA_MISMATCH')
  emb=np.load(a.feature_cache/'embeddings.npy',mmap_mode='r');X=load_npz(a.feature_cache/'sparse_features.npz');encode_total=float(cm['encoder_total_seconds']);token_s=float(cm['tokenization_seconds']);encoder_s=float(cm['encoder_forward_seconds'])
 else:
  a.feature_cache.mkdir(parents=True,exist_ok=False);t0=time.perf_counter();emb,token_s,encoder_s,session,tokenizer=embed(texts,a.model_dir);encode_total=time.perf_counter()-t0
  X=sparse(texts);np.save(a.feature_cache/'embeddings.npy',emb);save_npz(a.feature_cache/'sparse_features.npz',X,compressed=True)
  cache_meta.update({'encoder_total_seconds':encode_total,'tokenization_seconds':token_s,'encoder_forward_seconds':encoder_s})
  (a.feature_cache/'metadata.json').write_text(json.dumps(cache_meta,indent=2,sort_keys=True)+'\n')
 Xtr,Xdv=X[:ntr],X[ntr:];Ytr=labels;Ydv=np.array([REL.index(f['relation']) for f in flat_dev]);a.out.mkdir(parents=True,exist_ok=False);report={'status':'R61_H1_H2_DEVELOPMENT_SCREEN','registered_commit':head,'runner_sha256':sha(SCRIPT),'verifier_sha256':sha(ROOT/'scripts/verify_r61_h2_dev.py'),'generator_sha256':sha(ROOT/'experiments/r61_faustus_transfer/generate_data.py'),'source_manifest_sha256':sha(a.data_dir/'data_manifest.json'),'train_sha256':sha(a.data_dir/'train.jsonl'),'development_sha256':sha(a.data_dir/'development.jsonl'),'template_manifest_sha256':sha(TEMPLATE),'model_manifest_sha256':sha(MODEL_MANIFEST),'model_artifacts':{z['path']:z['sha256'] for z in json.loads(MODEL_MANIFEST.read_text())['artifacts']},'feature_cache_metadata_sha256':sha(a.feature_cache/'metadata.json'),'feature_cache_embeddings_sha256':sha(a.feature_cache/'embeddings.npy'),'feature_cache_sparse_sha256':sha(a.feature_cache/'sparse_features.npz'),'python':sys.version.split()[0],'platform':platform.platform(),'numpy':np.__version__,'scikit_learn':__import__('sklearn').__version__,'onnxruntime':ort.__version__,'tokenizers':__import__('tokenizers').__version__,'cpu_model':next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),'unknown'),'threads':1,'encoder_total_seconds':encode_total,'tokenization_seconds':token_s,'encoder_forward_seconds':encoder_s,'seed_results':[],'access_boundary':{'confirmation_created':False,'confirmation_scored':False,'raw_text_saved':False}}
 predrecords=[];factrecords=[]
 for seed in SEEDS:
  t=time.perf_counter();B=LogisticRegression(C=1.,max_iter=2000,solver='lbfgs',random_state=seed);B.fit(emb[:ntr],Ytr);fitb=time.perf_counter()-t
  Tb=B.predict_proba(emb[:ntr]);pb=B.predict(emb[ntr:]);t=time.perf_counter();W,b,softinfo=softfit(Xtr,Tb);soft_seconds=time.perf_counter()-t;pc=sm_predict(Xdv,W,b)
  t=time.perf_counter();Es=[]
  best=None
  for Cval in (1e-5,1e-4,1e-3):
   model=LogisticRegression(C=Cval,max_iter=1500,solver='lbfgs',random_state=seed);model.fit(Xtr,Ytr);p=model.predict(Xdv);mf=f1_score(Ydv,p,average='macro')
   if best is None or mf>best[0]+1e-12 or abs(mf-best[0])<=1e-12 and Cval<best[1]:best=(mf,Cval,model,p)
  E=best[2];pe=best[3];fite=time.perf_counter()-t
  predlabels={'B':pb,'C':pc,'E':pe}
  for ii,f in enumerate(flat_dev):factrecords.append({'seed':seed,'fact_id':f['fact_id'],'gold':int(Ydv[ii]),'B':int(pb[ii]),'C':int(pc[ii]),'E':int(pe[ii])})
  # relation predictions yield the fixed path executor answer for every held-out query
  start=len(flat_train)
  for group,arr in predlabels.items():
   per_story=[];cursor=0
   for s in dev:
    q={}
    for f in s['facts']:q[f['fact_id']]=REL[int(arr[cursor])];cursor+=1
    per_story.append(q)
   rr=answer_scores(dev,per_story)
   for rec in rr:predrecords.append({'seed':seed,'method':group,**rec})
  A=exact_cue(dev,tmp,[6]);ra=answer_scores(dev,A);rB=[x for x in predrecords if x['seed']==seed and x['method']=='B'];rC=[x for x in predrecords if x['seed']==seed and x['method']=='C']
  res={'seed':seed,'teacher_dev_answer_accuracy':metrics(rB),'student_dev_answer_accuracy':metrics(rC),'direct_sparse_dev_answer_accuracy':metrics([x for x in predrecords if x['seed']==seed and x['method']=='E']),'exact_cue_dev_answer_accuracy':metrics(ra),'teacher_fact_accuracy':float(np.mean(pb==Ydv)),'student_fact_accuracy':float(np.mean(pc==Ydv)),'direct_sparse_fact_accuracy':float(np.mean(pe==Ydv)),'selected_direct_C':best[1],'teacher_fit_seconds':fitb,'direct_sparse_fit_seconds':fite,'student_softmax_fit':softinfo,'student_fit_seconds':soft_seconds}
  report['seed_results'].append(res)
  modeldir=a.out/f'seed_{seed}';modeldir.mkdir();joblib.dump(B,modeldir/'teacher.joblib',compress=3);np.savez_compressed(modeldir/'student_softmax.npz',W=W,b=b);joblib.dump(E,modeldir/'direct_sparse.joblib',compress=3)
 (a.out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in predrecords));(a.out/'fact_predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in factrecords));
 bacc=float(np.mean([x['teacher_dev_answer_accuracy'] for x in report['seed_results']]));cacc=float(np.mean([x['student_dev_answer_accuracy'] for x in report['seed_results']]));
 report['prediction_sha256']=sha(a.out/'predictions.jsonl');report['fact_prediction_sha256']=sha(a.out/'fact_predictions.jsonl');report['mean_teacher_answer_accuracy']=bacc;report['mean_student_answer_accuracy']=cacc;report['mean_direct_sparse_answer_accuracy']=float(np.mean([x['direct_sparse_dev_answer_accuracy'] for x in report['seed_results']]));report['dev_h1_gate']=bool(bacc>=.95);report['dev_h2_gate']=bool(bacc>=.95 and cacc>=bacc-.02 and all(x['student_softmax_fit']['success'] for x in report['seed_results']));report['h1_h2_gate_decision']='PASS_R61_DEV_ADEQUACY' if report['dev_h1_gate'] or report['dev_h2_gate'] else 'FAIL_R61_DEV_ADEQUACY';report['model_artifact_bytes']={}
 for seed in SEEDS:
  d=a.out/f'seed_{seed}';report['model_artifact_bytes'][str(seed)]={p.name:p.stat().st_size for p in d.iterdir()};report['model_artifact_sha256']={str(seed):{p.name:sha(p) for p in (a.out/f'seed_{seed}').iterdir()} for seed in SEEDS}
 (a.out/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('mean_teacher_answer_accuracy','mean_student_answer_accuracy','mean_direct_sparse_answer_accuracy','dev_h1_gate','dev_h2_gate')},indent=2))
if __name__=='__main__':main()
