"""End-to-end construction, resident inference and paired eligible contrasts."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==768
hard = [r for r in rows if r['gate']]


def summarize(group):
    out = {}
    for a in 'BRAXW':
        logs = [r[a] if r['gate'] else r['B'] for r in group]
        rec = out[a] = dict(exact=sum(l['C_exact'] for l in logs),
                            direct_exact=sum(l['D_exact'] for l in logs),
                            unresolved=sum(bytes.fromhex(l['bank'])[1]==0 for l in logs))
        common = np.array([r['common_ns']+r['gate_ns']+r['B']['select_ns'] for r in group])
        extension = np.array([r[a]['select_ns'] if a!='B' and r['gate'] else 0 for r in group])
        bank = np.array([l['bank_ns'] for l in logs])
        comp = np.array([l['compile_ns'] for l in logs])
        rec['stage_ms'] = [v.mean()/1e6 for v in (common,extension,bank,comp)]
        for k,build in zip('DAC',[common+extension,common+extension+bank,common+extension+bank+comp]):
            ns = []
            for log in logs:
                samples = [v/16 for label,v in log['samples'] if label==k]
                assert len(samples)==3 and min(samples)>0
                ns.append(np.mean(samples))
            rec[k] = dict(accuracy=np.mean([l[k] for l in logs])/64,
                          build_ms=build.mean()/1e6,batch_us=np.mean(ns)/1000,
                          range_us=np.percentile(np.array(ns)/1000,[0,50,100]).tolist(),
                          total_ms={n:(build.mean()+n*np.mean(ns))/1e6 for n in (100,10000,1000000)})
    for x,y in ('AW','AX','XW','RA','BW'):
        diff = np.array([r[y]['C']-r[x]['C'] if r['gate'] else 0 for r in group])
        out[x+y] = dict(wins=int(sum(diff>0)),losses=int(sum(diff<0)),ties=int(sum(diff==0)),words=int(diff.sum()))
    return out


report = dict(eligible=len(hard),extra_calls=4*len(hard),hard=summarize(hard),all=summarize(rows))
bounds = []
for i,seed in enumerate(range(24001,24004)):
    block = rows[i*256:i*256+256]
    assert [r['key'] for r in block]==[seed*1000+j for j in range(256)]
    d = np.array([r['W']['C']-r['A']['C'] for r in block if r['gate']])/64
    assert len(d)
    ix = np.random.default_rng(seed).integers(len(d),size=(10000,len(d)))
    ci = np.quantile(d[ix].mean(1),[.025,.975]).tolist()
    bounds.append(ci)
    report[seed] = dict(n=len(d),delta=d.mean(),ci=ci)
    print(seed,report[seed])
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
print(report['H06'],len(hard))
for g in ('hard','all'):
    for a in 'BRAXW':
        r = report[g][a]
        print(g,a,*[round(r[k]['accuracy']*100,3) for k in 'DAC'],r['exact'],r['unresolved'],
              *np.round(r['stage_ms'],3).tolist(),round(r['C']['build_ms'],3),round(r['C']['batch_us'],3))
print(report['hard']['AW'],report['hard']['AX'],report['hard']['XW'])
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
