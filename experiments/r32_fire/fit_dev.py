#!/usr/bin/env python3
"""R32 frozen train+single-dev evaluation for multi-label FIRE HDC transfer."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits,threadpool_info
ROOT=Path(__file__).resolve().parents[2];D=2048;SEEDS=[32032,32033,32034]
SOURCE=ROOT/'experiments/r32_fire/source_manifest.json';MODEL_MANIFEST=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def file_sha(p:Path)->str:return sha(p.read_bytes())
def gitblob(b:bytes)->str:return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def verify_payload(p:Path,split:str,m:dict):
 b=p.read_bytes(); expected={'bytes':m[f'{split}_bytes'],'git_blob_sha1':m[f'{split}_git_blob_sha1'],'sha256':m[f'{split}_sha256']}
 got={'bytes':len(b),'git_blob_sha1':gitblob(b),'sha256':sha(b)}
 if got!=expected:raise RuntimeError(f'{split} payload integrity mismatch: {got}')
 return json.loads(b),got

def group_hash(tokens):return sha(' '.join(' '.join(map(str,tokens)).lower().split()).encode())
def marked(tokens,head,tail):
 before={};after={};
 for role,e,typ in [('HEAD',head,'H'),('TAIL',tail,'T')]:
  s=int(e['start']);z=int(e['end']);kind=e['type']
  before.setdefault(s,[]).append((0 if role=='HEAD' else 1,f'__{role}_{kind}_START__'))
  after.setdefault(z,[]).append((0 if role=='TAIL' else 1,f'__{role}_END__'))
 out=[]
 for pos in range(len(tokens)+1):
  out.extend(x for _,x in sorted(before.get(pos,[])))
  if pos<len(tokens):out.append(str(tokens[pos]))
  out.extend(x for _,x in sorted(after.get(pos+1,[])))
 return ' '.join(out)
def build_split(rows,relation_order):
 ri={x:i for i,x in enumerate(relation_order)};texts=[];ys=[];groups=[];ids=[];bad=0
 for row_i,row in enumerate(rows):
  ents=row['entities'];g=group_hash(row['tokens']);labels={}
  for rel in row['relations']:
   h,t,k=int(rel['head']),int(rel['tail']),rel['type']
   if not(0<=h<len(ents) and 0<=t<len(ents) and k in ri):bad+=1;continue
   labels.setdefault((h,t),set()).add(ri[k])
  for h,head in enumerate(ents):
   for t,tail in enumerate(ents):
    texts.append(marked(row['tokens'],head,tail));y=np.zeros(len(relation_order),np.uint8)
    for k in labels.get((h,t),()):y[k]=1
    ys.append(y);groups.append(g);ids.append([row_i,h,t])
 return texts,np.stack(ys),np.asarray(groups),ids,bad

def lexical_one(text):
 words=text.lower().split();v=np.zeros(D,np.int16);features=[]
 for n in range(1,4):
  for i in range(max(0,len(words)-n+1)):features.append('w'+str(n)+':'+' '.join(words[i:i+n]))
 flat=' '.join(words)
 for n in range(2,5):
  for i in range(max(0,len(flat)-n+1)):features.append('c'+str(n)+':'+flat[i:i+n])
 for f in features:
  b=hashlib.blake2b(f.encode(),digest_size=16).digest();i=int.from_bytes(b[:8],'little')%D;v[i]+=1 if (b[8]&1) else -1
 return np.where(v>=0,1,-1).astype(np.int8)
def lexical_matrix(texts):return np.stack([lexical_one(x) for x in texts])
def projection():
 rng=np.random.Generator(np.random.PCG64(22061206));return rng.standard_normal((384,D),dtype=np.float32)/np.sqrt(D)
def binarize(emb,proj):return np.where(emb@proj>=0,1,-1).astype(np.int8)
def fit_teacher(X,Y):
 return OneVsRestClassifier(LogisticRegression(C=1.0,solver='liblinear',max_iter=200,random_state=32032),n_jobs=1).fit(X,Y)
def teacher_probs(model,X):return np.asarray(model.predict_proba(X),dtype=np.float32)
def oof_teacher(X,Y,groups,n_splits=5):
 out=np.zeros_like(Y,dtype=np.float32);folds=GroupKFold(n_splits=n_splits)
 for tr,va in folds.split(X,Y,groups):out[va]=teacher_probs(fit_teacher(X[tr],Y[tr]),X[va])
 return out
def prototypes(X,Y):
 p=np.asarray(Y,dtype=np.float32).T@X.astype(np.float32);n=np.linalg.norm(p,axis=1,keepdims=True);return p/np.maximum(n,1e-12)
def cosine_scores(X,P):return X.astype(np.float32)@P.T/np.sqrt(D)
def micro_f1(y,p):
 tp=int(np.sum((y==1)&(p==1)));fp=int(np.sum((y==0)&(p==1)));fn=int(np.sum((y==1)&(p==0)));return 2*tp/max(2*tp+fp+fn,1)
def choose_threshold(scores,y):
 vals=np.linspace(-0.25,0.5,151);cand=[]
 for th in vals:cand.append((micro_f1(y,(scores>=th).astype(np.uint8)),float(th)))
 return max(cand,key=lambda z:(z[0],z[1]))[1]
def oof_hdc_threshold(X,Y,groups):
 scores=np.zeros(Y.shape,np.float32)
 for tr,va in GroupKFold(5).split(X,Y,groups):scores[va]=cosine_scores(X[va],prototypes(X[tr],Y[tr]))
 return choose_threshold(scores,Y),scores
def nested_soft_threshold(Xlex,Xemb,Y,groups):
 scores=np.zeros(Y.shape,np.float32);outer=GroupKFold(5)
 for otr,ova in outer.split(Xlex,Y,groups):
  inner=GroupKFold(4);soft=np.zeros((len(otr),Y.shape[1]),np.float32);g=groups[otr];
  for itr,iva in inner.split(Xemb[otr],Y[otr],g):
   soft[iva]=teacher_probs(fit_teacher(Xemb[otr][itr],Y[otr][itr]),Xemb[otr][iva])
  scores[ova]=cosine_scores(Xlex[ova],prototypes(Xlex[otr],soft))
 return choose_threshold(scores,Y),scores
def metrics(y,p,order):
 per={}
 for k,name in enumerate(order):
  tp=int(np.sum((y[:,k]==1)&(p[:,k]==1)));fp=int(np.sum((y[:,k]==0)&(p[:,k]==1)));fn=int(np.sum((y[:,k]==1)&(p[:,k]==0)));per[name]={'tp':tp,'fp':fp,'fn':fn,'f1':2*tp/max(2*tp+fp+fn,1)}
 return {'micro_f1':micro_f1(y,p),'exact_set_accuracy':float(np.mean(np.all(y==p,axis=1))),'positive_targets':int(y.sum()),'predicted_labels':int(p.sum()),'per_relation':per}
def main(train_path,dev_path,model_dir,out):
 start=time.perf_counter();threadpool_limits(1);sm=json.loads(SOURCE.read_text());mm=json.loads(MODEL_MANIFEST.read_text())
 if file_sha(MODEL_MANIFEST)!=sm['sentence_encoder_manifest_sha256']:raise RuntimeError('encoder manifest hash mismatch')
 train,train_src=verify_payload(train_path,'train',sm);dev,dev_src=verify_payload(dev_path,'dev',sm)
 if len(train)!=sm['expected_train_rows'] or len(dev)!=sm['expected_dev_rows']:raise RuntimeError('unexpected split row count')
 relorder=sorted({r['type'] for row in train for r in row['relations']})
 if len(relorder)!=18:raise RuntimeError('unexpected relation label vocabulary')
 tt,Y,g,ids,bad=build_split(train,relorder);dt,DY,dg,dids,dbad=build_split(dev,relorder)
 if bad or dbad:raise RuntimeError('invalid relation refs')
 if set(g.tolist())&set(dg.tolist()):raise RuntimeError('exact normalized sentence group overlaps train and dev')
 sys.path.insert(0,str(ROOT/'experiments/r18_minilm_h1'));import run_candidate as r18
 arts=r18.download_assets(model_dir,mm)
 import onnxruntime as ort
 from tokenizers import Tokenizer
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 t=time.perf_counter();sess=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));session_s=time.perf_counter()-t
 with threadpool_limits(1):
  emb_train,tok_s1,enc_s1=r18.embed_texts(tt,tok,sess,batch_size=32)
  emb_dev,tok_s2,enc_s2=r18.embed_texts(dt,tok,sess,batch_size=32)
 X=lexical_matrix(tt);DX=lexical_matrix(dt);proj=projection();HX=binarize(emb_train,proj);DHX=binarize(emb_dev,proj)
 # H1: same HDC executor, lexical vs contextual representation.
 thA,cvA=oof_hdc_threshold(X,Y,g);thB,cvB=oof_hdc_threshold(HX,Y,g)
 PA=prototypes(X,Y);PB=prototypes(HX,Y)
 # Teacher OOF probabilities are fold-held-out at sentence level.
 t=time.perf_counter();soft=oof_teacher(emb_train,Y,g,5);teacher_oof_s=time.perf_counter()-t
 thC,cvC=nested_soft_threshold(X,emb_train,Y,g)
 PC=prototypes(X,soft)
 teacher=fit_teacher(emb_train,Y)
 # H3 same lexical HDC input; primary seed plus fixed sensitivity seeds.
 mlps=[];mlp_logs=[]
 for seed in SEEDS:
  clf=MLPClassifier(hidden_layer_sizes=(64,),activation='relu',solver='adam',alpha=1e-4,batch_size=256,learning_rate_init=.001,max_iter=50,random_state=seed,early_stopping=False,tol=1e-4,n_iter_no_change=10)
  with warnings.catch_warnings(record=True) as ws:
   warnings.simplefilter('always');clf.fit(X.astype(np.float32),Y)
  mlps.append(clf);mlp_logs.append({'seed':seed,'n_iter':int(clf.n_iter_),'converged':int(clf.n_iter_)<50 and not any(isinstance(w.message,ConvergenceWarning) for w in ws),'warnings':[str(w.message) for w in ws]})
 # One registered dev pass; no test data read.
 sA=cosine_scores(DX,PA);sB=cosine_scores(DHX,PB);sC=cosine_scores(DX,PC)
 pred={'A_lexical_hdc':(sA>=thA).astype(np.uint8),'B_minilm_hdc':(sB>=thB).astype(np.uint8),'C_soft_distilled_hdc':(sC>=thC).astype(np.uint8),'D_minilm_teacher':(teacher_probs(teacher,emb_dev)>=.5).astype(np.uint8)}
 for i,clf in enumerate(mlps):pred[f'E_mlp_seed_{SEEDS[i]}']=(clf.predict_proba(DX.astype(np.float32))>=.5).astype(np.uint8)
 mets={k:metrics(DY,v,relorder) for k,v in pred.items()}
 primary_student=max([('A_lexical_hdc',mets['A_lexical_hdc']['micro_f1']),('C_soft_distilled_hdc',mets['C_soft_distilled_hdc']['micro_f1'])],key=lambda x:(x[1],x[0]=='A_lexical_hdc'))[0]
 primary_mlp=mlp_logs[0];h3_dev_adequate=primary_mlp['converged'] and mets['E_mlp_seed_32032']['micro_f1']>=.5
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 teacher_bytes=sum(x['bytes'] for x in arts.values())+sum(e.coef_.nbytes+e.intercept_.nbytes for e in teacher.estimators_)
 student_proto=PA if primary_student=='A_lexical_hdc' else PC
 student_threshold=thA if primary_student=='A_lexical_hdc' else thC
 np.savez_compressed(out/'student_deploy.npz',prototype=student_proto,threshold=np.array(student_threshold,dtype=np.float32))
 student_bytes=(out/'student_deploy.npz').stat().st_size
 (out/'student_deploy_manifest.json').write_text(json.dumps({'method':primary_student,'dimension':D,'feature':'deterministic hashed lexical n-gram bipolar vector','runtime_attention':False,'artifact_sha256':file_sha(out/'student_deploy.npz'),'artifact_bytes':student_bytes},indent=2,sort_keys=True)+'\n')
 h2_dev_adequate=mets['D_minilm_teacher']['micro_f1']>=.5
 h2_pretest_ready=h2_dev_adequate and student_bytes<=teacher_bytes
 # Keep only model arrays, ids and predictions; never sentence payload.
 np.savez_compressed(out/'models.npz',proto_A=PA,proto_B=PB,proto_C=PC,projection=proj,teacher_coef=np.stack([e.coef_ for e in teacher.estimators_]),teacher_intercept=np.array([e.intercept_[0] for e in teacher.estimators_]),mlp0_w0=mlps[0].coefs_[0],mlp0_w1=mlps[0].coefs_[1],mlp0_b0=mlps[0].intercepts_[0],mlp0_b1=mlps[0].intercepts_[1],thresholds=np.array([thA,thB,thC]),train_oof_teacher_probs=soft,train_cv_scores_A=cvA,train_cv_scores_B=cvB,train_nested_cv_scores_C=cvC)
 prediction_rows=[]
 for i,pair in enumerate(dids):prediction_rows.append({'source_pair':pair,'gold':DY[i].astype(int).tolist(),**{k:v[i].astype(int).tolist() for k,v in pred.items()}})
 result={'study':'R32 FIRE multi-label HDC and attention-free transfer','status':'DEV_FIT_COMPLETE_TEST_NOT_RUN','source':{'train':train_src,'dev':dev_src,'train_manifest_sha256':file_sha(SOURCE),'model_manifest_sha256':file_sha(MODEL_MANIFEST)},'model_artifacts':arts,'relation_label_order':relorder,'train_rows':len(train),'dev_rows':len(dev),'train_pair_count':len(Y),'dev_pair_count':len(DY),'train_sentence_group_count':len(set(g.tolist())),'dev_sentence_group_count':len(set(dg.tolist())),'train_pair_ids':ids,'dev_pair_ids':dids,'dev_group_fingerprints':dg.tolist(),'thresholds':{'A_lexical_hdc':thA,'B_minilm_hdc':thB,'C_soft_distilled_hdc':thC,'teacher':.5,'mlp':.5},'dev_metrics':mets,'h2_primary_student_selected_by_dev':primary_student,'h2_teacher_dev_adequate':h2_dev_adequate,'h2_pretest_ready':h2_pretest_ready,'h3_primary_comparator':{'seed':SEEDS[0],**primary_mlp,'adequate':h3_dev_adequate},'mlp_seeds':mlp_logs,'timing':{'miniLM_session_init_s':session_s,'train_tokenization_s':tok_s1,'train_encoder_s':enc_s1,'dev_tokenization_s':tok_s2,'dev_encoder_s':enc_s2,'teacher_oof_s':teacher_oof_s,'batch_size':32,'ort_threads':1,'threadpool_info':threadpool_info()},'memory':{'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'teacher_serialized_bytes':teacher_bytes,'primary_student_serialized_bytes':student_bytes,'primary_student_artifact_sha256':file_sha(out/'student_deploy.npz'),'model_archive_bytes':(out/'models.npz').stat().st_size},'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu_model':next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.lower().startswith('model name')),None),'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'onnxruntime':ort.__version__,'tokenizers':__import__('tokenizers').__version__,'elapsed_s':time.perf_counter()-start},'dev_predictions':prediction_rows,'test_opened':False,'runner_sha256':file_sha(Path(__file__))}
 result['models_sha256']=file_sha(out/'models.npz')
 (out/'dev_result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':result['status'],'dev_metrics':{k:v['micro_f1'] for k,v in mets.items()},'h2_primary_student':primary_student,'h3_dev_adequate':h3_dev_adequate,'test_opened':False,'elapsed_s':result['environment']['elapsed_s']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--train',type=Path,required=True);p.add_argument('--dev',type=Path,required=True);p.add_argument('--model-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.train,a.dev,a.model_dir,a.out)
