#!/usr/bin/env python3
"""Independent R115 verifier; no runner import or model deserialization."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('r110audit_r115',ROOT/'scripts/verify_r110_family_generalization.py'); a=importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
SEED=1152026; TRAIN=4096; DEV=512; DRAWS=10000; BOOT=115202612
WORDS=tuple(''.join(x) for n in range(9) for x in __import__('itertools').product('ab',repeat=n))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ci(d):
 x=np.asarray(d,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); v=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(x),size=(m,len(x))); v.extend(x[ix].mean(axis=1).tolist())
 return [float(np.quantile(v,.025)),float(np.quantile(v,.975))]
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--results',required=True); ap.add_argument('--predictions',required=True); ap.add_argument('--out',required=True); z=ap.parse_args()
 d=json.loads(Path(z.data).read_text()); r=json.loads(Path(z.results).read_text())
 assert d['status']=='R115_TRAIN_DEV_ONLY' and r['status']=='R115_DEV_SCREEN_COMPLETE' and 'test' not in d
 assert r['data_sha256']==sha(z.data) and r['runner_sha256']==d['runner_sha256'] and r['protocol_sha256']==d['protocol_sha256']
 g=a.enumerate_grammar(); assert len(g)==56014 and d['catalog_size']==len(g)
 picked=None
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(g)),TRAIN+DEV); tr=sorted(ids[:TRAIN]); dv=sorted(ids[TRAIN:])
  if all(any(g[i][2]==f for i in q) for q in (tr,dv) for f in range(6)): picked=(tr,dv,off); break
 assert picked is not None and picked[2]==d['sample_offset'] and tuple(d['words'])==WORDS
 groups=(d['train'],d['dev']); indices=(picked[0],picked[1])
 for rows,idxs in zip(groups,indices):
  assert len(rows)==len(idxs)
  for row,i in zip(rows,idxs):
   trans,mask,loops=g[i]; assert row['catalog_index']==i and tuple(row['target']['transitions'])==trans and row['target']['accept_mask']==mask and row['self_loops']==loops
   rr=random.Random(SEED+1000003*i+7919); qs=sorted(rr.sample(range(len(WORDS)),24)); assert [int(q) for q,_ in row['observations']]==qs
   assert all(int(y)==a.accepts(trans,mask,WORDS[q]) for q,y in row['observations'])
 table=np.zeros((len(g),len(WORDS)),dtype=np.uint8)
 for i,(tr,mask,_) in enumerate(g): table[i]=[a.accepts(tr,mask,w) for w in WORDS]
 yt=table[np.asarray(indices[0])].astype(bool); yd=table[np.asarray(indices[1])].astype(bool)
 p=np.load(z.predictions,allow_pickle=False); checked={}
 for seed in (17,23,41):
  s=str(seed); vals={name:p[f'{name}_seed{seed}'] for name in ('low_train','low_dev','high_train','high_dev')}
  assert vals['low_train'].shape==vals['high_train'].shape==(TRAIN,511) and vals['low_dev'].shape==vals['high_dev'].shape==(DEV,511)
  def met(raw,y):
   bits=raw>=.5; acc=np.mean(bits==y,axis=1); ex=np.all(bits==y,axis=1)
   return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(ex.sum()),'exact_table_rate':float(ex.mean())},acc
  lt,altr=met(vals['low_train'],yt); ld,ald=met(vals['low_dev'],yd); ht,ahtr=met(vals['high_train'],yt); hd,ahd=met(vals['high_dev'],yd)
  dtr=ahtr-altr; ddv=ahd-ald; computed={'low_alpha':{'train':lt,'dev':ld},'high_alpha':{'train':ht,'dev':hd},'high_minus_low':{'train_mean':float(dtr.mean()),'train_ci95':ci(dtr),'dev_mean':float(ddv.mean()),'dev_ci95':ci(ddv)}}
  saved=r['per_seed'][s]
  for arm in ('low_alpha','high_alpha'):
   for split in ('train','dev'):
    for key,val in computed[arm][split].items():
     got=saved[arm][split][key]
     assert abs(val-got)<1e-12 if isinstance(val,float) else val==got
  for key,val in computed['high_minus_low'].items():
   got=saved['high_minus_low'][key]
   if isinstance(val,list): assert np.allclose(val,got,atol=1e-12,rtol=0)
   else: assert abs(val-got)<1e-12
  for arm,info in saved['models'].items():
   path=Path(info['path']); path=path if path.is_absolute() else ROOT/path
   assert path.is_file() and sha(path)==info['sha256'] and path.stat().st_size==info['bytes']
  checked[s]=computed
 dm=[r['per_seed'][str(s)]['high_minus_low']['dev_mean'] for s in (17,23,41)]; dc=[r['per_seed'][str(s)]['high_minus_low']['dev_ci95'] for s in (17,23,41)]; tm=[r['per_seed'][str(s)]['high_minus_low']['train_mean'] for s in (17,23,41)]
 disposition='SUPPORTS_REGULARIZATION' if all(m>=.01 and c[0]>0 for m,c in zip(dm,dc)) and all(m>=-.01 for m in tm) else ('NO_MATERIAL_DEV_GAIN' if all(c[1]<=0 for c in dc) else 'UNCERTAIN')
 assert r['disposition']==disposition
 out={'status':'PASS_R115_DATA_AND_OUTPUT_AUDIT','grammar_size':len(g),'sample_offset':picked[2],'train_n':TRAIN,'dev_n':DEV,'test_rows_generated':False,'per_seed':checked,'disposition':disposition,
  'data_sha256':sha(z.data),'results_sha256':sha(z.results),'predictions_sha256':sha(z.predictions),'runner_sha256':r['runner_sha256'],'protocol_sha256':r['protocol_sha256']}
 Path(z.out).write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
