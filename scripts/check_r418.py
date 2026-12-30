"""Native byte-level, disjointness and functional audit plus paired intervals."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r416 import tree,bellman,replay
from r416 import build


def audit(root):
    with np.load('results/r416/training.npz') as f:
        seen = set(map(tuple,f['spec']))
    with open('results/r416/audit.jsonl') as src:
        seen.update(tuple(r['spec']) for r in map(json.loads,src))
    assert len(seen)==2432
    nets = {}
    for fit in range(41611,41614):
        with np.load(f'results/r417/{fit}R.npz') as f:
            nets[fit] = tuple(f.values())
    positions = set()
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for i,row in enumerate(map(json.loads,src)):
            t = row['spec']
            assert row['seed']==41801+i//128 and t[0]>t[1] and tuple(t) not in seen
            seen.add(tuple(t))
            mass = tree(t)
            opt,teacher = bellman(mass,t[2])
            assert len(row['runs'])==21 and len(row['models'])==6
            item = dict(spec=t,optimal=opt/10**21,excess=[],same=[],ns=[])
            for fit,net in nets.items():
                times = []
                trials = [z for z in row['runs'] if z[0]==fit]
                assert [z[1] for z in trials]==list(range(7))
                for _,rep,pos,*record in trials:
                    assert 0<=pos<384 and sorted(record[:3])==[0,1,2]
                    assert len(record)==7 and min(record[3:])>0
                    positions.add((fit,rep,pos))
                    times.append(record[3:])
                item['ns'].append(np.median(times,axis=0).astype(int).tolist())
                for arm in 'DR':
                    (_,_,slots,encoded), = [r for r in row['models'] if r[:2]==[fit,arm]]
                    table = replay(tuple(slots))
                    assert table==bytes(ord(x)-65 for x in encoded)
                    assert slots==build(t,arm,net,None,None)
                    if arm=='D':
                        assert table==teacher
                    else:
                        cost = bellman(mass,t[2],table)[0]
                        assert cost>=opt
                        item['excess'].append(cost/opt-1)
                        item['same'].append(int(table==teacher))
            yield item
    assert len(positions)==384*21


def report(data,root):
    assert len(data)==384
    ns = np.array([r['ns'] for r in data])
    loss = np.array([r['excess'] for r in data])
    ix = np.random.default_rng(418).integers(128,size=(10000,3,128))+np.arange(3)[None,:,None]*128
    def draw(x):
        return x.mean(1)[ix].mean((1,2))
    error = np.quantile(draw(loss),[.0125,.9875])
    speed = np.quantile(draw(ns[:,:,0])/draw(ns[:,:,1]),[.0125,.9875])
    setup = np.array([f['cache_setup_ns'] for f in json.loads((root/'meta.json').read_text())['fits']])
    return dict(excess=loss.mean(0).tolist(),same=np.sum([r['same'] for r in data],axis=0).tolist(),
                optimal=(loss==0).sum(0).tolist(),unique=replay.cache_info().misses,
                median_sums_ns=ns.sum(0).tolist(),cold_with_setup_ns=(ns[:,:,2].sum(0)+np.median(setup,1)).tolist(),
                ratio=ns[:,:,0].sum()/ns[:,:,1].sum(),speed=speed.tolist(),error=error.tolist(),
                status='PASS' if error[1]<=.01 and speed[0]>=2 else
                       'FAIL' if error[0]>.01 or speed[1]<2 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = list(audit(root))
    with (root/'audit.jsonl').open('x') as dst:
        for item in data:
            print(json.dumps(item),file=dst)
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(report(data,root),indent=2),file=dst)
