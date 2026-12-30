#!/usr/bin/env python3
"""Independent R117 verifier; imports R110 audit logic, never R117 runner/models."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sp=importlib.util.spec_from_file_location('r110audit_r117',ROOT/'scripts/verify_r110_family_generalization.py'); a=importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
SEED=1172026; LOW=2048; HIGH=8192; DEV=512; DRAWS=10000; BOOT=117202612
WORDS=tuple(''.join(x) for n in range(9) for x in __import__('itertools').product('ab',repeat=n))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ci(x):
 v=np.asarray(x,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT)); out=[]
 for start in range(0,DRAWS,128):
  m=min(128,DRAWS-start); ix=rng.integers(0,len(v),size=(m,len(v))); out.extend(v[ix].mean(axis=1).tolist())
 return [float(np.quantile(out,.025)),float(np.quantile(out,.975))]
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--results',required=True); ap.add_argument('--predictions',required=True); ap.add_argument('--out',required=True); z=ap.parse_args()
 d=json.loads(Path(z.data).read_text()); r=json.loads(Path(z.results).read_text()); assert d['status']=='R117_TRAIN_DEV_ONLY' and r['status']=='R117_DEV_SCREEN_COMPLETE' and 'test' not in d
 assert r['data_sha256']==sha(z.data) and r['runner_sha256']==d['runner_sha256'] and r['protocol_sha256']==d['protocol_sha256'] and r['amendment_sha256']==d['amendment_sha256']
 g=a.enumerate_grammar(); assert len(g)==56014 and d['catalog_size']==len(g)
 found=None
 for off in range(10000):
  ids=random.Random(SEED+off).sample(range(len(g)),HIGH+DEV); tr=ids[:HIGH]; dv=sorted(ids[HIGH:])
  if all(any(g[i][2]==f for i in group) for group in (tr[:LOW],tr,dv) for f in range(6)): found=(tr,dv,off); break
 assert found is not None and found[2]==d['sample_offset'] and tuple(d['words'])==WORDS
 train,dev=d['train'],d['dev']; assert len(train)==HIGH and len(dev)==DEV and [x['catalog_index'] for x in train]==found[0] and [x['catalog_index'] for x in dev]==found[1]
 for rows in (train,dev):
  for row in rows:
   trans,mask,loops=g[row['catalog_index']]; assert tuple(row['target']['transitions'])==trans and row['target']['accept_mask']==mask and row['self_loops']==loops
   rr=random.Random(SEED+1000003*row['catalog_index']+7919); qs=sorted(rr.sample(range(len(WORDS)),24)); assert [int(q) for q,_ in row['observations']]==qs
   assert all(int(y)==a.accepts(trans,mask,WORDS[q]) for q,y in row['observations'])
 table=np.zeros((len(g),len(WORDS)),dtype=np.uint8)
 for i,(tr,mask,_) in enumerate(g): table[i]=[a.accepts(tr,mask,w) for w in WORDS]
 ylow=table[np.asarray(found[0][:LOW])].astype(bool); yhigh=table[np.asarray(found[0])].astype(bool); yd=table[np.asarray(found[1])].astype(bool)
 pred=np.load(z.predictions,allow_pickle=False); checked={}
 for seed in (17,23,41):
  s=str(seed); q={n:{sp:pred[f'{sp}_n{n}_seed{seed}'] for sp in ('train','dev')} for n in (LOW,HIGH)}
  assert q[LOW]['train'].shape==(LOW,511) and q[HIGH]['train'].shape==(HIGH,511) and all(q[n]['dev'].shape==(DEV,511) for n in (LOW,HIGH))
  def tmet(raw,y):
   b=raw>=.5; acc=np.mean(b==y,axis=1); exact=np.all(b==y,axis=1)
   return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(exact.sum()),'exact_table_rate':float(exact.mean())},acc
  mtlo,atl=tmet(q[LOW]['train'],ylow); mthi,ath=tmet(q[HIGH]['train'],yhigh); mdlo,adl=tmet(q[LOW]['dev'],yd); mdhi,adh=tmet(q[HIGH]['dev'],yd)
  dt=adh-adl; table_delta={'mean':float(dt.mean()),'ci95':ci(dt)}
  cand=[]; A=[]; CL=[]; CH=[]
  for j,row in enumerate(dev):
   obs_ids=np.asarray([int(q) for q,_ in row['observations']],dtype=np.int32)
   obs_labels=np.asarray([int(y) for _,y in row['observations']],dtype=np.uint8)
   ids=np.flatnonzero(np.all(table[:,obs_ids]==obs_labels[None,:],axis=1)).tolist()
   assert ids
   truth=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
   aidx=ids[0]
   unseen=np.ones(len(WORDS),dtype=bool); unseen[[int(k) for k,_ in row['observations']]]=False
   def choose(raw):
    p=np.clip(raw[j],1e-6,1-1e-6); mat=table[np.asarray(ids,dtype=np.int32)][:,unseen].astype(np.float32); u=p[unseen]
    scores=-(mat*np.log(u)[None,:]+(1-mat)*np.log1p(-u)[None,:]).sum(axis=1); k=int(np.argmin(scores)); return ids[k],float(scores[k])
   li,ls=choose(q[LOW]['dev']); hi,hs=choose(q[HIGH]['dev'])
   def record(ix,score): return {'id':row['id'],'catalog_index':int(row['catalog_index']),'candidate_count':len(ids),'chosen_index':int(ix),'score':float(score),'equivalent':a.equivalent(g[ix][:2],truth),'target_in_candidates':truth in [g[k][:2] for k in ids]}
   A.append(record(aidx,0.)); CL.append(record(li,ls)); CH.append(record(hi,hs))
  rates={name:sum(x['equivalent'] for x in rr)/DEV for name,rr in (('A',A),('C_low',CL),('C_high',CH))}
  contrasts={}
  for left,right,name in [('C_high','C_low','C_high_minus_C_low'),('C_low','A','C_low_minus_A'),('C_high','A','C_high_minus_A')]:
   lr={'A':A,'C_low':CL,'C_high':CH}; delta=np.asarray([int(x['equivalent'])-int(y['equivalent']) for x,y in zip(lr[left],lr[right])],dtype=np.float64)
   contrasts[name]={'mean':float(delta.mean()),'ci95':ci(delta)}
  saved=r['per_seed'][s]
  for name,val in [(str(LOW),{'train':mtlo,'dev':mdlo}),(str(HIGH),{'train':mthi,'dev':mdhi})]:
   for split,val2 in val.items():
    for key,v in val2.items():
     got=saved['table'][name][split][key]; assert abs(v-got)<1e-12 if isinstance(v,float) else v==got
  assert abs(table_delta['mean']-saved['table']['high_minus_low']['mean'])<1e-12 and np.allclose(table_delta['ci95'],saved['table']['high_minus_low']['ci95'],atol=1e-12,rtol=0)
  assert rates=={name:saved['routed'][name]['equivalence_rate'] for name in rates}
  for name,val in contrasts.items():
   got=saved['routed'][name]; assert abs(val['mean']-got['mean'])<1e-12 and np.allclose(val['ci95'],got['ci95'],atol=1e-12,rtol=0)
  for n in (LOW,HIGH):
   info=saved['models'][str(n)]; path=Path(info['path']); path=path if path.is_absolute() else ROOT/path
   assert path.is_file() and sha(path)==info['sha256'] and path.stat().st_size==info['bytes']
  assert all(x['target_in_candidates'] for x in A+CL+CH)
  checked[s]={'table_high_minus_low':table_delta,'equivalence_rates':rates,'equivalence_contrasts':contrasts,'candidate_counts_range':[min(x['candidate_count'] for x in A),max(x['candidate_count'] for x in A)]}
 h1=[]; h1no=[]; h06=[]; h06no=[]; cost=[]
 for seed in (17,23,41):
  s=r['per_seed'][str(seed)]; td=s['table']['high_minus_low']; hd=s['routed']['C_high_minus_C_low']
  h1.append(td['mean']>=.01 and td['ci95'][0]>0); h1no.append(td['ci95'][1]<=0)
  h06.append(hd['mean']>=.01 and hd['ci95'][0]>0); h06no.append(hd['ci95'][1]<=0)
  cost.append(abs(s['fit_seconds']['8192']/s['fit_seconds']['2048']-1)<=.2)
 H1='SUPPORTS_DATA_DIVERSITY' if all(h1) and all(cost) else ('FAIL_NO_REPLICATION' if all(h1no) else 'UNCERTAIN')
 H06='SUPPORTS_DOWNSTREAM_TRANSFER' if all(h06) else ('FAIL_NO_POSITIVE_TRANSFER' if all(h06no) else 'UNCERTAIN')
 assert H1==r['H1_disposition'] and H06==r['H06_disposition']
 out={'status':'PASS_R117_DATA_AND_OUTPUT_AUDIT','grammar_size':len(g),'sample_offset':found[2],'train_n':HIGH,'dev_n':DEV,'test_rows_generated':False,
  'updates_per_fit':5120,'presentations_per_fit':655360,'per_seed':checked,'H1_disposition':H1,'H06_disposition':H06,
  'data_sha256':sha(z.data),'results_sha256':sha(z.results),'predictions_sha256':sha(z.predictions),'runner_sha256':r['runner_sha256'],'protocol_sha256':r['protocol_sha256'],'amendment_sha256':r['amendment_sha256']}
 Path(z.out).write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
