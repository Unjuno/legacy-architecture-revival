#!/usr/bin/env python3
"""Independent R32 train/dev replay; intentionally does not import the fit runner."""
from __future__ import annotations
import argparse,hashlib,json,sys,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/'experiments/r32_fire/source_manifest.json';MM=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';DIM=2048

def sh(b):return hashlib.sha256(b).hexdigest()
def fb(p):return sh(Path(p).read_bytes())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def check_data(p,split,m):
 raw=Path(p).read_bytes();got={'bytes':len(raw),'git_blob_sha1':blob(raw),'sha256':sh(raw)}
 exp={'bytes':m[f'{split}_bytes'],'git_blob_sha1':m[f'{split}_git_blob_sha1'],'sha256':m[f'{split}_sha256']}
 if got!=exp:raise SystemExit(f'{split} checksum mismatch before parse')
 return json.loads(raw),got
def gh(t):return sh(' '.join(' '.join(str(x) for x in t).lower().split()).encode())
def render(ts,h,t):
 bef={};aft={}
 for role,e in [('HEAD',h),('TAIL',t)]:
  bef.setdefault(int(e['start']),[]).append((0 if role=='HEAD' else 1,f'__{role}_{e["type"]}_START__'))
  aft.setdefault(int(e['end']),[]).append((0 if role=='TAIL' else 1,f'__{role}_END__'))
 z=[]
 for i in range(len(ts)+1):
  z.extend(v for _,v in sorted(bef.get(i,[])))
  if i<len(ts):z.append(str(ts[i]))
  z.extend(v for _,v in sorted(aft.get(i+1,[])))
 return ' '.join(z)
def construct(rows,order):
 ix={r:i for i,r in enumerate(order)};texts=[];ys=[];groups=[];ids=[]
 for ri,row in enumerate(rows):
  ents=row['entities'];g=gh(row['tokens']);by={}
  for rel in row['relations']:by.setdefault((rel['head'],rel['tail']),set()).add(ix[rel['type']])
  for h,he in enumerate(ents):
   for t,te in enumerate(ents):
    y=np.zeros(len(order),np.uint8)
    for c in by.get((h,t),()):y[c]=1
    texts.append(render(row['tokens'],he,te));ys.append(y);groups.append(g);ids.append([ri,h,t])
 return texts,np.stack(ys),np.asarray(groups),ids
def lex1(text):
 words=text.lower().split();v=np.zeros(DIM,np.int16);features=[]
 for n in range(1,4):
  for i in range(max(0,len(words)-n+1)):features.append('w'+str(n)+':'+' '.join(words[i:i+n]))
 s=' '.join(words)
 for n in range(2,5):
  for i in range(max(0,len(s)-n+1)):features.append('c'+str(n)+':'+s[i:i+n])
 for f in features:
  b=hashlib.blake2b(f.encode(),digest_size=16).digest();j=int.from_bytes(b[:8],'little')%DIM;v[j]+=1 if b[8]&1 else -1
 return np.where(v>=0,1,-1).astype(np.int8)
def lexmat(texts):return np.stack([lex1(x) for x in texts])
def proj():
 g=np.random.Generator(np.random.PCG64(22061206));return g.standard_normal((384,DIM),dtype=np.float32)/np.sqrt(DIM)
def hv(e,p):return np.where(e@p>=0,1,-1).astype(np.int8)
def fit_teacher(x,y):return OneVsRestClassifier(LogisticRegression(C=1.0,solver='liblinear',max_iter=200,random_state=32032),n_jobs=1).fit(x,y)
def probs(m,x):return np.asarray(m.predict_proba(x),dtype=np.float32)
def oof(x,y,g,n):
 out=np.zeros(y.shape,np.float32)
 for tr,va in GroupKFold(n_splits=n).split(x,y,g):out[va]=probs(fit_teacher(x[tr],y[tr]),x[va])
 return out
def proto(x,y):
 p=np.asarray(y,np.float32).T@x.astype(np.float32);return p/np.maximum(np.linalg.norm(p,axis=1,keepdims=True),1e-12)
def scores(x,p):return x.astype(np.float32)@p.T/np.sqrt(DIM)
def f1(y,p):
 tp=np.sum((y==1)&(p==1));fp=np.sum((y==0)&(p==1));fn=np.sum((y==1)&(p==0));return float(2*tp/max(2*tp+fp+fn,1))
def threshold(sc,y):
 vals=np.linspace(-.25,.5,151);return max(((f1(y,(sc>=v).astype(np.uint8)),float(v)) for v in vals),key=lambda a:(a[0],a[1]))[1]
