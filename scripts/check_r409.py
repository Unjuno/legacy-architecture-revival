"""Rebuild votes, enumerate every unused question and integrate both replies."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r396 import rows,votes,equivalent
from check_r402 import votes as scalar


def audit(ref,r,limit):
    key = ref['key']
    assert key==r['key']==limit['key'] and len(r['runs'])==9
    bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
    q,y = np.array(next(z['trace'] for z in ref['runs'] if z['arm']=='H')).T
    pred = votes(bank)
    loss = np.array([ref['w'][int(i+1).bit_length()-1] for i in q])@(pred[q]!=y[:,None])
    ids = sorted(np.flatnonzero(loss<=loss.min()+max(ref['w'])),key=lambda i:i!=loss.argmin())
    gold = bytes(ref['gold'][0]+[ref['gold'][1]])
    ok = np.array([int(equivalent(gold,bank[i])) for i in ids])
    assert bool(ok[0])==(limit['reason']=='correct')
    unused = sorted(set(range(511))-set(q))
    truth = scalar(gold)[unused]
    err = np.where(np.array(unused)<127,1,9)
    p = pred[unused][:,ids]
    weight = np.exp((loss.min()-loss[ids])/1000.)
    joint = [np.where(p==v,100-err[:,None],err[:,None])*weight for v in range(2)]
    score = np.round(sum(a.max(1) for a in joint)/(100*weight.sum()),12)
    winners = np.stack([a.argmax(1) for a in joint])
    expected = sum(np.where(truth==v,100-err,err)*ok[winners[v]] for v in range(2))/100
    yes = p.sum(1,dtype=np.int64)
    idx = dict(A=int(score.argmax()),T=int((yes*(len(ids)-yes)*(100-2*err)**2).argmax()))
    item = dict(key=key,reason=limit['reason'],C=int(ok[0]),count=len(ids),
                A=float(expected[idx['A']]),T=float(expected[idx['T']]),R=float(expected.mean()),
                best=float(expected.max()))
    for arm in 'ATR':
        trials = [z for z in r['runs'] if z[0]==arm]
        assert [z[1] for z in trials]==[40901,40902,40903]
        actual = []
        for _,seed,word,reply,model,prep,ns in trials:
            assert 0<prep<=ns
            i = 0
            if len(ids)>1:
                j = random.Random(key+seed*10**9).randrange(463) if arm=='R' else idx[arm]
                u = random.Random(key*100000+seed).random()
                assert word==unused[j] and reply==truth[j]^(u<err[j]/100)
                i = winners[reply,j]
            else:
                assert word==reply==-1
            assert model==bytes(bank[ids[i]]).hex()
            actual.append(int(ok[i]))
        item[arm+'_actual'] = actual
        item[arm+'_ns'] = int(np.median([z[-1] for z in trials]))
    return item


if __name__=='__main__':
    root = Path(sys.argv[1])
    with open('results/r408/limits.jsonl') as src, (root/'audit.jsonl').open('x') as dst:
        for args in zip(rows(Path('results/r404')),rows(root),map(json.loads,src),strict=True):
            print(json.dumps(audit(*args)),file=dst)
