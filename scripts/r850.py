"""Balanced comparison of three packed evaluators."""
from itertools import permutations
from r849 import (Path,sys,json,grammar,compile_lanes,encode,evaluate,
                  short_loop,tasks,sqlite3,clock,random,subprocess)
from experiments.faustus_minimal.lane_hits import fused

arms = ('merged','fused','lanes')


def merged(x,blob,q,rules):
    return short_loop([b if v is None else v for v,b in zip(x,blob)],q,rules)


def lanes(x,blob,q,rules):
    return evaluate(encode(x)|int.from_bytes(blob,'little'),q,rules)


def run(root):
    inputs = list(tasks(85001))
    start = clock()
    rules = {n:grammar(n) for n in (5,12)}
    ready = clock()
    masks = {n:compile_lanes(rules[n]) for n in rules}
    meta = dict(grammar_ns=ready-start,compile_ns=clock()-ready,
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
    rng = random.Random(850)
    with (root/'runs.jsonl').open('x') as f:
        for key,(seed,i,n,(x,h,q)) in enumerate(inputs):
            visible = [None if j in h else b for j,b in enumerate(x)]
            row = dict(seed=seed,i=i,n=n,task=[x,h,q],trials=[])
            methods = dict(merged=(merged,rules[n]),fused=(fused,rules[n]),lanes=(lanes,masks[n]))
            for order in rng.sample(list(permutations(arms)),6):
                trial = {}
                for a in order:
                    fn,rr = methods[a]
                    start = clock()
                    blob = db.execute('select value from packed where id=?',(key,)).fetchone()[0]
                    out = fn(visible,blob,q,rr)
                    trial[a] = [clock()-start,out]
                row['trials'].append(trial)
            print(json.dumps(row),file=f)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
