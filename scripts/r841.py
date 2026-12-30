"""Invariant slot features for inverse R595 programs."""
from itertools import combinations,product
from r839 import (Path,sys,json,np,sklearn,random,clock,MLPClassifier,execute,
                  bags,subprocess)
arms = ('zero','majority','direct','partial','extra')


def degrees(x,n):
    d = [0]*n
    for (u,v),b in zip(combinations(range(n),2),x,strict=True):
        d[u] += b
        d[v] += b
    return d


def slots(x,n):
    j = x.index(None)
    missing = list(combinations(range(n),2))[j]
    d = degrees([b or 0 for b in x],n)
    p = sum(d)/(2*(len(x)-1))
    return [(0,0,0,p)]+[(1,v,int(i in missing),p) for i,v in enumerate(d)]


def diagonal(x,n,k):
    return tuple(int(v>=k) for v in degrees(x,n))


def fit(seed):
    start = clock()
    rng = random.Random(seed)
    data = []
    for _ in range(2048):
        p = rng.choice((.2,.8))
        x = tuple(int(rng.random()<p) for _ in range(6))
        data.append((x,rng.randrange(6),diagonal(x,4,2)))
    ready = clock()
    k = min(range(5),key=lambda t:sum(diagonal(x,4,t)!=y for x,j,y in data))
    fitted = clock()
    X,Y = [],[]
    for x,j,y in data:
        X.extend(slots(x[:j]+(None,)+x[j+1:],4))
        Y.extend((x[j],)+y)
    expanded = clock()
    model = MLPClassifier((16,),activation='tanh',random_state=seed,
                          learning_rate_init=.01,max_iter=100).fit(X,Y)
    return model,k,[ready-start,fitted-ready,expanded-fitted,clock()-expanded],model.n_iter_


def build(a,x,model,k):
    if a=='extra':
        y = x
    elif a in ('zero','majority'):
        y = (int(a=='majority' and sum(x[1:])>=5),)+x[1:]
    else:
        b = tuple(map(int,model.predict(slots(x,5))))
        y = b[:1]+x[1:]
        if a=='direct':
            return y+b[1:]
    return y+diagonal(y,5,k)


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(84101,84106):
            model,k,cost,it = fit(seed)
            meta['training'].append([seed,k,cost,it])
            rng = random.Random(seed)
            for x in product((0,1),repeat=10):
                masked = (None,)+x[1:]
                row = dict(seed=seed,x=x)
                for a in rng.sample(arms,len(arms)):
                    start = clock()
                    bits = build(a,x if a=='extra' else masked,model,k)
                    made = clock()
                    program = execute(bits)
                    ready = clock()
                    hits = sorted({r['concept'] for r in program(bags)})
                    done = clock()
                    row[a] = [bits,hits,[made-start,ready-made,done-ready]]
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
