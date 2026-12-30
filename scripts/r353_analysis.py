"""Cohort bootstrap and full charges for within-log and across-log comparisons."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
fits = json.loads(Path('results/r352/meta.json').read_text())['fits']
history = json.loads(Path('results/r181/meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==768
out = {}
values = {}
for s in 'LC':
    out[s] = {}
    for a in 'BAGUK':
        records = []
        for i,r in enumerate(rows):
            j = i//256
            fit = fits[i//16]['H64']
            calibration = fit['data']+fit['base']+(fit['convert'] if s=='C' else 0)
            setup = meta['setup']
            if a in 'AG':
                setup += meta['load'][j]+history['data_ns']+history['fits'][str(18101+j)]['ns']
            rec = r[s][a]
            supply = r['common']+r[s]['acquire']
            local = supply+rec['build']+rec['execute']
            records.append([rec['exact'],rec['correct']/128,rec['errors'],supply,
                            rec['build'],rec['execute'],local,local+setup/256+calibration/16,
                            local+setup+calibration])
        exact,word,errors,supply,build,execute,local,charged,single = np.array(records).T
        values[s+a] = dict(exact=exact,word=word)
        report = dict(exact=int(exact.sum()),by_seed=exact.astype(int).reshape(3,256).sum(1).tolist(),
                      word=word.mean(),errors=errors.mean(),supply_ms=supply.mean()/1e6,
                      build_ms=build.mean()/1e6,execute_ms=execute.mean()/1e6,
                      local_ms=local.mean()/1e6,charged_ms=charged.mean()/1e6,
                      single_ms=single.mean()/1e6,range_median_ms=np.quantile(charged/1e6,[0,.5,1]).tolist())
        if a in 'GUK':
            report['covered'] = sum(r[s][a]['covered'] for r in rows)
        out[s][a] = report

rng = np.random.default_rng(353)
ix = rng.integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
checks = [('C'+a,'L'+a,'word',.005) for a in 'BAGK']
checks.extend([('CG','CU','exact',.01),('CA','CB','exact',-.01)])
for a,b,metric,margin in checks:
    diff = values[a][metric]-values[b][metric]
    cohort = diff.reshape(48,16).mean(1)
    lo,hi = np.quantile(cohort[ix].mean((1,2)),[.004,.996])
    decision = 'UNCERTAIN'
    if lo<hi:
        if lo>margin:
            decision = 'PASS'
        elif hi<margin:
            decision = 'FAIL'
    delta = values[a]['exact']-values[b]['exact']
    out[a+'-'+b] = dict(metric=metric,decision=decision,estimate=diff.mean(),interval=[lo,hi],
                         exact_gains=int(sum(delta>0)),exact_losses=int(sum(delta<0)),
                         exact_unchanged=int(sum(delta==0)))
print(json.dumps(out,indent=2))
