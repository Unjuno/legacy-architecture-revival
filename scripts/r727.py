"""Separate global firing, occupied concepts and exact marker evidence."""
from r726 import RULES, PAIRS, PATHS, SHAPES, graph, json, random, combinations, Path, sys, save

SIZES = (1,4,16,64)


def events(key,accepted,shapes,dest):
    rows = RULES[key](accepted)
    result = set()
    for r in rows:
        hub = r['concept']
        assert r['suggestion_class']=='event'
        for side in ('a','b'):
            i = r['marker_'+side]
            shape = SHAPES[shapes[i]]
            assert r['shape_'+side]==shape and dest[i]==hub
            assert r['path_'+side]==tuple((i,j) for j in range(len(PATHS[shape])))+(hub,)
        result.add((hub,*sorted((r['marker_a'],r['marker_b']))))
    assert len(result)==len(rows)
    return result


def run(seed):
    rng = random.Random(seed)
    prior = json.loads(Path(f'results/r726/{seed-100}.json').read_text())
    for keys,shapes,old in prior:
        routes = [rng.randrange(64) for _ in shapes]
        trials = []
        for size in SIZES:
            dest = [x%size for x in routes]
            accepted = graph(shapes,dest)
            expected = {pair:set() for pair in PAIRS}
            for i,j in combinations(range(32),2):
                if dest[i]==dest[j]:
                    expected[tuple(sorted((shapes[i],shapes[j])))].add((dest[i],i,j))
            outputs = [events(k,accepted,shapes,dest) for k in keys]
            assert events(keys[0],accepted,shapes,dest)==outputs[0]
            truth = expected[PAIRS[keys[-1]]]
            trial = []
            for k,p in zip(keys,outputs):
                assert p==expected[PAIRS[k]]
                trial.append([int(bool(p)==bool(truth)),int({x[0] for x in p}=={x[0] for x in truth}),
                              int(p==truth),len(p)])
            if size==1:
                assert [[a,c,d] for a,_,c,d in trial]==old[-1]
            trials.append(trial)
        yield [routes,trials]


if __name__=='__main__':
    for seed in range(72701,72706):
        save(Path(sys.argv[1])/f'{seed}.json',list(run(seed)))
