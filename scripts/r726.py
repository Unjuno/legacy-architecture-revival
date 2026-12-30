"""Inject archived programs into fresh typed paths converging at a hub."""
from itertools import chain, combinations
import random
from r694 import SHAPES, PAIRS, compile_rule, Path, save, sys
from r721 import SHIFT, panels, json
from experiments.faustus_minimal.marker_states import propagate

PATHS = {'Ref':'I','Constraint':'IS','Elaboration':'ISC','View':'IVc','Filler':'fsI'}
RULES = [compile_rule(i) for i in range(15)]


def graph(shapes, destinations=None):
    edges,origins = {},{}
    for i,s in enumerate(shapes):
        path = PATHS[SHAPES[s]]
        origins[i] = (i,0)
        for j,label in enumerate(path):
            target = ('hub' if destinations is None else destinations[i]) if j+1==len(path) else (i,j+1)
            edges[i,j] = [(label.upper(),label.islower(),target)]
    return propagate(edges,origins)


def events(key,accepted):
    rows = RULES[key](accepted)
    pairs = set()
    for r in rows:
        assert r['concept']=='hub' and r['suggestion_class']=='event'
        for side in ('a','b'):
            i = r['marker_'+side]
            length = len(PATHS[r['shape_'+side]])
            assert r['path_'+side]==tuple((i,j) for j in range(length))+('hub',)
        pairs.add(tuple(sorted((r['marker_a'],r['marker_b']))))
    assert len(pairs)==len(rows)
    return pairs


def run(seed):
    raw = json.loads(Path(f'results/r723/{seed}.json').read_text())
    rng = random.Random(seed+300)
    data = []
    streams = chain(panels(seed,SHIFT),panels(seed+5,SHIFT))
    for (batch,_,_),(out,_) in zip(streams,raw['data'],strict=True):
        target = batch[32][0]
        keys = [arm[0][0] for arm in out]+[rng.randrange(15),target]
        shapes = rng.choices(range(5),k=32)
        trials = []
        for n in (4,12,32):
            accepted = graph(shapes[:n])
            assert sorted((i,s) for i,s,_ in accepted['hub'])==list(enumerate(map(SHAPES.__getitem__,shapes[:n])))
            expected = [set() for _ in PAIRS]
            for i,j in combinations(range(n),2):
                expected[PAIRS.index(tuple(sorted((shapes[i],shapes[j]))))].add((i,j))
            truth = expected[target]
            outputs = [events(k,accepted) for k in keys]
            assert events(keys[0],accepted)==outputs[0]
            for k,pairs in zip(keys,outputs):
                assert pairs==expected[k]
            trials.append([[int(bool(p)==bool(truth)),int(p==truth),len(p)] for p in outputs])
        data.append([keys,shapes,trials])
    return data


if __name__=='__main__':
    for seed in range(72301,72306):
        save(Path(sys.argv[1])/f'{seed+300}.json',run(seed))
