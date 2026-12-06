#!/usr/bin/env python3
"""Independent R4c replay audit for saved episodes, noise and predictions."""
from __future__ import annotations
import argparse,hashlib,json,sys
import os
from pathlib import Path
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[var]='1'
import numpy as np
import statistics
from threadpoolctl import threadpool_limits
threadpool_limits(limits=1)
ROOT=Path(__file__).resolve().parents[1]
E=16;R=4;DIMS=(512,1024,2048,4096);SEEDS=(31,37,41);SNRS=(None,20,10,5,0);COUNTS=(8,16,32);EPS=250;Q=4
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def circular_product(a,b,correlate=False):
    af=np.fft.rfft(a);bf=np.fft.rfft(b)
    return np.fft.irfft((np.conj(af) if correlate else af)*bf,n=a.size).astype(np.float32)
def rebuild_episode(rng,n,j):
    keys=[(s,r) for s in range(E) for r in range(R)];chosen=rng.choice(len(keys),size=n,replace=False);objects=rng.integers(0,E,size=n)
    facts=[[int(keys[k][0]),int(keys[k][1]),int(o)] for k,o in zip(chosen,objects)];qid=rng.choice(n,size=Q,replace=False)
    return {'episode_id':f'n{n}-e{j:04d}','facts':facts,'queries':[[facts[i][0],facts[i][1],facts[i][2]] for i in qid],'n_facts':n}
def make_codebook(seed,D):
    r=np.random.default_rng(seed);e=r.choice(np.array([-1.,1.],np.float32),size=(E,D))/np.sqrt(D);rel=r.choice(np.array([-1.,1.],np.float32),size=(R,D))/np.sqrt(D)
    return e.astype(np.float32),rel.astype(np.float32)
