"""Independent forward oracle for nine and 32-target WordNet schedules."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t
from check_r612 import oracle
from check_r617 import check_projection
from r618 import (seeds,configs,streams,load_db,pools,sequence,windows,schedule,
                  terms,Sparse)


def verify_projection():
    graph = {i:() for i in range(32)}
    lemmas = {w:(i,) for i,w in enumerate(terms)}
    lemmas['all'] = tuple(graph)
    engine = Sparse(lemmas,graph)
    for v in windows:
        engine.update(v,False)
        assert engine.query('all')==31
        for word in terms:
            assert engine.query(word)==sum(16>>i for i,w in enumerate(v) if w==word)
    assert len(engine.bits)==32 and len(engine.tables)==16
    engine.clear_targets()
    assert not engine.tables and not engine.flags and not engine.bits


def audit(root,archive):
    check_projection()
    verify_projection()
    lemmas,graph,_ = load_db(archive)
    bins = pools(graph)[1]
    keys = sorted(lemmas)
    positions = {w:1<<i for i,w in enumerate(sorted(terms))}
    original = oracle(lemmas,graph,[],windows)
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    counts = {mode:[] for mode in configs}
    for seed,row in zip(seeds,rows,strict=True):
        k,edits = schedule(bins,seed)
        assert k==row['hub'] and seed==row['seed']
        for j,(batch,removed) in enumerate(zip(streams(keys,seed),edits,strict=True)):
            flags = oracle(lemmas,graph,removed,windows) if removed else original
            for mode,versions in [('nine',sequence),('wide',windows)]:
                known = 0
                cache = {}
                for v,(_,words),out in zip(versions,batch,row[mode]['output'][j],strict=True):
                    slots = [positions[w] for w in v]
                    known |= sum(slots)
                    table = cache.setdefault(tuple(v),{})
                    expected = bytearray()
                    for w in words:
                        code = flags[w]&known
                        if code not in table:
                            table[code] = sum(16>>i for i,b in enumerate(slots) if code&b)
                        expected.append(table[code])
                    assert len(expected)==4096 and expected.hex()==out
                counts[mode].append(sum(map(len,cache.values())))
    report = {}
    for mode in configs:
        stats = report[mode] = dict(distinct=counts[mode])
        totals = {}
        for arm in configs[mode]:
            rec = [r[mode][arm] for r in rows]
            setup = np.array([r['setup'] for r in rec])/1e6
            times = np.array([r['times'] for r in rec])/1e6
            edits = np.array([r['edit_ns'] for r in rec])/1e6
            other = times[:,:,1]-times[:,:,0]-edits.sum(2)
            assert times.shape==(8,4,3) and times.min()>0 and other.min()>0
            total = totals[arm] = setup[:,0]+times[:,:,1].sum(1)
            stats[arm] = dict(total_ms=total.mean(),target_ms=times[:,:,0].sum(1).mean(),
                              other_ms=other.sum(1).mean(),setup_ms=setup[:,0].mean(),
                              edit_ms=edits.sum((1,2)).mean(),range_ms=np.quantile(total,[0,.5,1]).tolist(),
                              cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                              peak_kib=np.median([r['kib'][-1][-1] for r in rec]))
            print(mode,arm,stats[arm])
        ref = 'cached' if mode=='wide' else 'packed'
        delta = 1-totals['sparse']/totals[ref]
        radius = t.ppf(.975,7)*delta.std(ddof=1)/np.sqrt(8)
        lo,hi = delta.mean()-radius,delta.mean()+radius
        stats['saving'] = [lo,delta.mean(),hi]
        if mode=='wide':
            stats['status'] = 'PASS' if lo>=.10 else 'FAIL' if hi<.10 else 'UNCERTAIN'
        print(mode,stats['saving'],min(counts[mode]),max(counts[mode]))
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
