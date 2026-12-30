"""Replay independent Boolean answers, every bank and paired seed intervals."""
from r869 import (Path,sys,json,random,compile_bank,panel,patch_bank,levels,arms,stream)
from check_r854 import median
from check_r866 import reference,np,gzip


def verify(r,p,first,data):
    banks = stream(r['seed'],first,r['n'])
    gold,z = data[0][0]
    opts = [[k for k in range(1,7) if all(not v or (d>=k)==(v==1)
              for d,v in enumerate(row,1))] for row in z]
    ks = median(opts,p)
    bank = compile_bank(first)
    truth = []
    errors = 0
    for j,(q,(_,x)) in enumerate(zip(banks,data,strict=True)):
        assert len(q)==len(set(q))==175
        if j:
            old = banks[j-1]
            assert sum(a!=b for a,b in zip(old,q))==len(set(q)-set(old))==r['n']
            assert all(a is not b for a,b in zip(old,q))
            patch_bank(bank,old,q)
            assert bank==compile_bank(q)
        truth.append(reference(ks,x,q))
        errors += (truth[-1]^reference(gold,x,q)).bit_count()
    trials = r['trials']
    assert len(trials)==6
    for j,t in enumerate(trials):
        assert set(t)==set(arms) and (not j%2 or list(t)==list(trials[j-1])[::-1])
        assert all(ns>0 and y==truth for ns,y in t.values())
    return [np.median([t[a][0] for t in trials]) for a in arms]+[errors]


def audit(root):
    path = root/'runs.jsonl'
    samples = {n:[] for n in levels}
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(869001,869065):
            p,_,first,data = panel(s)
            seen = set()
            for _ in levels:
                r = json.loads(next(file))
                assert r['seed']==s and r['p']==p
                seen.add(r['n'])
                samples[r['n']].append(verify(r,p,first,data))
            assert seen==set(levels)
        assert not file.read()
    ids = np.random.default_rng(869).integers(64,size=(10000,64))
    result = {}
    for n,rows in samples.items():
        x = np.array(rows)
        avg = x.mean(0)
        boot = x[ids].mean(1)
        rec = dict(mean_ns=avg[:3].tolist(),errors=int(x[:,3].sum()),
                   ns=np.percentile(x[:,:3],[0,50,100],axis=0).tolist())
        for j in range(2):
            rec[arms[j]] = [1-avg[2]/avg[j],*np.percentile(1-boot[:,2]/boot[:,j],[1.25,98.75])]
        result[n] = rec
    tests = [result[4][a] for a in arms[:2]]
    result['status'] = ('PASS' if min(t[1] for t in tests)>=.25 else
                        'FAIL' if min(t[2] for t in tests)<.25 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
