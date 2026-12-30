"""Paired timing ratios with per-resample common-teacher selection."""
from pathlib import Path
import json
import sys
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r287 import ARMS, bench

root = Path(sys.argv[1])
runs = []
for run in range(2):
    samples = []
    with (root/f'run{run}.jsonl').open() as f:
        for i,r in enumerate(map(json.loads,f)):
            assert r['key']==(38701+i//768)*1000+i%768
            _,seq = bench.order(r['key'],run,ARMS)
            assert [a for a,t in r['samples']]==sum([seq[j:]+seq[:j] for j in range(7)],[])
            assert min(t for a,t in r['samples'])>0
            samples.append([sum(t for a,t in r['samples'] if a==k)/112000 for k in ARMS])
    runs.append(np.array(samples).reshape(3,768,7))
times = np.mean(runs,0)


def ratios(m):
    common = m[:,:4].min(1)
    return np.column_stack((m[:,5]/common,m[:,6]/m[:,5],m[:,4]/common,
                            m[:,5]/m[:,2:4].min(1),m[:,4]/m[:,:2].min(1)))


def aggregate(t):
    means = t.mean(1)
    return dict(common_X_speed=means[:,:4].min(1).sum()/means[:,5].sum(),
                common_B_speed=means[:,:4].min(1).sum()/means[:,4].sum(),
                mean_us=dict(zip(ARMS,means.mean(0))))


out = dict(aggregate=aggregate(times),runs=list(map(aggregate,runs)),blocks=[])
passed,failed,valid = True,True,True
for i,block in enumerate(times):
    seed = 38701+i
    peaks = sum([json.loads((root/f'{seed}.{run}.peak').read_text()) for run in range(2)],[])
    mem = {}
    for k in ARMS:
        v = [t for a,t in peaks if a==k]
        assert len(v)==6 and min(v)>0
        mem[k] = np.median(v)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(50):
        ix = rng.integers(768,size=(200,768))
        draws.append(ratios(block[ix].mean(1)))
    lo,hi = np.quantile(np.vstack(draws),[.00625,.99375],axis=0)
    point = ratios(block.mean(0)[None])[0]
    record = dict(seed=seed,fastest=ARMS[block.mean(0)[:4].argmin()],peak_KiB=mem)
    for j,key in enumerate(('X_common','duplicate_X','B_common','X_own','B_own')):
        record[key] = [point[j],lo[j],hi[j]]
    out['blocks'].append(record)
    passed &= bool(hi[0]<=.5)
    failed &= bool(lo[0]>.5)
    valid &= bool(np.all(hi>lo) and .9<=point[1]<=1.1)
out['control_ok'] = valid
out['decision'] = 'UNCERTAIN' if not valid else 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
print(json.dumps(out,indent=2))