def oof_hdc(x,y,g):
 z=np.zeros(y.shape,np.float32)
 for tr,va in GroupKFold(5).split(x,y,g):z[va]=scores(x[va],proto(x[tr],y[tr]))
 return threshold(z,y),z
def nested(xl,xe,y,g):
 z=np.zeros(y.shape,np.float32)
 for otr,ova in GroupKFold(5).split(xl,y,g):
  soft=np.zeros((len(otr),y.shape[1]),np.float32)
  for itr,iva in GroupKFold(4).split(xe[otr],y[otr],g[otr]):soft[iva]=probs(fit_teacher(xe[otr][itr],y[otr][itr]),xe[otr][iva])
  z[ova]=scores(xl[ova],proto(xl[otr],soft))
 return threshold(z,y),z
def embed(texts,model_dir,manifest):
 import onnxruntime as ort
 from tokenizers import Tokenizer
 md=Path(model_dir)
 for rec in manifest['artifacts']:
  p=md/rec['path']
  if p.stat().st_size!=rec['size_bytes'] or fb(p)!=rec['sha256']:raise SystemExit('pinned encoder artifact mismatch')
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 sess=ort.InferenceSession(str(md/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(md/'tokenizer.json'));tok.enable_truncation(max_length=128)
 names={x.name:x.type for x in sess.get_inputs()};on=sess.get_outputs()[0].name;allx=[]
 for st in range(0,len(texts),32):
  es=tok.encode_batch(texts[st:st+32]);m=max(len(x.ids) for x in es);ids=np.zeros((len(es),m),np.int64);att=np.zeros_like(ids);typ=np.zeros_like(ids)
  for i,e in enumerate(es):ids[i,:len(e.ids)]=e.ids;att[i,:len(e.ids)]=e.attention_mask;typ[i,:len(e.ids)]=e.type_ids
  feed={}
  for k,v in [('input_ids',ids),('attention_mask',att),('token_type_ids',typ)]:
   if k in names:feed[k]=v if 'int64' in names[k] else v.astype(np.int32)
  out=sess.run([on],feed)[0]
  if out.ndim==3:
   mask=att[:,:,None].astype(out.dtype);out=(out*mask).sum(1)/np.maximum(mask.sum(1),1e-9)
  if out.shape[1]!=384:raise SystemExit('unexpected encoder width')
  out=out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-12);allx.append(out.astype(np.float32))
 return np.concatenate(allx)
