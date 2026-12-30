"""Inverse generation under a shared, unobserved task cutoff."""
from itertools import combinations
from math import sqrt
from r852 import (Path,sys,json,random,clock,sqlite3,subprocess,grammar,compile_lanes,
                  task,np,sklearn,MLPRegressor,acquire,bind,lanes)

arms = ('mid','fit','direct','project','shuffle','known','gold')


def sample(rng,n,p):
    latent = rng.randint(1,6)
    ks = [latent if rng.random()<p else rng.randint(1,6) for _ in range(n)]
    z = []
    for k in ks:
        row = [0]*5
        for d in rng.sample(range(1,6),3):
            row[d-1] = 1 if d>=k else -1
        z.append(row)
    return ks,z


def inputs(first=85401,count=5):
    universe = sorted(grammar(12))
    for seed in range(first,first+count):
        rng = random.Random(seed)
        for p in (.8,0):
            for i in range(128):
                ks,z = sample(rng,12,p)
                _,other = sample(rng,12,p)
                x,h,_ = task(rng,12,48)
                yield seed,p,i,ks,z,other,x,h,rng.sample(universe,175)


def features(z,context):
    pooled = [sum(col)/len(context) for col in zip(*context)]
    return [row+pooled for row in z]


def train(seed):
    rng = random.Random(str(seed)+'train')
    start = clock()
    data = [sample(rng,7,.8) for _ in range(1024)]
    generated = clock()
    same = sum(a==b for ks,_ in data for a,b in combinations(ks,2))
    p = sqrt(max(0,(6*same/(21*len(data))-1)/5))
    fitted = clock()
    X,Y = [],[]
    for ks,z in data:
        X.extend(features(z,z))
        Y.extend(ks)
    model = MLPRegressor(hidden_layer_sizes=(16,),activation='tanh',random_state=seed,
                         learning_rate_init=.01,max_iter=150).fit(X,Y)
    return model,p,[seed,p,generated-start,fitted-generated,clock()-fitted,model.n_iter_]


def posterior(z,p):
    # Unnormalized latent likelihoods. Within an interval the shared
    # component adds mass only at the candidate equal to the latent type.
    noise = (1-p)/6
    feasible = [[k for k in range(1,7) if all(not b or (d>=k)==(b>0)
                 for d,b in enumerate(row,1))] for row in z]
    weights = [1.]*6
    for ks in feasible:
        for i in range(6):
            weights[i] *= len(ks)*noise+p*(i+1 in ks)
    result = []
    for ks in feasible:
        other = [w/(len(ks)*noise+p*(i+1 in ks)) for i,w in enumerate(weights)]
        mass = sum(other)*noise
        acc = 0.
        for k in ks:
            acc += mass+p*other[k-1]
            if 2*acc >= sum(weights)*(1-1e-12):
                result.append(k)
                break
    return result


def predict(a,z,model,p,other=None):
    if a=='mid':
        return acquire(a,z,None)
    if a in ('fit','known'):
        return posterior(z,p)
    pred = np.clip(np.rint(model.predict(features(z,other if a=='shuffle' else z))),1,6).astype(int).tolist()
    if a=='project':
        for i,row in enumerate(z):
            for d,b in enumerate(row,1):
                if b:
                    pred[i] = min(pred[i],d) if b>0 else max(pred[i],d+1)
    return pred


def run(root):
    data = list(inputs())
    start = clock()
    base = compile_lanes(grammar(12))
    meta = dict(grammar_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__,sqlite3.sqlite_version],training=[])
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((j,bytes(v if i in h else 0 for i,v in enumerate(x)))
                    for j,(_,_,_,_,_,_,x,h,_) in enumerate(data)))
    db.commit()
    meta['source_ns'] = clock()-start
    rng = random.Random(854)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,p,i,ks,z,other,x,h,q) in enumerate(data):
            if i==0 and p:
                model,est,record = train(seed)
                meta['training'].append(record)
            visible = [None if j in h else b for j,b in enumerate(x)]
            row = dict(seed=seed,p=p,i=i,ks=ks,z=z,other=other,x=x,h=h,q=q)
            plans = {}
            for a in rng.sample(arms,len(arms)):
                start = clock()
                rules = ks if a=='gold' else predict(a,z,model,p if a=='known' else est,
                                                    other if a=='shuffle' else None)
                made = clock()
                plans[a] = bind(base,rules,12)
                row[a] = dict(rules=rules,build=[made-start,clock()-made],ns=[])
            for _ in range(3):
                for a in rng.sample(arms,len(arms)):
                    start = clock()
                    blob = db.execute('select value from packed where id=?',(key,)).fetchone()[0]
                    mask = lanes(visible,blob,q,plans[a])
                    elapsed = clock()-start
                    assert row[a].setdefault('mask',mask)==mask
                    row[a]['ns'].append(elapsed)
            print(json.dumps(row),file=f)
    db.close()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
