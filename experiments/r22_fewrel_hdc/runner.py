#!/usr/bin/env python3
"""R22 FewRel HDC train-only feasibility / validation development screen."""
from __future__ import annotations
import argparse, hashlib, json, math, platform, resource, sys, time
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'experiments/r22_fewrel_hdc/source_manifest.json'
PLAN=ROOT/'research/R22_FEWREL_HDC_PLAN.md'
RUNNER=Path(__file__).resolve()
D=10000
MARK_H=' [HEAD] '
MARK_T=' [TAIL] '

def sha_file(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def blob_sha(p):
 b=p.read_bytes(); return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def load_instances(path):
 data=json.loads(path.read_text()); out={}
 if not isinstance(data,dict): raise ValueError('FewRel root must be relation-key map')
 for rel,items in sorted(data.items()):
  if not isinstance(items,list): raise ValueError(f'{rel}: instances must be list')
  out[rel]=[]
  for i,x in enumerate(items):
   if not all(k in x for k in ('tokens','h','t')): raise ValueError(f'{rel}/{i}: missing tokens/h/t')
   tok=x['tokens']; h=x['h']; t=x['t']
   hpos=h[2][0]; tpos=t[2][0]; hs,he=min(hpos),max(hpos)+1; ts,te=min(tpos),max(tpos)+1
   if not (0<=hs<he<=len(tok) and 0<=ts<te<=len(tok)): raise ValueError(f'{rel}/{i}: invalid spans')
   if max(he,te)>len(tok): raise ValueError('entity span out of bounds')
   out[rel].append({'source_index':i,'tokens':tok,'h':h,'t':t,'text':render(tok,(hs,he),(ts,te))})
 return out
def render(tok,h,t):
 # insert markers at exact token boundaries; overlap is invalid for this protocol
 if max(h[0],t[0])<min(h[1],t[1]): raise ValueError('overlapping entity spans unsupported')
 pieces=[]
 for i,w in enumerate(tok):
  if i==h[0]: pieces.append('[HEAD]')
  if i==t[0]: pieces.append('[TAIL]')
  pieces.append(str(w))
  if i+1==h[1]: pieces.append('[/HEAD]')
  if i+1==t[1]: pieces.append('[/TAIL]')
 return ' '.join(pieces)
def episode_manifest(data, split, seeds, per_seed):
 classes=sorted(data); episodes=[]
 for seed in seeds:
  rng=np.random.default_rng(seed)
  for ei in range(per_seed):
   chosen=list(rng.choice(classes,size=5,replace=False))
   support=[]; query=[]
   for label,rel in enumerate(chosen):
    ids=rng.choice(len(data[rel]),size=6,replace=False).tolist()
    support.append({'relation':rel,'label':label,'source_index':int(ids[0])})
    for idx in ids[1:]: query.append({'relation':rel,'label':label,'source_index':int(idx)})
   episodes.append({'episode_id':f'{split}-{seed}-{ei:03d}','seed':seed,'classes':chosen,'support':support,'queries':query})
 return episodes
def feature(text):
 words=text.lower().split(); feats=[]
 for n in range(2,6):
  for i in range(len(words)-n+1): feats.append(('w'+str(n)+': '+' '.join(words[i:i+n]),1.0))
 compact=' '.join(words)
 for n in range(2,6):
  for i in range(len(compact)-n+1): feats.append(('c'+str(n)+':'+compact[i:i+n],0.5))
 v=np.zeros(D,dtype=np.float32)
 for f,w in feats:
  b=hashlib.sha256(f.encode()).digest(); idx=int.from_bytes(b[:8],'little')%D; sign=1 if b[8]&1 else -1; v[idx]+=w*sign
 norm=np.linalg.norm(v)
 return v/max(norm,1e-12)
def projection_matrix(input_dim=384, seed=22061205):
 # Fixed dense random sign projection, generated once and independent of data.
 rng=np.random.default_rng(seed); return rng.choice(np.array([-1.,1.],dtype=np.float32),size=(input_dim,D)) / math.sqrt(input_dim)
def project(x, matrix):
 y=x@matrix; return np.where(y>=0,1.,-1.).astype(np.float32)
def predict_proto(support_vec, support_y, query_vec, mode):
 labels=sorted(set(support_y)); prot=[]
 for lab in labels:
  z=support_vec[np.asarray(support_y)==lab].mean(0)
  z=z/max(np.linalg.norm(z),1e-12); prot.append(z)
 p=np.stack(prot)
 q=query_vec/max(np.linalg.norm(query_vec),1e-12)
 return np.argmax(q@p.T,axis=1).tolist()
def episode_result(data, ep, vecs):
 sup=[]
 for x in ep['support']: sup.append((x['label'],vecs[(x['relation'],x['source_index'])]))
 qs=[]
 for x in ep['queries']: qs.append((x['label'],vecs[(x['relation'],x['source_index'])]))
 sy=np.array([x[0] for x in sup]); sv=np.stack([x[1] for x in sup]); qy=np.array([x[0] for x in qs]); qv=np.stack([x[1] for x in qs])
 pred=predict_proto(sv,sy,qv,'cos')
 return {'episode_id':ep['episode_id'],'classes':ep['classes'],'gold':qy.tolist(),'pred':pred,'n_correct':int(np.sum(qy==pred)),'n':len(qy)}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data',type=Path,required=True); ap.add_argument('--model-dir',type=Path); ap.add_argument('--output',type=Path,required=True); ap.add_argument('--split',choices=['train','validation'],required=True); ap.add_argument('--episodes-per-seed',type=int,default=10); ap.add_argument('--seeds',nargs='+',type=int); a=ap.parse_args()
 m=json.loads(MANIFEST.read_text()); file=m['files']['train_wiki.json' if a.split=='train' else 'val_wiki.json']; src=a.data
 if src.stat().st_size!=file['size_bytes'] or blob_sha(src)!=file['git_blob_sha1']: raise RuntimeError('pinned FewRel Git blob mismatch; refusing to parse')
 started=time.perf_counter(); raw=load_instances(src); parse_s=time.perf_counter()-started
 seeds=a.seeds or ([1103,2207,3301] if a.split=='train' else [4409,5519,6619]); episodes=episode_manifest(raw,a.split,seeds,a.episodes_per_seed)
 all_ids={(x['relation'],x['source_index']) for ep in episodes for x in ep['support']+ep['queries']}
 texts={k:raw[k[0]][k[1]]['text'] for k in all_ids}
 lexical={k:feature(v) for k,v in texts.items()}
 output={'split':a.split,'episodes':episodes,'source_instances':{f'{r}:{i}':{'text_sha256':hashlib.sha256(texts[(r,i)].encode()).hexdigest()} for r,i in sorted(all_ids)},'lexical_hdc':[episode_result(raw,e,lexical) for e in episodes], 'dataset_sha256':sha_file(src),'dataset_git_blob_sha1':blob_sha(src),'dataset_bytes':src.stat().st_size,'parse_seconds':parse_s}
 if a.model_dir:
  # imports only when model requested; exact pinned R18 manifest verifies artifacts.
  sys.path.insert(0,str(ROOT/'experiments/r18_minilm_h1'))
  import run_candidate as r18
  manifest=json.loads((ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json').read_text())
  arts=r18.download_assets(a.model_dir,manifest)
  import onnxruntime as ort
  from tokenizers import Tokenizer
  opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
  sess=ort.InferenceSession(str(a.model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(a.model_dir/'tokenizer.json'))
  keys=sorted(all_ids); txt=[texts[k] for k in keys]; emb,tt,mt=r18.embed_texts(txt,tok,sess); e_map={k:emb[i] for i,k in enumerate(keys)}
  proj=projection_matrix(emb.shape[1]); hdc={k:project(e_map[k],proj) for k in keys}
  output['contextual_hdc']=[episode_result(raw,e,hdc) for e in episodes]; output['continuous_cosine']=[episode_result(raw,e,e_map) for e in episodes]
  output['model']={'manifest_sha256':sha_file(ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'),'artifacts':arts,'tokenization_seconds':tt,'encoder_seconds':mt,'revision':manifest['immutable_revision']}
 output['runtime']={'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'elapsed_seconds':time.perf_counter()-started,'runner_sha256':sha_file(RUNNER),'plan_sha256':sha_file(PLAN)}
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(output,sort_keys=True,indent=2)+'\n');print(json.dumps({'split':a.split,'episodes':len(episodes),'instance_rows':len(all_ids),'accuracy':float(np.mean([r['n_correct']/r['n'] for r in output['lexical_hdc']])),'has_contextual':bool(a.model_dir)}))
if __name__=='__main__': main()
