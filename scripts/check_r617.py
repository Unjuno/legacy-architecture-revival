"""Independent mask replay, projection checks, and paired R617 inference."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from check_r616 import verify_answers
from r617 import seeds, arms, Cached, Packed


def check_projection():
    graph = {i:() for i in range(10)}
    lemmas = {str(i):(i,) for i in graph}
    for mask in range(512):
        lemmas['m'+str(mask)] = tuple(i for i in range(9) if mask & (1<<i))
    for cls in (Cached,Packed):
        engine = cls(lemmas,graph)
        for v in ('38410','62578','38410','77880','01234'):
            engine.update(v,False)
            for mask in range(512):
                expected = sum(16>>j for j,w in enumerate(v) if mask&(1<<int(w)))
                assert engine.query('m'+str(mask))==expected
        try:
            engine.update('92345',False)
        except ValueError:
            pass
        else:
            raise AssertionError('accepted tenth target')
        engine.clear_targets()
        engine.update('92345',False)
        assert engine.query('9')==16


def audit(root,archive):
    check_projection()
    rows = verify_answers(root,archive,seeds)
    report,totals = {},{}
    for arm in arms:
        setup = np.array([r[arm]['setup'] for r in rows])/1e6
        times = np.array([r[arm]['times'] for r in rows])/1e6
        edits = np.array([r[arm]['edit_ns'] for r in rows])/1e6
        assert times.shape==(12,4,3) and edits.shape==(12,4,2)
        residual = times[:,:,1]-times[:,:,0]-edits.sum(2)
        assert times.min()>0 and edits.min()>=0 and residual.min()>0
        total = totals[arm] = setup[:,0]+times[:,:,1].sum(1)
        report[arm] = dict(setup_ms=setup[:,0].mean(),edit_ms=edits.sum((1,2)).mean(),
                           target_ms=times[:,:,0].sum(1).mean(),other_ms=residual.sum(1).mean(),
                           total_ms=total.mean(),range_ms=np.quantile(total,[0,.5,1]).tolist(),
                           cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                           peak_kib=np.median([r[arm]['kib'][-1][-1] for r in rows]))
        print(arm,report[arm])
    for ref in ('sets','cached'):
        delta = 1-totals['packed']/totals[ref]
        rad = t.ppf(.9875,11)*delta.std(ddof=1)/np.sqrt(12)
        lo,hi = delta.mean()-rad,delta.mean()+rad
        report['vs_'+ref] = dict(ci=[lo,delta.mean(),hi],wins=int(sum(delta>0)),
                                 status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
        print(ref,report['vs_'+ref])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
