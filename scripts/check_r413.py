"""Exhaustive unpruned decisions. Only evaluation uses the shifted rates."""
import json
from pathlib import Path
import sys
import numpy as np
from check_r396 import rows,votes,equivalent
from check_r402 import votes as scalar

CHANNELS = [(1,9),(5,20),(20,5),(30,30)]


def audit(ref,row,old):
    key = ref['key']
    assert key==row['key']==old['key'] and len(row['runs'])==12
    bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
    q,y = np.array(next(z['trace'] for z in ref['runs'] if z['arm']=='H')).T
    pred = votes(bank)
    lengths = np.array([(i+1).bit_length()-1 for i in range(511)])
    weights = np.array(ref['w'])[lengths]
    loss = weights[q]@(pred[q]!=y[:,None])
    ids = sorted(np.flatnonzero(loss<=loss.min()+max(ref['w'])),key=lambda i:i!=loss.argmin())
    unused = np.array(sorted(set(range(511))-set(q)))
    p = pred[unused][:,ids]
    mass = np.exp((loss.min()-loss[ids])/1000.)
    gold = bytes(ref['gold'][0]+[ref['gold'][1]])
    truth = scalar(gold)
    result = dict(key=key)
    for a in 'CAGF':
        trials = sorted(z for z in row['runs'] if z[0]==a)
        assert [z[1] for z in trials]==[0,1,2]
        word = -1
        idx = [0,0]
        if a!='C' and len(ids)>1:
            err = (np.where(unused<127,.01,.09) if a=='F' else
                   1/(1+np.exp(weights[unused]/1000.)))
            joint = [np.where(p==z,1-err[:,None],err[:,None])*mass for z in range(2)]
            score = np.round(sum(x.max(1) for x in joint)/mass.sum(),12)
            j = score.argmax()
            if a=='A' or score[j]-1/mass.sum()>=.05:
                word = int(unused[j])
                idx = [int(x[j].argmax()) for x in joint]
        tables = [bytes(bank[ids[i]]) for i in idx]
        assert all(z[2]==word and z[3]==b''.join(tables).hex() and z[4]>0 for z in trials)
        ok = [int(equivalent(t,gold)) for t in tables]
        right = 0 if word<0 else int(truth[word])
        expected = [(100-e)*ok[right]+e*ok[1-right] for e in
                    (pair[int(word>=127)] for pair in CHANNELS)]
        result[a] = dict(word=word,centi=expected,clean=ok[right],flipped=ok[1-right],ns=sorted(z[4] for z in trials)[1])
    assert result['C']['centi'][0]==100*old['C']
    assert (result['F']['word']>=0)==old['ask']
    assert abs(result['F']['centi'][0]-100*old['G'])<1e-8
    return result


def report(data):
    assert len(data)==768
    ix = np.random.default_rng(413).integers(8,size=(10000,6,8))+np.arange(6)[None,:,None]*8
    def sample(x):
        return x.reshape(48,16).sum(1)[ix].sum((1,2))
    def interval(x,minimum):
        lo,hi = np.quantile(x,[.005,.995])
        return dict(lo=lo,hi=hi,status='UNCERTAIN' if lo==hi else 'PASS' if lo>=minimum else
                    'FAIL' if hi<minimum else 'UNCERTAIN')
    stats = dict(channels=CHANNELS)
    values,asked = {},{}
    for a in 'CAGF':
        values[a] = np.array([r[a]['centi'] for r in data])
        words = np.array([r[a]['word'] for r in data])
        asked[a] = words>=0
        stats[a] = dict(clean=sum(r[a]['clean'] for r in data),flipped=sum(r[a]['flipped'] for r in data),
                        asked=int(asked[a].sum()),long=int((words>=127).sum()),
                        expected=(values[a].sum(0)/100).tolist(),ns=sum(r[a]['ns'] for r in data))
    assert sample(asked['A']).min()>0
    stats['saved'] = interval(1-sample(asked['G'])/sample(asked['A']),.5)
    stats['retention'] = [interval(sample(x)/76800,-.01) for x in (values['G']-values['A']).T]
    decisions = [r['status'] for r in [stats['saved'],*stats['retention']]]
    stats['status'] = 'FAIL' if 'FAIL' in decisions else 'PASS' if set(decisions)=={'PASS'} else 'UNCERTAIN'
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = []
    trials = iter(rows(root))
    for n,prior in [(410,'r411'),(412,'r412/gated')]:
        with open(f'results/{prior}/audit.jsonl') as src:
            for ref,old in zip(rows(Path(f'results/r{n}')),map(json.loads,src),strict=True):
                data.append(audit(ref,next(trials),old))
    assert next(trials,None) is None
    with (root/'audit.jsonl').open('x') as dst:
        for r in data:
            print(json.dumps(r),file=dst)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(report(data),indent=2),file=dst)
