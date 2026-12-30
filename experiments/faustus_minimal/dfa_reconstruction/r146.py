"""Frozen R144 networks on counterfactual observations."""
import sys
import time
import json
import random
from pathlib import Path
import numpy as np
import r110_family_generalization as m

out = Path(sys.argv[1])
out.mkdir()
root = Path('results/r144')
train = json.loads((root/'meta.json').read_text())['train']
cat = m.build_catalog()
_,_,_,positive,full = m.outcome_table(cat)
def minima(trace):
    planes = [0]*5
    for q,y in trace:
        carry = full ^ positive[q] if y else positive[q]
        for i,x in enumerate(planes):
            planes[i],carry = x^carry,x&carry
    keep = full
    for plane in reversed(planes):
        keep = keep & ~plane or keep
    return keep


def panel(key):
    rng = random.Random(key)
    return rng.sample(range(511),24),[int(rng.random()<.05) for _ in range(24)]


def predict(params,trace):
    x = m.encode_row(dict(observations=trace))
    for j in range(3):
        x = x @ params[j]+params[j+3]
        if j<2:
            x = np.maximum(x,0)
    return m.decode_prediction(x)


nets = {}
for seed in range(14401,14404):
    with np.load(root/f'{seed}.npz',allow_pickle=False) as z:
        nets[str(seed)] = [z[f'arr_{j}'] for j in range(6)]
with (out/'rows.jsonl').open('x') as f:
    for i,target in enumerate(train):
        old,a = panel(14400000+i)
        original = [[q,m.accepts(*cat[target][:2],m.WORDS[q])^a[j]] for j,q in enumerate(old)]
        used = set(old)
        r = dict(target=target)
        for pos,(q,y) in enumerate(original):
            if y:
                continue
            options = [w for w in range(511) if w not in used and
                       m.accepts(*cat[target][:2],m.WORDS[w])==a[pos]]
            if options:
                break
        else:
            print(json.dumps(r),file=f)
            continue
        replacement = random.Random(14610000+i).choice(options)
        for name in ('one','two','word'):
            trace = [pair.copy() for pair in original]
            if name=='word':
                trace[pos][0] = replacement
            else:
                trace[pos][1] ^= 1
                if name=='two':
                    trace[(pos+1)%24][1] ^= 1
            bits = minima(trace)
            selected = (bits & -bits).bit_length()-1
            v = r[name] = dict(trace=trace,A=selected)
            for seed,params in nets.items():
                model = predict(params,trace)
                v[seed] = [*model,m.equivalent(model,cat[target][:2])]
        print(json.dumps(r),file=f)
        assert time.process_time()<300
print(m.cpu_model_name(),sys.version,np.__version__,time.process_time())
