"""Replay held-out words, models and paired timings. Include a suffix oracle."""
from pathlib import Path
import json
import random
import sys
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
root = Path(sys.argv[1])
report = {}
bounds = []
bits = (np.arange(256)[:,None] >> np.arange(7,-1,-1)) & 1
features = np.eye(2)[bits].reshape(256,16)


def suffix_counts(t,mask):
    counts = [1,0,0,0]
    for _ in range(56):
        nxt = [0]*4
        for j,d in enumerate(t):
            nxt[d] += counts[j//2]
        counts = nxt
    assert sum(counts)==2**56
    h = np.tile(np.arange(4)[:,None],(1,256))
    for b in bits.T:
        h = np.asarray(t)[2*h+b]
    accepted = ((mask>>h)&1)
    return [sum(c*int(y) for c,y in zip(counts,col)) for col in accepted.T]


def run(machine,word):
    t,a = machine[:2]
    state = 0
    for x in word:
        state = t[state*2+int(x=='b')]
    return (a>>state)&1


for seed in range(17201,17204):
    prior = list(map(json.loads,Path(f'results/r170/{seed-200}.jsonl').read_text().splitlines()))
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==len(prior)==256
    stats = report[seed] = {}
    acc = []
    oracle = []
    learned = []
    for i,(r,p) in enumerate(zip(rows,prior)):
        key = seed*1000+i
        assert r['key']==key and r['target']==p['target'] and r['chosen']==p['F']['chosen']
        rng = random.Random(p['key']+500000000)
        seen = {''.join(rng.choices('ab',k=64)) for _ in range(64)}
        rng = random.Random(key-100000)
        rng.sample('DNS',3)
        for n in rng.sample([16,64,256],3):
            before = len(seen)
            while len(seen)<before+64:
                seen.add(''.join(rng.choices('ab',k=n)))
            rng.shuffle(list(range(6)))
        rng = random.Random(key)
        words = []
        while len(words)<64:
            word = ''.join(rng.choices('ab',k=64))
            if word not in seen:
                words.append(word)
                seen.add(word)
        assert words==r['words']
        w = np.asarray(r['w'])
        hidden = np.maximum(0,features@w[:256].reshape(16,16)+w[256:272])
        table = (hidden@w[272:288]+w[-1]>0).astype(int).tolist()
        assert table==r['table']
        out = r['outputs']
        assert out['D']==[run(cat[r['chosen']],word) for word in words]
        assert out['M']==out['L']==[table[int(word[-8:].translate(str.maketrans('ab','01')),2)] for word in words]
        gold = np.array([run(cat[r['target']],word) for word in words])
        acc.append([(gold==out[k]).mean() for k in 'DL'])
        counts = suffix_counts(*cat[r['target']][:2])
        oracle.append(sum(max(c,2**56-c) for c in counts)/2**64)
        learned.append(sum(c if b else 2**56-c for c,b in zip(counts,table))/2**64)
        orders = ['DML','DLM','MDL','MLD','LDM','LMD']
        random.Random(key+700000000).shuffle(orders)
        assert ''.join(a for a,_,_ in r['samples'])==''.join(orders)
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    def ci(x):
        return np.quantile(x,[.0125,.9875]).tolist()
    a = np.asarray(acc)
    gap = a[:,0]-a[:,1]
    stats.update(accuracy=a.mean(0).tolist(),delta=[gap.mean(),*ci(gap[ix].mean(1))],
                 suffix_oracle=np.mean(oracle),suffix_exact_mean=np.mean(learned),
                 warnings=sum(bool(r['warnings']) for r in rows))
    elapsed = {}
    common = np.mean([s[0] for p in prior for s in p['F']['samples']])
    for k in 'DML':
        samples = np.array([[(wall,cpu) for arm,wall,cpu in r['samples'] if arm==k] for r in rows])/16
        assert samples.shape==(256,6,2) and samples.min()>0
        elapsed[k] = samples[:,:,0].mean(1)
        fit = np.mean([r['convert_ns'] if k=='D' else r['fit_ns']+(r['compile_ns'] if k=='L' else 0)
                       for r in rows])
        stats[k] = dict(mean_ns=samples.mean(axis=(0,1)).tolist(),
                        wall_ns=np.quantile(samples[:,:,0],[0,.5,1]).tolist(),
                        offline_ns=fit,strings_per_second=64e9/elapsed[k].mean(),
                        projected_ms=[(common+fit+n*elapsed[k].mean())/1e6 for n in (1,100,10000)])
    for k in 'LM':
        d,x = elapsed['D'],elapsed[k]
        stats['D/'+k] = [d.mean()/x.mean(),*ci(d[ix].sum(1)/x[ix].sum(1))]
    bounds.append((stats['delta'],stats['D/L']))
report['decision'] = ('PASS' if all(a[1]>=-.01 and t[2]<=.5 for a,t in bounds) else
                      'FAIL' if all(a[2]<-.01 for a,t in bounds) or all(t[1]>.5 for a,t in bounds)
                      else 'UNCERTAIN')
print(json.dumps(report,indent=2))
