"""Joint predicate-set retrieval with a closed class bank."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.linalg import solve
from r661 import pools, evaluation, sparse, load_dense
from r665 import save


def scores(k, q, y):
    mean = k.mean(0)
    h = k - mean - mean[:, None] + mean.mean() + .1*np.eye(len(k))
    l = q - mean - q.mean(1, keepdims=True) + mean.mean()
    start = now()
    w = solve(h, y-y.mean(0), assume_a='pos')
    mid = now()
    s = l@w + y.mean(0)
    end = now()
    influence = solve(h, l.T, assume_a='pos').T
    influence += (1-influence.sum(1, keepdims=True))/len(k)
    idx = y.argmax(1)
    replay = np.array([np.bincount(idx, weights=row) for row in influence])
    assert np.allclose(s, replay, atol=1e-8, rtol=0)
    assert np.array_equal(s.argmax(1), replay.argmax(1))
    return s, [mid-start, end-mid]


def study(cache, dense=True):
    start = now()
    init, _, short, long = pools(cache)
    train = init+short+long
    dev, _ = evaluation(cache)
    ref = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    assert [v['id'] for v in dev] == [v['id'] for v in ref]
    names = sorted({k for r in train for k in r['labels']})
    labels = [tuple(sorted(names.index(v) for v in set(r['labels']))) for r in train]
    classes = sorted(set(labels))
    y = np.eye(len(classes))[[classes.index(v) for v in labels]]
    x, z, _ = sparse(train, dev, True)
    k, q = (x@x.T).toarray(), (z@x.T).toarray()
    result = dict(prep_ns=now()-start, bank=list(map(list, classes)), arms={}, ns={})
    result['arms']['nearest'] = [list(labels[i]) for i in q.argmax(1)]
    for arm in (['lexical','fusion'] if dense else ['lexical']):
        if arm=='fusion':
            a = np.vstack([load_dense(cache,p,len(rows)) for p,rows in
                           [('train',init),('r647_',short),('r661long',long)]])
            b = load_dense(cache,'r661dev',len(dev))
            k += 2*a@a.T
            q += 2*b@a.T
        s, costs = scores(k, q, y)
        result['arms'][arm] = [list(classes[i]) for i in s.argmax(1)]
        result['ns'][arm] = costs
    return result


if __name__=='__main__':
    save(Path(sys.argv[2]), study(Path(sys.argv[1]), '--lexical-only' not in sys.argv))
