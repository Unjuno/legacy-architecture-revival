"""Replay finite-horizon decisions from full change sets."""
from r880 import Path,sys,json,panel,rates,dataset,arms
from check_r877 import records,rebuild,thresholds,reference,np


from check_r879 import trace


def audit(root):
    meta = json.loads((root/'meta.json').read_text())
    source = json.loads(Path('results/r877/meta.json').read_text())
    tables = rebuild(877001,source['savings'])['cost']
    assert tables.hex()==meta['frozen']
    data = {p:[] for p in rates}
    rows = records(root,'runs')
    for s,info in zip(range(880001,880065),meta['training'],strict=True):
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
            traces.update(monitor=traces['retire'],bounded=traces['frozen'])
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
    out = dict(arms=arms)
    ids = np.random.default_rng(880).integers(64,size=(10000,64))
    data['mix'] = np.mean(list(data.values()),axis=0)
    for rate,x in data.items():
        avg = np.mean(x,axis=0)
        b = np.array(x)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for label,i,sign,target in [('overhead',1,1,.02),('saving',4,-1,.05)]:
            lo,hi = np.percentile(sign*(b[:,i]/b[:,0]-1),[1.25,98.75])
            rec[label] = [sign*(avg[i]/avg[0]-1),lo,hi,
                          'PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN']
        out[rate] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
