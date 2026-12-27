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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==22544-len({json.loads(l)['target'] for p in Path('results/r161').glob('*.jsonl') for l in open(p)})
ids = train+random.Random(16200).sample(sorted(set(pool)-set(train)),768)
from scipy.stats import binomtest
assert ids[:4096]==meta['train'] and len(set(ids))==4864
legal = {c[:2] for c in cat}
report = {}
bounds = []


def run(machine,word):
    t,a = machine
    state = 0
    for letter in word:
        state = t[2*state+int(letter=='b')]
    return (a>>state)&1


for block,seed in enumerate(range(16201,16204)):
    weights = {}
    for n in (1,8):
        assert meta['fits'][f'{seed}-{n}']['updates']==2560
        with np.load(root/f'{seed}-{n}.npz',allow_pickle=False) as z:
            weights[n] = dict(z)
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    stats = report[seed] = {}
    possible = unique = 0
    sizes = []
    for i,r in enumerate(rows,4096+block*256):
        target = ids[i]
        assert r['target']==target and r['key']==16200000+i
        rng = random.Random(r['key'])
        q = questions
        y = [int(cols[w,target])^int(rng.random()<.05) for w in q]
        assert r['trace']==[list(pair) for pair in zip(q,y)]
        loss = (cols[q]!=np.array(y)[:,None]).sum(0)
        ties = np.flatnonzero(loss==loss.min())
        possible += int(target in ties)
        unique += int(len(ties)==1)
        sizes.append(len(ties))
        for arm in 'ABCDE':
            z = weights[8 if arm in 'DE' else 1]
            x = np.asarray(y,dtype=np.float32)
            for j in range(3):
                x = x @ z[f'arr_{j}'] + z[f'arr_{j+3}']
                if j<2:
                    x = np.maximum(x,0)
            t = x[:32].reshape(8,4).argmax(1).tolist()
            mask = int((x[32:]>=.5) @ np.array([1,2,4,8]))
            assert r['D' if arm in 'DE' else 'B']['machine']==[t,mask]
            def score(k):
                return sum(int(a!=b) for a,b in zip(t,cat[k][0]))+bin(mask^cat[k][1]).count('1')
            v = r[arm]
            trans,a = v['machine']
            machine = (tuple(trans),a)
            assert len(trans)==8 and all(type(u)==int and 0<=u<4 for u in trans)
            assert type(a)==int and 0<=a<16 and v['valid']==(machine in legal)
            if arm not in 'BD':
                assert machine==cat[ties[0] if arm=='A' else min(ties,key=score)][:2]
            # At most eight states in disjoint union, refinement stabilizes within seven rounds.
            assert v['exact']==all(run(machine,w)==cols[j,target] for j,w in enumerate(m.WORDS))
            rng = random.Random(r['key']+500000000)
            assert v['outputs']==[run(machine,rng.choices('ab',k=64)) for _ in range(64)]
    stats.update(possible=possible,unique=unique,ties=np.quantile(sizes,[0,.5,1]).tolist())
    for arm in 'ABCDE':
        times = np.array([[r['acquire_ns'],r[arm]['decode_ns'],r[arm]['run_ns']] for r in rows])/1000
        stats[arm] = dict(valid=sum(r[arm]['valid'] for r in rows),
                          exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(backward(r[arm]['machine'],cat[r['target']]) for r in rows)/2**72,
                          us=np.quantile(np.c_[times,times.sum(1)],[0,.5,1],axis=0).tolist())
    for left,right in [('D','B'),('E','C'),('C','A'),('E','A')]:
        gains = sum(r[left]['exact'] and not r[right]['exact'] for r in rows)
        losses = sum(r[right]['exact'] and not r[left]['exact'] for r in rows)
        g,l = [binomtest(k,256).proportion_ci(.975) for k in (gains,losses)]
        limits = [g.low-l.high,g.high-l.low]
        stats[left+'-'+right] = [gains,losses,(gains-losses)/256,*limits]
        if left=='D':
            bounds.append(limits)
report['decision'] = 'PASS' if min(x for x,y in bounds)>=.02 else (
    'FAIL' if max(y for x,y in bounds)<.02 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
