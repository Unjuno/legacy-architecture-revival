"""Check every binary probe pattern, then integrate shared block decisions."""
import json
from itertools import product
from math import comb,prod,floor
from pathlib import Path
import random
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments/faustus_minimal/dfa_reconstruction'))
from r414 import stop

TRUTH = (0,1,1,0,1,0,0,1,1,1)
RATES = [(1,9),(5,20),(20,5),(30,30)]


def probability(s,l):
    total = 0
    for flags in product((0,1),repeat=10):
        replies = [y^f for y,f in zip(TRUTH,flags)]
        assert stop(replies)==(sum(flags)>1)
        if stop(replies):
            total += prod(p if f else 100-p for f,p in zip(flags,[s]*8+[l]*2))
    check = sum(comb(8,i)*s**i*(100-s)**(8-i)*comb(2,j)*l**j*(100-l)**(2-j)
                for i in range(9) for j in range(3) if i+j>=2)
    assert check==total
    return total/100**10


def interval(x,threshold):
    lo,hi = np.quantile(x,[.008,.992])
    return dict(lo=lo,hi=hi,status='UNCERTAIN' if lo==hi else 'PASS' if lo>=threshold else
                'FAIL' if hi<threshold else 'UNCERTAIN')


def main(root):
    with open('results/r413/audit.jsonl') as src:
        data = list(map(json.loads,src))
    assert [r['key'] for r in data]==[seed*10000+i for seed in (41001,41002,41003,41201,41202,41203)
                                    for i in range(128)]
    q = np.array([int(r['G']['word']>=0) for r in data])
    c = np.array([r['C']['clean'] for r in data])
    g = np.array([r['G']['centi'] for r in data])/100
    ix = np.random.default_rng(414).integers(8,size=(10000,6,8))+np.arange(6)[None,:,None]*8
    def draw(x):
        return x.reshape(48,16).sum(1)[ix].sum((1,2))
    probs = [probability(*rates) for rates in RATES]
    for bad in ([0]*9,[0]*9+[2],[0]*9+[True]):
        try:
            stop(bad)
        except ValueError:
            continue
        raise AssertionError('invalid probe accepted')
    with (root/'checks.jsonl').open() as src:
        checks = list(map(json.loads,src))
    assert len(checks)==72
    samples = np.zeros((3,6,4),bool)
    for k in range(3):
        rng = random.Random(41401+k)
        for b in range(6):
            u = [rng.random() for _ in range(10)]
            for j,(s,l) in enumerate(RATES):
                r = checks[24*k+4*b+j]
                flags = [int(x<p/100) for x,p in zip(u,[s]*8+[l]*2)]
                assert (r['seed'],r['block'],r['rates'])==(41401+k,b,[s,l])
                assert r['replies']==[a^b for a,b in zip(TRUTH,flags)]
                assert r['stop']==(sum(flags)>=2) and r['ns']>0
                samples[k,b,j] = r['stop']
    stats = dict(C=int(c.sum()),G_requests=int(q.sum()),channels=[],
                 check_ns=np.quantile([r['ns'] for r in checks],[0,.5,1]).tolist())
    for j,p in enumerate(probs):
        active = ~samples[:,:,j]
        requests = 60+(1-p)*q.sum()
        expected = p*c+(1-p)*g[:,j]
        stats['channels'].append(dict(rates=RATES[j],stop_probability=p,requests=requests,
            G_exact=g[:,j].sum(),exact=expected.sum(),saved=1-requests/q.sum(),
            minimum_block=floor(10*len(q)/(p*q.sum()))+1,
            sampled_requests=(60+active@q.reshape(6,128).sum(1)).tolist(),
            sampled_expected=(c.sum()+active@(g[:,j]-c).reshape(6,128).sum(1)).tolist(),
            matched_random_exact=c.sum()+(1-p)*(g[:,j]-c).sum()))
    stats['stale_high'] = dict(requests=stats['channels'][0]['requests'],
                               exact=probs[0]*c.sum()+(1-probs[0])*g[:,3].sum())
    assert draw(q).min()>0
    tests = dict(high_savings=interval(probs[3]-60/draw(q),.10),
                 high_vs_C=interval((1-probs[3])*draw(g[:,3]-c)/768,-.01),
                 nominal_vs_G=interval(probs[0]*draw(c-g[:,0])/768,-.01))
    stats['tests'] = tests
    decisions = {v['status'] for v in tests.values()}
    stats['status'] = 'FAIL' if 'FAIL' in decisions else 'PASS' if decisions=={'PASS'} else 'UNCERTAIN'
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(stats,indent=2),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]))
