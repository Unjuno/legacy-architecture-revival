"""Recurring templates. Compile within each timed panel."""
from itertools import permutations
from r866 import (Path,sys,json,clock,random,inputs,subprocess,grammar,compile_lanes,
                  adjacency,lanes,packed,source)
from experiments.faustus_minimal.output_masks import compile_bank,evaluate

methods = (adjacency,lanes,evaluate)


def run(root):
    data = [(s,f,i,t) for s in range(867001,867065) for f in range(2)
            for i,t in enumerate(inputs(s,f))]
    db,meta = source(data)
    base = compile_lanes(grammar(12))
    meta.update(revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta))
    rng = random.Random(867)
    with (root/'runs.jsonl').open('x') as dest:
        for start in range(0,len(data),16):
            s,f,_,(_,_,_,q) = data[start]
            jobs = [(j,data[j][3][2]) for j in range(start,start+16)]
            row = dict(seed=s,f=f,q=q,trials=[])
            for order in rng.sample(list(permutations(range(3))),6):
                trial = {}
                for a in order:
                    fn = methods[a]
                    results,times = [],[]
                    begin = clock()
                    program = compile_bank(q) if a==2 else base
                    times.append(clock()-begin)
                    for j,x in jobs:
                        results.append(fn(x,q,packed(db,j),program))
                        if len(results) in (1,4,8,16):
                            times.append(clock()-begin)
                    trial[a] = times,results
                    del program
                row['trials'].append(trial)
            print(json.dumps(row),file=dest)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
