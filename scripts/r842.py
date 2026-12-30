"""Paired local evidence sessions."""
from r841 import Path,sys,clock,random,json,product,subprocess
from experiments.faustus_minimal.selective import run
import sqlite3
import gc

arms = ('dict_all','dict_gate','sql_all','sql_gate')


def requests(rng,n):
    order = rng.sample(range(35),35)
    return [[q] for q in order] if n==1 else [order[:n]]


def measure(root):
    worlds = list(product((0,1),repeat=10))
    keys = random.Random(842).sample(range(10**8),1024)
    start = clock()
    data = {k:x[0] for k,x in zip(keys,worlds)}
    built = clock()
    db = sqlite3.connect(':memory:')
    db.execute('create table facts(id integer primary key, value integer)')
    db.executemany('insert into facts values(?,?)',data.items())
    db.commit()
    meta = dict(dict_ns=built-start,sql_from_dict_ns=clock()-built,
                python=sys.version,sqlite=sqlite3.sqlite_version,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    def read(k):
        nonlocal calls
        calls += 1
        if sql:
            return db.execute('select value from facts where id=?',(k,)).fetchone()[0]
        return data[k]
    gc.disable()
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(84201,84211):
            rng = random.Random(seed)
            for i in rng.sample(range(1024),1024):
                x = (None,)+worlds[i][1:]
                for n in rng.sample([1,5,35],3):
                    batches = requests(rng,n)
                    row = dict(seed=seed,i=i,n=n,q=sum(batches,[]))
                    for a in rng.sample(arms,4):
                        sql,gate = a.startswith('sql'),a.endswith('gate')
                        calls = 0
                        start = clock()
                        answers = [run(x,b,read,keys[i],gate) for b in batches]
                        elapsed = clock()-start
                        mask = sum(1<<q for q,v in zip(row['q'],sum(answers,[])) if v)
                        row[a] = [elapsed,calls,mask]
                    print(json.dumps(row),file=f)
    db.close()


if __name__=='__main__':
    measure(Path(sys.argv[1]))
