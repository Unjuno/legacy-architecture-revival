"""Integrate uniform choices and binary noise with integer probability weights."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent


def read(n):
    with gzip.open(f'results/r{n}/tasks.jsonl.gz') as f:
        yield from map(json.loads,f)


def votes(t):
    h = [0]
    for i in range(255):
        h.extend(t[2*h[i]:2*h[i]+2])
    return np.array([(t[10]>>s)&1 for s in h])


def audit(root):
    with (root/'tasks.jsonl').open() as src:
        for ref,bank,row in zip(read(400),read(401),map(json.loads,src),strict=True):
            key = row['key']
            assert ref['key']==key==bank['key']
            z = next(t for t in ref['runs'] if t['arm']=='H')
            buf = bytes.fromhex(bank['tables'])
            tables = [buf[i:i+11] for i in range(0,len(buf),11)]
            assert tables[0].hex()==z['model']
            gold = bytes(ref['gold'][0]+[ref['gold'][1]])
            ok = np.array([equivalent(t,gold) for t in tables],int)
            assert ok[0]==z['exact']
            result = dict(key=key,B=int(ok[0]),oracle=int(max(ok)),count=len(tables))
            if len(tables)==1:
                assert not row['runs']
                yield dict(result,T=int(ok[0]),R=int(ok[0]))
                continue
            unused = sorted(set(range(511))-{q for q,_ in z['trace']})
            assert len(unused)==463 and len(row['runs'])==18
            pred = np.stack([votes(t) for t in tables])
            truth = votes(gold)
            yes = pred.sum(0)
            err = np.where(np.arange(511)<127,1,9)
            gain = yes*(len(tables)-yes)*(100-2*err)**2
            q = unused[np.argmax(gain[unused])]
            # argmax over all zeros returns the canonical fallback.
            idx = np.stack([(1-pred).argmax(0),pred.argmax(0)])
            for bit in (0,1):
                for query in unused:
                    matches = np.flatnonzero(pred[:,query]==bit)
                    assert idx[bit,query]==(matches[0] if matches.size else 0)
            p1 = np.where(truth,100-err,err)
            score = ok[idx[1]]*p1+ok[idx[0]]*(100-p1)
            result.update(T=float(score[q]/100),R=float(score[unused].sum()/46300),
                          query=q,separates=bool(gain[q]),sample={})
            for a in 'TR':
                result['sample'][a] = []
                for seed in range(40201,40204):
                    runs = [t for t in row['runs'] if t['arm']==a and t['seed']==seed]
                    assert sorted(t['rep'] for t in runs)==[0,1,2]
                    k = q if a=='T' else unused[random.Random(seed*10**9+key).randrange(463)]
                    flip = random.Random(key*100000+seed).random()<err[k]/100
                    y = int(truth[k])^flip
                    assert all((t['q'],t['y'],t['idx'])==(k,y,idx[y,k]) for t in runs)
                    result['sample'][a].append(int(ok[idx[y,k]]))
                result[a+'_ns'] = {field:int(np.median([t[field] for t in row['runs'] if t['arm']==a]))
                                    for field in ('choose_ns','reply_ns','update_ns','total_ns')}
            yield result


def report(records):
    assert len(records)==384
    tied = [r for r in records if r['count']>1]
    assert len(tied)==22
    stats = dict(ties=len(tied),split=sum(t['separates'] for t in tied),
                 oracle=sum(t['oracle'] for t in records))
    v = {a:np.array([r[a] for r in records]) for a in 'BTR'}
    stats['B'] = int(v['B'].sum())
    for a in 'TR':
        sample = np.array([r['sample'][a] if 'sample' in r else [r['B']]*3 for r in records])
        stats[a] = dict(expected=v[a].sum(),gains=np.maximum(v[a]-v['B'],0).sum(),
                        losses=np.maximum(v['B']-v[a],0).sum(),sample=sample.sum(0).tolist(),
                        timing={k:sum(t[a+'_ns'][k] for t in tied) for k in tied[0][a+'_ns']})
    ix = np.random.default_rng(402).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a in 'RB':
        diff = v['T']-v[a]
        draws = diff.reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(draws,[.0125,.9875])
        stats['T-'+a] = dict(delta=diff.mean(),lo=lo,hi=hi,
            status='UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = list(audit(root))
    summary = report(records)
    with (root/'audit.jsonl').open('x') as out:
        for row in records:
            print(json.dumps(row),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
