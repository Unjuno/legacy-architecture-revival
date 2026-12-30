"""Independent state-space DP and trace verifier."""
from functools import lru_cache
from r843 import Path,sys,json,np,random,context,arms
from check_r839 import target,answer,triples


def verify(row,arms=arms):
    x,hidden,q = row['task']
    hits,weights = [],[]
    for i in range(8):
        y = x.copy()
        for j,k in enumerate(hidden):
            y[k] = (i>>(2-j))&1
        mask = answer(target(y))
        hits.append(sum(1<<j for j,t in enumerate(q) if triples.index(tuple(t)) in mask))
        weights.append(4**sum(y)+4**(10-sum(y)))

    def split(ids,j,b):
        return tuple(i for i in ids if ((i>>(2-j))&1)==b)

    @lru_cache(None)
    def dp(ids):
        if len({hits[i] for i in ids})==1:
            return 0
        return sum(weights[i] for i in ids)+min(
            dp(left)+dp(right) for j in range(3)
            if (left:=split(ids,j,0)) and (right:=split(ids,j,1)))

    all_ids = tuple(range(8))
    oracle = dp(all_ids)
    result = []
    for a in arms:
        p,out,build,run = row[a]
        assert len(p)==3 and set(p)<=set(range(3)) and p[0] not in p[1:]
        assert len(out)==8 and min(build,run)>0
        if a=='assist':
            assert p[0]==row['direct'][0][0]
        cost = 0
        for i,(hit,count) in enumerate(out):
            assert hit==hits[i]
            ids = all_ids
            root = p[0]
            second = p[1+((i>>(2-root))&1)]
            reads = 0
            for j in (root,second,3-root-second):
                if len({hits[h] for h in ids})==1:
                    break
                ids = split(ids,j,(i>>(2-j))&1)
                reads += 1
            assert count==reads
            cost += weights[i]*reads
        assert cost>=oracle and (a not in ('exact','backward') or cost==oracle)
        result.append(cost/sum(weights))
    return result


def check(root,arms=arms,first=84301):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(rows)==2560
    values = []
    for seed in range(first,first+5):
        rng = random.Random(str(seed)+'test')
        for _ in range(512):
            r = rows[len(values)]
            assert r['seed']==seed and r['task']==json.loads(json.dumps(context(rng,5)))
            values.append(verify(r,arms))
    x = np.array(values).reshape(5,512,len(arms))
    means = x.mean(1)
    boot = means[np.random.default_rng(843).integers(5,size=(10000,5))].mean(1)
    out = {}
    for i,a in enumerate(arms):
        lo,hi = np.percentile(1-boot[:,i]/boot[:,1],[2.5,97.5])
        d = x[:,:,i]-x[:,:,1]
        times = [[r['prepare_ns'],*r[a][2:],r['prepare_ns']+sum(r[a][2:])] for r in rows]
        out[a] = dict(reads=means[:,i].tolist(),mean=means[:,i].mean(),
                      change=[1-means[:,i].mean()/means[:,1].mean(),lo,hi],
                      wins=[int((d<0).sum()),int((d>0).sum()),int((d==0).sum())],
                      ns=np.percentile(times,[0,50,100],axis=0).tolist(),
                      mean_build_ns=np.mean(times,0)[:2].sum())
        if a=='direct':
            out['status'] = 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
