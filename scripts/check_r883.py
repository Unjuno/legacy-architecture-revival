"""Replay finite-horizon decisions from full change sets."""
from r883 import random,tail, Path,sys,json,panel,rates,dataset,arms
from check_r877 import records,rebuild,thresholds,reference,np


from check_r879 import trace


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    source = json.loads(Path('results/r877/meta.json').read_text())
    tables = rebuild(877001,source['savings'])['cost']
    assert tables.hex()==meta['frozen']
    data = {p:[] for p in rates}
    admitted = {p:[] for p in rates}
    synthesis = []
    rows = records(root,'runs')
    for s,info in zip(range(883001,883065),meta['training'],strict=True):
        assert s==info[0]
        p,_,first,jobs = panel(s,48)
        ks = thresholds(jobs,p)
        seen = set()
        for _ in rates:
            r = next(rows)
            assert r['seed']==s and r['p']==p
            rate = r['rate']
            seen.add(rate)
            seq = dataset(s,rate,first,jobs)
            expected = [reference(ks,x,q) for x,q in seq]
            traces = {a:trace(a,seq,tables) for a in ('retire','wait','frozen')}
            log = r['log']
            assert log==tail(random.Random(f'history/{s}/{rate}'),rate,32)
            synthesis.append(r['synthesis_ns'])
            successors = [y for x,y in zip(log,log[1:]) if x==4]
            accept = len(successors)>=8 and successors.count(4)/len(successors)>=.8
            policies = {a:a for a in traces}
            for a in ('wait','frozen'):
                policies['route_'+a] = a if accept else 'retire'
            assert traces['retire']==255
            trials = r['trials']
            assert len(trials)==10
            for row,scans in trials:
                assert set(row)==set(arms) and set(scans)=={'wait','frozen'}
                for name,(ns,policy) in scans.items():
                    assert ns>0 and policy==policies['route_'+name]
                for a,(ns,state,masks,policy) in row.items():
                    assert policy==(a if a in traces else 'retire')
                    assert ns>0 and state==traces[policy] and masks==expected
            cost = {a:np.median([t[a][0] for t,_ in trials]) for a in arms}
            routed = [cost[policies['route_'+a]]+np.median([v[a][0] for _,v in trials])
                      for a in ('wait','frozen')]
            data[rate].append(list(cost.values())+routed)
            if accept:
                admitted[rate].append(data[rate][-1])
        assert seen==set(rates)
    assert next(rows,None) is None
    out = dict(arms=arms+("route_wait","route_frozen"),accepted={k:len(v) for k,v in admitted.items()},
               accepted_ns=np.mean(sum(admitted.values(),[]),axis=0).tolist(),
               synthesis_ns=np.percentile(synthesis,[0,50,100]).tolist())
    ids = np.random.default_rng(883).integers(64,size=(10000,64))
    data['mix'] = np.mean(list(data.values()),axis=0)
    for rate,x in data.items():
        avg = np.mean(x,axis=0)
        b = np.array(x)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i in (0,5):
            lo,hi = np.percentile(1-b[:,6]/b[:,i],[1.25,98.75])
            rec[out["arms"][i]] = [1-avg[6]/avg[i],lo,hi,
                            'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
        out[rate] = rec
    old = []
    for row in records(Path('results/r882'),'runs'):
        logged = row['trials']
        chosen = [logged[0][a][3] for a in ('retire','route_wait','route_frozen')]
        old.append([np.median([t[a][0] for t in logged]) for a in chosen])
    assert len(old)==192
    out['r882_shared_ns'] = np.mean(old,axis=0).tolist()
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
