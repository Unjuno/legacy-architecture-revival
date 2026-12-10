#!/usr/bin/env python3
"""R4c controlled query-cue noise study for HRR associative retrieval."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, resource, statistics, subprocess, sys, time
from pathlib import Path
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np
from threadpoolctl import threadpool_limits
threadpool_limits(limits=1)

ROOT=Path(__file__).resolve().parents[2]
DIMS=(512,1024,2048,4096); FACT_COUNTS=(8,16,32); SNR_DB=(None,20,10,5,0); CODEBOOK_SEEDS=(31,37,41); EP_SEED=20261211
E=16; R=4; EPS=250; Q=4

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def conv(a,b): return np.fft.irfft(np.fft.rfft(a)*np.fft.rfft(b),n=len(a)).astype(np.float32)
def corr(a,b): return np.fft.irfft(np.conj(np.fft.rfft(a))*np.fft.rfft(b),n=len(a)).astype(np.float32)
def generate():
    rng=np.random.default_rng(EP_SEED); rows=[]
    keys=[(s,r) for s in range(E) for r in range(R)]
    for n in FACT_COUNTS:
        for j in range(EPS):
            chosen=rng.choice(len(keys),size=n,replace=False); objects=rng.integers(0,E,size=n)
            facts=[[int(keys[k][0]),int(keys[k][1]),int(o)] for k,o in zip(chosen,objects)]
            qidx=rng.choice(n,size=Q,replace=False)
            queries=[[facts[i][0],facts[i][1],facts[i][2]] for i in qidx]
            rows.append({'episode_id':f'n{n}-e{j:04d}','facts':facts,'queries':queries,'n_facts':n})
    return rows
def noise_for(seed,episode_id,query_id,snr,cue):
    if snr is None: return cue.copy(),0.0
    tag=f'{seed}|{episode_id}|{query_id}|{snr}'.encode(); ns=int.from_bytes(hashlib.sha256(tag).digest()[:8],'little')
    rng=np.random.default_rng(ns); z=rng.standard_normal(cue.size).astype(np.float32)
    target=np.linalg.norm(cue).astype(np.float64)*10.0**(-snr/20.0)
    z*=np.float32(target/max(float(np.linalg.norm(z)),1e-30))
    return cue+z,float(np.linalg.norm(z))
def codes(seed,D):
    rng=np.random.default_rng(seed);ent=rng.choice(np.array([-1.,1.],np.float32),size=(E,D))/np.sqrt(D);rel=rng.choice(np.array([-1.,1.],np.float32),size=(R,D))/np.sqrt(D)
    return ent.astype(np.float32),rel.astype(np.float32)
def make_cells(rows,seed,D):
    ent,rel=codes(seed,D); pairs=np.stack([conv(ent[s],rel[r]) for s in range(E) for r in range(R)])
    pair_norm=np.linalg.norm(pairs,axis=1); pair_unit=pairs/np.maximum(pair_norm[:,None],1e-30)
    exact_nearest=bool(all(int(np.argmax(pair_unit @ pair_unit[i]))==i for i in range(E*R)))
    cells=[]
    for ep in rows:
        mem=np.zeros(D,np.float32)
        for s,r,o in ep['facts']: mem+=conv(conv(ent[s],rel[r]),ent[o])
        keymap={(s,r):o for s,r,o in ep['facts']}
        qrows=[]
        for qi,(s,r,gold) in enumerate(ep['queries']):
            cue=conv(ent[s],rel[r]); variants={}
            for snr in SNR_DB:
                nc,norm=noise_for(seed,ep['episode_id'],qi,snr,cue)
                h_est=corr(nc,mem); h_pred=int(np.argmax(ent @ h_est))
                p_pred=int(np.argmax(pair_unit @ nc))
                decoded_key=(int(p_pred)//R,int(p_pred)%R)
                variants[str(snr) if snr is not None else 'clean']={'gold':int(gold),'hrr':h_pred,'pair_decoder':int(keymap.get(decoded_key,-1)),'pair_key_index':p_pred,'noise_l2':norm,'cue_l2':float(np.linalg.norm(cue))}
            qrows.append(variants)
        cells.append(qrows)
    return ent,rel,pairs,exact_nearest,cells
def aggregate(rows,seed,D,cells):
    out=[]
    for n in FACT_COUNTS:
      ix=[i for i,e in enumerate(rows) if e['n_facts']==n]
      for snr in SNR_DB:
        key=str(snr) if snr is not None else 'clean'
        ep_h=[];ep_p=[]; rec=[]
        for i in ix:
          qs=cells[i]; h=[qs[q][key]['hrr']==qs[q][key]['gold'] for q in range(Q)]; p=[qs[q][key]['pair_decoder']==qs[q][key]['gold'] for q in range(Q)]
          ep_h.append(float(np.mean(h)));ep_p.append(float(np.mean(p)))
          for q in range(Q): rec.append((rows[i]['episode_id'],q,qs[q][key]))
        rng=np.random.default_rng(14000+seed+D+n+(0 if snr is None else snr))
        boot_ix=rng.integers(0,len(ix),size=(2000,len(ix)))
        ah=np.asarray(ep_h); ap=np.asarray(ep_p)
        boot_h=ah[boot_ix].mean(axis=1);boot_p=ap[boot_ix].mean(axis=1);boot_diff=(ah-ap)[boot_ix].mean(axis=1)
        out.append({'codebook_seed':seed,'dimension':D,'n_facts':n,'snr_db':snr,'n_episodes':len(ix),'n_queries':len(rec),'bootstrap_resamples':2000,'hrr_accuracy':float(ah.mean()),'hrr_episode_bootstrap_95_ci':[float(np.quantile(boot_h,.025)),float(np.quantile(boot_h,.975))],'pair_decoder_accuracy':float(ap.mean()),'pair_decoder_episode_bootstrap_95_ci':[float(np.quantile(boot_p,.025)),float(np.quantile(boot_p,.975))],'paired_hrr_minus_pair_95_ci':[float(np.quantile(boot_diff,.025)),float(np.quantile(boot_diff,.975))]})
    return out

def method_hrr(ent,rel,ep,noisy,noise_seed,D):
    mem=np.zeros(D,np.float32)
    for s,r,o in ep['facts']:mem+=conv(conv(ent[s],rel[r]),ent[o])
    pred=[]
    for cue in noisy:pred.append(int(np.argmax(ent @ corr(cue,mem))))
    return pred
def method_pair(pair_unit,noisy,ep):
    memory={(s,r):o for s,r,o in ep['facts']}
    out=[]
    for cue in noisy:
        index=int(np.argmax(pair_unit@cue));out.append(int(memory.get((index//R,index%R),-1)))
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
    if a.out.exists() and any(a.out.iterdir()):raise FileExistsError(a.out)
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    status=subprocess.check_output(['git','status','--porcelain'],text=True).strip()
    if head!=a.registered_commit:raise RuntimeError(f'registered commit mismatch: expected {a.registered_commit}, got {head}')
    if status:raise RuntimeError('refusing registered data generation from a dirty worktree')
    a.out.mkdir(parents=True,exist_ok=True);rows=generate();(a.out/'episodes.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
    all_predictions=[];summaries=[];timings=[];mechanics=[]
    for seed in CODEBOOK_SEEDS:
      for D in DIMS:
        ent,rel,pairs,unique,cells=make_cells(rows,seed,D); pair_norm=np.linalg.norm(pairs,axis=1); pair_unit=pairs/np.maximum(pair_norm[:,None],1e-30)
        mechanics.append({'seed':seed,'dimension':D,'all_64_pair_codes_unique_by_exact_nearest':unique})
        for i,ep in enumerate(rows):
          for qi,(s,r,gold) in enumerate(ep['queries']):
            for snr in SNR_DB:
              k=str(snr) if snr is not None else 'clean';v=cells[i][qi][k]
              all_predictions.append({'codebook_seed':seed,'dimension':D,'episode_id':ep['episode_id'],'query_id':qi,'n_facts':ep['n_facts'],'snr_db':snr,'gold':int(gold),'hrr':v['hrr'],'pair_decoder':v['pair_decoder'],'pair_key_index':v['pair_key_index'],'noise_l2':v['noise_l2'],'oracle_dict':int({(x,y):z for x,y,z in ep['facts']}[(s,r)])})
        summaries.extend(aggregate(rows,seed,D,cells))
        pair_build_start=time.perf_counter_ns();pair_codes=np.stack([conv(ent[s],rel[r]) for s in range(E) for r in range(R)]);pair_build_ns=time.perf_counter_ns()-pair_build_start;unit=pair_codes/np.maximum(np.linalg.norm(pair_codes,axis=1)[:,None],1e-30)
        prim=[(i,e) for i,e in enumerate(rows) if e['n_facts']==16]
        for snr in (None,10):
          cue_batches=[]
          for i,ep in prim:
            cues=[]
            for qi,(s,r,_) in enumerate(ep['queries']):cues.append(noise_for(seed,ep['episode_id'],qi,snr,conv(ent[s],rel[r]))[0])
            cue_batches.append((ep,cues))
          # One complete 250-episode pass per method is discarded before timing.
          methods=('hrr','pair_decoder','oracle_dict') if snr is None else ('hrr','pair_decoder')
          for method in methods:
            for ep,cues in cue_batches:
              if method=='hrr':method_hrr(ent,rel,ep,cues,seed,D)
              elif method=='pair_decoder':method_pair(unit,cues,ep)
              else:
                m={(s,r):o for s,r,o in ep['facts']};[m[(s,r)] for s,r,_ in ep['queries']]
            samples=[]
            for _ in range(5):
              t=time.perf_counter_ns()
              for ep,cues in cue_batches:
                if method=='hrr':method_hrr(ent,rel,ep,cues,seed,D)
                elif method=='pair_decoder':method_pair(unit,cues,ep)
                else:
                  m={(s,r):o for s,r,o in ep['facts']};[(m[(s,r)]) for s,r,_ in ep['queries']]
              samples.append(time.perf_counter_ns()-t)
            timings.append({'seed':seed,'dimension':D,'n_facts':16,'snr_db':snr,'method':method,'repetitions':5,'median_250_episode_pass_ns':int(statistics.median(samples)),'all_times_ns':samples,'pair_codebook_build_ns':pair_build_ns if method=='pair_decoder' else None})
    import threadpoolctl
    env={'python':platform.python_version(),'numpy':np.__version__,'threadpoolctl':threadpoolctl.__version__,'threadpools':threadpoolctl.threadpool_info(),'platform':platform.platform(),'cpu':next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.lower().startswith('model name')),'unknown'),'threads':1,'peak_rss_kib':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)}
    status='EXPLORATORY_MECHANISM_DIAGNOSTIC' if all(x['all_64_pair_codes_unique_by_exact_nearest'] for x in mechanics) else 'INVALID_MECHANICS'
    summary={'status':status,'protocol':'R4c_HRR_NOISY_QUERY_PLAN','not_h1_h2_h3':True,'registered_commit':head,'data_file':'episodes.jsonl','data_sha256':sha(a.out/'episodes.jsonl'),'episodes':len(rows),'queries_per_episode':Q,'codebook_seeds':CODEBOOK_SEEDS,'dimensions':DIMS,'snr_db':SNR_DB,'primary_slice':{'fact_count':16,'snr_db':10},'mechanics':mechanics,'cells':summaries,'timings':timings,'persistent_bytes':{str(D):{'hrr_entity_relation_codebooks':int((E+R)*D*4),'pair_decoder_precomputed_pair_code_table':int(E*R*D*4),'one_episode_hrr_memory_vector':int(D*4),'one_episode_packed_symbolic_triple_payload_by_fact_count':{str(n):int(n*3) for n in FACT_COUNTS}} for D in DIMS},'environment':env,'runner_sha256':sha(Path(__file__).resolve())}
    (a.out/'predictions.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in all_predictions));(a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    sums=[]
    for f in sorted(a.out.glob('*')):
      if f.is_file() and f.name!='SHA256SUMS':sums.append(f'{sha(f)}  {f.name}')
    (a.out/'SHA256SUMS').write_text('\n'.join(sums)+'\n');print(json.dumps({'status':summary['status'],'episodes':len(rows),'prediction_rows':len(all_predictions),'primary_cells':[x for x in summaries if x['n_facts']==16 and x['snr_db']==10],'environment':env},indent=2))
if __name__=='__main__':main()
