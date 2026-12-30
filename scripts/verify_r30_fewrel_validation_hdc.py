#!/usr/bin/env python3
"""Independent R30 public-validation data/embedding/episode/prediction and analysis replay."""
from __future__ import annotations
import argparse,hashlib,json,math,unicodedata,platform,resource,os,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];D=10000
MAN=ROOT/'experiments/r30_fewrel_validation_hdc/source_manifest.json';MODEL=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def sample(data):
 avail={r:list(range(len(rows))) for r,rows in data.items()};out=[]
 for seed in [63012001,63012002,63012003,63012004]:
  rng=np.random.Generator(np.random.PCG64(seed))
  for j in range(30):
   cls=list(rng.choice(sorted(avail),5,replace=False));sup=[];qry=[]
   for lab,r in enumerate(cls):
    ix=rng.choice(avail[r],15,replace=False).tolist();sup.extend([{'relation':r,'label':lab,'source_index':int(k)} for k in ix[:5]]);qry.extend([{'relation':r,'label':lab,'source_index':int(k)} for k in ix[5:]])
   out.append({'episode_id':f'r30-{seed}-{j:03d}','seed':seed,'classes':cls,'support':sup,'queries':qry})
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
def boot(eps,a,b,seed,n=10000):
 # Paired query-level correctness differences, clustered by relation class,
 # then by seed and resampled episode within each relation/seed cell.
 cells={}
 for ep,pa,pb in zip(eps,a,b):
  rels=ep['classes']; q=ep['queries']; by={r:[] for r in rels}
  for j,item in enumerate(q):
   rel=item['relation']; by[rel].append(float((pb['pred'][j]==pb['gold'][j])-(pa['pred'][j]==pa['gold'][j])))
  for rel,vals in by.items():cells.setdefault((ep['seed'],rel),[]).append(np.asarray(vals,dtype=np.float64))
 rels=sorted({r for _,r in cells});seeds=sorted({ss for ss,_ in cells});point=[]
 for rel in rels:
  z=[v for (ss,rr),episodes in cells.items() if rr==rel for e in episodes for v in e]
  point.append(float(np.mean(z)))
 rng=np.random.Generator(np.random.PCG64(seed));samples=[]
 for _ in range(n):
  picked_rel=rng.choice(rels,len(rels),replace=True);picked_seed=rng.choice(seeds,len(seeds),replace=True);z=[]
  for rel in picked_rel:
   for ss in picked_seed:
    es=cells.get((int(ss),str(rel)),[])
    if not es:continue
    ids=rng.integers(0,len(es),len(es))
    z.extend(float(np.mean(es[int(i)])) for i in ids)
  samples.append(float(np.mean(z)))
 return {'mean':float(np.mean(point)),'ci95':[float(np.quantile(samples,.025)),float(np.quantile(samples,.975))],'resamples':n,'seed':seed,'cluster_order':'relation_class_then_seed_then_episode'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--train-data',type=Path,required=True);p.add_argument('--model-dir',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();run=json.loads(a.archive.read_text());manifest=json.loads(MAN.read_text())
 if blob(a.data)!=manifest['validation_blob_sha1'] or sha(a.data)!=manifest['validation_sha256']:raise AssertionError('validation integrity')
 if blob(a.train_data)!=manifest['train_blob_sha1'] or sha(a.train_data)!=manifest['train_sha256']:raise AssertionError('train integrity')
 data=json.loads(a.data.read_text());train=json.loads(a.train_data.read_text())
 if set(data).intersection(train):raise AssertionError('relation split overlap')
 if len(data)!=manifest['expected_validation_relation_count'] or len(train)!=manifest['expected_train_relation_count']:raise AssertionError('unexpected split class count')
 if sha(MODEL)!=manifest['model_manifest_sha256'] or run['model_manifest_sha256']!=sha(MODEL):raise AssertionError('model manifest changed')
 if run['source_manifest_sha256']!=sha(MAN):raise AssertionError('source manifest changed')
 eps=sample(data)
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
 if run['relation_class_overlap_count']!=0 or run['validation_accessed'] is not True or run['hidden_test_accessed'] is not False:raise AssertionError('split boundary record mismatch')
 aA=np.mean([x['n_correct']/x['n'] for x in pa]);aB=np.mean([x['n_correct']/x['n'] for x in pb]);aC=np.mean([x['n_correct']/x['n'] for x in pc]);h1=boot(eps,pa,pb,63012005)
 Cadequate=aC>=.5 and not any(rec['warnings'] for rec in fit_records)
 timing=run['timing'];speed=timing['C_full_task_seconds']/timing['B_full_task_seconds'] if timing['B_full_task_seconds'] else None
 common=timing['common_encoder_projection_seconds']/len(eps);btimes=timing['B_prototype_query_seconds_by_episode'];ctimes=[x+y for x,y in zip(timing['C_fit_seconds_by_episode'],timing['C_query_seconds_by_episode'])];rng=np.random.Generator(np.random.PCG64(63012006));clusters=sorted(set(x['seed'] for x in eps));speed_samples=[]
 byseed={s:[] for s in clusters}
 for i,e in enumerate(eps):byseed[e['seed']].append(i)
 for _ in range(10000):
  chosen=rng.choice(clusters,len(clusters),replace=True);bi=[];ci=[]
  for ss in chosen:
   ids=rng.choice(byseed[ss],len(byseed[ss]),replace=True);bi.extend([common+btimes[j] for j in ids]);ci.extend([common+ctimes[j] for j in ids])
  speed_samples.append(float(np.mean(ci)/np.mean(bi)))
 speed_ci=[float(np.quantile(speed_samples,.025)),float(np.quantile(speed_samples,.975))]
 dec1='PASS_PUBLIC_VALIDATION' if aB>=.5 and h1['mean']>=.03 and h1['ci95'][0]>0 else ('FAIL_PUBLIC_VALIDATION' if aB<.5 or h1['ci95'][1]<.03 else 'UNCERTAIN')
 h3diff=boot(eps,pc,pb,63012005);dec3='NOT_RUN_COMPARATOR_INADEQUATE' if not Cadequate else ('PASS_NARROW_PUBLIC_VALIDATION' if h3diff['ci95'][0]>-.01 and speed_ci[0]>=2 else ('FAIL_NARROW_PUBLIC_VALIDATION' if h3diff['ci95'][1]<-.01 or speed_ci[1]<2 else 'UNCERTAIN'))
 report={'audit':'PASS_R30_INDEPENDENT_REPLAY','episodes':len(eps),'queries':sum(x['n'] for x in pa),'unique_examples':len(used),'validation_relation_count':len(data),'train_relation_count':len(train),'relation_class_overlap_count':len(set(data).intersection(train)),'validation_accessed':True,'hidden_test_accessed':False,'accuracy':{'A_lexical_hdc':float(aA),'B_minilm_hdc':float(aB),'C_logistic_same_hv':float(aC)},'H1_B_minus_A_macro_hierarchical':h1,'H1_decision':dec1,'C_adequacy':Cadequate,'H3_B_minus_C_macro_hierarchical':h3diff,'C_over_B_complete_path_time_ratio':{'mean':speed,'ci95':speed_ci,'resamples':10000,'seed':63012006},'H3_decision':dec3,'model_runtime_versions':{'onnxruntime':ortv,'tokenizers':tokv},'validation_sha256':sha(a.data),'validation_blob_sha1':blob(a.data),'train_sha256':sha(a.train_data),'archive_sha256':sha(a.archive)}
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
