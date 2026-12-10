#!/usr/bin/env python3
"""R24 train-only MiniLM-to-HDC and same-input logistic screen."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time,unicodedata,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits,threadpool_info
ROOT=Path(__file__).resolve().parents[2];D=10000
R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json';R23=ROOT/'results/fewrel_positional_hdc_20261205_r1/train_only.json';MANIFEST=ROOT/'experiments/r24_fewrel_minilm_hdc/source_manifest.json';MODEL_MANIFEST=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def load(p):
 d=json.loads(p.read_text());out={}
 for r,items in sorted(d.items()):
  out[r]=[]
  for i,x in enumerate(items):
   tok=x['tokens'];h=x['h'][2][0];t=x['t'][2][0]
   out[r].append({'source_index':i,'tokens':tok,'hpos':h,'tpos':t,'text':render(tok,h,t)})
 return out
def render(tokens,h,t):
 hs,he=min(h),max(h)+1;ts,te=min(t),max(t)+1
 if max(hs,ts)<min(he,te):raise ValueError('overlapping entity spans')
 parts=[]
 for i,w in enumerate(tokens):
  if i==hs:parts.append('[HEAD]')
  if i==ts:parts.append('[TAIL]')
  parts.append(str(w))
  if i+1==he:parts.append('[/HEAD]')
  if i+1==te:parts.append('[/TAIL]')
 return ' '.join(parts)
def episodes(data,excluded):
 avail={r:[i for i in range(len(rows)) if f'{r}:{i}' not in excluded] for r,rows in data.items()};out=[]
 for seed in [62120601,62120602,62120603,62120604]:
  rng=np.random.Generator(np.random.PCG64(seed))
  for e in range(30):
   cls=list(rng.choice(sorted(avail),5,replace=False));sup=[];qry=[]
   for label,r in enumerate(cls):
    ids=rng.choice(avail[r],15,replace=False).tolist();sup.extend([{'relation':r,'label':label,'source_index':int(i)} for i in ids[:5]]);qry.extend([{'relation':r,'label':label,'source_index':int(i)} for i in ids[5:]])
   out.append({'episode_id':f'r24-{seed}-{e:03d}','seed':seed,'classes':cls,'support':sup,'queries':qry})
 return out
def lexical(text):
 words=text.lower().split();feats=[]
 for n in range(2,6):feats += [('w'+str(n)+':'+' '.join(words[i:i+n]),1.) for i in range(len(words)-n+1)]
 c=' '.join(words)
 for n in range(2,6):feats += [('c'+str(n)+':'+c[i:i+n],.5) for i in range(len(c)-n+1)]
 v=np.zeros(D,np.float32)
 for f,w in feats:
  b=hashlib.sha256(f.encode()).digest();v[int.from_bytes(b[:8],'little')%D]+=w*(1 if b[8]&1 else -1)
 return v/max(np.linalg.norm(v),1e-12)
def projection(dim=384):
 rng=np.random.Generator(np.random.PCG64(22061206));return rng.standard_normal((dim,D),dtype=np.float32)/np.sqrt(D)
def head_query(H,ep):
 s=ep['support'];q=ep['queries'];sy=np.array([x['label'] for x in s]);sv=np.stack([H[x['relation'],x['source_index']] for x in s]);qy=np.array([x['label'] for x in q]);qv=np.stack([H[x['relation'],x['source_index']] for x in q]);P=[]
 for label in range(5):
  z=sv[sy==label].sum(0);P.append(z/max(np.linalg.norm(z),1e-12))
 pred=np.argmax(qv@np.stack(P).T,axis=1);return qy,pred

def main(data_path,model_dir,out):
 t0=time.perf_counter();pool=threadpool_limits(limits=1);src=json.loads(MANIFEST.read_text());mm=json.loads(MODEL_MANIFEST.read_text())
 if blob(data_path)!=src['train_blob_sha1'] or sha(data_path)!=src['train_sha256']:raise RuntimeError('pinned train file mismatch')
 raw=load(data_path);old22=json.loads(R22.read_text());old23=json.loads(R23.read_text());ex22=set(old22['source_instances']);ex23=set(old23['source_ids']);ex=ex22|ex23
 if sha(R22)!=src['r22_episode_archive_sha256'] or sha(R23)!=src['r23_episode_archive_sha256']:raise RuntimeError('prior archive hash mismatch')
 if sha(MODEL_MANIFEST)!=src['model_manifest_sha256']:raise RuntimeError('model manifest hash mismatch')
 if hashlib.sha256('\n'.join(sorted(ex22)).encode()).hexdigest()!=src['r22_excluded_ids_sha256'] or hashlib.sha256('\n'.join(sorted(ex23)).encode()).hexdigest()!=src['r23_excluded_ids_sha256']:raise RuntimeError('excluded source IDs mismatch')
 eps=episodes(raw,ex);used=sorted({(z['relation'],z['source_index']) for e in eps for z in e['support']+e['queries']});texts=[raw[r][i]['text'] for r,i in used]
 sys.path.insert(0,str(ROOT/'experiments/r18_minilm_h1'));import run_candidate as r18
 tasset=time.perf_counter();arts=r18.download_assets(model_dir,mm);asset_hash_s=time.perf_counter()-tasset
 import onnxruntime as ort
 from tokenizers import Tokenizer
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 tinit=time.perf_counter();sess=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));init_s=time.perf_counter()-tinit
 with threadpool_limits(limits=1):emb,token_s,onnx_s=r18.embed_texts(texts,tok,sess,batch_size=32)
 tmake=time.perf_counter();proj=projection(emb.shape[1]);projection_init_s=time.perf_counter()-tmake;tproj=time.perf_counter();cont=emb@proj;binary=np.where(cont>=0,1.,-1.).astype(np.float32);proj_s=time.perf_counter()-tproj
 tA=time.perf_counter();A={k:lexical(raw[k[0]][k[1]]['text']) for k in used};lexical_s=time.perf_counter()-tA;B={k:binary[i] for i,k in enumerate(used)}
 pa=[];pb=[];pc=[];fit_times=[];queryC=[];conv=[];qA=[];qB=[]
 for ep in eps:
  t=time.perf_counter();ya,ypa=head_query(A,ep);qA.append(time.perf_counter()-t);pa.append({'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':ya.tolist(),'pred':ypa.tolist(),'n_correct':int(np.sum(ya==ypa)),'n':len(ya)})
  t=time.perf_counter();y,yp=head_query(B,ep);qB.append(time.perf_counter()-t);pb.append({'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':y.tolist(),'pred':yp.tolist(),'n_correct':int(np.sum(y==yp)),'n':len(y)})
  X=np.stack([B[(x['relation'],x['source_index'])] for x in ep['support']]);yl=np.array([x['label'] for x in ep['support']]);Q=np.stack([B[(x['relation'],x['source_index'])] for x in ep['queries']]);qy=np.array([x['label'] for x in ep['queries']])
  clf=LogisticRegression(C=.1,solver='lbfgs',max_iter=200,random_state=20261205)
  with threadpool_limits(limits=1):
   with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always');t=time.perf_counter();clf.fit(X,yl);fit_times.append(time.perf_counter()-t);tq=time.perf_counter();ypc=clf.predict(Q);queryC.append(time.perf_counter()-tq);conv.append({'n_iter':clf.n_iter_.tolist(),'warnings':[str(w.message) for w in ws]})
  pc.append({'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':qy.tolist(),'pred':ypc.tolist(),'n_correct':int(np.sum(qy==ypc)),'n':len(qy)})
 model_bytes=sum(x.nbytes for x in [proj])+sum(x.nbytes for x in B.values());clf_bytes=int(sum(np.prod(c.coef_.shape) for c in [clf])*4) if 'clf' in locals() else 0
 cpu='unknown'
 try:
  for line in Path('/proc/cpuinfo').read_text().splitlines():
   if line.lower().startswith('model name'):cpu=line.split(':',1)[1].strip();break
 except Exception:pass
 res={'protocol':'R24 MiniLM HDC train-only screen','dataset_sha256':sha(data_path),'dataset_git_blob_sha1':blob(data_path),'source_manifest_sha256':sha(MANIFEST),'model_manifest_sha256':sha(MODEL_MANIFEST),'model_artifacts':arts,'model_revision':mm['immutable_revision'],'r22_archive_sha256':sha(R22),'r23_archive_sha256':sha(R23),'r22_excluded_ids_sha256':src['r22_excluded_ids_sha256'],'r23_excluded_ids_sha256':src['r23_excluded_ids_sha256'],'episodes':eps,'source_ids':[f'{r}:{i}' for r,i in used],'predictions':{'A_lexical_hdc':pa,'B_minilm_hdc':pb,'C_logistic_same_hv':pc},'logistic_fit':conv,'timing':{'asset_hash_verify_seconds':asset_hash_s,'model_session_init_seconds':init_s,'tokenization_seconds':token_s,'onnx_forward_and_pool_seconds':onnx_s,'projection_matrix_init_seconds':projection_init_s,'projection_and_binarization_seconds':proj_s,'A_full_task_seconds':lexical_s+sum(qA),'B_full_task_seconds':token_s+onnx_s+projection_init_s+proj_s+sum(qB),'C_full_task_seconds':token_s+onnx_s+projection_init_s+proj_s+sum(fit_times)+sum(queryC),'common_encoder_projection_seconds':token_s+onnx_s+projection_init_s+proj_s,'A_lexical_feature_seconds':lexical_s,'A_episode_query_seconds_by_episode':qA,'B_projection_and_sign_seconds':proj_s,'B_prototype_query_seconds_by_episode':qB,'C_fit_seconds_by_episode':fit_times,'C_query_seconds_by_episode':queryC,'C_episode_fit_and_query_seconds':sum(fit_times)+sum(queryC),'encoding_batch_size':32,'ort_intra_op_threads':1,'ort_inter_op_threads':1,'threadpoolctl_limit':1,'single_threadpool_inventory':threadpool_info()},'memory':{'teacher_model_artifact_bytes':sum(x['bytes'] for x in arts.values()),'projection_bytes':proj.nbytes,'B_hypervectors_bytes':binary.nbytes,'B_episodic_prototype_bytes':5*D*4,'C_coefficients_bytes_per_episode':5*D*4,'peak_process_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},'environment':{'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine(),'cpu_model':cpu,'logical_cpus':os.cpu_count(),'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'onnxruntime':ort.__version__,'tokenizers':__import__('tokenizers').__version__,'elapsed_seconds':time.perf_counter()-t0},'runner_sha256':sha(Path(__file__))}
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print(json.dumps({m:float(np.mean([x['n_correct']/x['n'] for x in rows])) for m,rows in res['predictions'].items()}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--model-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.data,a.model_dir,a.output)
