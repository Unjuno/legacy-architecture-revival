"""New batches from disagreement regions of frozen empirical cost lines."""
from bisect import bisect_right
from r780 import (Path, sys, json, Random, signature, sample, prior, run,
                  methods, routes, now, np)


def boundary():
    seen = prior()
    for line in Path('results/r777/runs.jsonl').read_text().splitlines():
        seen.add(signature(json.loads(line)['ids']))
    for r in map(json.loads,Path('results/r780/runs.jsonl').read_text().splitlines()):
        seen.update(signature(ids) for ids in r['batch'])
    assert len(seen)==25500
    cells = [(n,size,seed) for size,n in [(8,68),(8,160),(10,78),(10,128)]
             for seed in range(7811,7821)]
    Random(781).shuffle(cells)
    for n,size,seed in cells:
        rng = Random(10000*seed+n)
        yield seed,size-8,sample(rng,size,n,seen),rng


def compile_rule(model,stats):
    start = now()
    fixed,pooled,_,_ = model
    points = {0}
    for i,c in enumerate(fixed):
        for j,b in enumerate(fixed):
            if pooled[i]>pooled[j] and b>=c:
                k = int((b-c)/(pooled[i]-pooled[j]))
                points.update((k,k+1))
    starts = sorted(points)
    ids = [methods[int(np.argmin(fixed+n*pooled))] for n in starts]

    def lookup(n):
        return ids[bisect_right(starts,n)-1]
    stats.update(compile_ns=now()-start,starts=starts,ids=ids)
    assert all(lookup(n)==methods[int(np.argmin(fixed+n*pooled))] for n in range(10001))
    return lookup


if __name__=='__main__':
    run(Path(sys.argv[1]),boundary,routes+('compiled',),compile_rule)
