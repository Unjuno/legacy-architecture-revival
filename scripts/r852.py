"""Learn thresholds offline from sparse self-collision evidence."""
from itertools import product
from sklearn.neural_network import MLPRegressor
from r851 import Path,sys,json,grammar,compile_lanes,sqlite3,clock,random,subprocess
from r845 import task,np
import sklearn
from experiments.faustus_minimal.threshold_hits import bind,fused,lanes

arms = ('fixed','mid','direct','project','gold')
backends = dict(fused=fused,lanes=lanes)


def probes(rng,n):
    ks = [rng.randint(1,6) for _ in range(n)]
    rows = []
    for k in ks:
        row = [0]*5
        for d in rng.sample(range(1,6),3):
            row[d-1] = 1 if d>=k else -1
        rows.append(row)
    return ks,rows


def fit(seed):
    start = clock()
    rng = random.Random(str(seed)+'train')
    X,Y = [],[]
    for _ in range(1024):
        ks,z = probes(rng,7)
        X.extend(z)
        Y.extend(ks)
    ready = clock()
    model = MLPRegressor(hidden_layer_sizes=(16,),activation='tanh',random_state=seed,
                         learning_rate_init=.01,max_iter=150).fit(X,Y)
    return model,[seed,ready-start,clock()-ready,model.n_iter_]


def inputs():
    for seed in range(85201,85206):
        rng = random.Random(seed)
        universe = sorted(grammar(12))
        for i in range(128):
            ks,z = probes(rng,12)
            x,h,_ = task(rng,12,48)
            yield seed,i,ks,z,x,h,rng.sample(universe,175)


def acquire(a,z,model,gold=None):
    if a=='fixed':
        return [2]*len(z)
    if a=='gold':
        return gold
    if a!='mid':
        pred = np.clip(np.rint(model.predict(z)),1,6).astype(int).tolist()
        if a=='direct':
            return pred
    result = []
    for i,row in enumerate(z):
        low = 1+max((d for d,b in enumerate(row,1) if b<0),default=0)
        high = min((d for d,b in enumerate(row,1) if b>0),default=6)
        result.append((low+high)//2 if a=='mid' else min(high,max(low,pred[i])))
    return result


def run(root):
    data = list(inputs())
    start = clock()
    base = grammar(12)
    ready = clock()
    tables = dict(fused=base,lanes=compile_lanes(base))
    meta = dict(grammar_ns=ready-start,lanes_ns=clock()-ready,training=[],
                versions=[sys.version,np.__version__,sklearn.__version__,sqlite3.sqlite_version],
                revision=subprocess.getoutput('git rev-parse HEAD'))
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((key,bytes(v if j in h else 0 for j,v in enumerate(x)))
                    for key,(_,_,_,_,x,h,_) in enumerate(data)))
    db.commit()
    meta['source_ns'] = clock()-start
    rng = random.Random(852)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,i,ks,z,x,h,q) in enumerate(data):
            if not i:
                model,stats = fit(seed)
                meta['training'].append(stats)
            visible = [None if j in h else v for j,v in enumerate(x)]
            row = dict(seed=seed,i=i,gold_rules=ks,observations=z,x=x,h=h,q=q)
            plans = {}
            for a in rng.sample(arms,len(arms)):
                start = clock()
                rules = acquire(a,z,model,ks if a=='gold' else None)
                row[a] = dict(rules=rules,acquire_ns=clock()-start)
                for b in rng.sample(list(backends),2):
                    start = clock()
                    plans[a,b] = bind(tables[b],rules,12)
                    row[a][b] = dict(bind_ns=clock()-start,ns=[])
            for _ in range(3):
                for a,b in rng.sample(list(product(arms,backends)),10):
                    fn,program = backends[b],plans[a,b]
                    start = clock()
                    blob = db.execute('select value from packed where id=?',(key,)).fetchone()[0]
                    mask = fn(visible,blob,q,program)
                    elapsed = clock()-start
                    rec = row[a][b]
                    assert rec.setdefault('mask',mask)==mask
                    rec['ns'].append(elapsed)
            print(json.dumps(row),file=f)
    db.close()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
