"""Recreate fixed plans with scalar partitions and check all real evidence."""
import itertools
import random
import sys
from pathlib import Path

from test_r266 import check, records, run

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import excluded, five_targets


def plans(r,x):
    raw = bytes.fromhex(r['short']['final'])
    tables = [raw[i+1:i+12] for i in range(0,len(raw),12)]
    votes = [[run(t,bin(q+1)[3:]) for t in tables] for q in range(511)]
    base = list(raw[::12])
    prior = [19**(max(base)-v) for v in base]
    groups = [list(range(16))]
    result = {'batch':[]}
    for _ in range(4):
        def score(bits):
            value = 0
            for g in groups:
                yes = sum(prior[i] for i in g if bits[i])
                value += yes*sum(prior[i] for i in g if not bits[i])
            return value

        q = max(range(511),key=lambda i:score(votes[i]))
        result['batch'].append(q)
        groups = [[i for i in g if votes[q][i]==v] for g in groups for v in (0,1)]
        groups = [g for g in groups if g]
    for arm in ('sim','equal_sim','equal'):
        weights = prior.copy() if arm=='sim' else [1]*16
        rng = random.Random(r['key']+900000000)
        draw = rng.randrange(sum(weights))
        idx = next(i for i,w in enumerate(itertools.accumulate(weights)) if w>draw)
        result[arm] = []
        for j in range(4):
            total = sum(weights)
            q = min(range(511),key=lambda i:abs(total-2*sum(
                w for w,b in zip(weights,votes[i]) if b)))
            result[arm].append(q)
            y = x[arm]['trace'][j][1] if arm=='equal' else votes[q][idx]^int(rng.random()<.05)
            weights = [w*19 if b==y else w for w,b in zip(weights,votes[q])]
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
        seen.update(tuple(r['gold'][0]) for r in records('results/'+name+'/runs.jsonl'))
    seen.update(tuple(r['gold'][0]) for r in records('results/r265/screen.jsonl'))
    attempts = records(root/'screen.jsonl')
    rows = records(root/'selected.jsonl')
    runs = records(root/'runs.jsonl')
    for seed in range(26701,26704):
        stream = five_targets(seed,seen)
        n = 0
        for i in range(8000):
            t,mask = next(stream)
            a = next(attempts)
            assert a['key']==seed*10000+i and a['gold']==[list(t),mask]
            if not a['n']:
                continue
            r,x = next(rows),next(runs)
            assert r['key']==a['key'] and r['gold']==a['gold']
            assert int.from_bytes(bytes.fromhex(r['short']['bank'])[:2],'little')==a['n']
            frozen = plans(r,x)
            check(r,x,('active','disagree',*frozen),frozen)
            n += 1
            if n==128:
                break
        assert n==128
    assert all(next(it,None) is None for it in (attempts,rows,runs))
    print('Verified selection, 2304 compilations and 9216 answers')
