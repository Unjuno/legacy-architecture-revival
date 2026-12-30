"""Audit all orderings and independent hit parity."""
from r850 import Path,sys,json,arms,tasks,permutations,grammar,fused
from check_r849 import np,answer,exhaustive,combinations_with_replacement,product


def audit(root):
    exhaustive()
    q = list(combinations_with_replacement(range(5),3))
    rules = grammar(5)
    for x in product((0,1),repeat=10):
        for start in (0,1):
            visible = [b if i%2==start else None for i,b in enumerate(x)]
            blob = bytes(b if i%2!=start else 0 for i,b in enumerate(x))
            assert fused(visible,blob,q,rules)==answer(5,x,q)
    data = {5:[],12:[]}
    with (root/'runs.jsonl').open() as f:
        for r,(s,i,n,(x,h,q)) in zip(map(json.loads,f),tasks(85001),strict=True):
            assert [s,i,n,[x,h,list(map(list,q))]]==[r[k] for k in ('seed','i','n','task')]
            ref = answer(n,x,q)
            assert sorted(map(tuple,r['trials']))==sorted(permutations(arms))
            assert all(ns>0 and v==ref for t in r['trials'] for ns,v in t.values())
            data[n].append([np.median([t[a][0] for t in r['trials']]) for a in arms])
    ids = np.random.default_rng(850).integers(16,size=(10000,16))
    result = {}
    for n,x in data.items():
        m = np.array(x).reshape(16,32,3).mean(1)
        avg = m.mean(0)
        boot = m[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i,a in enumerate(arms[:2]):
            rec[a] = [1-avg[2]/avg[i],*np.percentile(1-boot[:,2]/boot[:,i],[2.5,97.5])]
        result[n] = rec
    tests = [result[12][a] for a in arms[:2]]
    result['status'] = ('PASS' if min(c[1] for c in tests)>=.1 else
                        'FAIL' if min(c[2] for c in tests)<.1 else 'UNCERTAIN')
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
