#!/usr/bin/env python3
"""Independent R22 input/episode/prediction and checksum audit."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'experiments/r22_fewrel_hdc/source_manifest.json'
RUNNER=ROOT/'experiments/r22_fewrel_hdc/runner.py'
def blob(p):
 b=p.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def load(path):
 d=json.loads(path.read_text()); out={}
 for r,items in sorted(d.items()):
  out[r]=[]
  for i,x in enumerate(items):
   hp=x['h'][2][0];tp=x['t'][2][0];h=(min(hp),max(hp)+1);t=(min(tp),max(tp)+1);tok=x['tokens']; pieces=[]
   if max(h[0],t[0])<min(h[1],t[1]): raise ValueError('overlapping spans')
   for j,w in enumerate(tok):
    if j==h[0]:pieces.append('[HEAD]')
    if j==t[0]:pieces.append('[TAIL]')
    pieces.append(str(w))
    if j+1==h[1]:pieces.append('[/HEAD]')
    if j+1==t[1]:pieces.append('[/TAIL]')
   out[r].append({'source_index':i,'text':' '.join(pieces)})
 return out
def episode_expected(data, split, seeds, per_seed):
 classes=sorted(data); out=[]
 for seed in seeds:
  rng=np.random.default_rng(seed)
  for i in range(per_seed):
   c=list(rng.choice(classes,5,replace=False)); sup=[];q=[]
   for label,r in enumerate(c):
    ids=rng.choice(len(data[r]),6,replace=False).tolist();sup.append({'relation':r,'label':label,'source_index':int(ids[0])})
    q += [{'relation':r,'label':label,'source_index':int(k)} for k in ids[1:]]
   out.append({'episode_id':f'{split}-{seed}-{i:03d}','seed':seed,'classes':c,'support':sup,'queries':q})
 return out
def independent_features(text):
 D=10000; words=text.lower().split(); fs=[]
 for n in range(2,6):
  fs += [('w'+str(n)+': '+' '.join(words[i:i+n]),1.) for i in range(len(words)-n+1)]
 compact=' '.join(words)
 for n in range(2,6):fs += [('c'+str(n)+':'+compact[i:i+n],.5) for i in range(len(compact)-n+1)]
 v=np.zeros(D,np.float32)
 for f,w in fs:
  b=hashlib.sha256(f.encode()).digest();v[int.from_bytes(b[:8],'little')%D]+=w*(1 if b[8]&1 else -1)
 return v/max(np.linalg.norm(v),1e-12)
def score_episode(data, ep, vec):
 labs=[];support=[]
 for x in ep['support']:labs.append(x['label']);support.append(vec[(x['relation'],x['source_index'])])
 prot=[]
 for lab in sorted(set(labs)):
  z=np.mean([v for y,v in zip(labs,support) if y==lab],axis=0);prot.append(z/max(np.linalg.norm(z),1e-12))
 gold=[];pred=[]
 for q in ep['queries']:
  z=vec[(q['relation'],q['source_index'])];z=z/max(np.linalg.norm(z),1e-12);gold.append(q['label']);pred.append(int(np.argmax(np.stack(prot)@z)))
 return {'episode_id':ep['episode_id'],'classes':ep['classes'],'gold':gold,'pred':pred,'n_correct':int(np.sum(np.asarray(gold)==pred)),'n':len(gold)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 out=json.loads(a.archive.read_text());m=json.loads(MANIFEST.read_text());key='train_wiki.json' if out['split']=='train' else 'val_wiki.json';spec=m['files'][key]
 assert a.data.stat().st_size==spec['size_bytes'] and blob(a.data)==spec['git_blob_sha1']
 raw=load(a.data);seeds=sorted(set(ep['seed'] for ep in out['episodes'])); per=len(out['episodes'])//len(seeds);expected=episode_expected(raw,out['split'],seeds,per)
 if expected!=out['episodes']:raise AssertionError('episode manifest differs from independent resampling')
 keys=sorted({(x['relation'],x['source_index']) for ep in expected for x in ep['support']+ep['queries']})
 source={f'{r}:{i}':{'text_sha256':hashlib.sha256(raw[r][i]['text'].encode()).hexdigest()} for r,i in keys}
 if source!=out['source_instances']:raise AssertionError('source text ledger mismatch')
 vec={(r,i):independent_features(raw[r][i]['text']) for r,i in keys};pred=[score_episode(raw,ep,vec) for ep in expected]
 if pred!=out['lexical_hdc']:raise AssertionError('lexical HDC output mismatch')
 report={'status':'PASS_TRAIN_INPUT_AND_LEXICAL_AUDIT','split':out['split'],'episodes':len(expected),'source_instances':len(keys),'train_only_accuracy':float(np.mean([x['n_correct']/x['n'] for x in pred])),'dataset_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),'runner_sha256':hashlib.sha256(RUNNER.read_bytes()).hexdigest(),'contextual_independent_replay':'NOT_RUN'}
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
