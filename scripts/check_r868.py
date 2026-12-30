"""Verify learned decisions with explicit posterior sums and graph sets."""
from r868 import Path,sys,json,panel
from check_r854 import median
from check_r866 import reference,np,gzip


def audit(root):
    data = dict(stable=[],changing=[])
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s,r in zip(range(868001,868065),map(json.loads,file),strict=True):
            p,_,q,jobs = panel(s)
            assert r['seed']==s and r['p']==p
            for mode in data:
                masks = []
                errors = 0
                for i,(_,x) in enumerate(jobs):
                    gold,z = jobs[0 if mode=='stable' else i][0]
                    opts = [[k for k in range(1,7) if all(
                        not v or (d>=k)==(v==1) for d,v in enumerate(row,1))] for row in z]
                    out = reference(median(opts,p),x,q)
                    masks.append(out)
                    errors += (out^reference(gold,x,q)).bit_count()
                trials = r[mode]
                assert len(trials)==6
                for j,t in enumerate(trials):
                    assert set(t)=={'adj','bank'} and (not j%2 or list(t)==list(trials[j-1])[::-1])
                    assert all(ns>0 and actual==masks for ns,actual in t.values())
                data[mode].append([np.median([t[a][0] for t in trials]) for a in ('adj','bank')]
                                  +[errors,16*sum(len(set(t))<3 for t in q)])
    ids = np.random.default_rng(868).integers(64,size=(10000,64))
    result = {}
    for mode,samples in data.items():
        x = np.array(samples)
        b = x[ids].mean(1)
        lo,hi = np.percentile(b[:,0]/b[:,1],[1.25,98.75])
        avg = x.mean(0)
        result[mode] = dict(mean_ns=avg[:2].tolist(),ns=np.percentile(x[:,:2],[0,50,100],axis=0).tolist(),
                            errors=int(x[:,2].sum()),repeated=int(x[:,3].sum()),accuracy=1-avg[2]/avg[3],
                            ratio=[avg[0]/avg[1],lo,hi],
                            status='PASS' if lo>=2 else 'FAIL' if hi<2 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
