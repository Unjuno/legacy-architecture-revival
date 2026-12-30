#!/usr/bin/env python3
"""Independent replay and hierarchical paired bootstrap for R23."""
from __future__ import annotations
import argparse,hashlib,json,unicodedata
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];D=10000;R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json';MANIFEST=ROOT/'experiments/r23_fewrel_position_hdc/source_manifest.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def load(p):return json.loads(p.read_text())
def episode_replay(data,excluded):
 avail={r:[i for i in range(len(v)) if f'{r}:{i}' not in excluded] for r,v in data.items()};out=[]
 for seed in [62120501,62120502,62120503,62120504]:
  rng=np.random.Generator(np.random.PCG64(seed))
  for e in range(30):
   chosen=list(rng.choice(sorted(avail),5,replace=False));s=[];q=[]
   for lab,r in enumerate(chosen):
    ids=rng.choice(avail[r],15,replace=False).tolist();s.extend([{'relation':r,'label':lab,'source_index':int(i)} for i in ids[:5]]);q.extend([{'relation':r,'label':lab,'source_index':int(i)} for i in ids[5:]])
   out.append({'episode_id':f'r23-{seed}-{e:03d}','seed':seed,'classes':chosen,'support':s,'queries':q})
 return out
def render_feature(text):
 words=text.lower().split();fs=[]
 for n in range(2,6):fs += [('w'+str(n)+':'+' '.join(words[i:i+n]),1.) for i in range(len(words)-n+1)]
 c=' '.join(words)
 for n in range(2,6):fs += [('c'+str(n)+':'+c[i:i+n],.5) for i in range(len(c)-n+1)]
 v=np.zeros(D,np.float32)
 for f,w in fs:
  z=hashlib.sha256(f.encode()).digest();v[int.from_bytes(z[:8],'little')%D]+=w*(1 if z[8]&1 else -1)
 return v/max(np.linalg.norm(v),1e-12)
def token_vector(token):
 b=hashlib.sha256(b'R23-token-hv-v1\0'+token.encode()).digest();rng=np.random.Generator(np.random.PCG64(int.from_bytes(b[:8],'little')));return rng.integers(0,2,size=D,dtype=np.int8).astype(np.float32)*2-1
def encode_position(item,cache):
 x=item['tokens'];hp=item['h'][2][0];tp=item['t'][2][0];hs,he=min(hp),max(hp)+1;ts,te=min(tp),max(tp)+1
 if max(hs,ts)<min(he,te):raise ValueError('overlap')
 v=np.zeros(D,np.float32);i=0
 while i<len(x):
  if i==hs:k='[HEAD]';end=he;offset=D//4
  elif i==ts:k='[TAIL]';end=te;offset=3*D//4
  else:k=unicodedata.normalize('NFKC',str(x[i])).lower();end=i+1;offset=0
  if k not in cache:cache[k]=token_vector(k)
  v+=np.roll(cache[k],(i+offset)%D);i=end
 return v/max(np.linalg.norm(v),1e-12)
def replay_predictions(data,eps,vecs):
 rows=[]
 for ep in eps:
  sy=np.array([z['label'] for z in ep['support']]);sv=np.stack([vecs[(z['relation'],z['source_index'])] for z in ep['support']]);qv=np.stack([vecs[(z['relation'],z['source_index'])] for z in ep['queries']]);qy=np.array([z['label'] for z in ep['queries']]);P=[]
  for lab in range(5):
   p=sv[sy==lab].sum(0);P.append(p/max(np.linalg.norm(p),1e-12))
  pred=np.argmax(qv@np.stack(P).T,axis=1);rows.append({'episode_id':ep['episode_id'],'seed':ep['seed'],'gold':qy.tolist(),'pred':pred.tolist(),'n_correct':int(np.sum(pred==qy)),'n':len(qy)})
 return rows
