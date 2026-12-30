"""Single-session acquisition and execution, without reusing answers."""
from r845 import Path,sys,json,task,random,clock,prepare,plan,subprocess
from experiments.faustus_minimal.online_hits import grammar,bounded,eager
import sqlite3


def execute(a,n,x,h,q,read,rules):
    if a=='gate':
        return bounded(x,q,read,rules)
    if a=='influence':
        _,node = plan(*prepare(n,x,h,q),len(h),'influence')
        while isinstance(node,tuple):
            node = node[1+read(h[node[0]])]
        return node
    return eager(x,h,q,read,rules,a=='support')


def tasks(first=84601):
    for seed in range(first,first+16):
        rng = random.Random(seed)
        for i in range(32):
            for n,k in [(5,8),(12,48)]:
                yield seed,i,n,task(rng,n,k)


def run(root):
    start = clock()
    rules = {n:grammar(n) for n in (5,12)}
    meta = dict(grammar_ns=clock()-start,sqlite=sqlite3.sqlite_version,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    inputs = list(tasks())
    start = clock()
    data = {100*i+j:x[j] for i,(_,_,_,(x,h,q)) in enumerate(inputs) for j in h}
    ready = clock()
    db = sqlite3.connect(':memory:')
    db.execute('create table facts(id integer primary key, value integer)')
    db.executemany('insert into facts values(?,?)',data.items())
    db.commit()
    meta.update(dict_ns=ready-start,sql_ns=clock()-ready)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rng = random.Random(846)

    def read(j):
        trace.append(j)
        if backend=='sql':
            return db.execute('select value from facts where id=?',(base+j,)).fetchone()[0]
        return data[base+j]

    with (root/'runs.jsonl').open('x') as f:
        for idx,(seed,i,n,(x,h,q)) in enumerate(inputs):
            base = 100*idx
            visible = [None if j in h else b for j,b in enumerate(x)]
            arms = ['gate','all','support']+(['influence'] if n==5 else [])
            row = dict(seed=seed,i=i,n=n,task=[x,h,q],trials=[])
            for _ in range(3):
                trial = {}
                for backend,a in rng.sample([(b,a) for b in ('dict','sql') for a in arms],2*len(arms)):
                    trace = []
                    start = clock()
                    out = execute(a,n,visible,h,q,read,rules[n])
                    trial[backend+'_'+a] = [clock()-start,out,trace]
                row['trials'].append(trial)
            print(json.dumps(row),file=f)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
