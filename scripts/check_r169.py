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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==15637
ids = random.Random(16900).sample(sorted(set(pool)-set(train)),768)
report = {}
bounds = []
for block,seed in enumerate(range(16901,16904)):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert [r['target'] for r in rows]==ids[256*block:256*(block+1)]
    stats = report[seed] = {}
    for a in 'BF':
        replay = list(map(json.loads,(root/f'{a}{seed}.jsonl').read_text().splitlines()))
        assert len(replay)==256
        for ref,test in zip(rows,replay):
            assert ref['key']==test['key'] and ref['target']==test['target']
            assert all(ref[a][k]==test[a][k] for k in ('trace','top','chosen','outputs','exact'))
        stats[a+'_memory'] = json.loads((root/f'{a}{seed}.memory').read_text())
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key']
        noise = random.Random(key)
        flips = [int(noise.random()<.05) for _ in range(28)]
        for arm in 'PF':
            assert all(r[arm][k]==r['B'][k] for k in ('trace','top','chosen','outputs','exact'))
        for arm in 'B':
            n = 12
            y = cols[questions[:n],r['target']] ^ flips[:n]
            loss = (cols[questions[:n]]!=y[:,None]).sum(0,dtype=np.uint8)
            top = loss.argsort(kind='stable')[:16].tolist()
            z = r[arm]
            assert z['top']==top and len(z['trace'])==28
            costs = loss.copy()
            for j,(q,answer) in enumerate(z['trace']):
                if j<n:
                    assert q==questions[j]
                else:
                    current = costs.argsort(kind='stable')[:16].tolist()
                    a,b = sorted(current,key=lambda k:(costs[k],k))[:2]
                    options = np.where(cols[:,a]!=cols[:,b])[0]
                    counts = cols[:,current].sum(1,dtype=np.int32)
                    assert q==max(options,key=lambda w:counts[w]*(16-counts[w]))
                    costs += cols[q]!=answer
                assert answer==(int(cols[q,r['target']])^flips[j])
            chosen = int(costs.argmin())
            assert z['chosen']==chosen and z['exact']==(chosen==r['target'])
            t,mask = cat[chosen][:2]
            rng = random.Random(key+500000000)
            assert len(z['outputs'])==64
            for result in z['outputs']:
                state = 0
                for ch in rng.choices('ab',k=64):
                    state = t[2*state+int(ch=='b')]
                assert result==(mask>>state)%2
    for arm in 'BPF':
        times = np.array([[r[arm]['build_ns'],r[arm]['run_ns']] for r in rows])/1000
        stats[arm] = dict(included=sum(r['target'] in r[arm]['top'] for r in rows),
                          rescued=sum(r[arm]['exact'] and r['target'] not in r[arm]['top'] for r in rows),
                          exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(backward(cat[r[arm]['chosen']],cat[r['target']]) for r in rows)/2**72,
                          us=np.quantile(np.c_[times,times.sum(1)],[0,.5,1],axis=0).tolist())
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    build = np.array([[r[a]['build_ns'] for r in rows] for a in 'BPF'])/1000
    run = np.array([[r[a]['run_ns'] for r in rows] for a in 'BPF'])/1000
    for i,arm in enumerate('BPF'):
        stats[arm]['means_us'] = [build[i].mean(),run[i].mean()]
        stats[arm]['reuse_us'] = [build[i].mean()+k*run.mean() for k in (1,100,10000)]
    total = build+run
    for j,name in enumerate(('B','P')):
        ci = np.quantile(total[2,ix].sum(1)/total[j,ix].sum(1),[.025,.975])
        stats['F/'+name] = [total[2].mean()/total[j].mean(),*ci]
        if j==0:
            bounds.append(ci)
rss = [b['F_memory']['peak_kib']<b['B_memory']['peak_kib'] for b in report.values()]
storage = meta['P']['bytes']+2048<=meta['B']['bytes']/4
report['decision'] = ('PASS' if storage and all(rss) and all(u<=1.15 for l,u in bounds) else
                      'FAIL' if not storage or not any(rss) or all(l>1.15 for l,u in bounds)
                      else 'UNCERTAIN')
print(json.dumps(report,indent=2))
