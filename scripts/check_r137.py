"""Dense acquisition replay and backward exact agreement counts."""
import sys
import json
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def backward(a,b):
    pairs = [(i,j) for i in range(4) for j in range(4)]
    edges = [[4*a[0][2*i+s]+b[0][2*j+s] for s in range(2)] for i,j in pairs]
    v = [int((a[1]>>i)%2==(b[1]>>j)%2) for i,j in pairs]
    for _ in range(64):
        v = [v[x]+v[y] for x,y in edges]
    return v[0]


r139 = sys.argv[2:] == ["--r139"]
r138 = sys.argv[2:] == ['--r138']

def probe_suffix(row, prefix, loss, stats):
    trace = row['trace']
    n = len(prefix)
    assert trace[:n]==prefix and n<=len(trace)<=48
    loss = loss.copy()
    leader = loss.argmin()
    stats['plain_exact'] += int(leader==row['target'])
    stats['extra_calls'] += len(trace)-n
    noise = random.Random(row['key']+900000000)
    for _ in range(n):
        noise.random()
    if n<48:
        stats['probes'] += 1
        assert len(trace)>n
    for step,(q,y) in enumerate(trace[n:]):
        ids = loss.argsort(kind='stable')[:128]
        opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
        if step==0:
            assert q==min(opts,key=lambda v:(len(m.WORDS[v]),v))
            confirmed = y==cols[q,leader]
            stats['rejected'] += int(not confirmed)
            assert len(trace)==(n+1 if confirmed else 48)
        else:
            votes = cols[np.ix_(opts,ids)].sum(axis=1)
            assert q==opts[(votes*(128-votes)).argmax()]
        assert y==(int(cols[q,row['target']]) ^ int(noise.random()<.05))
        loss += cols[q]^y
    assert row['chosen']==loss.argmin()
    if leader!=row['chosen']:
        stats['changes'].append([row['key'],int(leader),row['chosen'],row['target']])
    return loss


def counters():
    return dict(plain_exact=0,extra_calls=0,probes=0,rejected=0,changes=[])


cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
excluded = set()
for f in [Path('results/r122/tasks.jsonl'),*Path('results/r123').glob('*.jsonl'),
          *Path('results/r124').glob('*.jsonl')]:
    excluded.update(json.loads(line)['target'] for line in open(f))
for s in range(12301,12304):
    excluded.update(json.load(open(f'results/r123/{s}.fit'))[0])
    excluded.update(x[0] for x in json.load(open(f'results/r128/{s+500}-128.json'))['rows'])
for path in Path('results/r130').glob('*.jsonl'):
    excluded.update(json.loads(line)['target'] for line in open(path))
for path in Path('results/r132b').glob('*.jsonl'):
    excluded.update(json.loads(line)['target'] for line in open(path))
for cycle in range(133,139 if r139 else 138 if r138 else 137):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
report = {}
bounds = []
first_seed = 13901 if r139 else 13801 if r138 else 13701
for seed in range(first_seed,first_seed+3):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).choices(pool,k=512)
    block = report[seed] = {}
    if r139:
        block["probe"] = counters()
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key']
        loss = np.zeros(len(cat),np.uint8)
        initial = random.Random(key).sample(range(511),12)
        noise = random.Random(key+900000000)
        trace = r['48']['trace']
        assert len(trace)==48
        stopped = False
        for j,(q,y) in enumerate(trace):
            if j<12:
                assert q==initial[j]
            else:
                ids = loss.argsort(kind='stable')[:128]
                opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                votes = cols[np.ix_(opts,ids)].sum(axis=1)
                assert q==opts[(votes*(128-votes)).argmax()]
            assert y==(int(cols[q,r['target']]) ^ int(noise.random()<.05))
            loss += cols[q]^y
            check = []
            if j+1 >= 24 and not stopped:
                first,second = np.partition(loss,1)[:2]
                if second-first >= (4 if r138 or r139 else 3) or j==47:
                    stopped = True
                    check.append('gap')
            if j==47:
                check.append('48')
            for arm in check:
                z = r[arm]
                if r139 and arm=='gap':
                    probe_suffix(dict(z,key=key,target=r['target']),trace[:j+1],loss,block['probe'])
                else:
                    assert z['trace']==trace[:j+1]
                    assert z['chosen']==loss.argmin()
                a,b = cat[r['target']],cat[z['chosen']]
                assert z['exact']==(a==b) and z['agree']==backward(a,b)
                rng = random.Random(key+500000000)
                assert len(z['outputs'])==64
                for y in z['outputs']:
                    state = 0
                    for ch in rng.choices('ab',k=64):
                        state = b[0][2*state+int(ch=='b')]
                    assert y==(b[1]>>state)%2
    for arm in ('gap','48'):
        times = np.array([[r[arm][k] for k in ('build_ns','run_ns')] for r in rows])/1000
        block[arm] = dict(exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(r[arm]['agree'] for r in rows)/2**73,
                          us=np.quantile(np.c_[times,times.sum(axis=1)],[0,.5,1],axis=0).tolist())
        calls = [len(r[arm]['trace']) for r in rows]
        block[arm]['calls'] = [min(calls),np.mean(calls),max(calls)]
    from math import comb
    def lower(k):
        if not k:
            return 0.
        lo,hi = 0.,1.
        coeff = [comb(512,i) for i in range(k)]
        for _ in range(55):
            p = (lo+hi)/2
            if sum(c*p**i*(1-p)**(512-i) for i,c in enumerate(coeff))>.975:
                lo = p
            else:
                hi = p
        return hi
    losses = sum(int(r['48']['exact'] and not r['gap']['exact']) for r in rows)
    block['gains'] = sum(int(r['gap']['exact'] and not r['48']['exact']) for r in rows)
    block['losses'] = losses
    risk = block['risk_ci'] = [lower(losses),1-lower(512-losses)]
    t = np.array([[r[a]['build_ns'] for r in rows] for a in ('gap','48')])
    idx = np.random.default_rng(seed).integers(512,size=(10000,512))
    ratio = block['ratio_ci'] = np.quantile(t[0,idx].sum(1)/t[1,idx].sum(1),[.025,.975]).tolist()
    block['ratio'] = t[0].sum()/t[1].sum()
    bounds.append((risk,ratio))
report['decision'] = 'PASS' if all(r[1]<=.01 and t[1]<=.80 for r,t in bounds) else (
    'FAIL' if all(r[0]>.01 for r,t in bounds) or all(t[0]>.80 for r,t in bounds) else 'UNCERTAIN')
if r139:
    known = json.loads((Path(sys.argv[1])/'known.json').read_text())
    old = json.loads(Path('results/r138/13803.jsonl').read_text().splitlines()[501])
    assert known['key']==old['key'] and known['target']==old['target']
    prefix = old['gap']['trace']
    loss = sum(cols[q]^y for q,y in prefix)
    report['known'] = counters()
    probe_suffix(known,prefix,loss,report['known'])
print(json.dumps(report,indent=2))