def keyed_noise(seed,eid,qid,snr,cue):
    if snr is None:return cue.copy(),0.0
    digest=hashlib.sha256(f'{seed}|{eid}|{qid}|{snr}'.encode()).digest();rng=np.random.default_rng(int.from_bytes(digest[:8],'little'));noise=rng.normal(size=cue.shape).astype(np.float32)
    target=float(np.linalg.norm(cue))*10.0**(-snr/20.0);noise*=np.float32(target/max(float(np.linalg.norm(noise)),1e-30));return cue+noise,float(np.linalg.norm(noise))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--result',type=Path,required=True);a=ap.parse_args();root=a.result
    rows=read(root/'episodes.jsonl');raw=read(root/'predictions.jsonl');summary=json.loads((root/'summary.json').read_text())
    rng=np.random.default_rng(20261211);expected=[]
    for n in COUNTS:
      for j in range(EPS):expected.append(rebuild_episode(rng,n,j))
    assert rows==expected,'episode generation differs from registered generator rule'
    assert len(rows)==750 and len(raw)==180000
    assert summary['data_sha256']==sha(root/'episodes.jsonl')
    by={(x['codebook_seed'],x['dimension'],x['episode_id'],x['query_id'],x['snr_db']):x for x in raw};assert len(by)==len(raw)
    checked=0;max_noise_rel_error=0.0; all_unique=True
    for seed in SEEDS:
      for D in DIMS:
        ent,rel=make_codebook(seed,D);pair=np.stack([circular_product(ent[s],rel[r]) for s in range(E) for r in range(R)]);pair/=np.maximum(np.linalg.norm(pair,axis=1)[:,None],1e-30);all_unique &= all(int(np.argmax(pair@pair[i]))==i for i in range(E*R))
        for ep in rows:
          mem=np.zeros(D,np.float32)
          for s,r,o in ep['facts']:mem+=circular_product(circular_product(ent[s],rel[r]),ent[o])
          facts={(s,r):o for s,r,o in ep['facts']}
          for qi,(s,r,gold) in enumerate(ep['queries']):
            cue=circular_product(ent[s],rel[r]);cn=float(np.linalg.norm(cue))
            for snr in SNRS:
              nc,nl=keyed_noise(seed,ep['episode_id'],qi,snr,cue);h=int(np.argmax(ent@circular_product(nc,mem,correlate=True)));pi=int(np.argmax(pair@nc));key=(pi//R,pi%R);p=int(facts.get(key,-1));row=by[(seed,D,ep['episode_id'],qi,snr)]
              assert (row['gold'],row['hrr'],row['pair_decoder'],row['pair_key_index'],row['oracle_dict'])==(gold,h,p,pi,gold if (s,r) in facts else -1),(seed,D,ep['episode_id'],qi,snr)
              assert abs(row['noise_l2']-nl)<=max(1e-7,1e-5*max(nl,1e-7))
              if snr is not None and nl>0:max_noise_rel_error=max(max_noise_rel_error,abs(nl/cn-10.0**(-snr/20.0)))
              checked+=1
    assert all_unique,'pair-code collision under exact nearest-neighbor decode'
    assert checked==180000
    assert set((x['codebook_seed'],x['dimension'],x['episode_id'],x['query_id'],x['snr_db']) for x in raw)==set(by)
    assert all(x['all_64_pair_codes_unique_by_exact_nearest'] for x in summary['mechanics'])
    assert len(summary['cells'])==180
    for cell in summary['cells']:
      seed,D,n,snr=(cell['codebook_seed'],cell['dimension'],cell['n_facts'],cell['snr_db'])
      group=[x for x in raw if (x['codebook_seed'],x['dimension'],x['n_facts'],x['snr_db'])==(seed,D,n,snr)]
      assert len(group)==1000
      episodes=[]
      for ep in (f'n{n}-e{j:04d}' for j in range(EPS)):
        erows=sorted((x for x in group if x['episode_id']==ep),key=lambda x:x['query_id']);assert len(erows)==Q
        episodes.append((float(np.mean([x['hrr']==x['gold'] for x in erows])),float(np.mean([x['pair_decoder']==x['gold'] for x in erows]))))
      h=np.asarray([x[0] for x in episodes]);p=np.asarray([x[1] for x in episodes]);rng=np.random.default_rng(14000+seed+D+n+(0 if snr is None else snr));ix=rng.integers(0,EPS,size=(2000,EPS));bh=h[ix].mean(axis=1);bp=p[ix].mean(axis=1);bd=(h-p)[ix].mean(axis=1)
      assert abs(cell['hrr_accuracy']-float(h.mean()))<1e-12 and abs(cell['pair_decoder_accuracy']-float(p.mean()))<1e-12
      assert np.allclose(cell['hrr_episode_bootstrap_95_ci'],np.quantile(bh,[.025,.975]),rtol=0,atol=1e-12)
      assert np.allclose(cell['pair_decoder_episode_bootstrap_95_ci'],np.quantile(bp,[.025,.975]),rtol=0,atol=1e-12)
      assert np.allclose(cell['paired_hrr_minus_pair_95_ci'],np.quantile(bd,[.025,.975]),rtol=0,atol=1e-12)
    assert len(summary['timings'])==60
    for t in summary['timings']:
      assert len(t['all_times_ns'])==t['repetitions']==5 and t['median_250_episode_pass_ns']==statistics.median(t['all_times_ns'])
      if t['method']=='oracle_dict':assert t['snr_db'] is None
      if t['snr_db'] is not None:assert t['method']!='oracle_dict'
    for n in COUNTS:
      vals=[x for x in raw if x['n_facts']==n and x['snr_db'] is None];assert all(x['oracle_dict']==x['gold'] for x in vals)
    print(json.dumps({'audit':'PASS','episodes_reconstructed':len(rows),'prediction_rows_replayed':checked,'summary_cells_replayed':len(summary['cells']),'timing_records_checked':len(summary['timings']),'all_pair_codes_unique':all_unique,'max_noise_ratio_absolute_error':max_noise_rel_error},indent=2))
if __name__=='__main__':main()
