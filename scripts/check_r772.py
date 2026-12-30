"""Verify exact feasibility and summarize costs by vocabulary size."""
from statistics import median
from r772 import history, signature, modes, compile_panel, np, json, Path, sys
from check_r771 import feasible


def audit(root):
    seen = history()
    report = {}
    delta,ratio = [],[]
    rng = np.random.default_rng(772)
    for size in [8,10]:
        group = []
        train = []
        for seed in range(7721,7724):
            block = json.loads((root/f'train{size}_{seed}.json').read_text())
            train.append(block['ns'])
            test = list(map(json.loads,(root/f'test{size}_{seed}.jsonl').read_text().splitlines()))
            assert len(test)==100 and len(block['ids'])==len(block['labels'])==512
            for ids in block['ids']+[r['ids'] for r in test]:
                sig = signature(ids)
                assert len(set(ids))==size and sig not in seen
                seen.add(sig)
            for r in test:
                ids = r['ids']
                ok = feasible(ids)
                for m in modes:
                    row = r['rows'][m]
                    assert len(row['ns'])==3
                    assert ok==(row['table'] is not None)
                    assert row['table']==compile_panel(ids,row['panel'])
                    assert row['first']==(compile_panel(ids,row['proposal']) is not None)
                group.append(r['rows'])
        first = {m:np.array([int(g[m]['first']) for g in group]) for m in modes}
        times = {m:np.array([median(map(sum,g[m]['ns'])) for g in group])/1000 for m in modes}
        ok = first['rare'].astype(bool)
        stats = dict(mean_train_ms=(np.mean(train,axis=0)/1e6).tolist())
        for m,t in times.items():
            stats[m] = dict(first=int(first[m].sum()),mean=t.mean(),median=np.median(t),
                            span=[t.min(),t.max()],valid=t[ok].mean(),invalid=t[~ok].mean(),
                            balanced=(t[ok].mean()+t[~ok].mean())/2)
        diff = first['joint']-first['marginal']
        stats['changes'] = [int((diff==n).sum()) for n in [-1,0,1]]
        report[size] = stats
        ix = (rng.integers(100,size=(10000,3,100))+np.arange(3)[None,:,None]*100).reshape(10000,300)
        assert ok[ix].sum(1).min()>0
        delta.append(np.r_[diff.sum()/ok.sum(),diff[ix].sum(1)/ok[ix].sum(1)])
        ratio.append([np.r_[t.mean(),t[ix].mean(1)] for t in (times['joint'],times['rare'])])
    for metric,arr in [('recovery',np.mean(delta,axis=0)),('time',np.sum(ratio,axis=0))]:
        if metric=='time':
            arr = arr[0]/arr[1]
        lo,hi = np.quantile(arr[1:],[.025,.975])
        if metric=='time':
            status = 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'
        else:
            status = 'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN'
        report[metric] = [arr[0],lo,hi,status]
    return report


if __name__=='__main__':
    report = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(report,indent=2),file=f)
    for n in [8,10]:
        print(n,report[n]['mean_train_ms'],report[n]['changes'])
        for m in modes:
            print(m,*[round(report[n][m][k],2) for k in ('first','mean','valid','invalid','balanced')])
    print(report['recovery'],report['time'])
