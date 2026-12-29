"""Paired wall and thread CPU timings on controlled duplicate marker tapes."""
from pathlib import Path
from time import perf_counter_ns as now,thread_time_ns as cpu
import json,random,os,sys,subprocess
import numpy as np
from scipy.stats import t
from r593 import fixture,validate,methods,factory
from r590 import measure
from r585 import prepare,propose_collisions,collect
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions,signature


def timed(inputs,m,build=None):
    edges,origins,changes = inputs
    updates = search = proposals = compute = 0
    outputs = []
    start = now()
    fn = factory(prepare(edges),m)
    propose = build() if build else propose_collisions
    ready = now()
    for markers,tape in zip(origins,changes,strict=True):
        begin = now()
        for u,i,value in tape:
            fn.replace(u,i,value)
        updates += now()-begin
        clock = cpu()
        begin = now()
        accepted = fn(markers)
        search += now()-begin
        compute += cpu()-clock
        begin = now()
        outputs.append((list(accepted.items()),propose(accepted)))
        proposals += now()-begin
    return outputs,[now()-start,ready-start,updates,search,proposals,compute]


def summary(rows):
    result = {}
    for k,label in enumerate(['total','init','update','search','propose','search_cpu']):
        diff = []
        stats = {}
        for level in [0,3]:
            subset = [r for r in rows if r['copies']==level]
            means = {}
            for m in methods:
                a = np.array([[v[k] for v in r[m]] for r in subset])
                means[m] = np.median(a,axis=1).reshape(16,2).mean(axis=1)
                stats[f'{m}{level}'] = dict(typical_ns=means[m].mean(),raw_ns=a.mean(),
                                             ns=np.quantile(a,[0,.5,1]).tolist())
            diff.append(means['late']-means['early'])
        delta = diff[1]-diff[0]
        rad = t.ppf(.975,15)*delta.std(ddof=1)/4
        stats['interaction_ns'] = [delta.mean()-rad,delta.mean(),delta.mean()+rad]
        result[label] = stats
    lo,_,hi = result['search']['interaction_ns']
    result['status'] = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(59401,59417):
            rng = random.Random(seed)
            for j in range(2):
                ref = None
                for level in rng.sample([0,3],2):
                    inputs = fixture(seed,j,level)
                    row = dict(seed=seed,j=j,copies=level,late=[],early=[])
                    for _ in range(5):
                        for m in rng.sample(methods,2):
                            output,times = timed(inputs,m)
                            if ref is None:
                                ref = output
                            assert output==ref
                            row[m].append(times)
                    print(json.dumps(row),file=f)
                    rows.append(row)
    result = summary(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


def audit(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert sorted((r['seed'],r['j'],r['copies']) for r in rows)==[
        (s,j,k) for s in range(59401,59417) for j in range(2) for k in (0,3)]
    records = []
    for row in rows:
        s,j,k = row['seed'],row['j'],row['copies']
        inputs = fixture(s,j,k)
        validate(s,j,k,inputs)
        edges,origins,changes = inputs
        graph = prepare(edges)
        baseline = collect(inputs,'stock')[0]
        record = dict(seed=s,j=j,copies=k)
        for m in methods:
            assert len(row[m])==5 and all(sum(v[1:5])<=v[0] and min(v)>0 for v in row[m])
            assert timed(inputs,m)[0]==baseline
            record[m],observed = measure(inputs,m)
            assert observed==baseline
        for markers,edits,(items,proposals) in zip(origins,changes,baseline,strict=True):
            for u,i,v in edits:
                assert graph[u][i]!=v
                graph[u][i] = v
            accepted = independent_accepts(graph,markers)
            assert accepted=={(m,u,l) for u,entries in items for m,l,_ in entries}
            assert independent_collisions(accepted)==set(map(signature,proposals))
        records.append(record)
    assert summary(rows)==json.loads((root/'report.json').read_text())
    path = root/'queue.jsonl'
    if path.exists():
        assert records==list(map(json.loads,path.read_text().splitlines()))
    else:
        with path.open('x') as f:
            for r in records:
                print(json.dumps(r),file=f)
    print('1024 versions verified')


if __name__=='__main__':
    (audit if sys.argv[2:]==['check'] else run)(Path(sys.argv[1]))
