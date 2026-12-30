"""Verify every policy path and recompute the optimum by output cofactoring."""
from functools import lru_cache
from r845 import Path,sys,json,np,random,arms,task
from check_r839 import answer,target,triples
import gzip


def optimum(outputs,ones,visible):
    @lru_cache(None)
    def visit(y,d,b):
        if y.count(y[0])==len(y):
            return 0
        mass = (4**b+4**(d-b))*5**(10-d)
        best = float('inf')
        for j in range(10-d):
            step = 1<<j
            chunks = [y[i:i+step] for i in range(0,len(y),step)]
            cost = visit(b''.join(chunks[::2]),d+1,b)+visit(b''.join(chunks[1::2]),d+1,b+1)
            best = min(best,cost)
        return mass+best
    result = visit(bytes(outputs),visible,ones)
    visit.cache_clear()
    return result


def verify(r):
    k = len(r['h'])
    qs = [triples.index(tuple(t)) for t in r['q']]
    outputs = []
    costs = dict.fromkeys(arms,0)
    total = 0
    for i in range(1<<k):
        x = r['x'].copy()
        for j,pos in enumerate(r['h']):
            x[pos] = (i>>j)&1
        hits = answer(target(x))
        mask = sum(1<<j for j,t in enumerate(qs) if t in hits)
        outputs.append(mask)
        w = 4**sum(x)+4**(10-sum(x))
        total += w
        for a in arms:
            node = r[a][1]
            used = set()
            while type(node)==list:
                j,l,h = node
                assert type(j)==int and 0<=j<k and j not in used
                used.add(j)
                node = h if i>>j&1 else l
            assert type(node)==int and node==mask
            costs[a] += w*len(used)
    assert costs['dp']==optimum(outputs,sum(b or 0 for b in r['x']),10-k)==min(costs.values())
    assert all(costs[a]==r[a][0] for a in arms)
    return [[costs[a]/total,r['prep']+r[a][2]] for a in arms]


def check(root):
    path = root/'runs.jsonl'
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as f:
        rows = list(map(json.loads,f))
    assert len(rows)==960
    data = {k:[] for k in (4,6,8)}
    records = iter(rows)
    for seed in range(84501,84506):
        rng = random.Random(seed)
        for i in range(64):
            x,h,q = task(rng,5,8)
            for k in rng.sample([4,6,8],3):
                r = next(records)
                assert [seed,i,h[:k],[None if j in h[:k] else b for j,b in enumerate(x)],
                        list(map(list,q))]==[r[t] for t in ('seed','i','h','x','q')]
                rng.sample(arms,4)
                data[k].append(verify(r))
    out = {}
    ids = np.random.default_rng(845).integers(5,size=(10000,5))
    for k,values in data.items():
        x = np.array(values)
        boot = x.reshape(5,64,4,2).mean(1)[ids].mean(1)
        rec = dict(means=dict(zip(arms,x.mean(0).tolist())),
                   ns=np.percentile(x[:,:,1],[0,50,100],axis=0).tolist())
        for j in (1,3):
            quality = np.percentile(boot[:,2,0]/boot[:,j,0],[2.5,97.5])
            speed = np.percentile(boot[:,j,1]/boot[:,2,1],[2.5,97.5])
            status = ('PASS' if quality[1]<=1.01 and speed[0]>=2 else
                      'FAIL' if quality[0]>1.01 or speed[1]<2 else 'UNCERTAIN')
            rec[arms[j]] = [quality.tolist(),speed.tolist(),status]
        out[k] = rec
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
