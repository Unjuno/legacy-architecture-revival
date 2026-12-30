#!/usr/bin/env python3
"""Independent R116 audit; no R116 runner import or model loading."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sp=importlib.util.spec_from_file_location('r110audit_r116',ROOT/'scripts/verify_r110_family_generalization.py'); a=importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
SEED=1162026; SIZES=(2048,4096,8192); CAPS={2048:320,4096:160,8192:80}; DEV=512; DRAWS=10000; BOOT=116202612
WORDS=tuple(''.join(x) for n in range(9) for x in __import__('itertools').product('ab',repeat=n))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ci(x):
 v=np.asarray(x,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); out=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(v),size=(m,len(v))); out.extend(v[ix].mean(axis=1).tolist())
 return [float(np.quantile(out,.025)),float(np.quantile(out,.975))]
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--results',required=True); ap.add_argument('--predictions',required=True); ap.add_argument('--out',required=True); z=ap.parse_args()
 d=json.loads(Path(z.data).read_text()); r=json.loads(Path(z.results).read_text()); assert d['status']=='R116_TRAIN_DEV_ONLY' and r['status']=='R116_DEV_SCREEN_COMPLETE' and 'test' not in d
 assert r['data_sha256']==sha(z.data) and r['runner_sha256']==d['runner_sha256'] and r['protocol_sha256']==d['protocol_sha256']
 g=a.enumerate_grammar(); assert len(g)==56014 and d['catalog_size']==len(g)
 found=None
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(g)),8192+DEV); tr=ids[:8192]; dv=sorted(ids[8192:])
  if all(any(g[i][2]==f for i in group) for group in (tr[:2048],tr[:4096],tr,dv) for f in range(6)): found=(tr,dv,off); break
 assert found is not None and found[2]==d['sample_offset'] and tuple(d['words'])==WORDS
 train,dev=d['train'],d['dev']; assert len(train)==8192 and len(dev)==DEV and [x['catalog_index'] for x in train]==found[0] and [x['catalog_index'] for x in dev]==found[1]
 for rows in (train,dev):
  for row in rows:
   trans,mask,loops=g[row['catalog_index']]; assert tuple(row['target']['transitions'])==trans and row['target']['accept_mask']==mask and row['self_loops']==loops
   rr=random.Random(SEED+1000003*row['catalog_index']+7919); qs=sorted(rr.sample(range(len(WORDS)),24)); assert [int(q) for q,_ in row['observations']]==qs
   assert all(int(y)==a.accepts(trans,mask,WORDS[q]) for q,y in row['observations'])
 table=np.zeros((len(g),len(WORDS)),dtype=np.uint8)
 for i,(tr,mask,_) in enumerate(g): table[i]=[a.accepts(tr,mask,w) for w in WORDS]
 yt={n:table[np.asarray(found[0][:n])].astype(bool) for n in SIZES}; yd=table[np.asarray(found[1])].astype(bool); p=np.load(z.predictions,allow_pickle=False); checked={}
 for seed in (17,23,41):
  s=str(seed); ac={}
  for n in SIZES:
   trp=p[f'train_n{n}_seed{seed}']; dvp=p[f'dev_n{n}_seed{seed}']; assert trp.shape==(n,511) and dvp.shape==(DEV,511)
   def met(raw,y):
    b=raw>=.5; acc=np.mean(b==y,axis=1); ex=np.all(b==y,axis=1)
    return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(ex.sum()),'exact_table_rate':float(ex.mean())},acc
   mt,at=met(trp,yt[n]); md,ad=met(dvp,yd); ac[n]=ad; saved=r['per_seed'][s][str(n)]
   for split,val in (('train',mt),('dev',md)):
    for key,v in val.items():
     got=saved[split][key]; assert (abs(v-got)<1e-12 if isinstance(v,float) else v==got)
   assert saved['n_iter']==CAPS[n]
   model=Path(saved['model']['path']); model=model if model.is_absolute() else ROOT/model
   assert model.is_file() and sha(model)==saved['model']['sha256'] and model.stat().st_size==saved['model']['bytes']
   assert abs(saved['fit_seconds']-r['fit_seconds'][s][str(n)])<1e-12
  contrasts={}
  for left,right in ((8192,2048),(8192,4096),(4096,2048)):
   delta=ac[left]-ac[right]; contrasts[f'{left}_minus_{right}']={'mean':float(delta.mean()),'ci95':ci(delta)}
  for name,val in contrasts.items():
   got=r['per_seed'][s]['contrasts'][name]
   assert abs(val['mean']-got['mean'])<1e-12 and np.allclose(val['ci95'],got['ci95'],atol=1e-12,rtol=0)
  checked[s]=contrasts
 means=[]; no_gain=True; support=True; cost_ok=True
 for seed in (17,23,41):
  s=r['per_seed'][str(seed)]; c=s['contrasts']; d1=c['8192_minus_2048']; d2=c['8192_minus_4096']; means.append(d1['mean'])
  support &= d1['mean']>=.01 and d1['ci95'][0]>0 and d2['mean']>=0
  no_gain &= d1['ci95'][1]<=0
  cost_ok &= abs(r['fit_seconds'][str(seed)]['8192']/r['fit_seconds'][str(seed)]['2048']-1)<=.2
 disposition='SUPPORTS_DATA_DIVERSITY' if support and cost_ok else ('NO_MATERIAL_DATA_DIVERSITY_GAIN' if no_gain else 'UNCERTAIN')
 assert disposition==r['disposition'] and bool(cost_ok)==r['cost_ratio_8192_vs_2048_within_20pct']
 out={'status':'PASS_R116_DATA_AND_OUTPUT_AUDIT','grammar_size':len(g),'sample_offset':found[2],'train_n':len(train),'dev_n':len(dev),'test_rows_generated':False,
  'nominal_updates_per_fit':5120,'task_presentations_per_fit':655360,'per_seed':checked,'disposition':disposition,
  'data_sha256':sha(z.data),'results_sha256':sha(z.results),'predictions_sha256':sha(z.predictions),'runner_sha256':r['runner_sha256'],'protocol_sha256':r['protocol_sha256']}
 Path(z.out).write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
