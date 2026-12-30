"""Dense mismatch counts, manual slot decoding and product reachability."""
from pathlib import Path
from collections import Counter
import sys
import random
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def equivalent(t,mask,u,gold):
    pending = [(0,0)]
    for a,b in pending:
        if ((mask>>a)^(gold>>b))&1:
            return False
        for s in (0,1):
            pair = t[2*a+s],u[2*b+s]
            if pair not in pending:
                pending.append(pair)
    return True


root = Path('results/r144')
ids = json.loads((root/'meta.json').read_text())['train']
assert len(ids)==len(set(ids))==4096
cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
seeds = ['14401','14402','14403']
nets = {}
for seed in seeds:
    with np.load(root/f'{seed}.npz',allow_pickle=False) as z:
        nets[seed] = [z[f'arr_{j}'] for j in range(6)]
matched = sys.argv[2:] == ["--r146"]
arms = ["one","two","word"] if matched else ['original','noise','words','both','fair']
counts = {s:Counter({k:0 for k in arms}) for s in ['A']+seeds}
paired = {s:[] for s in seeds}
overlap = Counter()
with (Path(sys.argv[1])/'rows.jsonl').open() as f:
    for i,(target,r) in enumerate(zip(ids,map(json.loads,f),strict=True)):
        assert target==r['target']
        streams = [random.Random(k+i) for k in (14400000,14500000,14600000)]
        qs = [g.sample(range(511),24) for g in streams[:2]]
        errors = [[int(g.random()<.05) for _ in range(24)] for g in streams[:2]]
        if matched:
            original = qs[0]
            labels = cols[original,target]^errors[0]
            for pos in np.flatnonzero(labels==0):
                candidates = np.flatnonzero(cols[:,target]==cols[original[pos],target])
                choices = np.setdiff1d(candidates,original)
                if choices.size:
                    break
            else:
                assert list(r)==['target']
                continue
            replacement = int(random.Random(14610000+i).choice(choices))
        else:
            overlap[len(set(qs[0]) & set(qs[1]))] += 1
        for k,name in enumerate(arms):
            v = r[name]
            if matched:
                q,y = original.copy(),labels.tolist()
                if name=='word':
                    q[pos] = replacement
                else:
                    for offset in range(k+1):
                        y[(pos+offset)%24] ^= 1
            else:
                q = qs[k//2 if k<4 else 0]
                y = (cols[q,target]^errors[k%2]).tolist() if k<4 else [streams[2].randrange(2) for _ in q]
            assert v['trace']==[list(z) for z in zip(q,y)]
            loss = np.zeros(len(cat),np.uint8)
            for word,answer in v['trace']:
                loss += cols[word]^answer
            assert v['A']==loss.argmin()
            counts['A'][name] += int(target==v['A'])
            x = np.zeros((1,1022),np.float32)
            x[0,q] = 1
            x[0,np.array(q)+511] = y
            for seed,w in nets.items():
                h = np.maximum(0,x@w[0]+w[3])
                h = np.maximum(0,h@w[1]+w[4])
                raw = (h@w[2]+w[5])[0]
                t,a,ok = v[seed]
                assert t==raw[:32].reshape(8,4).argmax(1).tolist()
                assert a==int((raw[32:]>=.5) @ np.array([1,2,4,8]))
                assert ok==equivalent(t,a,*cat[target][:2])
                counts[seed][name] += int(ok)
        for seed in seeds:
            paired[seed].append(int(r[arms[1]][seed][2])-int(r[arms[2]][seed][2]))
n = len(paired[seeds[0]])
assert n>=3000
threshold = .05 if matched else .20
report = dict(eligible=n,counts=counts,overlap=overlap,contrasts={})
bounds = []
for seed,delta in paired.items():
    hist = np.bincount(np.array(delta)+1,minlength=3)
    samples = np.random.default_rng(int(seed)).multinomial(n,hist/n,size=10000)
    ci = np.quantile((samples[:,2]-samples[:,0])/n,[.025,.975])
    report['contrasts'][seed] = [np.mean(delta),*ci,*hist.tolist()]
    bounds.append(ci)
report['decision'] = 'UNCERTAIN' if any(l==u for l,u in bounds) else (
    'PASS' if min(l for l,u in bounds)>=threshold else
    'FAIL' if max(u for l,u in bounds)<threshold else 'UNCERTAIN')
if not matched:
    del report["eligible"]
print(json.dumps(report,indent=2))
