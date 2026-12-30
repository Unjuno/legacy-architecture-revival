"""Exhaustive Boolean parity and paired session audit."""
from itertools import combinations_with_replacement,product
from r849 import (arms,Path,sys,json,grammar,compile_lanes,encode,evaluate,
                  short_loop,tasks)
from check_r846 import np,answer


def exhaustive():
    rules = grammar(5)
    lanes = compile_lanes(rules)
    q = list(combinations_with_replacement(range(5),3))
    for x in product((0,1),repeat=10):
        expected = answer(5,x,q)
        assert short_loop(x,q,rules)==expected==evaluate(encode(x),q,lanes)


def audit(root):
    exhaustive()
    data = {5:[],12:[]}
    with (root/'runs.jsonl').open() as f:
        for row,(s,i,n,(x,h,q)) in zip(map(json.loads,f),tasks(84901),strict=True):
            assert [s,i,n,[x,h,list(map(list,q))]]==[row[k] for k in ('seed','i','n','task')]
            ref = answer(n,x,q)
            assert len(row['trials'])==5
            for t in row['trials']:
                assert set(t)==set(arms) and all(ns>0 and v==ref for ns,v in t.values())
            data[n].append([np.median([t[a][0] for t in row['trials']]) for a in arms]
                           +[row['encode_ns']])
    out = {}
    ids = np.random.default_rng(849).integers(16,size=(10000,16))
    for n,x in data.items():
        m = np.array(x).reshape(16,32,6).mean(1)
        avg = m.mean(0)
        boot = m[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist())
        for j in (3,4):
            rec[arms[j]] = {a:[1-avg[j]/avg[i],*np.percentile(1-boot[:,j]/boot[:,i],[2.5,97.5])]
                            for i,a in enumerate(arms[:3])}
        out[n] = rec
    tests = list(out[5]['convert'].values())
    out['status'] = ('PASS' if min(c[1] for c in tests)>=.1 else
                     'FAIL' if min(c[2] for c in tests)<.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(audit(root),indent=2),file=f)
