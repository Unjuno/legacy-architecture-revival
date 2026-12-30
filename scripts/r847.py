"""Same logical information, alternative physical storage."""
from r846 import (Path,sys,clock,json,sqlite3,subprocess,grammar,random,
                  tasks,bounded,eager)


def session(a,n,x,h,q,rules,db,key):
    trace = []
    blob = None
    base = key*100

    def read(j):
        nonlocal blob
        trace.append(j)
        if a=='scalar':
            return db.execute('select value from facts where id=?',(base+j,)).fetchone()[0]
        if blob is None:
            blob = db.execute('select value from packed where id=?',(key,)).fetchone()[0]
        return blob[j]

    if a=='range':
        y = x.copy()
        for idx,b in db.execute('select id,value from facts where id>=? and id<?',(base,base+100)):
            y[idx-base] = b
            trace.append(idx-base)
        return eager(y,[],q,read,rules,False),trace
    if a=='all':
        return eager(x,h,q,read,rules,False),trace
    return bounded(x,q,read,rules),trace


def run(root):
    inputs = list(tasks(84701))
    rules = {n:grammar(n) for n in (5,12)}
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table facts(id integer primary key,value integer)')
    db.executemany('insert into facts values(?,?)',
                   ((100*i+j,x[j]) for i,(_,_,_,(x,h,q)) in enumerate(inputs) for j in h))
    db.commit()
    ready = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((i,bytes(b if j in h else 0 for j,b in enumerate(x)))
                    for i,(_,_,_,(x,h,q)) in enumerate(inputs)))
    db.commit()
    meta = dict(rows_ns=ready-start,packed_ns=clock()-ready,revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rng = random.Random(847)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,i,n,(x,h,q)) in enumerate(inputs):
            visible = [None if j in h else b for j,b in enumerate(x)]
            row = dict(seed=seed,i=i,n=n,task=[x,h,q],trials=[])
            for _ in range(3):
                trial = {}
                for a in rng.sample(['range','all','gate','scalar'],4):
                    start = clock()
                    out,trace = session(a,n,visible,h,q,rules[n],db,key)
                    trial[a] = [clock()-start,out,trace]
                row['trials'].append(trial)
            print(json.dumps(row),file=f)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
