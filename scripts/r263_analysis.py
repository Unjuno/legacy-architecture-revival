"""Independent label, ranking and paired inference checks for R263."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from collections import Counter
from r251_exact import count, run

root = Path(sys.argv[1])
rows = list(map(json.loads,open(root/'runs.jsonl')))
assert [r['key'] for r in rows]==[1000*s+i for s in range(26301,26304) for i in range(256)]
assert len({tuple(r['gold'][0]) for r in rows})==768
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
report = dict(setup_ms=setup)
for r in rows:
    target = bytes(r['gold'][0]+[r['gold'][1]])
    x,y = r['short'],r['full']
    n = len(x['trace'])
    assert 48<=n<=52 and len(y['trace'])==52 and x['trace']==y['trace'][:n]
    raw = bytes.fromhex(y['pool'])
    loss = list(raw[::12])
    assert loss==sorted(loss)
    outside = min(loss[-1],x['cutoff'])
    for j in range(48,min(n+1,52)):
        best,runner = sorted(loss)[:2]
        safe = best+52-j<runner and best+52-j<outside
        assert safe==(j==n)
        if safe:
            assert len(bytes.fromhex(x['bank']))==13
            assert bytes.fromhex(x['table'])==raw[12*loss.index(best)+1:12*loss.index(best)+12]
            break
        q,label = x['trace'][j]
        for i in range(256):
            loss[i] += run(raw[12*i+1:12*i+12],bin(q+1)[3:])!=label
    for arm in ('full','short'):
        x = r[arm]
        rng = random.Random(r['key'])
        samples = [(bin(q+1)[3:],y) for q,y in x['trace']]
        assert len(samples)<=52 and len(bytes.fromhex(r['full']['pool']))==3072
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
idx = np.random.default_rng(263).integers(256,size=(10000,3,256))
idx = (idx+256*np.arange(3)[None,:,None]).reshape(10000,768)
draws = t[idx].mean(1)/u[idx].mean(1)
lo,hi = np.quantile(draws,[.0125,.9875])
report['time_ratio'] = dict(point=t.mean()/u.mean(),ci=[lo,hi],
    decision='PASS' if hi<=.90 else 'FAIL' if lo>.90 else 'UNCERTAIN')
report['seed_ratios'] = (t.reshape(3,256).mean(1)/u.reshape(3,256).mean(1)).tolist()
report['changed'] = {k:sum(r['short'][k]!=r['full'][k] for r in rows)
                     for k in ('bank','table','final','trace')}
report['functional'] = 'FAIL' if report['changed']['bank'] or report['changed']['table'] else 'PASS'
saved = np.array([52-len(r['short']['trace']) for r in rows])
bounds = np.quantile(saved[idx].mean(1),[.0125,.9875])
report['saved'] = dict(mean=saved.mean(),ci=bounds.tolist(),total=int(saved.sum()),
                       histogram=Counter(map(int,saved)))
report['decision'] = ('PASS' if hi<=.90 and bounds[0]>0 else
                      'FAIL' if lo>.90 or bounds[1]<=0 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
