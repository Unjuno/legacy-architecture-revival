"""Frozen policy and finite remaining-use ablations."""
from r877 import (Path,sys,json,clock,random,panel,posterior,dataset,
                  execute,tail,rates,subprocess)

arms = ('retire','wait','frozen','sham','repeat')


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
    rng = random.Random(883)
    with (root/'runs.jsonl').open('x') as f:
        for s in range(883001,883065):
            p,offline,first,data = panel(s,48)
            meta['training'].append([s,offline])
            for rate in rng.sample(rates,3):
                jobs = dataset(s,rate,first,data)
                start = clock()
                log = tail(random.Random(f'history/{s}/{rate}'),rate,32)
                synthesis = clock()-start
                row = dict(log=log,synthesis_ns=synthesis,seed=s,rate=rate,p=p,trials=[])
                for j in range(10):
                    trial = {}
                    scans = {}
                    for name in rng.sample(('wait','frozen'),2):
                        start = clock()
                        policy = name if stable(log) else 'retire'
                        scans[name] = [clock()-start,policy]
                    for a in rng.sample(arms,5):
                        start = clock()
                        policy = a
                        if a=='sham':
                            stable(log)
                            policy = 'retire'
                        elif a=='repeat':
                            policy = 'retire'
                        ks = posterior(data[0][0][1],p)
                        trace,out = execute(policy,ks,jobs,tables,True)
                        trial[a] = [clock()-start,trace,out,policy]
                    row['trials'].append([trial,scans])
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
