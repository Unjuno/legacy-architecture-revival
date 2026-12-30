"""Verify all output slots and reconstruct sparse cache keys independently."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t
from r619 import seeds, modes, engines, streams, load_db, pools, windows, schedule, orders
from r618 import terms
from check_r612 import oracle


def validate(rows,archive,seeds=seeds,stable_recorded=True):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    bins = pools(graph)[1]
    positions = {w:1<<i for i,w in enumerate(sorted(terms))}
    original = oracle(lemmas,graph,[],windows)
    counts = {mode:[] for mode in modes}
    # Convert each requested order back to the original five slots.
    undo = [bytes(sum((16>>dest) for i,dest in enumerate(order) if value&(16>>i))
                  for value in range(32)) for order in orders]
    assert len(set(undo))==64 and all(len(set(v))==32 for v in undo)
    for seed,row in zip(seeds,rows,strict=True):
        k,edits = schedule(bins,seed)
        assert k==row['hub'] and seed==row['seed']
        for j,(batch,removed) in enumerate(zip(streams(keys,seed),edits,strict=True)):
            flags = oracle(lemmas,graph,removed,windows) if removed else original
            known = 0
            seen = {mode:set() for mode in modes}
            data = {mode:bytes.fromhex(row[mode]['output'][j]) for mode in modes if stable_recorded or mode!='stable'}
            assert all(len(v)==17*4096 for v in data.values())
            for b,(v,(_,words)) in enumerate(zip(windows,batch,strict=True)):
                slots = tuple(positions[w] for w in v)
                known |= sum(slots)
                for i in range(64):
                    start = 4096*b+64*i
                    churn = data['churn'][start:start+64]
                    stable = bytes(undo[i][x] for x in churn)
                    if stable_recorded:
                        assert stable==data['stable'][start:start+64]
                    perm = tuple(slots[k] for k in orders[i])
                    for w,y in zip(words[i*64:i*64+64],stable,strict=True):
                        value = flags[w]
                        assert y==sum(16>>t for t,bit in enumerate(slots) if value&bit)
                        seen['stable'].add((slots,value&known))
                        seen['churn'].add((perm,value&known))
            assert len(seen['churn'])>len(seen['stable'])
            for mode in modes:
                counts[mode].append(len(seen[mode]))
    return counts


def audit(root,archive):
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    counts = validate(rows,archive)
    result,savings = {},{}
    for mode in modes:
        stats = result[mode] = dict(keys=counts[mode])
        print(mode,np.mean(counts[mode]))
        totals = {}
        for arm in engines:
            rec = [r[mode][arm] for r in rows]
            setup = np.array([r['setup'] for r in rec])/1e6
            times = np.array([r['times'] for r in rec])/1e6
            edits = np.array([r['edit_ns'] for r in rec])/1e6
            other = times[:,:,1]-times[:,:,0]-edits.sum(2)
            assert times.shape==(12,4,3) and times.min()>0 and other.min()>0
            total = totals[arm] = setup[:,0]+times[:,:,1].sum(1)
            stats[arm] = dict(total_ms=total.mean(),target_ms=times[:,:,0].sum(1).mean(),
                              other_ms=other.sum(1).mean(),setup_ms=setup[:,0].mean(),
                              edit_ms=edits.sum((1,2)).mean(),range_ms=np.quantile(total,[0,.5,1]).tolist(),
                              cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                              peak_kib=np.median([r['kib'][-1][-1] for r in rec]))
            print(arm,stats[arm])
        savings[mode] = 1-totals['sparse']/totals['cached']
        stats['saving'] = savings[mode].mean()
        print('saving',stats['saving'])
    d = savings['stable']-savings['churn']
    radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
    lo,hi = d.mean()-radius,d.mean()+radius
    result['interaction'] = [lo,d.mean(),hi]
    result['status'] = 'PASS' if lo>=.10 else 'FAIL' if hi<.10 else 'UNCERTAIN'
    print(result['status'],result['interaction'])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==result
    else:
        path.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
