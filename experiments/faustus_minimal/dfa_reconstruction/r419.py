"""Train one multi-output decision tree per horizon and fit seed."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import sklearn
from sklearn.tree import DecisionTreeRegressor
from r416 import specs


def split():
    seen = set(specs())
    with open('results/r418/audit.jsonl') as src:
        seen.update(tuple(r['spec']) for r in map(json.loads,src))
    for seed in range(41900,41904):
        rng = random.Random(seed)
        for _ in range(2048 if seed==41900 else 128):
            while True:
                t = (*rng.sample(range(1,36),2),rng.randint(1,30))
                if t not in seen:
                    seen.add(t)
                    yield t
                    break


def run(exe,n,x,seed=0,model=''):
    wire = f'{n} {len(x)} {seed}\n'+' '.join(str(v) for t in x for v in t)+'\n'+model
    return iter(subprocess.check_output([exe],input=wire.encode()).decode().splitlines())


def pack(tree):
    lines = [str(tree.node_count)]
    for i,(col,left,right,cut) in enumerate(zip(tree.feature,tree.children_left,tree.children_right,tree.threshold)):
        line = f'{col} {left} {right} {cut}'
        if col<0:
            line += ' '+' '.join(map(str,np.rint(tree.value[i,:,0]).astype(int)))
        lines.append(line)
    return '\n'.join(lines)


def main(root,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,sklearn=sklearn.__version__,
                numpy=np.__version__,gcc=subprocess.getoutput('g++ -dumpfullversion'),fits=[])
    tasks = list(split())
    train,test = tasks[:2048],tasks[2048:]
    np.save(root/'specs.npy',tasks)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for n in (10,20,40,80):
            lines = run(exe,n,train)
            teacher = int(next(lines))
            y = np.array([list(map(int,line.split())) for line in lines],np.uint8)
            assert y.shape==(2048,2*n-2)
            np.save(root/f'labels{n}.npy',y)
            for seed in range(41911,41914):
                start = clock()
                model = DecisionTreeRegressor(random_state=seed,min_samples_leaf=2).fit(train,y)
                fit = clock()-start
                start = clock()
                packed = pack(model.tree_)
                conversion = clock()-start
                (root/f'{n}-{seed}.txt').write_text(packed+'\n')
                lines = run(exe,n,test,seed,packed)
                meta['fits'].append(dict(n=n,seed=seed,teacher_ns=teacher,fit_ns=fit,
                                          pack_ns=conversion,bytes=int(next(lines))))
                rows = [dict(n=n,fit=seed,seed=41901+i//128,spec=t,runs=[]) for i,t in enumerate(test)]
                for rep in range(7):
                    for pos in range(384):
                        i,*record = map(int,next(lines).split())
                        rows[i]['runs'].append([rep,pos,*record])
                check = np.rint(model.predict(test)).astype(int)
                for i,r in enumerate(rows):
                    for arm in 'DT':
                        r[arm] = list(map(int,next(lines).split()))
                    assert r['T']==check[i].tolist()
                    print(json.dumps(r,separators=(',',':')),file=dst)
                assert next(lines,None) is None
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
