"""Paired R444 costs in ns, prices in ns per expected probe equivalent."""
import json
import math
from pathlib import Path
import statistics
import sys
import numpy as np

root = Path(sys.argv[1])
source = Path('results/r444')
fits = json.loads(Path('results/r419/meta.json').read_text())['fits']
samples = list(map(json.loads,(root/'samples.jsonl').read_text().splitlines()))
assert len(samples)==18*323
summary = []
pairs = []
for seed in range(44401,44404):
    fit = next(z for z in fits if z['n']==80 and z['seed']==seed-2490)
    training = sum(fit[k] for k in ('teacher_ns','fit_ns','pack_ns'))
    s = dict(seed=seed, concurrent_shortfalls=0, post_release_drops=0)
    for a in 'PT':
        maxima = []
        for rep in range(3):
            v = [r[3:] for r in samples if r[:3]==[seed,rep,a]]
            assert [r[0] for r in v]==list(range(323))
            assert all(min(r[1:4])>0 for r in v)
            s['concurrent_shortfalls'] += sum(r[1]<r[3] for r in v[:-1])
            s['post_release_drops'] += int(v[-1][1]<v[-2][1])
            maxima.append(max(r[3] for r in v))
        s[a] = maxima
    s['lower'] = statistics.median(s['P'])<statistics.median(s['T'])
    with np.load(source/f'{seed}.npz') as f:
        work = {a:float(f['opt'].sum()+f[a+'gap'].sum()) for a in 'PT'}
        saved = float((f['Tgap']-f['Pgap']).sum())
        assert saved>0
    for folder in [source,source/'repeat']:
        rows = list(map(json.loads,(folder/'runs.jsonl').read_text().splitlines()))
        for rep in range(5):
            record = {r[2]:r[3:] for r in rows if r[:2]==[seed,rep]}
            fixed = record['p'][0]+record['P'][0]-training-record['t'][0]-record['T'][0]
            online = record['P'][1]-record['T'][1]
            net = 80000*saved-online
            assert fixed>0 and online>0
            first = math.floor(fixed/net)+1 if net>0 else None
            if first:
                assert (first-1)*net<=fixed<first*net
            p = dict(seed=seed,run=folder.name,rep=rep,fixed_delta=fixed,
                     online_delta=online,saved=saved,first=first,floor_price=online/saved)
            for n in (1,4):
                costs = {a:record[a.lower()][0]+record[a][0]+(training if a=='T' else 0)
                         +n*(record[a][1]+80000*work[a]) for a in 'PT'}
                delta = costs['P']-costs['T']
                assert abs(delta-(fixed-n*net))<.01
                p[str(n)] = dict(price=(fixed/n+online)/saved,delta=delta,**costs)
            pairs.append(p)
    for n in ('1','4'):
        s[n] = sum(p[n]['delta']<0 for p in pairs if p['seed']==seed)
    summary.append(s)
for name,data in [('pairs',pairs),('summary',summary)]:
    with (root/f'{name}.json').open('x') as out:
        print(json.dumps(data,indent=2),file=out)
