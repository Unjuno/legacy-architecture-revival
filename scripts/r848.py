"""Trace-free packed sessions."""
from r847 import tasks,grammar,sqlite3,clock,subprocess,json,random,Path,sys,bounded
from check_r846 import answer,np


def session(a,x,q,rules,db,key):
    sql = 'select value from packed where id=?'
    if a=='all':
        blob = db.execute(sql,(key,)).fetchone()[0]
        y = [b if v is None else v for v,b in zip(x,blob)]
        out = 0
        for j,t in enumerate(q):
            cross,rest = rules[t]
            if any(y[i] for i in cross) or sum(y[i] for i in rest)>=2:
                out |= 1<<j
        return out
    blob = None

    def read(i):
        nonlocal blob
        if blob is None:
            blob = db.execute(sql,(key,)).fetchone()[0]
        return blob[i]
    return bounded(x,q,read,rules)


def run(root):
    inputs = list(tasks(84801))
    rules = {n:grammar(n) for n in (5,12)}
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((i,bytes(b if j in h else 0 for j,b in enumerate(x)))
                    for i,(_,_,_,(x,h,q)) in enumerate(inputs)))
    db.commit()
    meta = dict(packed_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rng = random.Random(848)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,i,n,(x,h,q)) in enumerate(inputs):
            visible = [None if j in h else b for j,b in enumerate(x)]
            row = dict(seed=seed,i=i,n=n,task=[x,h,q],trials=[])
            for _ in range(3):
                trial = {}
                for a in rng.sample(['all','gate'],2):
                    start = clock()
                    out = session(a,visible,q,rules[n],db,key)
                    trial[a] = [clock()-start,out]
                row['trials'].append(trial)
            print(json.dumps(row),file=f)
    db.close()


def check(root):
    data = {5:[],12:[]}
    with (root/'runs.jsonl').open() as f:
        for r,(s,i,n,(x,h,q)) in zip(map(json.loads,f),tasks(84801),strict=True):
            assert [s,i,n,[x,h,list(map(list,q))]]==[r[k] for k in ('seed','i','n','task')]
            ref = answer(n,x,q)
            assert len(r['trials'])==3
            assert all(ns>0 and v==ref for t in r['trials'] for ns,v in t.values())
            data[n].append([np.median([t[a][0] for t in r['trials']]) for a in ('all','gate')])
    ids = np.random.default_rng(848).integers(16,size=(10000,16))
    out = {}
    for n,x in data.items():
        means = np.array(x).reshape(16,32,2).mean(1)
        draws = means[ids].mean(1)
        lo,hi = np.percentile(1-draws[:,1]/draws[:,0],[2.5,97.5])
        a,g = means.mean(0)
        out[n] = dict(mean_ns=[a,g],ns=np.percentile(x,[0,50,100],axis=0).tolist(),
                      saving=[1-g/a,lo,hi])
        if n==5:
            out['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
    with (root/'summary.json').open('x') as f:
        print(json.dumps(out,indent=2),file=f)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)==2:
        run(root)
    check(root)
