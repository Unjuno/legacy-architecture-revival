"""Changing graph tapes for FAUSTUS marker cache tests."""
from pathlib import Path
from time import perf_counter_ns as now
import json,sys,subprocess,os,random
import numpy as np
from scipy.stats import t
from r584 import fixture,prepare,bind,propose_collisions,make_graph

arms = ['stock','clear','local','eager']


def tape(seed,j,edits):
    edges,batches = fixture(seed,j,True)
    graph = prepare(edges)
    slots = [(u,i) for u in graph for i in range(len(graph[u]))]
    nodes = make_graph(seed,j)['nodes']
    rng = random.Random(f'{seed}:{j}:updates')
    changes = [[]]
    for _ in batches[1:]:
        batch = []
        for u,i in rng.sample(slots,edits):
            a,b,v = graph[u][i]
            field = rng.randrange(3)
            if field==0:
                a = rng.choice([x for x in 'IDSCFV=#X' if x!=a])
            elif field==1:
                b = not b
            else:
                v = rng.choice([x for x in nodes if x!=v])
            graph[u][i] = (a,b,v)
            batch.append((u,i,(a,b,v)))
        changes.append(batch)
    return edges,batches,changes


def policy(graph,m):
    return bind(graph,'lazy' if m in ('clear','local') else m)


def collect(inputs,m,measure=False,factory=policy):
    edges,batches,changes = inputs
    start = now()
    graph = prepare(edges)
    search = factory(graph,m)
    replace = getattr(search,'replace',None)
    init = now()-start
    update = 0
    outputs,sizes = [],[]
    for origins,edits in zip(batches,changes,strict=True):
        if edits:
            begin = now()
            if replace is not None:
                for u,i,value in edits:
                    replace(u,i,value)
            else:
                for u,i,value in edits:
                    graph[u][i] = value
                if m!='stock':
                    search.invalidate(None if m=='clear' else {u for u,_,_ in edits})
            update += now()-begin
        accepted = search(origins)
        outputs.append((list(accepted.items()),propose_collisions(accepted)))
        if measure:
            sizes.append(0 if m=='stock' else search.storage())
    return outputs,[now()-start,init,update],sizes


def describe(rows,methods,controls,target,primary=1):
    result = {}
    for edits in sorted({r['edits'] for r in rows}):
        subset = [r for r in rows if r['edits']==edits]
        assert len(subset)==128
        stats,means = {},{}
        for m in methods:
            a = np.array([r['times'][m] for r in subset])
            typical = np.median(a,axis=1)
            means[m] = typical[:,0].reshape(8,16).mean(axis=1)
            sizes = [max(r['sizes'][m]) for r in subset]
            stats[m] = dict(typical_ns=typical.mean(axis=0).tolist(),raw_ns=a[:,:,0].mean(),
                            ns=np.quantile(a[:,:,0],[0,.5,1]).tolist(),
                            mean_peak_bytes=np.mean(sizes),max_bytes=max(sizes))
        margins = {}
        for m in controls:
            d = .9*means[m]-means[target]
            rad = t.ppf(.9875,7)*d.std(ddof=1)/np.sqrt(8)
            margins[m] = [d.mean()-rad,d.mean(),d.mean()+rad]
        result[str(edits)] = dict(stats=stats,margins=margins)
    ranges = result[str(primary)]['margins'].values()
    result['status'] = 'PASS' if all(v[0]>=0 for v in ranges) else 'FAIL' if any(v[2]<0 for v in ranges) else 'UNCERTAIN'
    return result


def run(root,number=585,methods=arms,controls=('stock','clear'),target='local',factory=policy,primary=1,summarize=describe):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(100*number+1,100*number+9):
            rng = random.Random(seed)
            for j in range(16):
                for edits in rng.sample([1,8],2):
                    inputs = tape(seed,j,edits)
                    times = {m:[] for m in methods}
                    reference = None
                    for _ in range(3):
                        for m in rng.sample(methods,len(methods)):
                            outputs,cost,_ = collect(inputs,m,factory=factory)
                            if reference is None:
                                reference = outputs
                            assert outputs==reference
                            times[m].append(cost)
                    sizes = {}
                    for m in methods:
                        out,_,sizes[m] = collect(inputs,m,True,factory)
                        assert out==reference
                    row = dict(seed=seed,j=j,edits=edits,times=times,sizes=sizes,
                               counts=[[sum(len(v) for _,v in a),len(p)] for a,p in reference])
                    print(json.dumps(row,separators=(',',':')),file=f)
                    rows.append(row)
    result = summarize(rows,methods,controls,target,primary)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':
    run(Path(sys.argv[1]))
