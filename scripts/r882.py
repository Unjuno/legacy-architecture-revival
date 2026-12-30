"""Frozen policy and finite remaining-use ablations."""
from r877 import (Path,sys,json,clock,random,panel,posterior,dataset,
                  execute,tail,rates,subprocess)

arms = ('retire','wait','frozen','route_wait','route_frozen')


def stable(log):
    total = stays = 0
    for i in range(1,len(log)):
        if log[i-1]==4:
            total += 1
            stays += log[i]==4
    return total>=8 and 5*stays>=4*total


def run(root):
    start = clock()
    source = json.loads((Path('results/r877/meta.json')).read_text())
    frozen = source['training'][0][3]['cost']
    tables = dict(frozen=bytes.fromhex(frozen))
    meta = dict(load_ns=clock()-start,frozen=frozen,python=sys.version,
                revision=subprocess.getoutput('git rev-parse HEAD'),training=[])
    rng = random.Random(882)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(882001,882065):
            p,offline,first,data = panel(s,48)
            meta['training'].append([s,offline])
            for rate in rng.sample(rates,3):
                jobs = dataset(s,rate,first,data)
                start = clock()
                log = tail(random.Random(f'history/{s}/{rate}'),rate,32)
                synthesis = clock()-start
                order = rng.sample(arms,5)
                row = dict(log=log,synthesis_ns=synthesis,seed=s,rate=rate,p=p,trials=[])
                for j in range(5):
                    trial = {}
                    for a in order[j:]+order[:j]:
                        start = clock()
                        policy = a
                        if a in ('route_wait','route_frozen'):
                            policy = a[6:] if stable(log) else 'retire'
                        ks = posterior(data[0][0][1],p)
                        trace,out = execute(policy,ks,jobs,tables,True)
                        trial[a] = [clock()-start,trace,out,policy]
                    row['trials'].append(trial)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
