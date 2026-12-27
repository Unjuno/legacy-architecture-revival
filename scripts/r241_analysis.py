"""Paired task bootstrap with reallocation under each resampled quota."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rng = np.random.default_rng(24101)


def read(path):
    return list(map(json.loads,path.open()))


old = read(Path('results/r240/runs.jsonl'))
new = read(root/'runs.jsonl')
alloc = read(root/'allocations.jsonl')
assert len(old)==len(new)==len(alloc)==768
assert [r['key'] for r in old]==[r['key'] for r in new]==[r['key'] for r in alloc]==sorted(set(r['key'] for r in old))
tie = np.array([r['gate'] for r in old])
base = np.array([r['B']['C'] for r in old])
gain = np.array([r['A']['C'] for r in new])-base
exact = np.array([int(r['A']['C_exact'])-int(t['B']['C_exact']) for r,t in zip(new,old)])
masks = dict(tie=tie,learned=np.array([r['selected'][0] for r in alloc]),
             simple=np.array([r['selected'][1] for r in alloc]),oracle=np.zeros(768,bool))
summary = dict(blocks=[],uniform_expected_gain=0)
for start in range(0,768,256):
    s = slice(start,start+256)
    n = int(tie[s].sum())
    summary['uniform_expected_gain'] += n*gain[s].mean()
    masks['oracle'][s] = (-gain[s]).argsort(kind='stable').argsort()<n
    ix = rng.integers(256,size=(10000,256))
    quota = tie[s][ix].sum(1)
    rec = dict(seed=old[start]['key']//1000,n=n)
    for name in ('learned','simple'):
        priority = np.array([-a[name] for a in alloc[s]]).argsort(kind='stable').argsort()
        assert np.array_equal(priority<n,masks[name][s])
        ordered = np.take_along_axis(gain[s][ix],priority[ix].argsort(axis=1),axis=1)
        diff = (ordered*(np.arange(256)<quota[:,None])).sum(1)-(gain[s]*tie[s])[ix].sum(1)
        rec[name] = dict(delta=float((gain[s]*(masks[name][s].astype(int)-tie[s])).mean()/64),
                         ci=np.quantile(diff/(64*256),[.025,.975]).tolist())
    summary['blocks'].append(rec)

bounds = [b['learned']['ci'] for b in summary['blocks']]
summary['decision'] = ('UNCERTAIN' if any(l==h for l,h in bounds) else
                       'PASS' if min(l for l,h in bounds)>=.001 else
                       'FAIL' if max(h for l,h in bounds)<.001 else 'UNCERTAIN')
summary['majority'] = dict(wrong=int(((base<64)&~tie).sum()),better=int(((gain>0)&~tie).sum()),
                           worse=int(((gain<0)&~tie).sum()),gain=int(gain[~tie].sum()))
for name,mask in masks.items():
    delta = gain*mask-gain*tie
    summary[name] = dict(accuracy=float((base+gain*mask).mean()/64),
                         exact=int(sum(r['B']['C_exact'] for r in old)+exact[mask].sum()),
                         diverted=int((mask&~tie).sum()),added=int(gain[mask&~tie].sum()),
                         removed=int(gain[~mask&tie].sum()),
                         better=int((delta>0).sum()),worse=int((delta<0).sum()),
                         extension_ns=sum(r['A']['select_ns'] for r,v in zip(new,mask) if v))
with (root/'summary.json').open('x') as f:
    json.dump(summary,f,indent=2)
print(json.dumps(summary))

# Sum recorded components, using a common initial pass and a single final compilation.
meta = json.loads((root/'meta.json').read_text())
costs = {}
for name,rank_ns in [('tie',0),('learned',meta['predict_ns']),('simple',meta['simple_ns'])]:
    final = [a['A'] if v else b['B'] for a,b,v in zip(new,old,masks[name])]
    initial = sum(b['common_ns']+b['gate_ns']+b['B']['select_ns'] for b in old)
    pack = sum(x['bank_ns']+x['compile_ns'] for x in final)
    deploy = [np.median([ns for k,ns in x['samples'] if k=='C'])/16 for x in final]
    costs[name] = dict(initial_ns=initial,pack_ns=pack,score_ns=rank_ns,
                       fit_ns=meta['fit_ns'] if name=='learned' else 0,
                       component_ns=initial+pack+rank_ns+summary[name]['extension_ns'],
                       batch64_ns=np.percentile(deploy,[0,50,100]).tolist())
with (root/'components.json').open('x') as f:
    json.dump(costs,f,indent=2)