def hierarchical_bootstrap(a,b,seed=20261205,n=10000):
 by={s:[] for s in sorted(set(x['seed'] for x in a))};byb={s:[] for s in by}
 for x,y in zip(a,b):by[x['seed']].append(x['n_correct']/x['n']);byb[y['seed']].append(y['n_correct']/y['n'])
 rng=np.random.Generator(np.random.PCG64(seed));ss=list(by);vals=[]
 for _ in range(n):
  sampled=rng.choice(ss,len(ss),replace=True);diff=[]
  for s in sampled:
   ids=rng.integers(0,len(by[s]),len(by[s]));diff.extend([byb[s][i]-by[s][i] for i in ids])
  vals.append(float(np.mean(diff)))
 return {'mean_difference':float(np.mean([y['n_correct']/y['n']-x['n_correct']/x['n'] for x,y in zip(a,b)])),'ci95':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],'resamples':n,'seed':seed,'clusters':len(ss)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 run=json.loads(a.archive.read_text());old=json.loads(R22.read_text());excluded=set(old['source_instances']);r22sha=digest(R22);data=json.loads(a.data.read_text());eps=episode_replay(data,excluded)
 if blob(a.data)!='4fee283724b455bab1fcbf76bfdef02283bb44f5':raise AssertionError('train data blob mismatch')
 if run['dataset_sha256']!=digest(a.data):raise AssertionError('dataset sha256 mismatch')
 if run['source_manifest_sha256']!=digest(MANIFEST):raise AssertionError('source manifest mismatch')
 if eps!=run['episodes']:raise AssertionError('episode mismatch')
 if run['excluded_r22_archive_sha256']!=r22sha:raise AssertionError('R22 archive changed')
 if run['excluded_r22_ids_sha256']!=hashlib.sha256('\n'.join(sorted(excluded)).encode()).hexdigest():raise AssertionError('excluded source IDs mismatch')
 used=sorted({(z['relation'],z['source_index']) for ep in eps for z in ep['support']+ep['queries']});
 if run['source_ids']!=[f'{r}:{i}' for r,i in used]:raise AssertionError('source ID list mismatch')
 cache={};A={};B={}
 for r,i in used:
  item=data[r][i];tokens=item['tokens'];hp=item['h'][2][0];tp=item['t'][2][0]
  # Independently generate role-marked surface for lexical baseline.
  hs,he=min(hp),max(hp)+1;ts,te=min(tp),max(tp)+1;parts=[]
  for k,w in enumerate(tokens):
   if k==hs:parts.append('[HEAD]')
   if k==ts:parts.append('[TAIL]')
   parts.append(str(w))
   if k+1==he:parts.append('[/HEAD]')
   if k+1==te:parts.append('[/TAIL]')
  A[(r,i)]=render_feature(' '.join(parts));B[(r,i)]=encode_position(item,cache)
 pa=replay_predictions(data,eps,A);pb=replay_predictions(data,eps,B)
 if pa!=run['predictions']['A_lexical_hdc'] or pb!=run['predictions']['B_positional_hdc']:raise AssertionError('prediction replay mismatch')
 accA=float(np.mean([x['n_correct']/x['n'] for x in pa]));accB=float(np.mean([x['n_correct']/x['n'] for x in pb]));boot=hierarchical_bootstrap(pa,pb)
 report={'audit':'PASS_R23_INDEPENDENT_REPLAY','episodes':len(eps),'queries':sum(x['n'] for x in pa),'source_instances':len(used),'r22_excluded_ids':len(excluded),'accuracy_A':accA,'accuracy_B':accB,'B_minus_A':boot,'H1_decision':'PASS' if accB>=.5 and boot['mean_difference']>=.05 and boot['ci95'][0]>0 else ('FAIL' if accB<.5 or boot['ci95'][1]<.05 else 'UNCERTAIN'),'dataset_sha256':digest(a.data),'archive_sha256':digest(a.archive)}
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
