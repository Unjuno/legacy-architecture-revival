"""Reconstruct the input blocks via independent vote expansion and verify labels."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r396 import rows,minimal,greedy,votes,run,equivalent

ARMS = 'RMJU'


def inputs(r,arm='H'):
    z = next(t for t in r['runs'] if t['arm']==arm)
    tables = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)[:,1:]
    ids,y = np.array(z['trace']).T
    weights = np.array([r['w'][int(q+1).bit_length()-1] for q in ids])
    costs = weights@(votes(tables)[ids]!=y[:,None])
    assert costs.argmin()==z['index']
    mass = np.exp((costs.min()-costs)/1000.)
    mass /= mass.sum()
    bits = (tables[:,10,None]>>np.arange(5))&1
    marginal = np.r_[np.concatenate([np.bincount(col,mass,minlength=5) for col in tables[:,:10].T]),mass@bits]
    raw = np.zeros(511)
    for q,label in z['trace']:
        raw[q] = 1 if label else -1
    return raw,marginal


def verify(root,*,arms=ARMS,scale=None,auxiliary_fn=None):
    original = rows(Path('results/r395'))
    trials = rows(root)
    assert len(trials)==1152 and len(original)==384
    blocks = list(map(inputs,original))
    for j in range(3):
        nets = {}
        for a in arms:
            with np.load(root/f'{39701+j}{a}.npz') as src:
                nets[a] = tuple(src.values())
        for i,r in enumerate(original):
            trial = trials[j*384+i]
            assert trial['seed']==39701+j and trial['key']==r['key']
            raw,marginal = blocks[i]
            gold = bytes(r['gold'][0]+[r['gold'][1]])
            rng = random.Random(r['key']+981000000)
            words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = bytes(run(gold,s) for s in words)
            result = dict(seed=trial['seed'],key=r['key'])
            for a,(w,v,b,c) in nets.items():
                if auxiliary_fn is not None:
                    x = np.r_[auxiliary_fn(a,r,blocks,i)*scale,np.array(r["w"])/5000,marginal]
                elif scale is None:
                    x = np.r_[raw if a!='M' else np.zeros(511),np.array(r['w'])/5000,
                              dict(R=np.zeros(55),M=marginal,J=marginal,U=blocks[i-1][1])[a]]
                else:
                    auxiliary = blocks[i-1][0] if a in ('U','V') else raw
                    factor = dict(M=0.,J=1.,E=scale,U=scale,V=1.)[a]
                    x = np.r_[auxiliary*factor,np.array(r['w'])/5000,marginal]
                logits = np.maximum(x@w+b,0)@v+c
                t = greedy(1/(1+np.exp(-logits)))
                seen = 1
                for k,d in enumerate(t[:10]):
                    assert k//2<seen and d<=seen
                    seen += d==seen
                assert seen==5 and len(t)==11 and t[10]<32
                out = bytes(run(t,s) for s in words)
                runs = [z for z in trial['runs'] if z['arm']==a]
                assert [z['rep'] for z in runs]==[0,1,2]
                assert all(z['model']==t.hex() and z['labels']==out.hex() for z in runs)
                result[a] = dict(exact=equivalent(t,gold),match=t==gold,minimal=minimal(t),
                                 correct=sum(u==v for u,v in zip(truth,out)),
                                 edges=sum(u==v for u,v in zip(gold[:10],t[:10])),
                                 build=int(np.median([z['build_ns'] for z in runs])),
                                 execute=int(np.median([z['execute_ns'] for z in runs])))
            yield result


def report(records,*,arms=ARMS,seed=397,tests=(('M','R',.10),('J','M',.01),('J','U',.10))):
    def values(a,k):
        return np.array([r[a][k] for r in records]).reshape(3,384)
    idx = np.random.default_rng(seed).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    stats = {a:{k:values(a,k).sum(1).tolist() for k in records[0][a]} for a in arms}
    for a,b,target in tests:
        diff = values(a,'exact').astype(int)-values(b,'exact')
        sample = diff.mean(0).reshape(24,16).mean(1)[idx].mean((1,2))
        lo,hi = np.quantile(sample,[.008,.992])
        stats[a+'-'+b] = dict(delta=diff.mean(),lo=lo,hi=hi,
            gains=(diff>0).sum(1).tolist(),losses=(diff<0).sum(1).tolist(),
            status='UNCERTAIN' if lo==hi else 'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = list(verify(root))
    with gzip.open(root/'audit.jsonl.gz','xt') as out:
        for r in records:
            print(json.dumps(r),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(records),indent=2),file=out)
