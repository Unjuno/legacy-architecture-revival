#!/usr/bin/env python3
"""Independent R114 audit; imports only the R110 verifier, never the runner/models."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('independent_r110_for_r114',ROOT/'scripts/verify_r110_family_generalization.py')
audit=importlib.util.module_from_spec(sp); sp.loader.exec_module(audit)
SEED=1142026; TRAIN=4096; DEV=512; DRAWS=10000; BOOT_SEED=114202612
WORDS=tuple(''.join(x) for n in range(9) for x in __import__('itertools').product('ab',repeat=n))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ci(delta):
    a=np.asarray(delta,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT_SEED)); vals=[]
    for start in range(0,DRAWS,128):
        m=min(128,DRAWS-start); ix=rng.integers(0,len(a),size=(m,len(a))); vals.extend(a[ix].mean(axis=1).tolist())
    return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--results',required=True); ap.add_argument('--predictions',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
    data=json.loads(Path(a.data).read_text()); res=json.loads(Path(a.results).read_text())
    assert data['status']=='R114_TRAIN_DEV_ONLY' and res['status']=='R114_DEV_DIAGNOSTIC_COMPLETE'
    assert 'test' not in data and 'test_rows' not in data
    assert res['data_sha256']==sha(a.data) and res['runner_sha256']==data['runner_sha256'] and res['protocol_sha256']==data['protocol_sha256']
    grammar=audit.enumerate_grammar(); assert len(grammar)==56014==data['catalog_size']
    expected=None
    for off in range(10000):
        ids=random.Random(SEED+off).sample(range(len(grammar)),TRAIN+DEV); tr=sorted(ids[:TRAIN]); dv=sorted(ids[TRAIN:])
        if all(any(grammar[i][2]==fam for i in group) for group in (tr,dv) for fam in range(6)):
            expected=(tr,dv,off); break
    assert expected is not None and expected[2]==data['sample_offset']
    words=tuple(data['words']); assert words==WORDS
    source_groups=[data['train'],data['dev']]; index_groups=[expected[0],expected[1]]
    for name,rows,ids in zip(('train','dev'),source_groups,index_groups):
        assert len(rows)==len(ids) and [r['catalog_index'] for r in rows]==ids
        for row,i in zip(rows,ids):
            trans,mask,loops=grammar[i]; assert tuple(row['target']['transitions'])==trans and row['target']['accept_mask']==mask and row['self_loops']==loops
            rr=random.Random(SEED+1000003*i+7919); qids=sorted(rr.sample(range(len(words)),24))
            assert [int(q) for q,_ in row['observations']]==qids
            assert all(int(y)==audit.accepts(trans,mask,words[q]) for q,y in row['observations'])
    index={g[:2]:i for i,g in enumerate(grammar)}
    targets=np.zeros((len(grammar),len(words)),dtype=np.uint8)
    for i,(trans,mask,_) in enumerate(grammar):
        targets[i]=[audit.accepts(trans,mask,w) for w in words]
    ytr=targets[np.asarray(index_groups[0])].astype(bool); ydv=targets[np.asarray(index_groups[1])].astype(bool)
    pred=np.load(a.predictions,allow_pickle=False); checked={}
    for seed in (17,23,41):
        key=str(seed); btr=pred[f'B80_train_seed{seed}']; bdv=pred[f'B80_dev_seed{seed}']
        t80tr=pred[f'T80_train_seed{seed}']; t80dv=pred[f'T80_dev_seed{seed}']; t32tr=pred[f'T320_train_seed{seed}']; t32dv=pred[f'T320_dev_seed{seed}']
        assert btr.shape==(TRAIN,36) and bdv.shape==(DEV,36)
        assert all(x.shape==(TRAIN,511) for x in (t80tr,t32tr)) and all(x.shape==(DEV,511) for x in (t80dv,t32dv))
        def b_metrics(raw,rows,truth):
            acc=[]; valid=[]; eq=[]; exact=[]
            for out,row,y in zip(raw,rows,truth):
                tr=tuple(int(np.argmax(out[j*4:(j+1)*4])) for j in range(8)); mask=sum((1<<j) for j in range(4) if out[32+j]>=.5); dfa=(tr,mask)
                target=(tuple(row['target']['transitions']),int(row['target']['accept_mask']))
                valid.append(audit.bfs_canonical(tr)==tr and audit.is_minimal(*dfa)); eq.append(audit.equivalent(dfa,target)); exact.append(dfa==target)
                acc.append(float(np.mean([audit.accepts(*dfa,w)==int(bit) for w,bit in zip(words,y)])))
            return {'mean_bit_accuracy':float(np.mean(acc)),'valid_n':int(sum(valid)),'equivalent_n':int(sum(eq)),'canonical_exact_n':int(sum(exact))}
        def t_metrics(raw,truth):
            bits=raw>=.5; acc=np.mean(bits==truth,axis=1); exact=np.all(bits==truth,axis=1)
            return {'mean_bit_accuracy':float(acc.mean()),'exact_table_n':int(exact.sum()),'exact_table_rate':float(exact.mean())},acc
        bmtr=b_metrics(btr,data['train'],ytr); bmdv=b_metrics(bdv,data['dev'],ydv)
        m80tr,acc80tr=t_metrics(t80tr,ytr); m80dv,acc80dv=t_metrics(t80dv,ydv)
        m32tr,acc32tr=t_metrics(t32tr,ytr); m32dv,acc32dv=t_metrics(t32dv,ydv)
        dtr=acc32tr-acc80tr; ddv=acc32dv-acc80dv
        observed={'B80':{'train':bmtr,'dev':bmdv},'T80':{'train':m80tr,'dev':m80dv},'T320':{'train':m32tr,'dev':m32dv},
          'T320_minus_T80':{'train_mean':float(dtr.mean()),'train_ci95':ci(dtr),'dev_mean':float(ddv.mean()),'dev_ci95':ci(ddv)}}
        expected_seed=res['per_seed'][key]
        for arm,meta in expected_seed['models'].items():
            model_path=Path(meta['path'])
            if not model_path.is_absolute(): model_path=ROOT/model_path
            assert model_path.is_file() and sha(model_path)==meta['sha256'] and model_path.stat().st_size==meta['bytes']
        for arm in ('B80','T80','T320'):
            for split in ('train','dev'):
                for met,val in observed[arm][split].items():
                    got=expected_seed[arm][split][met]
                    assert abs(val-got)<1e-12 if isinstance(val,float) else val==got
        for met,val in observed['T320_minus_T80'].items():
            got=expected_seed['T320_minus_T80'][met]
            if isinstance(val,list): assert np.allclose(val,got,atol=1e-12,rtol=0)
            else: assert abs(val-got)<1e-12
        checked[key]=observed
    vals=[res['per_seed'][str(s)]['T320_minus_T80']['train_mean'] for s in (17,23,41)]
    cis=[res['per_seed'][str(s)]['T320_minus_T80']['train_ci95'] for s in (17,23,41)]
    dev=[res['per_seed'][str(s)]['T320_minus_T80']['dev_mean'] for s in (17,23,41)]
    disposition='SUPPORTS_OPTIMIZATION_HEADROOM' if all(x>=.05 and c[0]>0 for x,c in zip(vals,cis)) and all(x>=0 for x in dev) else ('NO_MATERIAL_TRAIN_GAIN' if all(c[1]<=.01 for c in cis) else 'UNCERTAIN')
    assert disposition==res['disposition']
    report={'status':'PASS_R114_DATA_AND_OUTPUT_AUDIT','grammar_size':len(grammar),'sample_offset':expected[2],
      'train_n':TRAIN,'dev_n':DEV,'test_rows_generated':False,'per_seed':checked,'disposition':disposition,
      'data_sha256':sha(a.data),'results_sha256':sha(a.results),'predictions_sha256':sha(a.predictions),
      'runner_sha256':res['runner_sha256'],'protocol_sha256':res['protocol_sha256']}
    Path(a.out).write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
