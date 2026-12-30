"""Validate workloads and separate ownership from session costs."""
import json
from pathlib import Path
import sys
import numpy as np


def verdict(flags):
    return 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    with (root/'runs.jsonl').open() as f:
        runs = list(map(json.loads,f))
    assert len(runs)==144 and len(meta['fits'])==3
    results = []
    for i,m in enumerate(meta['fits']):
        seed,fit = m['seed'],m['fit']
        assert seed==42101+i and fit==41911+i
        h = next(t for t in train if t['n']==80 and t['seed']==fit)
        assert h['bytes']==m['tree_bytes']
        creation = dict(D=0,L=0,E=m['compute']+m['write'],
                        T=m['convert']+m['pack']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns')))
        with np.load(root/f'{seed}.npz') as src:
            streams = src['ids']
        with np.load(f'results/r420/{fit}-values.npz') as src:
            dp,tree = src['costs'].T
        assert streams.shape==(4,30000) and streams.max()<35700
        previous = set()
        for j,(ids,pct) in enumerate(zip(streams,(5,25,50,90))):
            assert len(set(ids))==300*pct and previous<set(ids)
            previous = set(ids)
            session,full = {},{}
            for a in 'DLET':
                times = sorted((r,setup+ns) for s,r,k,arm,setup,ns in runs
                               if (s,k,arm)==(seed,j,a) and min(setup,ns)>0)
                assert [r for r,t in times]==[0,1,2]
                session[a] = sorted(t for r,t in times)[1]
                full[a] = session[a]+creation[a]
            advantage = 1-full['T']/min(full[a] for a in 'DLE')
            reuse = 1-session['E']/session['T']
            excess = float(np.mean(tree[ids]/dp[ids]-1))
            results.append(dict(seed=seed,pct=pct,session=session,full=full,excess=excess,
                                advantage=advantage,reuse=reuse,
                                creation_pass=advantage>=.2 and excess<=.01,
                                persistence_pass=reuse>=.2))
    primary = [r for r in results if r['pct']==50]
    return dict(creation=verdict([r['creation_pass'] for r in primary]),
                persistence=verdict([r['persistence_pass'] for r in primary]),
                joint=verdict([r['persistence_pass'] and r['creation_pass'] for r in primary]),
                results=results)


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = report(root)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
