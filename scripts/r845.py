"""Compile variable-depth read trees over finite collision worlds."""
from r843 import (Path,sys,json,np,random,clock,subprocess,degrees,
                  combinations,combinations_with_replacement)
from functools import lru_cache
import gc

arms = ('fixed','influence','learned','dp')


def task(rng,n,k):
    p = rng.choice((.2,.8))
    x = [int(rng.random()<p) for _ in range(n*(n-1)//2)]
    hidden = rng.sample(range(len(x)),k)
    q = rng.sample(list(combinations_with_replacement(range(n),3)),5)
    return x,hidden,q


def prepare(n,x,h,q):
    pairs = list(combinations(range(n),2))+[(i,i) for i in range(n)]
    requests = [[pairs.index(e) for e in combinations(t,2)] for t in q]
    v,w = [],[]
    for i in range(1<<len(h)):
        y = x.copy()
        for j,pos in enumerate(h):
            y[pos] = (i>>j)&1
        k = sum(y)
        w.append(4**k+4**(len(y)-k))
        bits = y+[int(d>=2) for d in degrees(y,n)]
        v.append(sum(1<<r for r,t in enumerate(requests) if any(bits[j] for j in t)))
    return v,w


def plan(v,w,k,arm,coef=None,examples=None):
    @lru_cache(None)
    def solve(ids,free):
        if all(v[i]==v[ids[0]] for i in ids):
            return 0,v[ids[0]]
        mass = sum(w[i] for i in ids)
        scores = []
        local = []
        for j in free:
            bit = 1<<j
            left = tuple(i for i in ids if not i&bit)
            right = tuple(i+bit for i in left)
            rest = tuple(t for t in free if t!=j)
            if arm=='fixed':
                choice = j,left,right,rest
                break
            if arm=='dp':
                a,l = solve(left,rest)
                b,r = solve(right,rest)
                scores.append((mass+a+b,(j,l,r)))
                if examples is None:
                    continue
            influence = sum(w[i]+w[i+bit] for i in left if v[i]!=v[i+bit])/mass
            if arm=='influence':
                score = -influence
            else:
                settled = sum(sum(w[i] for i in g) for g in (left,right)
                              if all(v[i]==v[g[0]] for i in g))/mass
                diff = sum((w[i]+w[i+bit])*(v[i]^v[i+bit]).bit_count() for i in left)/mass
                f = (influence,settled,diff,influence**2,settled*influence)
                if arm=='dp':
                    local.append((f,a+b))
                    continue
                score = sum(c*x for c,x in zip(coef,f))
            if j==free[0] or score<best:
                best = score
                choice = j,left,right,rest
        if arm=='dp':
            if examples is not None:
                optimum = min(c for _,c in local)
                examples.extend((f,(c-optimum)/mass) for f,c in local)
            return min(scores,key=lambda s:s[0])
        j,left,right,rest = choice
        a,l = solve(left,rest)
        b,r = solve(right,rest)
        return mass+a+b,(j,l,r)
    try:
        return solve(tuple(range(len(v))),tuple(range(k)))
    finally:
        solve.cache_clear()


def fit(seed):
    rng = random.Random(str(seed)+'train')
    start = clock()
    examples = []
    for _ in range(256):
        x,h,q = task(rng,4,4)
        plan(*prepare(4,x,h,q),4,'dp',examples=examples)
    made = clock()
    X,y = zip(*examples)
    coef = np.linalg.lstsq(np.column_stack((np.ones(len(X)),X)),y,rcond=None)[0][1:].tolist()
    return coef,[made-start,clock()-made,len(X)]


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),numpy=np.__version__,training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(84501,84506):
            coef,training = fit(seed)
            meta['training'].append([seed,coef,training])
            rng = random.Random(seed)
            for i in range(64):
                x,h,q = task(rng,5,8)
                for k in rng.sample([4,6,8],3):
                    hidden = h[:k]
                    visible = [None if j in hidden else b for j,b in enumerate(x)]
                    gc.collect(0)
                    start = clock()
                    v,w = prepare(5,visible,hidden,q)
                    row = dict(seed=seed,i=i,x=visible,h=hidden,q=q,prep=clock()-start)
                    for a in rng.sample(arms,4):
                        start = clock()
                        cost,tree = plan(v,w,k,a,coef)
                        row[a] = [cost,tree,clock()-start]
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
