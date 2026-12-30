"""Compare cold and reused marker propagation with proposal output."""
from pathlib import Path
from time import perf_counter_ns as now
import os,sys,subprocess,random,json
from collections import defaultdict
import numpy as np
from scipy.stats import t
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.transition_cache import bind
from experiments.faustus_minimal.marker_states import propose_collisions
from experiments.faustus_minimal.generate_graph_parity_fixtures import make_graph

arms = ['stock','plain','lazy','eager']


def fixture(seed,j,dense):
    r = make_graph(seed,j)
    nodes,edges = r['nodes'],r['edges']
    if dense:
        rng = random.Random(f'dense/{seed}/{j}')
        original = edges.copy()
        for _ in range(7*len(original)):
            _,a,b,_ = rng.choice(original)
            edges.append([rng.choice(nodes),a,b,rng.choice(nodes)])
    rng = random.Random(f'origins/{seed}/{j}')
    origins = r['origins']
    return edges,[origins]+[dict(zip(origins,rng.sample(nodes,len(origins)))) for _ in range(31)]


def prepare(edges):
    graph = defaultdict(list)
    for u,a,b,v in edges:
        graph[u].append((a,b,v))
    return graph


def collect(edges,batches,mode):
    start = now()
    fn = bind(prepare(edges),mode)
    outputs = []
    for i,origins in enumerate(batches):
        accepted = fn(origins)
        outputs.append((accepted,propose_collisions(accepted)))
        if i==0:
            first = now()-start
    return outputs,[first,now()-start]


def summary(rows):
    result = {}
    for dense in [False,True]:
        subset = [r for r in rows if r['dense']==dense]
        assert len(subset)==128
        for k,n in enumerate([1,32]):
            means,stats = {},{}
            for m in arms:
                a = np.array([[t[k] for t in r['times'][m]] for r in subset])
                means[m] = np.median(a,axis=1).reshape(8,16).mean(axis=1)
                stats[m] = dict(typical_ns=means[m].mean(),raw_ns=a.mean(),
                                ns=np.quantile(a,[0,.5,1]).tolist())
            d = .9*means['stock']-means['lazy']
            rad = t.ppf(.975,7)*d.std(ddof=1)/np.sqrt(8)
            stats['margin_ns'] = [d.mean()-rad,d.mean(),d.mean()+rad]
            result[('dense' if dense else 'sparse')+str(n)] = stats
    result['status'] = 'PASS' if d.mean()-rad>=0 else 'FAIL' if d.mean()+rad<0 else 'UNCERTAIN'
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(58401,58409):
            rng = random.Random(seed)
            for j in range(16):
                for dense in rng.sample([False,True],2):
                    edges,batches = fixture(seed,j,dense)
                    times = {m:[] for m in arms}
                    reference = None
                    for _ in range(3):
                        for m in rng.sample(arms,4):
                            outputs,cost = collect(edges,batches,m)
                            if reference is None:
                                reference = outputs
                            assert outputs==reference
                            times[m].append(cost)
                    row = dict(seed=seed,j=j,dense=dense,edges=len(edges),times=times,
                               counts=[[sum(map(len,a.values())),len(p)] for a,p in reference])
                    print(json.dumps(row),file=f)
                    rows.append(row)
    result = summary(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':
    run(Path(sys.argv[1]))
