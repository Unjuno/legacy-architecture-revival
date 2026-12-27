"""Check orbit separation, native plans and actual branch polarity."""
from itertools import permutations
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
out = json.loads((root/'outputs.json').read_text())
targets = {r['mask']:r['adaptive'] for r in json.load(open('results/r219/cuts.json'))}
masks = sorted(targets)
folds = {r['mask']:r for r in out['folds']}
assert len(folds)==len(out['folds'])==len(masks)==96
columns = {c:tuple(map(int,format(c,'04b'))) for c in range(1,8)}


def capacity(plan):
    a,b,c = [columns[j] for j in plan]
    return len(set(zip(a,[z if x else y for x,y,z in zip(a,b,c)])))


def decode(code):
    return [code>>j&7 for j in (0,3,6)]


with np.load(root/'models.npz') as data:
    lut = data['lut']
    assert lut.nbytes==256 and data['weights'].nbytes==1344
for i,m in enumerate(masks):
    valid = [c for c in columns if m&(1<<(c-1))]
    for p in permutations(range(4)):
        ids = [int(''.join(str(columns[c][k]^columns[c][p[0]]) for k in p),2) for c in valid]
        other = sum(1<<(k-1) for k in ids)
        assert folds[m]['orbit']==folds[other]['orbit']
    row = folds[m]
    assert set(row['plan'])<=set(valid) and capacity(row['plan'])==row['capacity']
    assert row['optimal']==targets[m]
    for name,codes in out['reference'][0].items():
        plan = decode(codes[i])
        assert set(plan)<=set(valid)
        if name!='linear':
            assert capacity(plan)==targets[m]
        if name in ('search','lookup'):
            assert codes[i]==lut[m]

for i,r in enumerate(map(json.loads,(root/'inputs.jsonl').open())):
    def accept(t,q):
        s = 0
        for bit in bin(q+1)[3:]:
            s = t[2*s+int(bit)]
        return (t[10]>>s)&1
    ids = {}
    for q in range(511):
        vals = [accept(t,q) for t in r['tables']]
        c = int(''.join(str(v^vals[0]) for v in vals),2)
        if c:
            ids.setdefault(c,(q,vals[0]))
    mask = sum(1<<(c-1) for c in ids)
    for name,words in out['reference'][1].items():
        a,b,c = decode(out['reference'][0][name][masks.index(mask)])
        if ids[a][1]:
            b,c = c,b
        assert [words[i]>>j&511 for j in (0,9,18)]==[ids[k][0] for k in (a,b,c)]

times = list(map(json.loads,(root/'times.jsonl').open()))
assert len(times)==132
summary = dict(optimal=sum(r['optimal']==r['capacity'] for r in folds.values()),
               identical=sum(r['identical'] for r in folds.values()),
               orbits=len(set(r['orbit'] for r in folds.values())))
summary['H08'] = 'PASS' if summary['optimal']/96>=.99 else 'FAIL'
for full,n in enumerate((96,58)):
    records = []
    for seed in range(22001,22004):
        rows = [r for r in times if r['seed']==seed and r['full']==full and r['step']>=0]
        assert [r['step'] for r in rows]==list(range(21))
        ns = {k:np.array([r['ns'][k] for r in rows])/(128*n) for k in rows[0]['ns']}
        ix = np.random.default_rng(seed).integers(21,size=(10000,21))
        ratio = np.median(ns['rule'][ix],1)/np.median(ns['lookup'][ix],1)
        records.append(dict(seed=seed,ci=np.quantile(ratio,[.025,.975]).tolist(),
                            ns={k:[float(x.min()),float(np.median(x)),float(x.max())] for k,x in ns.items()}))
    summary['tables' if full else 'mask'] = records
summary['H09'] = ('PASS' if all(r['ci'][0]>=2 for r in records) else
                  'FAIL' if all(r['ci'][1]<2 for r in records) else 'UNCERTAIN')
with (root/'summary.json').open('x') as fh:
    json.dump(summary,fh,indent=2)
print(summary['H08'],summary['H09'],summary['optimal'],summary['identical'],summary['orbits'])
for k in ('mask','tables'):
    for r in summary[k]:
        print(k,r['seed'],r['ci'],{a:round(v[1],2) for a,v in r['ns'].items()})
