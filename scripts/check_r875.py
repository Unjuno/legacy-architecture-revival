"""Independent posterior, graph, policy state and checkpoint audit."""
from r875 import (Path,sys,json,panel,stream,arms,modes,points,counts,Online,compile_bank)
from check_r869 import median,reference,np,gzip


def verify(r,p,first,data):
    z = data[0][0][1]
    opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
             for d,v in enumerate(row,1))] for row in z]
    ks = median(opts,p)
    edits = counts(r['mode'])
    banks = stream(r['seed'],first,edits)
    assert [sum(a!=b for a,b in zip(old,new)) for old,new in zip(banks,banks[1:])]==edits
    expected = []
    engines = {a:Online(a,ks) for a in arms}
    for j,((_,x),q) in enumerate(zip(data,banks,strict=True)):
        expected.append(reference(ks,x,q))
        bank = compile_bank(q)
        for a,e in engines.items():
            assert e.step(x,q)==expected[-1]
            active = a!='direct' and (j<8 or
                (j>=16 and a=='now' and edits[j-1]==4) or
                (j>=18 and a=='wait' and r['mode']=='stable'))
            assert e.bank==(bank if active else None)
    order = list(r['trials'][0])
    assert set(order)==set(arms) and len(r['trials'])==4
    for j,t in enumerate(r['trials']):
        assert list(t)==order[j:]+order[:j]
        for times,answers in t.values():
            assert answers==expected and len(times)==len(points)
            assert all(a<b for a,b in zip([0]+times,times))
    return np.median([[t[a][0] for a in arms] for t in r['trials']],axis=0)


def audit(root):
    samples = {m:[] for m in modes}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(875001,875065):
            p,_,first,data = panel(s,48)
            seen = set()
            for _ in modes:
                r = json.loads(next(file))
                assert r['seed']==s and r['p']==p
                seen.add(r['mode'])
                samples[r['mode']].append(verify(r,p,first,data))
            assert seen==set(modes)
        assert not file.read()
    ids = np.random.default_rng(875).integers(64,size=(10000,64))
    result = {}
    for mode,v in samples.items():
        x = np.array(v)
        avg = x.mean(0)
        boot = x[ids].mean(1)
        j,gate = (2,.1) if mode=='stable' else (3,-.1)
        lo,hi = np.percentile(1-boot[:,j,-1]/boot[:,1,-1],[1.25,98.75])
        result[mode] = dict(mean_ns=avg.tolist(),ns=np.percentile(x[:,:,-1],[0,50,100],axis=0).tolist(),
                            saving=[1-avg[j,-1]/avg[1,-1],lo,hi],
                            status='PASS' if lo>=gate else 'FAIL' if hi<gate else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
