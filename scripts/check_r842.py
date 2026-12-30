"""Compare every request with both R841 worlds and the original executor."""
from r842 import Path,sys,json,product,arms,run
from check_r841 import np,weight,answer,target
from r839 import bags,execute
import gzip


def verify(root):
    worlds = list(product((0,1),repeat=10))
    masks = []
    for x in worlds:
        ref = answer(target(x))
        assert ref=={r['concept'] for r in execute(tuple(target(x)))(bags)}
        masks.append(sum(1<<q for q in ref))
    for i,x in enumerate(worlds):
        for q in range(35):
            calls = []
            def read(key):
                calls.append(key)
                return x[0]
            got = run((None,)+x[1:],[q],read,i,True)
            assert got==[bool(masks[i]>>q&1)]
            assert calls==([i] if (masks[i]^masks[i^512])>>q&1 else [])
    results = {n:np.zeros((10,1024,5)) for n in (1,5,35)}
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        for r in map(json.loads,f):
            s,i,n,q = r['seed']-84201,r['i'],r['n'],r['q']
            assert 0<=s<10 and 0<=i<1024 and not results[n][s,i,0]
            assert len(q)==len(set(q))==(35 if n==1 else n) and 0<=min(q)<=max(q)<35
            requested = sum(1<<j for j in q)
            diff = (masks[i]^masks[i^512])&requested
            calls = diff.bit_count() if n==1 else int(bool(diff))
            sessions = 35 if n==1 else 1
            for a in arms:
                ns,c,m = r[a]
                assert ns>0 and c==(calls if a.endswith('gate') else sessions)
                assert m==masks[i]&requested
            results[n][s,i] = np.array([r[a][0] for a in arms]+[calls])/sessions
    ids = np.random.default_rng(842).integers(10,size=(10000,10))
    out = {}
    for prior in ('mixture','fair'):
        w = np.array([weight(x,prior) for x in worlds])
        out[prior] = {}
        for n,v in results.items():
            assert (v[:,:,:4]>0).all()
            means = (v*w[None,:,None]).sum(1)
            avg = means.mean(0)
            row = dict(ns=dict(zip(arms,avg[:4])),calls=avg[4],
                       pass_range=np.percentile(means,[0,50,100],axis=0).tolist())
            for j,key in [(0,'dict'),(2,'sql')]:
                boot = means[ids,j:j+2].mean(1)
                lo,hi = np.percentile(1-boot[:,1]/boot[:,0],[2.5,97.5])
                row[key] = [1-avg[j+1]/avg[j],lo,hi]
                row[key+'_extra_ns'] = max(0.,(avg[j+1]-avg[j])/(1-avg[4]))
                if (prior,n,key)==('mixture',1,'sql'):
                    out['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
            out[prior][n] = row
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = verify(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
