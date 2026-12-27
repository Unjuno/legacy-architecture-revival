"""Independent label, ranking and paired inference checks for R262."""
import json
import math
from pathlib import Path
import random
import sys
import numpy as np
from collections import Counter
from r251_exact import count, run

root = Path(sys.argv[1])
rows = list(map(json.loads,open(root/'runs.jsonl')))
assert [r['key'] for r in rows]==[1000*s+i for s in range(26201,26204) for i in range(256)]
assert len({tuple(r['gold'][0]) for r in rows})==768
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
report = dict(setup_ms=setup)
for r in rows:
    target = bytes(r['gold'][0]+[r['gold'][1]])
    assert r['short']['trace']==r['full']['trace']
    for arm in ('full','short'):
        x = r[arm]
        rng = random.Random(r['key'])
        samples = [(bin(q+1)[3:],y) for q,y in x['trace']]
        assert len(samples)==52 and len(bytes.fromhex(r['full']['pool']))==3072
        assert all(run(target,w)^int(rng.random()<.05)==y for w,y in samples)
        final = bytes.fromhex(x['final'])
        assert len(final)==192
        ranks = []
        for i in range(0,192,12):
            t = final[i+1:i+12]
            errors = [run(t,w)!=y for w,y in samples]
            assert sum(errors)==final[i]
            ranks.append((sum(errors),sum(errors[:48]),sum(errors[:40])))
        assert ranks==sorted(ranks)
        table = bytes.fromhex(x['table'])
        assert count(table,target,70)==x['hits'] and (target==table)==x['exact']
        assert sum(x['ns'])==x['total_ns']
    x = r['short']
    losses = bytes.fromhex(x['short_final'])[::12]
    cutoff = x['cutoff']
    assert list(losses)==sorted(losses) and len(losses)==16
    assert 0<x['gate_ns']<=x['ns'][3]
    if x['reason']=='complete':
        assert max(losses)<cutoff
    elif x['reason']=='majority':
        assert min(losses)<cutoff<=max(losses) and losses.count(min(losses))==1
        assert len(bytes.fromhex(x['bank']))==13
    else:
        assert x['reason']=='rescan' and max(losses)>=cutoff
        assert min(losses)>=cutoff or losses.count(min(losses))>1
    if x['reason']!='rescan':
        assert x['final']==x['short_final']
    if x['reason']!='majority':
        assert x['final']==r['full']['final']

def values(arm):
    data = [r[arm] for r in rows]
    ms = np.array([x['total_ns'] for x in data])/1e6
    acc = np.array([x['hits']/2**70 for x in data])
    report[arm] = dict(accuracy=acc.mean(),exact=sum(x['exact'] for x in data),
        fallbacks=sum(x['fallback'] for x in data),mean_ms=ms.mean(),
        min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
        stages_ms=(np.mean([x['ns'] for x in data],0)/1e6).tolist(),
        audit_ms=np.mean([x['audit_ns'] for x in data])/1e6,
        cold_ms=ms.mean()+setup,amortized_ms=ms.mean()+setup/768)
    return acc,ms+setup/768

a,t = values('short')
b,u = values('full')
idx = np.random.default_rng(262).integers(256,size=(10000,3,256))
idx = (idx+256*np.arange(3)[None,:,None]).reshape(10000,768)
draws = t[idx].mean(1)/u[idx].mean(1)
lo,hi = np.quantile(draws,[.0125,.9875])
report['time_ratio'] = dict(point=t.mean()/u.mean(),ci=[lo,hi],
    decision='PASS' if hi<=.75 else 'FAIL' if lo>.75 else 'UNCERTAIN')
report['seed_ratios'] = (t.reshape(3,256).mean(1)/u.reshape(3,256).mean(1)).tolist()
report['changed'] = {k:sum(r['short'][k]!=r['full'][k] for r in rows)
                     for k in ('bank','table','final','trace')}
report['functional'] = 'FAIL' if report['changed']['bank'] or report['changed']['table'] else 'PASS'
report['gate_ms'] = np.mean([r['short']['gate_ns'] for r in rows])/1e6
report['routes'] = Counter(r['short']['reason'] for r in rows)
report['rescued_lists'] = sum(r['short']['reason']=='rescan' and
                              r['short']['short_final']!=r['full']['final'] for r in rows)
cases = json.loads((root/'challenge.json').read_text())
bad = {r['key']:r for r in map(json.loads,open('results/r261/runs.jsonl'))
       if r['short']['table']!=r['full']['table']}
assert len(bad)==len(cases)==5 and set(bad)=={r['key'] for r in cases}
for case in cases:
    assert case['reason']=='rescan'
    assert all(case[k]==bad[case['key']]['full'][k] for k in ('bank','table','trace'))
gap = .75*report['full']['mean_ms']-report['short']['mean_ms']
report['estimated_builds_for_25pct_saving'] = math.ceil(.25*setup/gap) if gap>0 else None
print(json.dumps(report,indent=2))
