"""Replay finite-horizon decisions from full change sets."""
from r881 import Path,sys,json,panel,rates,dataset,arms
from check_r877 import records,rebuild,thresholds,reference,np


from check_r879 import trace


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    source = json.loads(Path('results/r877/meta.json').read_text())
    tables = rebuild(877001,source['savings'])['cost']
    assert tables.hex()==meta['frozen']
    data = {p:[] for p in rates}
    prep = []
    rows = records(root,'runs')
    for s,info in zip(range(881001,881065),meta['training'],strict=True):
        assert s==info[0]
        p,_,first,jobs = panel(s,48)
        ks = thresholds(jobs,p)
        seen = set()
        for _ in rates:
            r = next(rows)
            assert r['seed']==s and r['p']==p
            prep.append(r['prep_ns'])
            rate = r['rate']
            seen.add(rate)
            seq = dataset(s,rate,first,jobs)
            expected = [reference(ks,x,q) for x,q in seq]
            traces = {a:trace(a,seq,tables) for a in ('retire','wait','frozen')}
            traces.update(given_wait=traces['wait'],given=traces['frozen'])
            assert traces['retire']==255
            order = list(r['trials'][0])
            assert set(order)==set(arms) and len(r['trials'])==5
            for j,row in enumerate(r['trials']):
                assert list(row)==order[j:]+order[:j]
                for a,(ns,state,masks) in row.items():
                    assert ns>0 and state==traces[a] and masks==expected
            data[rate].append([np.median([t[a][0] for t in r['trials']]) for a in arms])
        assert seen==set(rates)
    assert next(rows,None) is None
    out = dict(arms=arms,prep_ns=np.percentile(prep,[0,50,100]).tolist())
    ids = np.random.default_rng(881).integers(64,size=(10000,64))
    data['mix'] = np.mean(list(data.values()),axis=0)
    for rate,x in data.items():
        avg = np.mean(x,axis=0)
        b = np.array(x)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i in (0,3):
            lo,hi = np.percentile(1-b[:,4]/b[:,i],[1.25,98.75])
            rec[arms[i]] = [1-avg[4]/avg[i],lo,hi,
                            'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
        out[rate] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
