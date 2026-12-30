"""Boolean workloads with nested label counts and densities."""
from r794 import Path,sys,json,random,gc,now,tape,acquire
from r796 import task
from experiments.faustus_minimal.boolean_queries import answer,label_map

modes = ['repeat','pair','shape','combined','selected']
sizes = (1,3,6,24)


def cases(seeds,degrees=(8,24),vertices=32):
    labels = list(label_map(acquire()))
    assert len(labels)==6
    for seed in seeds:
        for j in range(4):
            rng = random.Random(100*seed+j)
            starts = rng.sample(range(vertices),8)
            targets = {label:rng.sample(range(vertices),4) for label in labels}
            queries = [(targets[label][i],label) for i in range(4)
                       for label in rng.sample(labels,6)]
            for d in degrees:
                graph = {i:[] for i in range(vertices)}
                for u,link,inv,v in tape(seed,j,d,vertices)[0]:
                    graph[u].append((link,inv,v))
                for n in (2,8):
                    origins = dict(enumerate(starts[:n]))
                    yield (seed,j,d,n),graph,origins,queries


def truth(graph,origins,queries):
    seen = {(r['concept'],r['suggestion_class']) for r in task.engine_candidates(graph,origins)}
    return [q in seen for q in queries]


def run(root):
    rng = random.Random(798)
    with (root/'runs.jsonl').open('x') as f:
        for key,g,o,q in cases(range(79801,79817)):
            expected = truth(g,o,q)
            row = dict(key=key,queries=q,origins=o,expected=expected)
            gc.collect()
            for k in rng.sample(sizes,len(sizes)):
                times = {m:[] for m in modes}
                inputs = q[:k]
                for _ in range(5):
                    for m in rng.sample(modes,len(modes)):
                        gc.disable()
                        try:
                            start = now()
                            table = acquire()
                            out = answer(g,o,inputs,table,m)
                            dt = now()-start
                        finally:
                            gc.enable()
                        assert out==expected[:k]
                        times[m].append(dt)
                        del out,table
                row[k] = times
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
