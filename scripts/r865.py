"""Equal accuracy with distinct source capabilities."""
from itertools import permutations
from r864 import Path,sys,json,random,setup,inputs,clock,subprocess,sqlite3,resolve

arms = ('scalar','delayed','bulk')


def session(a,z,x,q,base,db,key):
    blob = None
    calls = 0

    def get():
        return db.execute('select value from packed where id=?',(key,)).fetchone()[0]

    def read(u,d):
        nonlocal blob,calls
        if a=='scalar':
            calls += 1
            return db.execute('select cutoff <= ? from evidence where id=?',(d,12*key+u)).fetchone()[0]
        if blob is None:
            blob = get()
            calls += 1
        return d>=blob[u]

    if a=='bulk':
        thresholds = get()
        bits = int.from_bytes(bytes(x),'little')
        mask = 0
        for j,t in enumerate(q):
            cross,rest = base[t]
            if bits & cross or (bits & rest).bit_count()>=thresholds[t[1]]:
                mask |= 1<<j
        return mask,1
    return resolve(z,x,q,read,'exact',None),calls


def run(root):
    data = [(s,f,i,t) for s in range(865001,865065) for f in range(2)
            for i,t in enumerate(inputs(s,f))]
    start = clock()
    _,base = setup()
    meta = dict(setup_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'))
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table evidence(id integer primary key,cutoff integer)')
    db.executemany('insert into evidence values(?,?)',
                   ((12*j+u,k) for j,(_,_,_,(ks,z,x,q)) in enumerate(data) for u,k in enumerate(ks)))
    db.commit()
    ready = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((j,bytes(t[0])) for j,(_,_,_,t) in enumerate(data)))
    db.commit()
    meta.update(scalar_ns=ready-start,bulk_ns=clock()-ready)
    (root/'meta.json').write_text(json.dumps(meta))
    rng = random.Random(865)
    with (root/'runs.jsonl').open('x') as dest:
        for key,(s,f,i,(_,z,x,q)) in enumerate(data):
            row = dict(seed=s,f=f,i=i,trials=[])
            for order in rng.sample(list(permutations(arms)),6):
                trial = {}
                for a in order:
                    start = clock()
                    mask,count = session(a,z,x,q,base,db,key)
                    trial[a] = [clock()-start,mask,count]
                row['trials'].append(trial)
            print(json.dumps(row),file=dest)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
