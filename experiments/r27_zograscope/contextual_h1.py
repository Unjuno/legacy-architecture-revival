#!/usr/bin/env python3
"""R27 exploratory train-only frozen DistilBERT representation screen."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,os,pathlib,platform,subprocess,sys,time,statistics
import numpy as np
import random
import torch
from transformers import AutoModel,AutoTokenizer
from sklearn.linear_model import SGDClassifier
from sklearn.feature_extraction.text import HashingVectorizer
from threadpoolctl import threadpool_limits

REV='12040accade4e8a0f71eabdb258fecc2e7e948be'
ART={'config.json':'69c94b0222d5d1f4b0ad027ca7416cdafb98378cbbb8305d0bf47c9365c60c83','tokenizer_config.json':'a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10','vocab.txt':'07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3','tokenizer.json':'ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98','model.safetensors':'5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063'}
SEEDS=[17,23,29]
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def load_rows(path):
 raw=path.read_bytes(); rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))); return raw,rows
def labels(rows):
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); from cypher_ast import parse
 out=[]
 for r in rows:
  a=parse(r['mr'])
  for m in a['matches']:
   for n in m['nodes']:
    for c in n['where']:c[1]='<R27_VALUE_SLOT>'
  out.append(stable(a).decode())
 return out
def fold(rows, labs, seed):
 groups={}; nq={}
 for i,r in enumerate(rows):groups.setdefault(labs[i],{}).setdefault(r['mr'],[]).append(i);nq.setdefault(r['nl'],[]).append(i)
 valid=set()
 for lab,qg in groups.items():
  if len(qg)>=2:
   q=min(qg,key=lambda z:hashlib.sha256(f'{seed}\0{z}'.encode()).hexdigest());valid.update(qg[q])
 for inds in nq.values():
  if any(i in valid for i in inds):valid.update(inds)
 train=set(range(len(rows)))-valid
 for lab,qg in groups.items():
  if len(qg)>=2 and not any(labs[i]==lab for i in train):
   ix=[i for i in range(len(rows)) if labs[i]==lab];valid.difference_update(ix);train.update(ix)
 eligible={lab for lab,qg in groups.items() if len(qg)>=2};valid={i for i in valid if labs[i] in eligible and any(labs[j]==labs[i] for j in train)}
 return sorted(train),sorted(valid)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--model-dir',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 repo=pathlib.Path(__file__).resolve().parents[2]; head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
 if head!=a.registered_commit:raise SystemExit('COMMIT_MISMATCH '+head)
 if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip():raise SystemExit('DIRTY_CHECKOUT')
 if a.out.exists() and any(a.out.iterdir()):raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
 for f,h in ART.items():
  p=a.model_dir/f
  if sha(p.read_bytes())!=h:raise SystemExit('MODEL_ARTIFACT_HASH_MISMATCH '+f)
 raw,rows=load_rows(a.input);labs=labels(rows)
 if len(rows)!=2905:raise SystemExit('ROW_COUNT_MISMATCH')
 torch.set_num_threads(1);tokenizer=AutoTokenizer.from_pretrained(str(a.model_dir),local_files_only=True);model=AutoModel.from_pretrained(str(a.model_dir),local_files_only=True).eval();model.to('cpu')
 # Compute frozen CLS vectors once; no trainable model sees a held-out row.
 vecs=np.zeros((len(rows),768),dtype=np.float32);enc_time=0.;batch_time=0.;batch=32
 with torch.inference_mode():
  for st in range(0,len(rows),batch):
   texts=[r['nl'] for r in rows[st:st+batch]];t=time.perf_counter();enc=tokenizer(texts,padding=True,truncation=True,max_length=128,return_tensors='pt');out=model(**enc);batch_time+=time.perf_counter()-t;enc_time+=time.perf_counter()-t;vecs[st:st+len(texts)]=out.last_hidden_state[:,0,:].cpu().numpy()
 # H1 per seed: both feature routes use identical groups and linear readout.
 reports=[];records=[];folds=[]
 for seed in SEEDS:
  tr,va=fold(rows,labs,seed); labinv=sorted({labs[i] for i in tr});li={x:i for i,x in enumerate(labinv)};yt=np.array([li[labs[i]] for i in tr]);yv=np.array([li[labs[i]] for i in va])
  with threadpool_limits(limits=1):
   hv=HashingVectorizer(ngram_range=(1,2),analyzer='word',n_features=2**16,alternate_sign=False,norm='l2',lowercase=True,token_pattern=r'(?u)\b\w+\b');Xtr=hv.transform([rows[i]['nl'] for i in tr]);Xv=hv.transform([rows[i]['nl'] for i in va]);lex=SGDClassifier(loss='log_loss',alpha=1e-5,max_iter=1000,tol=1e-4,random_state=seed);lex.fit(Xtr,yt);lp=lex.predict(Xv)
   cxtr=vecs[tr].copy();cxv=vecs[va].copy();cxtr/=np.maximum(np.linalg.norm(cxtr,axis=1,keepdims=True),1e-12);cxv/=np.maximum(np.linalg.norm(cxv,axis=1,keepdims=True),1e-12);ctx=SGDClassifier(loss='log_loss',alpha=1e-5,max_iter=1000,tol=1e-4,random_state=seed);t=time.perf_counter();ctx.fit(cxtr,yt);ctxfit=time.perf_counter()-t;cp=ctx.predict(cxv)
  lm=float(np.mean(lp==yv));cm=float(np.mean(cp==yv));lma=float(np.mean([np.mean(lp[yv==c]==c) for c in sorted(set(yv))]));cma=float(np.mean([np.mean(cp[yv==c]==c) for c in sorted(set(yv))]));reports.append({'seed':seed,'n':len(va),'classes':len(set(yv)),'lexical_micro':lm,'contextual_micro':cm,'lexical_macro':lma,'contextual_macro':cma,'contextual_fit_seconds':ctxfit})
  for i,y,p1,p2 in zip(va,yv,lp,cp):records.append({'seed':seed,'row_id':rows[i]['id'],'gold':int(y),'lexical':int(p1),'contextual':int(p2),'gold_hash':sha(labs[i].encode()),'lexical_hash':sha(labinv[int(p1)].encode()),'contextual_hash':sha(labinv[int(p2)].encode()),'group_hash':sha(rows[i]['mr'].encode()),'lexical_correct':int(p1==y),'contextual_correct':int(p2==y)})
  folds.append({'seed':seed,'train':len(tr),'validation':len(va),'train_ids_sha256':sha('\n'.join(rows[i]['id'] for i in tr).encode()),'validation_ids_sha256':sha('\n'.join(rows[i]['id'] for i in va).encode())})
 # Paired bootstrap over unique exact-MR groups within each seed; 10k fixed resamples.
 rng=random.Random(20261205); boot=[]
 for seed in SEEDS:
  rs=[x for x in records if x['seed']==seed]; groups={}
  for x in rs:groups.setdefault(x['group_hash'],[]).append(x)
  keys=sorted(groups); diffs=[]
  for _ in range(10000):
   draw=[keys[rng.randrange(len(keys))] for _ in keys]; sel=[z for k in draw for z in groups[k]]
   diffs.append(sum(x['contextual_correct']-x['lexical_correct'] for x in sel)/len(sel))
  diffs.sort();obs=sum(x['contextual_correct']-x['lexical_correct'] for x in rs)/len(rs)
  boot.append({'seed':seed,'query_groups':len(keys),'paired_micro_delta':obs,'bootstrap_ci95':[diffs[250],diffs[9749]]})
 a.out.mkdir(parents=True,exist_ok=True);(a.out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in records));(a.out/'folds.json').write_text(json.dumps(folds,indent=2,sort_keys=True)+'\n')
 manifest={'status':'TRAIN_ONLY_H1_SCREEN','registered_commit':head,'source_sha256':sha(raw),'source_bytes':len(raw),'model_id':'distilbert/distilbert-base-uncased','model_revision':REV,'model_artifacts':ART,'torch':torch.__version__,'transformers':__import__('transformers').__version__,'numpy':np.__version__,'python':sys.version.split()[0],'platform':platform.platform(),'cpu':next((z.split(':',1)[1].strip() for z in pathlib.Path('/proc/cpuinfo').read_text(errors='ignore').splitlines() if z.startswith('model name')),'UNKNOWN'),'threads':1,'dtype':'float32','batch':batch,'max_length':128,'tokenizer_plus_encoder_seconds':batch_time,'reports':reports,'paired_query_group_bootstrap':boot,'bootstrap_seed':20261205,'bootstrap_resamples':10000,'access_boundary':{'official_eval_members':False,'graph_dump':False,'raw_text_archived':False},'limitation':'Exploratory train-only H1 only; no H2/H3; full-path isolated RSS and latency not measured'}
 (a.out/'run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print(json.dumps({'reports':reports,'encoder_forward_seconds':enc_time},indent=2))
if __name__=='__main__':main()
