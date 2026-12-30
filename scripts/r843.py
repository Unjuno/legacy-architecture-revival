"""Generate adaptive three-slot read programs from posterior worlds."""
from itertools import combinations,combinations_with_replacement,product
from sklearn.tree import DecisionTreeRegressor
from r841 import Path,sys,json,np,random,clock,subprocess,sklearn,degrees

worlds = list(product(range(2),repeat=3))
policies = [(i,j,k) for i,j,k in product(range(3),repeat=3) if i!=j and i!=k]
arms = ('fixed','greedy','direct','assist','exact')


def context(rng,n):
    p = rng.choice((.2,.8))
    length = n*(n-1)//2
    hidden = rng.sample(range(length),3)
    x = [None if i in hidden else int(rng.random()<p) for i in range(length)]
    q = rng.sample(list(combinations_with_replacement(range(n),3)),5)
    return x,hidden,q


def prepare(n,x,hidden,q):
    pairs = list(combinations(range(n),2))+[(u,u) for u in range(n)]
    queries = [[pairs.index(e) for e in combinations(t,2)] for t in q]
    values,weights = [],[]
    for w in worlds:
        y = x.copy()
        for j,b in zip(hidden,w):
            y[j] = b
        k = sum(y)
        weights.append(4**k+4**(len(y)-k))
        bits = y+[int(v>=2) for v in degrees(y,n)]
        values.append(sum(1<<i for i,t in enumerate(queries) if any(bits[j] for j in t)))
    features = [sum(b or 0 for b in x),len(x)-3]+[values.index(v) for v in values]
    return values,weights,features


def compile_policy(policy,values):
    def node(ids,order):
        if len({values[i] for i in ids})==1:
            return values[ids[0]]
        j = order[0]
        def branch(b):
            rest = ([policy[1+b],3-j-policy[1+b]] if len(order)==3 else order[1:])
            return node([i for i in ids if worlds[i][j]==b],rest)
        return j,branch(0),branch(1)
    return node(range(8),[policy[0],None,None])


def evaluate(tree):
    results = []
    for w in worlds:
        node,count = tree,0
        while isinstance(node,tuple):
            node = node[1+w[node[0]]]
            count += 1
        results.append((node,count))
    return results


def costs(v,w):
    return [sum(b*c for b,(_,c) in zip(w,evaluate(compile_policy(p,v))))/sum(w)
            for p in policies]


def greedy(v,w,root=None):
    def select(ids,allowed):
        def score(j):
            groups = [[i for i in ids if worlds[i][j]==b] for b in (0,1)]
            return sum(sum(w[i] for i in g) for g in groups if len({v[i] for i in g})>1)
        return min(allowed,key=score)
    r = select(range(8),range(3)) if root is None else root
    return (r,*(select([i for i in range(8) if worlds[i][r]==b],
                       [j for j in range(3) if j!=r]) for b in (0,1)))


def choose(a,v,w,z,model):
    if a=='fixed':
        return policies[0]
    if a=='greedy':
        return greedy(v,w)
    if a=='exact':
        return policies[int(np.argmin(costs(v,w)))]
    p = policies[int(np.argmin(model.predict([z])[0]))]
    return p if a=='direct' else greedy(v,w,p[0])


def run(root,planner=None):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in (range(84301,84306) if planner is None else range(84401,84406)):
            insert = random.Random(str(seed)+"insert")
            train = random.Random(str(seed)+'train')
            test = random.Random(str(seed)+'test')
            order = random.Random(seed)
            X,Y = [],[]
            start = clock()
            for _ in range(2048):
                v,w,z = prepare(4,*context(train,4))
                X.append(z)
                Y.append(costs(v,w))
            ready = clock()
            model = DecisionTreeRegressor(random_state=seed).fit(X,Y)
            meta['training'].append([seed,ready-start,clock()-ready,model.tree_.node_count])
            for _ in range(512):
                task = context(test,5)
                start = clock()
                v,w,z = prepare(5,*task)
                row = dict(seed=seed,task=task,prepare_ns=clock()-start)
                sequence = order.sample(arms,len(arms))
                if planner is not None:
                    sequence.insert(insert.randrange(6),"backward")
                for a in sequence:
                    start = clock()
                    p = planner(v,w) if a=="backward" else choose(a,v,w,z,model)
                    assert p in policies
                    tree = compile_policy(p,v)
                    built = clock()
                    out = evaluate(tree)
                    row[a] = [p,out,built-start,clock()-built]
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
