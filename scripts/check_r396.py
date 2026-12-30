"""Independent full-bank votes, slot and functional replay."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes
from test_r310 import run,equivalent


def minimal(t):
    labels = [(t[10]>>j)&1 for j in range(5)]
    for _ in range(4):
        sig = [(labels[j],labels[t[2*j]],labels[t[2*j+1]]) for j in range(5)]
        labels = [sig.index(x) for x in sig]
    return len(set(labels))==5


def greedy(p):
    result = []
    seen = 1
    for j in range(10):
        legal = [k for k in range(min(seen+1,5))
                 if seen+(k==seen)>=max(5-(9-j),min(5,(j+1)//2+1))]
        value = max(legal,key=lambda k:p[5*j+k])
        result.append(value)
        seen += int(value==seen)
    return bytes(result+[sum(1<<j for j in range(5) if p[50+j]>=.5)])


def rows(path):
    with gzip.open(path/'tasks.jsonl.gz') as src:
        return list(map(json.loads,src))


def verify(root):
    original = rows(Path('results/r395'))
    trials = rows(root)
    assert len(trials)==1152 and len(original)==384
    nets = []
    for seed in range(39601,39604):
        with np.load(root/f'{seed}.npz') as f:
            nets.append(tuple(f.values()))
    for i,r in enumerate(original):
        ref = next(t for t in r['runs'] if t['arm']=='H')
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)[:,1:]
        ids,labels = np.array(ref['trace']).T
        loss = np.array([r['w'][(int(q)+1).bit_length()-1] for q in ids])@(votes(bank)[ids]!=labels[:,None])
        assert ref['index']==loss.argmin()
        weights = np.exp((loss.min()-loss)/1000.)
        weights /= weights.sum()
        bits = (bank[:,10,None]>>np.arange(5))&1
        x = np.r_[np.concatenate([np.bincount(col,weights,minlength=5) for col in bank[:,:10].T]),weights@bits]
        available = set(map(bytes,bank))
        gold = bytes(r['gold'][0]+[r['gold'][1]])
        rng = random.Random(r['key']+981000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(run(gold,w) for w in words)
        cache = {}
        for j,(w,v,b,c) in enumerate(nets):
            trial = trials[j*384+i]
            assert trial['seed']==39601+j and trial['key']==r['key']
            logits = np.maximum(0,x@w+b)@v+c
            p = 1/(1+np.exp(-logits))
            scores = np.log(p[:50].reshape(10,5))[np.arange(10),bank[:,:10]].sum(1)
            scores += (bits*np.log(p[50:])+(1-bits)*np.log1p(-p[50:])).sum(1)
            expected = dict(C=bytes(bank[loss.argmin()]),Q=greedy(x),A=bytes(bank[scores.argmax()]),D=greedy(p))
            result = dict(seed=trial['seed'],key=r['key'],ref=ref['exact'])
            for a,t in expected.items():
                runs = [z for z in trial['runs'] if z['arm']==a]
                assert [z['rep'] for z in runs]==[0,1,2]
                if t not in cache:
                    cache[t] = bytes(run(t,s) for s in words)
                out = cache[t]
                assert all(z['model']==t.hex() and z['labels']==out.hex() for z in runs)
                assert len(t)==11 and t[10]<32 and max(t[:10])<5
                seen = 1
                for k,d in enumerate(t[:10]):
                    assert k//2<seen and d<=seen
                    seen += d==seen
                assert seen==5
                result[a] = dict(exact=equivalent(t,gold),match=t==gold,minimal=minimal(t),
                                 novel=t not in available,novel_correct=t==gold and t not in available,
                                 correct=sum(u==v for u,v in zip(truth,out)),
                                 edges=sum(u==v for u,v in zip(gold[:10],t[:10])),
                                 build=int(np.median([z['build_ns'] for z in runs])),
                                 execute=int(np.median([z['execute_ns'] for z in runs])))
            yield result


def report(records):
    ix = np.random.default_rng(396).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    def values(a,k):
        return np.array([r[a][k] for r in records]).reshape(384,3)
    def draws(arr):
        return arr.mean(1).reshape(24,16).mean(1)[ix].mean((1,2))
    stats = {}
    for a in 'CQAD':
        stats[a] = {k:values(a,k).sum(0).tolist() for k in records[0][a]}
        stats[a]['wins_vs_C'] = (values(a,'exact')&~values('C','exact')).sum(0).tolist()
        stats[a]['losses_vs_C'] = (~values(a,'exact')&values('C','exact')).sum(0).tolist()
    ref = np.array([r['ref'] for r in records]).reshape(384,3)
    for h,delta,threshold in [('H08',draws(values('D','exact'))-draws(ref),-.01),
                              ('H04',draws(values('A','exact'))-draws(values('C','exact')),.01),
                              ('H09',1-draws(values('D','build'))/draws(values('C','build')),.10)]:
        lo,hi = np.quantile(delta,[.008,.992])
        stats[h] = dict(lo=lo,hi=hi,status='UNCERTAIN' if hi==lo else 'PASS' if lo>=threshold else
                        'FAIL' if hi<threshold else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = list(verify(root))
    # Post hoc bank membership diagnostic, separate from registered decisions.
    with (root/'membership.jsonl').open('x') as out:
        for row in records:
            entry = dict(key=row['key'],seed=row['seed'])
            for a in 'CQAD':
                entry[a] = {k:row[a].pop(k) for k in ('novel','novel_correct')}
            print(json.dumps(entry),file=out)
    summary = report(records)
    with gzip.open(root/'audit.jsonl.gz','xt') as out:
        for row in records:
            print(json.dumps(row),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
