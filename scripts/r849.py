"""Compare byte lanes with list execution using identical source rows."""
from r848 import Path,sys,clock,json,sqlite3,subprocess,grammar,random,tasks,session
from experiments.faustus_minimal.lane_hits import compile_lanes,encode,evaluate,short_loop

arms = ('all','gate','loop','convert','reuse')


def dispatch(a,x,q,rules,db,key):
    if a in ('all','gate'):
        return session(a,x,q,rules,db,key)
    blob = db.execute('select value from packed where id=?',(key,)).fetchone()[0]
    if a=='loop':
        return short_loop([b if v is None else v for v,b in zip(x,blob)],q,rules)
    visible = encode(x) if a=='convert' else x
    return evaluate(visible | int.from_bytes(blob,'little'),q,rules)


def run(root):
    inputs = list(tasks(84901))
    start = clock()
    rules = {n:grammar(n) for n in (5,12)}
    built = clock()
    lanes = {n:compile_lanes(rules[n]) for n in rules}
    meta = dict(grammar_ns=built-start,compile_ns=clock()-built,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    db = sqlite3.connect(':memory:')
    start = clock()
    db.execute('create table packed(id integer primary key,value blob)')
    db.executemany('insert into packed values(?,?)',
                   ((i,bytes(b if j in h else 0 for j,b in enumerate(x)))
                    for i,(_,_,_,(x,h,q)) in enumerate(inputs)))
    db.commit()
    meta['packed_ns'] = clock()-start
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rng = random.Random(849)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,i,n,(x,h,q)) in enumerate(inputs):
            visible = [None if j in h else b for j,b in enumerate(x)]
            start = clock()
            ready = encode(visible)
            row = dict(encode_ns=clock()-start,seed=seed,i=i,n=n,task=[x,h,q],trials=[])
            for _ in range(5):
                trial = {}
                for a in rng.sample(arms,len(arms)):
                    xx = ready if a=='reuse' else visible
                    rr = lanes[n] if a in ('convert','reuse') else rules[n]
                    start = clock()
                    out = dispatch(a,xx,q,rr,db,key)
                    trial[a] = [clock()-start,out]
                row['trials'].append(trial)
            print(json.dumps(row),file=f)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
