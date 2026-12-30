"""Eager factorial control for R865. Identical public byte interface."""
from r865 import Path,sys,json,clock,random,sqlite3,inputs,subprocess
from r860 import edges,grammar,compile_lanes


def packed(db,key):
    return db.execute('select value from packed where id=?',(key,)).fetchone()[0]


def rows(db,key):
    return bytes(v for v, in db.execute(
        'select value from facts where id>=? and id<? order by id',(12*key,12*key+12)))


def adjacency(x,q,ks,base):
    active = set()
    degree = [0]*12
    for pair,b in zip(edges,x):
        if b:
            active.add(pair)
            u,v = pair
            degree[u] += 1
            degree[v] += 1
    out = 0
    for i,(a,b,c) in enumerate(q):
        if ((a,b) in active or (a,c) in active or (b,c) in active or
                ((a==b or b==c) and degree[b]>=ks[b])):
            out |= 1<<i
    return out


def lanes(x,q,ks,base):
    bits = int.from_bytes(bytes(x),'little')
    out = 0
    for i,t in enumerate(q):
        cross,rest = base[t]
        if bits & cross or (bits & rest).bit_count()>=ks[t[1]]:
            out |= 1<<i
    return out


methods = ((rows,adjacency),(packed,adjacency),(rows,lanes),(packed,lanes))


def source(data):
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table facts(id integer primary key,value integer)')
    db.executemany('insert into facts values(?,?)',
                   ((12*j+u,k) for j,(_,_,_,(ks,_,_,_)) in enumerate(data) for u,k in enumerate(ks)))
    db.commit()
    ready = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((j,bytes(t[0])) for j,(_,_,_,t) in enumerate(data)))
    db.commit()
    return db,dict(rows_ns=ready-start,packed_ns=clock()-ready)


def run(root):
    data = [(s,f,i,t) for s in range(866001,866065) for f in range(2)
            for i,t in enumerate(inputs(s,f))]
    db,meta = source(data)
    start = clock()
    base = compile_lanes(grammar(12))
    meta.update(compile_ns=clock()-start,sqlite=sqlite3.sqlite_version,python=sys.version,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta))
    rng = random.Random(866)
    with (root/'runs.jsonl').open('x') as dest:
        for key,(s,f,i,(gold,z,x,q)) in enumerate(data):
            order = rng.sample(range(4),4)
            row = dict(seed=s,f=f,i=i,trials=[])
            for j in range(4):
                trial = {}
                for a in order[j:]+order[:j]:
                    fetch,answer = methods[a]
                    start = clock()
                    ks = fetch(db,key)
                    mask = answer(x,q,ks,base)
                    elapsed = clock()-start
                    assert ks==bytes(gold)
                    trial[a] = [elapsed,mask]
                row['trials'].append(trial)
            print(json.dumps(row),file=dest)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
