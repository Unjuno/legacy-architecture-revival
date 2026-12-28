"""Audit lazy projected schedules against uncached solves on continuous inputs."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest
from r434 import SIZES, collect, draws, project, score, verdict

SEEDS = range(43501,43504)
ARMS = 'AKHF'


def quantize(x,a):
    y = project(x,'A' if a=='A' else 'K')
    if a in 'HF':
        scale = 2 if a=='H' else 4
        for j in (0,2):
            mask = x[:,0]>3
            y[mask,j] = np.floor(x[mask,j]*scale+.5)/scale
    return y


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==120
    blocks,strata = [],{}
    for j,n in enumerate(SIZES):
        gaps = []
        for seed in SEEDS:
            with np.load(root/f'{seed}-{n}.npz') as f:
                x,opt = f['grid'],f['opt']
                assert np.array_equal(x,draws(seed)[j])
                arms,errors = {},[]
                for a in ARMS:
                    count = len(np.unique(quantize(x,a),axis=0))
                    times = sorted((r,t) for s,k,r,b,t,m in runs
                                   if (s,k,b,m)==(seed,n,a,count) and t>0)
                    assert [r for r,_ in times]==list(range(5))
                    ns = sorted(t for _,t in times)[2]
                    delta = score(x,f[a])-opt
                    assert delta.min()>-1e-9
                    if a=='A':
                        assert delta.max()<1e-9
                        delta[:] = 0
                    gap = delta/opt
                    errors.append(gap)
                    arms[a] = dict(ns=ns,solves=count,above=int((gap>.01).sum()),
                                   maximum=float(gap.max()),worst=x[gap.argmax()].tolist(),
                                   avoidable_ns=float(ns+80000*delta.sum()),
                                   total_ns=float(ns+80000*(opt+delta).sum()))
                blocks.append(dict(seed=seed,n=n,arms=arms))
                gaps.append(np.array(errors))
        g = np.hstack(gaps)
        stats = {}
        for a,v in zip(ARMS,g):
            bad = v>.01
            count = int(bad.sum())
            stats[a] = dict(above=count,maximum=float(v.max()),mean=float(v.mean()),
                            ci95=list(binomtest(count,len(v)).proportion_ci()),
                            upper95=binomtest(count,len(v),alternative='less').proportion_ci().high,
                            broken=int((bad&(g[1]<=.01)).sum()),fixed=int((~bad&(g[1]>.01)).sum()))
        strata[n] = stats
    status = {}
    for a in 'HF':
        peak = max(s[a]['maximum'] for s in strata.values())
        quality = 'UNCERTAIN' if abs(peak-.01)<=1e-9 else 'PASS' if peak<.01 else 'FAIL'
        speed = verdict([b['arms'][a]['ns']<=.8*b['arms']['A']['ns']
                         for b in blocks if b['n']==20000])
        status[a] = dict(quality=quality,speed=speed)
    return dict(status=status,strata=strata,blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2],SEEDS,ARMS,quantize,True)
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