def main():
 a=argparse.ArgumentParser();a.add_argument('--train',required=True);a.add_argument('--dev',required=True);a.add_argument('--model-dir',required=True);a.add_argument('--result-dir',required=True);a.add_argument('--out',required=True);x=a.parse_args();threadpool_limits(1)
 sm=json.loads(SRC.read_text());mm=json.loads(MM.read_text());res=json.loads((Path(x.result_dir)/'dev_result.json').read_text());models=np.load(Path(x.result_dir)/'models.npz')
 if fb(SRC)!=res['source']['train_manifest_sha256'] or fb(MM)!=sm['sentence_encoder_manifest_sha256'] or fb(Path(x.result_dir)/'models.npz')!=res['models_sha256']:raise SystemExit('manifest/model archive hash mismatch')
 student_manifest=json.loads((Path(x.result_dir)/'student_deploy_manifest.json').read_text());student_blob=Path(x.result_dir)/'student_deploy.npz'
 if fb(student_blob)!=student_manifest['artifact_sha256'] or student_blob.stat().st_size!=student_manifest['artifact_bytes']:raise SystemExit('student deployment artifact checksum mismatch')
 train,th=check_data(x.train,'train',sm);dev,dh=check_data(x.dev,'dev',sm)
 if th!=res['source']['train'] or dh!=res['source']['dev']:raise SystemExit('source identity mismatch')
 order=sorted({r['type'] for row in train for r in row['relations']});tx,y,g,ids=construct(train,order);dx,dy,dg,dids=construct(dev,order)
 if ids!=res['train_pair_ids'] or dids!=res['dev_pair_ids'] or order!=res['relation_label_order'] or dg.tolist()!=res['dev_group_fingerprints']:raise SystemExit('pair reconstruction mismatch')
 if set(g.tolist())&set(dg.tolist()):raise SystemExit('train/dev sentence group overlap')
 X=lexmat(tx);DX=lexmat(dx);E=embed(tx,x.model_dir,mm);DE=embed(dx,x.model_dir,mm);P=models['projection'];HX=hv(E,P);DHX=hv(DE,P)
 if not np.allclose(proto(X,y),models['proto_A'],atol=1e-6):raise SystemExit('A prototype mismatch')
 if not np.allclose(proto(HX,y),models['proto_B'],atol=1e-6):raise SystemExit('B prototype mismatch')
 soft=oof(E,y,g,5)
 if not np.allclose(soft,models['train_oof_teacher_probs'],atol=1e-6):raise SystemExit('teacher OOF probability mismatch')
 if not np.allclose(proto(X,soft),models['proto_C'],atol=1e-6):raise SystemExit('C prototype mismatch')
 chosen='A_lexical_hdc' if f1(dy,(scores(DX,models['proto_A'])>=models['thresholds'][0]).astype(np.uint8))>=f1(dy,(scores(DX,models['proto_C'])>=models['thresholds'][2]).astype(np.uint8)) else 'C_soft_distilled_hdc'
 if chosen!=res['h2_primary_student_selected_by_dev'] or chosen!=student_manifest['method']:raise SystemExit('dev student selection mismatch')
 teacher=fit_teacher(E,y)
 coef=np.stack([q.coef_ for q in teacher.estimators_]);inter=np.array([q.intercept_[0] for q in teacher.estimators_])
 if not np.allclose(coef,models['teacher_coef'],atol=1e-6) or not np.allclose(inter,models['teacher_intercept'],atol=1e-6):raise SystemExit('teacher refit mismatch')
 scA=scores(DX,models['proto_A']);scB=scores(DHX,models['proto_B']);scC=scores(DX,models['proto_C']);ths=models['thresholds'];pA=(scA>=ths[0]);pB=(scB>=ths[1]);pC=(scC>=ths[2]);pD=probs(teacher,DE)>=.5
 z0=np.maximum(DX.astype(np.float32)@models['mlp0_w0']+models['mlp0_b0'],0);pE=1/(1+np.exp(-(z0@models['mlp0_w1']+models['mlp0_b1'])))>=.5
 preds={'A_lexical_hdc':pA,'B_minilm_hdc':pB,'C_soft_distilled_hdc':pC,'D_minilm_teacher':pD,'E_mlp_seed_32032':pE}
 for i,p in enumerate(preds.values()):
  if not np.array_equal(p.astype(np.uint8),np.asarray([row[list(preds.keys())[i]] for row in res['dev_predictions']],np.uint8)):raise SystemExit(f'dev prediction mismatch {list(preds)[i]}')
 met={k:f1(dy,v) for k,v in preds.items()};saved={k:v['micro_f1'] for k,v in res['dev_metrics'].items()}
 if any(abs(met[k]-saved[k])>1e-12 for k in met):raise SystemExit('dev metric mismatch')
 # Independently replay the registered train-only OOF score arrays and thresholds.
 ta,ca=oof_hdc(X,y,g);tb,cb=oof_hdc(HX,y,g);tc,cc=nested(X,E,y,g)
 if not (np.allclose(ca,models['train_cv_scores_A'],atol=1e-6) and np.allclose(cb,models['train_cv_scores_B'],atol=1e-6) and np.allclose(cc,models['train_nested_cv_scores_C'],atol=1e-6)):raise SystemExit('HDC CV score mismatch')
 if not np.allclose([ta,tb,tc],ths,atol=0,rtol=0):raise SystemExit('threshold mismatch')
 fit=MLPClassifier(hidden_layer_sizes=(64,),activation='relu',solver='adam',alpha=1e-4,batch_size=256,learning_rate_init=.001,max_iter=50,random_state=32032,early_stopping=False,tol=1e-4,n_iter_no_change=10)
 with warnings.catch_warnings(record=True) as ws:
  warnings.simplefilter('always');fit.fit(X.astype(np.float32),y)
 if not np.allclose(fit.coefs_[0],models['mlp0_w0'],atol=1e-6) or not np.allclose(fit.coefs_[1],models['mlp0_w1'],atol=1e-6):raise SystemExit('primary MLP refit mismatch')
 if int(fit.n_iter_)!=res['h3_primary_comparator']['n_iter'] or (int(fit.n_iter_)<50 and not any(isinstance(w.message,ConvergenceWarning) for w in ws))!=res['h3_primary_comparator']['converged']:raise SystemExit('primary MLP convergence record mismatch')
 out={'audit':'PASS_R32_INDEPENDENT_TRAIN_DEV_REPLAY','train_source':th,'dev_source':dh,'train_pairs':len(y),'dev_pairs':len(dy),'pair_targets_match':True,'HDC_prototypes_match':True,'teacher_OOF_and_full_refit_match':True,'train_CV_scores_and_thresholds_match':True,'dev_predictions_match':True,'dev_micro_f1':met,'primary_MLP_refit_match':True,'test_opened':False,'verifier_sha256':fb(Path(__file__))}
 Path(x.out).parent.mkdir(parents=True,exist_ok=True);Path(x.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
