"""Exhaustively test order decoders and replay all R620 workloads."""
import gzip
from itertools import permutations
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r620 import Canonical,seeds,engines
from check_r619 import validate


def decoder_test():
    graph = {i:() for i in range(5)}
    lemmas = {str(i):(i,) for i in graph}
    for b in range(32):
        lemmas['mask'+str(b)] = tuple(i for i in graph if b&(1<<i))
    engine = Canonical(lemmas,graph)
    for order in permutations('01234'):
        engine.update(order,False)
        answers = bytes(engine.query('mask'+str(b)) for b in range(32))
        expected = bytes(sum(16>>j for j,w in enumerate(order) if b&(1<<int(w))) for b in range(32))
        assert engine.decode(answers)==expected
    assert len(engine.tables)==1 and len(engine.decoders)==120
    engine.clear_targets()
    assert not engine.tables and not engine.decoders and engine.decoder is None


def audit(root,archive):
    decoder_test()
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    counts = validate(rows,archive,seeds,False)
    report = dict(keys=counts)
    totals = {}
    for arm in engines:
        rec = [r['churn'][arm] for r in rows]
        setup = np.array([r['setup'] for r in rec])/1e6
        times = np.array([r['times'] for r in rec])/1e6
        edits = np.array([r['edit_ns'] for r in rec])/1e6
        other = times[:,:,1]-times[:,:,0]-edits.sum(2)
        assert times.shape==(12,4,3) and times.min()>0 and other.min()>0
        total = totals[arm] = setup[:,0]+times[:,:,1].sum(1)
        report[arm] = dict(total_ms=total.mean(),target_ms=times[:,:,0].sum(1).mean(),
                           other_ms=other.sum(1).mean(),setup_ms=setup[:,0].mean(),
                           edit_ms=edits.sum((1,2)).mean(),range_ms=np.quantile(total,[0,.5,1]).tolist(),
                           cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                           peak_kib=np.median([r['kib'][-1][-1] for r in rec]))
        print(arm,report[arm])
    for ref in ('sparse','cached'):
        d = 1-totals['canonical']/totals[ref]
        radius = t.ppf(.9875,11)*d.std(ddof=1)/np.sqrt(12)
        lo,hi = d.mean()-radius,d.mean()+radius
        report['vs_'+ref] = dict(ci=[lo,d.mean(),hi],
                                 status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
        print(ref,report['vs_'+ref])
    print({k:np.mean(v) for k,v in counts.items()})
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
