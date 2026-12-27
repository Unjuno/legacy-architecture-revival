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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==22544-768-len({json.loads(l)['target'] for p in Path('results/r161').glob('*.jsonl') for l in open(p)})
ids = train+random.Random(16300).sample(sorted(set(pool)-set(train)),768)
from scipy.stats import binomtest
assert len(set(ids))==4864
legal = {c[:2] for c in cat}
report = {}
bounds = []


def run(machine,word):
    t,a = machine
    state = 0
    for letter in word:
        state = t[2*state+int(letter=='b')]
    return (a>>state)&1


transitions = np.array([c[0] for c in cat])
masks = np.array([c[1] for c in cat])
for block,seed in enumerate(range(16301,16304)):
    with np.load(f'results/r162/{seed-100}-8.npz',allow_pickle=False) as archive:
        z = dict(archive)
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    stats = report[seed] = {}
    possible = unique = 0
    sizes = []
    for i,r in enumerate(rows,4096+block*256):
        target = ids[i]
        assert r['target']==target and r['key']==seed*1000+i-4096-block*256
        rng = random.Random(r['key'])
        q = questions
        y = [int(cols[w,target])^int(rng.random()<.05) for w in q]
        assert r['trace']==[list(pair) for pair in zip(q,y)]
        loss = (cols[q]!=np.array(y)[:,None]).sum(0)
        ties = np.flatnonzero(loss==loss.min())
        possible += int(target in ties)
        unique += int(len(ties)==1)
        sizes.append(len(ties))
        x = np.asarray(y,dtype=np.float32)
        for j in range(3):
            x = x @ z[f'arr_{j}'] + z[f'arr_{j+3}']
            if j<2:
                x = np.maximum(x,0)
        t = x[:32].reshape(8,4).argmax(1).tolist()
        mask = int((x[32:]>=.5) @ np.array([1,2,4,8]))
        assert r['D']['machine']==[t,mask]
        score = np.zeros(len(cat))
        for j in range(8):
            score += x[4*j+transitions[:,j]].astype(float)*2
        for j in range(4):
            score += ((masks>>j)&1)*(2*float(x[32+j])-1)
        for arm in 'ADPRH':
            if arm in 'PRH':
                if arm=='R':
                    ranked = random.Random(r['key']+800000000).sample(range(len(cat)),16)
                else:
                    values = loss if arm=='H' else -score
                    ranked = np.lexsort((np.arange(len(cat)),values))[:16].tolist()
                assert r[arm]['ranked']==ranked
                chosen = [min(ranked[:n],key=loss.__getitem__) for n in (1,4,16)]
                assert r[arm]['chosen']==chosen
            v = r[arm]
            trans,a = v['machine']
            machine = (tuple(trans),a)
            assert len(trans)==8 and all(type(u)==int and 0<=u<4 for u in trans)
            assert type(a)==int and 0<=a<16 and v['valid']==(machine in legal)
            if arm!='D':
                assert machine==cat[ties[0] if arm=='A' else chosen[-1]][:2]
            # At most eight states in disjoint union, refinement stabilizes within seven rounds.
            assert v['exact']==all(run(machine,w)==cols[j,target] for j,w in enumerate(m.WORDS))
            rng = random.Random(r['key']+500000000)
            assert v['outputs']==[run(machine,rng.choices('ab',k=64)) for _ in range(64)]
    stats.update(possible=possible,unique=unique,ties=np.quantile(sizes,[0,.5,1]).tolist())
    for arm in 'ADPRH':
        times = np.array([[r['acquire_ns'],r[arm]['decode_ns'],r[arm]['run_ns']] for r in rows])/1000
        stats[arm] = dict(valid=sum(r[arm]['valid'] for r in rows),
                          exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(backward(r[arm]['machine'],cat[r['target']]) for r in rows)/2**72,
                          us=np.quantile(np.c_[times,times.sum(1)],[0,.5,1],axis=0).tolist())
        if arm in 'PRH':
            stats[arm]['included'] = [sum(r['target'] in r[arm]['ranked'][:n] for r in rows)
                                      for n in (1,4,16)]
            stats[arm]['selected'] = [sum(r['target']==r[arm]['chosen'][j] for r in rows)
                                      for j in range(3)]
    for left,right in [('P','D'),('P','A')]:
        gains = sum(r[left]['exact'] and not r[right]['exact'] for r in rows)
        losses = sum(r[right]['exact'] and not r[left]['exact'] for r in rows)
        g,l = [binomtest(k,256).proportion_ci(.975) for k in (gains,losses)]
        limits = [g.low-l.high,g.high-l.low]
        stats[left+'-'+right] = [gains,losses,(gains-losses)/256,*limits]
        if right=='D':
            bounds.append(limits)
report['decision'] = 'PASS' if min(x for x,y in bounds)>=.02 else (
    'FAIL' if max(y for x,y in bounds)<.02 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
