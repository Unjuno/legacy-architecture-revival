"""Frozen policy and finite remaining-use ablations."""
from r877 import (Path,sys,json,clock,random,panel,posterior,dataset,
                  execute,schedule,rates,subprocess)

arms = ('retire','given_wait','wait','frozen','given')


def run(root):
    start = clock()
    source = json.loads((Path('results/r877/meta.json')).read_text())
    frozen = source['training'][0][3]['cost']
    tables = dict.fromkeys(("given","frozen"),bytes.fromhex(frozen))
    meta = dict(load_ns=clock()-start,frozen=frozen,python=sys.version,
                revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    rng = random.Random(881)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(881001,881065):
            p,offline,first,data = panel(s,48)
            meta['training'].append([s,offline])
            for rate in rng.sample(rates,3):
                jobs = dataset(s,rate,first,data)
                start = clock()
                tables['flags'] = [False]+[
                    sum(old[i]!=new[i] for i in schedule['spaced'][0])<=2
                    for (_,old),(_,new) in zip(jobs,jobs[1:])]
                prep_ns = clock()-start
                order = rng.sample(arms,5)
                row = dict(prep_ns=prep_ns,seed=s,rate=rate,p=p,trials=[])
                for j in range(5):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        ks = posterior(data[0][0][1],p)
                        trace,out = execute(a,ks,jobs,tables,True)
                        trial[a] = [clock()-start,trace,out]
                    row['trials'].append(trial)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
