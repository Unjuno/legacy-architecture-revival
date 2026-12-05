#!/usr/bin/env python3
"""Independent R24 data/embedding/episode/prediction and analysis replay."""
from __future__ import annotations
import argparse,hashlib,json,math,unicodedata,platform,resource,os,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];D=10000
R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json';R23=ROOT/'results/fewrel_positional_hdc_20261205_r1/train_only.json';MAN=ROOT/'experiments/r24_fewrel_minilm_hdc/source_manifest.json';MODEL=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def sample(data,excluded):
 avail={r:[i for i in range(len(rows)) if f'{r}:{i}' not in excluded] for r,rows in data.items()};out=[]
 for seed in [62120601,62120602,62120603,62120604]:
  rng=np.random.Generator(np.random.PCG64(seed))
  for j in range(30):
   cls=list(rng.choice(sorted(avail),5,replace=False));s=[];q=[]
   for lab,r in enumerate(cls):
    ix=rng.choice(avail[r],15,replace=False).tolist();s.extend([{'relation':r,'label':lab,'source_index':int(k)} for k in ix[:5]]);q.extend([{'relation':r,'label':lab,'source_index':int(k)} for k in ix[5:]])
   out.append({'episode_id':f'r24-{seed}-{j:03d}','seed':seed,'classes':cls,'support':s,'queries':q})
 return out
def marked(tokens,h,t):
 hs,he=min(h),max(h)+1;ts,te=min(t),max(t)+1
 if max(hs,ts)<min(he,te):raise ValueError('overlap')
 out=[]
 for i,word in enumerate(tokens):
  if i==hs:out.append('[HEAD]')
  if i==ts:out.append('[TAIL]')
  out.append(str(word))
  if i+1==he:out.append('[/HEAD]')
  if i+1==te:out.append('[/TAIL]')
 return ' '.join(out)
def lexical(text):
 w=text.lower().split();fs=[]
 for n in range(2,6):fs.extend([('w'+str(n)+':'+' '.join(w[i:i+n]),1.) for i in range(len(w)-n+1)])
 c=' '.join(w)
 for n in range(2,6):fs.extend([('c'+str(n)+':'+c[i:i+n],.5) for i in range(len(c)-n+1)])
 v=np.zeros(D,np.float32)
 for f,z in fs:
  b=hashlib.sha256(f.encode()).digest();v[int.from_bytes(b[:8],'little')%D]+=z*(1 if b[8]&1 else -1)
 return v/max(np.linalg.norm(v),1e-12)
def embed_all(texts,model_dir):
 import onnxruntime as ort
 from tokenizers import Tokenizer
 mf=json.loads(MODEL.read_text());
 for x in mf['artifacts']:
  p=model_dir/x['path']
  if p.stat().st_size!=x['size_bytes'] or sha(p)!=x['sha256']:raise AssertionError('model artifact mismatch '+x['path'])
 tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));tok.enable_truncation(max_length=128)
 opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1;opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 sess=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opt,providers=['CPUExecutionProvider']);ins={x.name:x.type for x in sess.get_inputs()};out=sess.get_outputs()[0].name;rows=[]
 for st in range(0,len(texts),32):
  toks=tok.encode_batch(texts[st:st+32]);w=max(len(x.ids) for x in toks);ids=np.zeros((len(toks),w),np.int64);mask=np.zeros_like(ids);types=np.zeros_like(ids)
  for i,x in enumerate(toks):ids[i,:len(x.ids)]=x.ids;mask[i,:len(x.ids)]=x.attention_mask;types[i,:len(x.ids)]=x.type_ids
  feed={}
  for n,v in [('input_ids',ids),('attention_mask',mask),('token_type_ids',types)]:
   if n in ins:feed[n]=v if 'int64' in ins[n] else v.astype(np.int32)
  h=sess.run([out],feed)[0]
  if h.ndim==3:
   m=mask[...,None].astype(h.dtype);h=(h*m).sum(1)/np.maximum(m.sum(1),1e-9)
  h=h/np.maximum(np.linalg.norm(h,axis=1,keepdims=True),1e-12);rows.extend(h.astype(np.float32))
 return np.stack(rows),ort.__version__,__import__('tokenizers').__version__
