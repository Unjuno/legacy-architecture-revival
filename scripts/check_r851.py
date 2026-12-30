"""Check nested inputs and balanced trial counts independently."""
from itertools import combinations_with_replacement
from r851 import Path,sys,json,arms,tasks,permutations,random
from check_r846 import np,answer


def audit(root):
    data = {5:[],35:[],175:[]}
    with (root/'runs.jsonl').open() as f:
        rows = map(json.loads,f)
        for s,i,n,(x,h,_) in tasks(85101):
            if n!=12:
                continue
            triples = list(combinations_with_replacement(range(n),3))
            queries = random.Random(str(s)+'/'+str(i)).sample(triples,175)
            seen = set()
            for _ in range(3):
                r = next(rows)
                size = len(r['task'][2])
                q = queries[:size]
                seen.add(size)
                assert [s,i,n,[x,h,list(map(list,q))]]==[r[k] for k in ('seed','i','n','task')]
                ref = answer(n,x,q)
                assert sorted(map(tuple,r['trials']))==sorted(permutations(arms))
                assert all(ns>0 and v==ref for t in r['trials'] for ns,v in t.values())
                data[size].append([np.median([t[a][0] for t in r['trials']]) for a in arms]+[r['encode_ns']])
            assert seen==set(data)
        assert next(rows,None) is None
    ids = np.random.default_rng(851).integers(16,size=(10000,16))
    result = {}
    for n,x in data.items():
        m = np.array(x).reshape(16,32,4).mean(1)
        avg = m.mean(0)
        boot = m[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for i in (0,2):
            rec[arms[i]] = [1-avg[i]/avg[1],*np.percentile(1-boot[:,i]/boot[:,1],[2.5,97.5])]
        result[n] = rec
    _,lo,hi = result[175]['lanes']
    result['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
