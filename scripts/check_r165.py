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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==18709
ids = random.Random(16510).sample(sorted(set(pool)-set(train)),768)
report = {}
bounds = []
for block,seed in enumerate(range(16511,16514)):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert [r['target'] for r in rows]==ids[256*block:256*(block+1)]
    stats = report[seed] = {}
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key']
        noise = random.Random(key)
        flips = [int(noise.random()<.05) for _ in range(28)]
        y = cols[questions,r['target']] ^ flips[:24]
        loss = (cols[questions]!=y[:,None]).sum(0)
        top = np.lexsort((np.arange(len(cat)),loss))[:16].tolist()
        assert r['S']['trace']==r['F']['trace']
        assert r['T']['trace']==r['U']['trace']
        for arm in 'SFTU':
            z = r[arm]
            assert z['top']==top and len(z['trace'])==28
            costs = loss.copy()
            for j,(q,answer) in enumerate(z['trace']):
                if j<24:
                    assert q==questions[j]
                else:
                    current = (np.lexsort((np.arange(len(cat)),costs))[:16].tolist()
                               if arm in 'TU' else top)
                    a,b = sorted(current,key=lambda k:(costs[k],k))[:2]
                    options = np.where(cols[:,a]!=cols[:,b])[0]
                    counts = cols[:,current].sum(1,dtype=np.int32)
                    assert q==max(options,key=lambda w:counts[w]*(16-counts[w]))
                    costs += cols[q]!=answer
                assert answer==(int(cols[q,r['target']])^flips[j])
            chosen = int(costs.argmin()) if arm in 'FU' else min(top,key=lambda k:(costs[k],k))
            assert z['chosen']==chosen and z['exact']==(chosen==r['target'])
            t,mask = cat[chosen][:2]
            rng = random.Random(key+500000000)
            assert len(z['outputs'])==64
            for result in z['outputs']:
                state = 0
                for ch in rng.choices('ab',k=64):
                    state = t[2*state+int(ch=='b')]
                assert result==(mask>>state)%2
    stats['included'] = sum(r['target'] in r['S']['top'] for r in rows)
    stats['outside_rescues'] = sum(r['U']['exact'] and r['target'] not in r['S']['top'] for r in rows)
    for arm in 'SFTU':
        times = np.array([[r[arm]['build_ns'],r[arm]['run_ns']] for r in rows])/1000
        stats[arm] = dict(exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(backward(cat[r[arm]['chosen']],cat[r['target']]) for r in rows)/2**72,
                          us=np.quantile(np.c_[times,times.sum(1)],[0,.5,1],axis=0).tolist())
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    for left,right in ('US','TS','FS','UT','UF'):
        diff = np.array([int(r[left]['exact'])-int(r[right]['exact']) for r in rows])
        limits = np.quantile(diff[ix].mean(1),[.025,.975]).tolist()
        stats[left+'-'+right] = [diff.mean(),*limits,int(sum(diff>0)),int(sum(diff<0))]
        if left+right=='US':
            bounds.append(limits)
report['decision'] = ('UNCERTAIN' if any(l==u for l,u in bounds) else
                      'PASS' if all(l>=.05 for l,u in bounds) else
                      'FAIL' if all(u<.05 for l,u in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
