from statistics import median
import numpy as np
from check_r771 import feasible
from r775 import history, signature, compile_panel, Path, json, sys


def audit(rows):
    seen = history()
    report = {'setup_ns':rows[0]['setup_ns']}
    assert len(rows)==600
    valid = []
    for j,r in enumerate(rows):
        ids = r['ids']
        assert len(ids)==8+2*(j//300) and r['seed']==7751+(j//100)%3
        sig = signature(ids)
        assert sig not in seen
        seen.add(sig)
        ok = feasible(ids)
        valid.append(ok)
        for z in r['rows'].values():
            assert len(z['ns'])==5 and (z['panel'] is not None)==ok
            assert z['table']==compile_panel(ids,z['panel'])
            assert (z['table'] is not None)==ok
    ok = np.array(valid)
    report['feasible'] = [int(ok[:300].sum()),int(ok[300:].sum())]
    rng = np.random.default_rng(775)
    ix = rng.integers(100,size=(10000,6,100))+np.arange(6)[None,:,None]*100
    for k in ('0','1','2'):
        t = np.array([median(map(sum,r['rows'][k]['ns'])) for r in rows])/1000
        if k=='0':
            base = t
        ratio = t[ix].sum((1,2))/base[ix].sum((1,2))
        lo,hi = np.quantile(ratio,[.025,.975])
        saving = base.mean()-t.mean()
        report[k] = dict(mean_us=t.mean(),median_us=np.median(t),range_us=[t.min(),t.max()],
                         size_us=[t[:300].mean(),t[300:].mean()],
                         feasible_us=t[ok].mean(),infeasible_us=t[~ok].mean(),
                         ratio=t.mean()/base.mean(),ci=[lo,hi],
                         break_even=int(np.ceil(report['setup_ns'][1]/1000/saving)) if saving>0 else None,
                         decision='BASE' if k=='0' else 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    report = audit(list(map(json.loads,Path(sys.argv[1]).read_text().splitlines())))
    print(json.dumps(report))
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(report,indent=2),file=f)
