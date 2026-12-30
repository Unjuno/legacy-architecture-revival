"""Reconstruct exact decisions and conditional deployment cost curves."""
from statistics import median
from math import ceil
import numpy as np
from check_r771 import feasible
from r777 import (Path,sys,json,prepare,index_pairs,compact_index,decode,
                  modes,signature,prior,compile_panel)


def check(root):
    support = prepare()
    pairs,ref = index_pairs(support)
    starts,compact = compact_index(support)
    assert compact==ref and starts[-1]==len(pairs)==7875
    assert all(decode(starts,k)==p for k,p in enumerate(pairs))
    seen = prior()
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(rows)==1000
    ok = []
    for j,r in enumerate(rows):
        ids = r['ids']
        assert len(set(ids))==len(ids)==8+2*(j//500) and r['seed']==7771+(j//100)%5
        sig = signature(ids)
        assert sig not in seen
        seen.add(sig)
        valid = feasible(ids)
        ok.append(valid)
        for m in modes:
            z = r['rows'][m]
            assert len(z['ns'])==5
            assert (z['panel'] is not None)==valid
            assert (compile_panel(ids,z['panel']) is not None)==valid
            if m in ('ordered','compact'):
                assert z['panel']==r['rows']['indexed']['panel']
    return rows,np.array(ok)


def analyze(root,rows,ok):
    meta = json.loads((root/'setup.json').read_text())
    result = dict(feasible=[int(ok[:500].sum()),int(ok[500:].sum())])
    shared = (meta['static_ns']+median(meta['times']['support']))/1000
    rng = np.random.default_rng(777)
    ix = rng.integers(100,size=(10000,10,100))+np.arange(10)[None,:,None]*100
    samples = {}
    for m in modes:
        t = np.array([median(map(sum,r['rows'][m]['ns'])) for r in rows])/1000
        samples[m] = t[ix].mean((1,2))
        memory = meta['memory'][m]
        setup = shared+median(meta['times'][m])/1000
        means = {'natural':t.mean(),'valid':t[ok].mean(),'invalid':t[~ok].mean(),
                 'balanced':(t[ok].mean()+t[~ok].mean())/2}
        curves = {k:{n:(setup+n*v)/1000 for n in (1,10,100,1000,10000)} for k,v in means.items()}
        result[m] = dict(setup_us=setup,means_us=means,projected_ms=curves,
                         size_us=[t[:500].mean(),t[500:].mean()],
                         quantiles_us=np.quantile(t,[0,.5,1]).tolist(),
                         memory={k:median(z[k] for z in memory) for k in memory[0]})
    for a,b,gate in [('indexed','one',.8),('compact','indexed',1.05)]:
        u,v = result[a],result[b]
        lo,hi = np.quantile(samples[a]/samples[b],[.025,.975])
        mem = u['memory']['retained']/v['memory']['retained']
        status = 'PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN'
        if a=='compact' and mem>.70:
            status='FAIL'
        result[a+'_vs_'+b] = dict(ratio=u['means_us']['natural']/v['means_us']['natural'],
                                    ci=[lo,hi],memory_ratio=mem,status=status)
    for name in ['indexed','compact','ordered']:
        a,b = result[name],result['one']
        a['break_even_vs_one']={}
        for k,v in a['means_us'].items():
            save = b['means_us'][k]-v
            a['break_even_vs_one'][k] = max(1,ceil((a['setup_us']-b['setup_us'])/save)) if save>0 else None
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = analyze(root,*check(root))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
    for m,r in result.items():
        if m in modes:
            print(m,r['setup_us'],r['means_us'],r['memory'],r.get('break_even_vs_one'))
        else:
            print(m,r)
