"""Full-catalogue tie count, feasibility, independent scoring and paired analysis."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r397 import rows,inputs,minimal,equivalent,run


def rank(tables,p):
    p = np.clip(p,1e-12,1-1e-12)
    def score(t):
        return sum(np.log(p[5*i+k]) for i,k in enumerate(t[:10])) + sum(
            np.log(p[50+j]) if (t[10]>>j)&1 else np.log1p(-p[50+j]) for j in range(5))
    return max(range(len(tables)),key=lambda i:score(tables[i]))


def verify(root,so):
    lib = ct.CDLL(so)
    lib.init367.restype = None
    lib.init367()
    lib.count401.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int]
    nets = {}
    for seed in range(39701,39704):
        with np.load(f'results/r400/{seed}M-40.npz') as src:
            nets[seed] = tuple(src.values())
    for r,ref in zip(rows(root),rows(Path('results/r400')),strict=True):
        assert r['key']==ref['key']
        z = next(t for t in ref['runs'] if t['arm']=='H')
        trace = np.array(z['trace'],np.int32)
        weights = np.array([ref['w'][int(q+1).bit_length()-1] for q,_ in trace],np.int32)
        data = bytes.fromhex(r['tables'])
        tables = [data[i:i+11] for i in range(0,len(data),11)]
        assert tables==sorted(set(tables)) and tables[0].hex()==z['model']
        assert r['cost']==z['cost']
        assert len(tables)==lib.count401(trace.ctypes.data,weights.ctypes.data,r['cost'])
        gold = bytes(ref['gold'][0]+[ref['gold'][1]])
        for t in tables:
            seen = 1
            for j,k in enumerate(t[:10]):
                assert j//2<seen and k<=seen and k<5
                seen += k==seen
            assert seen==5 and 0<t[10]<31 and minimal(t)
            assert equivalent(t,gold)==(t==gold)
            loss = sum(w*(run(t,bin(q+1)[3:].replace('1','b'))!=y)
                       for (q,y),w in zip(z['trace'],weights))
            assert loss==r['cost']
        item = dict(key=r['key'],count=len(tables),oracle=gold in tables,search=r['search_ns'])
        if len(tables)>1:
            _,x = inputs(ref)
        assert len(r['runs'])==36
        for seed,(w,v,b,c) in nets.items():
            choice = dict.fromkeys('BLQR',0)
            if len(tables)>1:
                vec = np.r_[np.zeros(511),np.array(ref['w'])/5000,x]
                logits = np.maximum(vec@w+b,0)@v+c
                choice.update(L=rank(tables,1/(1+np.exp(-logits))),Q=rank(tables,x),
                              R=random.Random(r['key']+seed).randrange(len(tables)))
            for a,idx in choice.items():
                trials = [t for t in r['runs'] if t[0]==seed and t[2]==a]
                assert [t[1] for t in trials]==[0,1,2] and all(t[3]==idx for t in trials)
                item.setdefault(a,[]).append([idx,tables[idx]==gold,int(np.median([t[4] for t in trials]))])
        yield item


def report(records):
    assert len(records)==384
    stats = dict(tied=sum(r['count']>1 for r in records),oracle=sum(r['oracle'] for r in records),
                 search_ns=sum(r['search'] for r in records))
    ok = {}
    for a in 'BLQR':
        idx,correct,ns = np.array([r[a] for r in records]).transpose(2,0,1)
        ok[a] = correct
        stats[a] = dict(exact=correct.sum(0).tolist(),changes=(idx!=0).sum(0).tolist(),
                        selector_ns=ns.sum(0).tolist())
    ix = np.random.default_rng(401).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a in 'BQ':
        diff = ok['L']-ok[a]
        sample = diff.mean(1).reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(sample,[.0125,.9875])
        stats['L-'+a] = dict(delta=diff.mean(),lo=lo,hi=hi,gains=(diff>0).sum(0).tolist(),
            losses=(diff<0).sum(0).tolist(),status='UNCERTAIN' if lo==hi else
            'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    stats['preservation'] = 'FAIL' if (ok['L']<ok['B']).any() else 'PASS'
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = list(verify(root,sys.argv[2]))
    summary = report(records)
    with (root/'audit.jsonl').open('x') as out:
        for r in records:
            print(json.dumps(r),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
