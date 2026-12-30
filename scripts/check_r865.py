"""Direct set semantics and independent feasible answers."""
from r865 import Path,sys,json,inputs,arms,permutations
from check_r856 import gzip,np,combinations


def audit(root):
    data = []
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(865001,865065):
            for f in range(2):
                for i,(ks,z,x,q) in enumerate(inputs(s,f)):
                    row = json.loads(next(file))
                    assert (row['seed'],row['f'],row['i'])==(s,f,i)
                    trials = row['trials']
                    assert sorted(map(tuple,trials))==sorted(permutations(arms))
                    edges = {e for e,v in zip(combinations(range(12),2),x) if v}
                    deg = [sum(u in e for e in edges) for u in range(12)]
                    uncertain = set()
                    gold = 0
                    for j,t in enumerate(q):
                        if any(e in edges for e in combinations(t,2)):
                            gold |= 1<<j
                        elif len(set(t))<3:
                            u = t[1]
                            options = {deg[u]>=k for k in range(1,7) if all(
                                not b or (d>=k)==(b>0) for d,b in enumerate(z[u],1))}
                            if len(options)>1:
                                uncertain.add(u)
                            if deg[u]>=ks[u]:
                                gold |= 1<<j
                    calls = [len(uncertain),int(bool(uncertain)),1]
                    for t in trials:
                        for a,c in zip(arms,calls):
                            assert t[a][0]>0 and t[a][1:]==[gold,c]
                    data.append([np.median([t[a][0] for t in trials]) for a in arms]+calls)
        assert next(file,None) is None
    x = np.array(data)
    avg = x.mean(0)
    blocks = x.reshape(64,32,6).mean(1)
    boot = blocks[np.random.default_rng(865).integers(64,size=(10000,64))].mean(1)
    lo,hi = np.percentile(1-boot[:,0]/boot[:,2],[2.5,97.5])
    return dict(mean=avg.tolist(),ns=np.percentile(x[:,:3],[0,50,100],axis=0).tolist(),
                saving=[1-avg[0]/avg[2],lo,hi],status='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
