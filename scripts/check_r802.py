"""Independent replay and paired dispatch analysis."""
from r802 import (Path,sys,json,np,median,fit,stream,sizes,arms,fixed,degrees,choose,
                  truth,execute,independent_collisions,independent_accepts)


def replay(root,fit=fit,stream=stream,execute=execute,choose=choose,arms=arms):
    table = fit()
    assert json.loads((root/'policy.json').read_text())['entries']==[[*x,y] for x,y in table.items()]
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    records = []
    for r,(key,g,o,q) in zip(rows,stream(),strict=True):
        assert r['key']==list(key) and r['queries']==list(map(list,q))
        assert r['origins']=={str(i):x for i,x in o.items()}
        hits = independent_collisions(independent_accepts(g,o))
        labels = {(t,l) for t,_,_,l in hits}
        assert r['expected']==truth(g,o,q)==[x in labels for x in q]
        for k in sizes:
            times = []
            for m in arms:
                assert execute(m,g,o,q[:k],table)==r['expected'][:k]
                t = r[str(k)][m]
                assert len(t)==5 and min(t)>0
                times.append(median(t)/1000)
            decisions = [choose(m,g,o,q[:k],table) for m in arms[3:]]
            records.append(((*key,k),times,decisions))
    return records


def summarize(records,arms=arms,degrees=degrees,seed=802,gate=.90):
    t = np.asarray([r[1] for r in records])
    picks = np.asarray([r[2] for r in records])
    keys = np.asarray([r[0] for r in records])
    assert t.shape==(512*len(degrees),len(arms))
    clusters = t.reshape(16,-1,len(arms)).mean(1)
    draws = np.random.default_rng(seed).integers(16,size=(10000,16))
    boot = clusters[draws].mean(1)
    lo,hi = np.quantile(boot[:,-1]/boot[:,:-1].min(1),[.025,.975])
    status = 'PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN'
    strata = {}
    for d in degrees:
        for n in (2,8):
            for k in sizes:
                mask = (keys[:,2:]==[d,n,k]).all(1)
                assert mask.sum()==64
                choices = np.unique(picks[mask],axis=0).reshape(len(arms)-3)
                strata[f'{d}_{n}_{k}'] = dict(zip(arms[3:],choices),
                    mean_us=dict(zip(arms,t[mask].mean(0))))
    delta = t[:,-1]-t[:,3]
    return dict(status=status,ratio=t[:,-1].mean()/t[:,:-1].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(arms,t.mean(0))),median_us=dict(zip(arms,np.median(t,axis=0))),
                range_us=dict(zip(arms,[[min(x),max(x)] for x in t.T])),
                best_case_us=t[:,:3].min(1).mean(),
                disagree=int(sum(picks[:,0]!=picks[:,-1])),
                learned_faster_same_slower_vs_hand=[int(sum(f(delta,0))) for f in
                                                     (np.less,np.equal,np.greater)],
                strata=strata)


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = summarize(replay(root))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
