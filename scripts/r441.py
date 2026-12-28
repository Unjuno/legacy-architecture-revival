"""Pair R440 trajectories under a permutation of prices and their tapes."""
from pathlib import Path
import json
import sys
import numpy as np
from r440 import N, SEEDS, inputs, collect, report, verdict


def order(seed):
    x,_ = inputs(seed)
    rng = np.random.Generator(np.random.PCG64(seed+100))
    return np.concatenate([rng.permutation(q) for q in np.argsort(x[:,2]).reshape(4,N)])


def shifted(seed):
    ids = order(seed)
    x,tape = inputs(seed)
    return x[ids],tape[ids]


def run(root,worker):
    root.mkdir()
    for seed in SEEDS:
        for arm in ('SM' if seed==44002 else 'MS'):
            collect(root/f'{arm}{seed}',worker,inputs if arm=='M' else shifted,[seed])
    for arm in 'MS':
        dest = root/arm
        dest.mkdir()
        with (dest/'runs.jsonl').open('x') as log:
            for seed in SEEDS:
                src = root/f'{arm}{seed}'
                log.write((src/'runs.jsonl').read_text())
                for name in ('meta.json',f'{seed}.npz'):
                    (src/name).rename(dest/(f'meta-{seed}.json' if name=='meta.json' else name))


def verify(root,seed):
    ids = order(seed)
    assert np.array_equal(np.sort(ids),np.arange(4*N))
    name = f'{seed}.npz'
    with np.load(root/'M'/name) as m, np.load(root/'S'/name) as s, np.load(Path('results/r440')/name) as old:
        assert set(m.files)==set(s.files)==set(old.files)
        for key in m.files:
            assert np.array_equal(m[key],old[key])
            if len(m[key])==4*N:
                assert np.array_equal(m[key][ids],s[key])
        for a in 'LTB':
            def traces(f):
                return np.concatenate([f[a+str(j)] for j in range(4)])
            assert np.array_equal(traces(m)[ids],traces(s))
        prices = s['grid'][:,2].reshape(4,N)
        assert np.all(prices[:-1].max(axis=1)<prices[1:].min(axis=1))


def analyze(root):
    for seed in SEEDS:
        verify(root,seed)
    mixed = report(root/'M')['blocks']
    shift = report(root/'S',shifted)['blocks']
    rows = []
    for m,s in zip(mixed,shift):
        assert m['seed']==s['seed']
        for a in 'LTB':
            u,v = m['arms'][a],s['arms'][a]
            assert sum(u['solves'])==sum(v['solves'])
            assert u['above'][-1]==v['above'][-1]
            assert abs(u['mean'][-1]-v['mean'][-1])<1e-12
        def retention(b):
            arm = b['arms']
            return 1-arm['L']['avoidable_ns'][-1]/arm['C']['avoidable_ns'][-1]
        def advantage(b):
            arm = b['arms']
            return 1-arm['L']['avoidable_ns'][-1]/min(arm[a]['avoidable_ns'][-1] for a in 'TB')
        drop = retention(m)-retention(s)
        rows.append(dict(seed=s['seed'],M=m['arms'],S=s['arms'],
                         retention_M=retention(m),retention_S=retention(s),drop=drop,
                         advantage_M=advantage(m),advantage_S=advantage(s),
                         passed=advantage(s)>=.05 and s['arms']['L']['mean'][-1]<=.01))
    return dict(primary=verdict([r['passed'] for r in rows]),
                retention=verdict([r['drop']>=.20 for r in rows]),rows=rows)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        run(root,Path(sys.argv[2]))
    result = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)


def repeat_shifted(root,worker):
    """Post hoc reverse seed order sensitivity, kept separate from primary."""
    dest = root/'repeatS'
    collect(dest,worker,shifted,list(reversed(SEEDS)))
    for seed in SEEDS:
        name = f'{seed}.npz'
        with np.load(dest/name) as src, np.load(root/'S'/name) as old:
            assert all(np.array_equal(src[k],old[k]) for k in old.files)
    blocks = report(dest,shifted)['blocks']
    with (dest/'blocks.json').open('x') as f:
        print(json.dumps(blocks,indent=2),file=f)
