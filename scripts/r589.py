"""Nested degree fixtures with constant update fraction and fanout."""
from pathlib import Path
import json,random,sys,os,subprocess
import numpy as np
from scipy.stats import t
from r585 import collect
from r588 import factory
from experiments.faustus_minimal.generate_graph_parity_fixtures import LABELS

degrees = [8,32,64]
arms = ['stock','delayed','patch','mask']


def tape(seed,j,d,vertices=8):
    rng = random.Random(f'{seed}/{j}/degree')
    nodes = list(range(vertices))
    def link():
        return rng.choice(LABELS),bool(rng.randrange(2)),rng.choice(nodes)
    current = [[link() for _ in range(64)] for u in nodes]
    edges = [(u,*v) for u in nodes for v in current[u][:d]]
    origins = [dict(enumerate(rng.sample(nodes,3))) for _ in range(16)]
    changes = [[]]
    for _ in range(15):
        batch = []
        for u in rng.sample(nodes,vertices//2):
            for start in range(0,64,8):
                i = start+rng.randrange(8)
                v = link()
                while v==current[u][i]:
                    v = link()
                current[u][i] = v
                if i<d:
                    batch.append((u,i,v))
        changes.append(batch)
    return edges,origins,changes


def summary(rows,methods,controls,target,axis='degree'):
    result = {}
    levels = sorted({r[axis] for r in rows})
    seeds = sorted({r['seed'] for r in rows})
    count = len(seeds)
    for d in levels:
        subset = [r for r in rows if r[axis]==d]
        assert [r["seed"] for r in subset]==[s for s in seeds for _ in range(len(subset)//count)]
        means,stats = {},{}
        for m in methods:
            a = np.array([r['times'][m] for r in subset])
            typical = np.median(a,axis=1)
            means[m] = typical[:,0].reshape(count,-1).mean(axis=1)
            stats[m] = dict(typical_ns=typical.mean(axis=0).tolist(),raw_ns=a[:,:,0].mean(),
                            ns=np.quantile(a[:,:,0],[0,.5,1]).tolist(),
                            mean_peak_bytes=np.mean([max(r['sizes'][m]) for r in subset]))
        margins = {}
        for m in controls:
            delta = .9*means[m]-means[target]
            rad = t.ppf(1-.025/(len(levels)*len(controls)),count-1)*delta.std(ddof=1)/np.sqrt(count)
            margins[m] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
        status = ('PASS' if all(a[0]>=0 for a in margins.values()) else
                  'FAIL' if any(a[2]<0 for a in margins.values()) else 'UNCERTAIN')
        result[str(d)] = dict(stats=stats,margins=margins,status=status,
                              counts=np.mean([r['counts'] for r in subset],axis=(0,1)).tolist())
    return result


def run(root,number=589,methods=arms,controls=('delayed',),target='patch',build=factory,fixture=tape,levels=degrees,streams=8,graphs=8,rounds=3,axis='degree'):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(100*number+1,100*number+1+streams):
            rng = random.Random(seed)
            for j in range(graphs):
                for d in rng.sample(levels,len(levels)):
                    inputs = fixture(seed,j,d)
                    times = {m:[] for m in methods}
                    reference = None
                    for _ in range(rounds):
                        for m in rng.sample(methods,len(methods)):
                            outputs,cost,_ = collect(inputs,m,factory=build)
                            if reference is None:
                                reference = outputs
                            assert outputs==reference
                            times[m].append(cost)
                    sizes = {}
                    for m in methods:
                        out,_,sizes[m] = collect(inputs,m,True,build)
                        assert out==reference
                    row = dict(seed=seed,j=j,times=times,sizes=sizes,
                               counts=[[sum(len(v) for _,v in a),len(p)] for a,p in reference])
                    row[axis] = d
                    print(json.dumps(row,separators=(',',':')),file=f)
                    rows.append(row)
    result = summary(rows,methods,controls,target,axis)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print([r['status'] for r in result.values()])


if __name__=='__main__':
    run(Path(sys.argv[1]))