def project(E):
 g=np.random.Generator(np.random.PCG64(22061206));R=g.standard_normal((E.shape[1],D),dtype=np.float32)/np.sqrt(D);z=E@R;return np.where(z>=0,1.,-1.).astype(np.float32)
def pred_hdc(H,ep):
 s=ep['support'];q=ep['queries'];sy=np.array([x['label'] for x in s]);sv=np.stack([H[(x['relation'],x['source_index'])] for x in s]);qy=np.array([x['label'] for x in q]);qv=np.stack([H[(x['relation'],x['source_index'])] for x in q]);P=[]
 for lab in range(5):
  z=sv[sy==lab].sum(0);P.append(z/max(np.linalg.norm(z),1e-12))
 yp=np.argmax(qv@np.stack(P).T,axis=1);return {'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':qy.tolist(),'pred':yp.tolist(),'n_correct':int(np.sum(qy==yp)),'n':len(qy)}
def boot(a,b,seed,n=10000):
 d={s:[] for s in sorted(set(x['seed'] for x in a))}
 for x,y in zip(a,b):d[x['seed']].append(y['n_correct']/y['n']-x['n_correct']/x['n'])
 rng=np.random.Generator(np.random.PCG64(seed));vals=[];ss=list(d)
 for _ in range(n):
  cl=rng.choice(ss,len(ss),replace=True);z=[]
  for s in cl:z.extend([d[s][i] for i in rng.integers(0,len(d[s]),len(d[s]))])
  vals.append(np.mean(z))
 return {'mean':float(np.mean([np.mean(v) for v in d.values()])),'ci95':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],'resamples':n,'seed':seed}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--model-dir',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();run=json.loads(a.archive.read_text());manifest=json.loads(MAN.read_text());data=json.loads(a.data.read_text())
 if blob(a.data)!=manifest['train_blob_sha1'] or sha(a.data)!=manifest['train_sha256']:raise AssertionError('dataset integrity')
 r22=json.loads(R22.read_text());r23=json.loads(R23.read_text());e22=set(r22['source_instances']);e23=set(r23['source_ids']);excluded=e22|e23
 if sha(R22)!=manifest['r22_episode_archive_sha256'] or sha(R23)!=manifest['r23_episode_archive_sha256']:raise AssertionError('exclusion archive changed')
 if sha(MODEL)!=manifest['model_manifest_sha256'] or run['model_manifest_sha256']!=sha(MODEL):raise AssertionError('model manifest changed')
 if run['source_manifest_sha256']!=sha(MAN):raise AssertionError('source manifest changed')
 if hashlib.sha256('\n'.join(sorted(e22)).encode()).hexdigest()!=manifest['r22_excluded_ids_sha256'] or hashlib.sha256('\n'.join(sorted(e23)).encode()).hexdigest()!=manifest['r23_excluded_ids_sha256']:raise AssertionError('excluded IDs hash')
 eps=sample(data,excluded)
 if eps!=run['episodes']:raise AssertionError('episode manifest mismatch')
 used=sorted({(z['relation'],z['source_index']) for ep in eps for z in ep['support']+ep['queries']})
 if run['source_ids']!=[f'{r}:{i}' for r,i in used]:raise AssertionError('source list mismatch')
 texts=[]
 for r,i in used:
  x=data[r][i];texts.append(marked(x['tokens'],x['h'][2][0],x['t'][2][0]))
 E,ortv,tokv=embed_all(texts,a.model_dir);binary=project(E);A={};B={};
 for ix,(r,i) in enumerate(used):A[(r,i)]=lexical(texts[ix]);B[(r,i)]=binary[ix]
 pa=[];pb=[];pc=[];fit=[];qC=[];fit_records=[]
 for ep in eps:
  pa.append(pred_hdc(A,ep));pb.append(pred_hdc(B,ep))
  X=np.stack([B[(z['relation'],z['source_index'])] for z in ep['support']]);y=np.array([z['label'] for z in ep['support']]);Q=np.stack([B[(z['relation'],z['source_index'])] for z in ep['queries']]);qy=np.array([z['label'] for z in ep['queries']]);clf=LogisticRegression(C=.1,solver='lbfgs',max_iter=200,random_state=20261205)
  with threadpool_limits(limits=1):
   with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always');clf.fit(X,y);yp=clf.predict(Q);fit_records.append({'n_iter':clf.n_iter_.tolist(),'warnings':[str(w.message) for w in ws]})
  fit.append(clf.n_iter_.tolist());pc.append({'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':qy.tolist(),'pred':yp.tolist(),'n_correct':int(np.sum(yp==qy)),'n':len(qy)})
 if pa!=run['predictions']['A_lexical_hdc'] or pb!=run['predictions']['B_minilm_hdc'] or pc!=run['predictions']['C_logistic_same_hv']:raise AssertionError('predictions differ on independent replay')
 if fit_records!=run['logistic_fit']:raise AssertionError('logistic convergence records mismatch')
 if run['model_revision']!=json.loads(MODEL.read_text())['immutable_revision']:raise AssertionError('model revision mismatch')
 aA=np.mean([x['n_correct']/x['n'] for x in pa]);aB=np.mean([x['n_correct']/x['n'] for x in pb]);aC=np.mean([x['n_correct']/x['n'] for x in pc]);h1=boot(pa,pb,20261206)
 Cadequate=aC>=.5 and not any(rec['warnings'] for rec in fit_records)
 timing=run['timing'];speed=timing['C_full_task_seconds']/timing['B_full_task_seconds'] if timing['B_full_task_seconds'] else None
 common=timing['common_encoder_projection_seconds']/len(eps);btimes=timing['B_prototype_query_seconds_by_episode'];ctimes=[x+y for x,y in zip(timing['C_fit_seconds_by_episode'],timing['C_query_seconds_by_episode'])];rng=np.random.Generator(np.random.PCG64(20261207));clusters=sorted(set(x['seed'] for x in eps));speed_samples=[]
 byseed={s:[] for s in clusters}
 for i,e in enumerate(eps):byseed[e['seed']].append(i)
 for _ in range(10000):
  chosen=rng.choice(clusters,len(clusters),replace=True);bi=[];ci=[]
  for ss in chosen:
   ids=rng.choice(byseed[ss],len(byseed[ss]),replace=True);bi.extend([common+btimes[j] for j in ids]);ci.extend([common+ctimes[j] for j in ids])
  speed_samples.append(float(np.mean(ci)/np.mean(bi)))
 speed_ci=[float(np.quantile(speed_samples,.025)),float(np.quantile(speed_samples,.975))]
 dec1='PASS' if aB>=.5 and h1['mean']>=.03 and h1['ci95'][0]>0 else ('FAIL' if aB<.5 or h1['ci95'][1]<.03 else 'UNCERTAIN')
 h3diff=boot(pc,pb,20261207);dec3='NOT_RUN_COMPARATOR_INADEQUATE' if not Cadequate else ('PASS_NARROW' if h3diff['ci95'][0]>-.01 and speed_ci[0]>=2 else ('FAIL_NARROW' if h3diff['ci95'][1]<-.01 or speed_ci[1]<2 else 'UNCERTAIN'))
 report={'audit':'PASS_R24_INDEPENDENT_REPLAY','episodes':len(eps),'queries':sum(x['n'] for x in pa),'unique_examples':len(used),'excluded_r22_ids':len(e22),'excluded_r23_ids':len(e23),'accuracy':{'A_lexical_hdc':float(aA),'B_minilm_hdc':float(aB),'C_logistic_same_hv':float(aC)},'H1_B_minus_A':h1,'H1_decision':dec1,'C_adequacy':Cadequate,'H3_B_minus_C':h3diff,'C_over_B_complete_path_time_ratio':{'mean':speed,'ci95':speed_ci,'resamples':10000,'seed':20261207},'H3_decision':dec3,'model_runtime_versions':{'onnxruntime':ortv,'tokenizers':tokv},'dataset_sha256':sha(a.data),'archive_sha256':sha(a.archive)}
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
