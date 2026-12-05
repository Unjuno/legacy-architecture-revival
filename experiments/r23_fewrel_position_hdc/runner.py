#!/usr/bin/env python3
"""R23 fresh train-only positional/role-bound HDC comparison."""
from __future__ import annotations
import hashlib,json,math,platform,resource,time,unicodedata
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];D=10000;MANIFEST=ROOT/'experiments/r23_fewrel_position_hdc/source_manifest.json'
R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def load(p):
 d=json.loads(p.read_text());out={}
 for r,items in sorted(d.items()):
  out[r]=[]
  for i,x in enumerate(items):
   h=x['h'][2][0];t=x['t'][2][0]
   out[r].append({'source_index':i,'tokens':x['tokens'],'hpos':h,'tpos':t,'text':render(x['tokens'],h,t)})
 return out
def render(tokens,h,t):
 h0,h1=min(h),max(h)+1;t0,t1=min(t),max(t)+1
 if max(h0,t0)<min(h1,t1):raise ValueError('overlapping entity mentions unsupported')
 out=[]
 for i,w in enumerate(tokens):
  if i==h0:out.append('[HEAD]')
  if i==t0:out.append('[TAIL]')
  out.append(str(w))
  if i+1==h1:out.append('[/HEAD]')
  if i+1==t1:out.append('[/TAIL]')
 return ' '.join(out)
def episodes(data,excluded):
 avail={r:[x['source_index'] for x in rows if f'{r}:{x["source_index"]}' not in excluded] for r,rows in data.items()}
 if any(len(x)<15 for x in avail.values()):raise ValueError('insufficient fresh examples in relation')
 out=[]
 for seed in [62120501,62120502,62120503,62120504]:
  rng=np.random.Generator(np.random.PCG64(seed));classes=sorted(avail)
  for e in range(30):
   chosen=list(rng.choice(classes,5,replace=False));sup=[];qry=[]
   for lab,r in enumerate(chosen):
    ix=rng.choice(avail[r],15,replace=False).tolist()
    sup.extend([{'relation':r,'label':lab,'source_index':int(z)} for z in ix[:5]])
    qry.extend([{'relation':r,'label':lab,'source_index':int(z)} for z in ix[5:]])
   out.append({'episode_id':f'r23-{seed}-{e:03d}','seed':seed,'classes':chosen,'support':sup,'queries':qry})
 return out
def lex(text):
 words=text.lower().split();fs=[]
 for n in range(2,6):fs += [('w'+str(n)+':'+' '.join(words[i:i+n]),1.) for i in range(len(words)-n+1)]
 compact=' '.join(words)
 for n in range(2,6):fs += [('c'+str(n)+':'+compact[i:i+n],.5) for i in range(len(compact)-n+1)]
 v=np.zeros(D,np.float32)
 for f,w in fs:
  b=hashlib.sha256(f.encode()).digest();v[int.from_bytes(b[:8],'little')%D]+=w*(1 if b[8]&1 else -1)
 return v/max(np.linalg.norm(v),1e-12)
def tokenhv(tok):
 b=hashlib.sha256(b'R23-token-hv-v1\0'+tok.encode()).digest();rng=np.random.Generator(np.random.PCG64(int.from_bytes(b[:8],'little')));return rng.integers(0,2,size=D,dtype=np.int8).astype(np.float32)*2-1
def positional(item,cache):
 tok=item['tokens'];h=item['hpos'];t=item['tpos'];hs,he=min(h),max(h)+1;ts,te=min(t),max(t)+1;v=np.zeros(D,np.float32)
 if max(hs,ts)<min(he,te):raise ValueError('overlapping entity mentions unsupported')
 i=0
 while i<len(tok):
  if i==hs:key='[HEAD]';end=he;role_offset=D//4
  elif i==ts:key='[TAIL]';end=te;role_offset=3*D//4
  else:key=unicodedata.normalize('NFKC',str(tok[i])).lower();end=i+1;role_offset=0
  if key not in cache:cache[key]=tokenhv(key)
  v+=np.roll(cache[key],(i+role_offset)%D);i=end
 return v/max(np.linalg.norm(v),1e-12)
def predict(data,ep,vec):
 sv=np.stack([vec[(x['relation'],x['source_index'])] for x in ep['support']]); sy=np.array([x['label'] for x in ep['support']]);qv=np.stack([vec[(x['relation'],x['source_index'])] for x in ep['queries']]);qy=np.array([x['label'] for x in ep['queries']]);pro=[]
 for lab in range(5):
  z=sv[sy==lab].sum(0);pro.append(z/max(np.linalg.norm(z),1e-12))
 pred=np.argmax(qv@np.stack(pro).T,axis=1)
 return {'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':qy.tolist(),'pred':pred.tolist(),'n_correct':int(np.sum(qy==pred)),'n':len(qy)}
def main(data,out):
 t0=time.perf_counter();raw=load(data);old=json.loads(R22.read_text());excluded=set(old['source_instances']);eps=episodes(raw,excluded)
 used=sorted({(x['relation'],x['source_index']) for e in eps for x in e['support']+e['queries']});tA=time.perf_counter();A={k:lex(raw[k[0]][k[1]]['text']) for k in used};timeA=time.perf_counter()-tA;cache={};tB=time.perf_counter();B={k:positional(raw[k[0]][k[1]],cache) for k in used};timeB=time.perf_counter()-tB
 tpa=time.perf_counter();predA=[predict(raw,e,A) for e in eps];timePA=time.perf_counter()-tpa;tpb=time.perf_counter();predB=[predict(raw,e,B) for e in eps];timePB=time.perf_counter()-tpb
 res={'protocol':'R23 position-bound HDC train-only','dataset_git_blob_sha1':blob(data),'dataset_sha256':sha(data),'excluded_r22_archive_sha256':sha(R22),'excluded_r22_ids_sha256':hashlib.sha256('\n'.join(sorted(excluded)).encode()).hexdigest(),'source_manifest_sha256':sha(MANIFEST),'episodes':eps,'predictions':{'A_lexical_hdc':predA,'B_positional_hdc':predB},'source_ids':[f'{r}:{i}' for r,i in used],'runtime':{'lexical_encoding_seconds':timeA,'positional_encoding_seconds':timeB,'lexical_episode_query_seconds':timePA,'positional_episode_query_seconds':timePB,'lexical_vectors_serialized_bytes':sum(v.nbytes for v in A.values()),'positional_vectors_serialized_bytes':sum(v.nbytes for v in B.values()),'token_codebook_cache_bytes':sum(v.nbytes for v in cache.values()),'prototypes_per_episode_bytes':5*D*4,'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'elapsed_seconds':time.perf_counter()-t0,'runner_sha256':sha(Path(__file__))}}
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n');print(json.dumps({k:float(np.mean([x['n_correct']/x['n'] for x in v])) for k,v in res['predictions'].items()}))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.data,a.output)
