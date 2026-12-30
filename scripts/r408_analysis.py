"""Summed per-task median components plus shared R404 acquisition."""
import json
from pathlib import Path
import sys
import numpy as np
from check_r396 import rows


def report(root):
    with (root/'audit.jsonl').open() as src:
        data = list(map(json.loads,src))
    assert len(data)==384
    panel = Path('results/r404')
    refs = rows(panel)
    runs = json.loads((panel/'meta.json').read_text())['runs']
    cal = sum(r['cal_ns'] for r in refs)
    shared = [cal+sum(r['setup_ns'] for r in runs if r['arm']=='H' and r['rep']==i)
              +sum(z['retrieval']+z['selection'] for r in refs for z in r['runs']
                   if z['arm']=='H' and z['rep']==i) for i in range(3)]
    loads = json.loads((root/'meta.json').read_text())['load_ns']
    stats = dict(H=sum(r['H'] for r in data),oracle=sum(r['oracle'] for r in data),
                 shared_ns=shared,ambiguous=sum(r['count']>1 for r in data))
    ok = {}
    for a in 'CPN':
        metrics = {k:np.array([[z[k] for z in r[a]] for r in data]) for k in data[0][a][0]}
        ok[a] = metrics['exact']
        s = stats[a] = {k:v.sum(0).tolist() for k,v in metrics.items()}
        s['wins'] = (ok[a]>ok['C']).sum(0).tolist()
        s['losses'] = (ok[a]<ok['C']).sum(0).tolist()
        s['stitched_ns'] = (np.array(s['build'])+s['execute']+sorted(shared)[1]
                            +(np.array(loads) if a =='P' else 0)).tolist()
    stats['reachable'] = sum(r['reachable'] for r in data)
    with open('results/r407/audit.jsonl') as src:
        prior = list(map(json.loads,src))
    assert [r['key'] for r in prior]==[r['key'] for r in data]
    assert all(r['oracle']==t['oracle'] and r['C'][0]['exact']==t['C'][0]['exact']
               for r,t in zip(prior,data))
    ok['L'] = np.array([[v['exact'] for v in r['L']] for r in prior])
    ix = np.random.default_rng(408).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a in 'CL':
        diff = (ok['P']-ok[a]).mean(1)
        sample = diff.reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(sample,[.0125,.9875])
        stats['P-'+a] = dict(delta=diff.mean(),lo=lo,hi=hi,
            status='UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    decisions = [stats['P-'+a]['status'] for a in 'CL']
    stats['status'] = ('FAIL' if any(stats['P']['losses']) or 'FAIL' in decisions
                       else 'PASS' if decisions==['PASS','PASS'] else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(root),indent=2),file=out)
