"""Frozen ridge allocator, paired evaluation and replay."""
import json
import sys
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
from cutoff32 import probability

WEIGHT = np.array([19**(12-i) if i <= 12 else 0 for i in range(49)], np.int64)


def inputs(loss, learned):
    minimum = loss.min(1)
    gap = loss - minimum[:, None]
    mass = WEIGHT[gap].sum(1) - WEIGHT[0]
    if not learned:
        return mass
    counts = [np.log1p((gap == i).sum(1)) for i in range(5)]
    return np.column_stack([np.ones(len(loss)), minimum, *counts, mass/(mass+WEIGHT[0])])


def load(path):
    runs, labels = [list(map(json.loads, (path / name).open()))
                    for name in ('runs.jsonl', 'scores.jsonl')]
    assert len(runs) == len(labels) == 384
    assert [r['key'] for r in runs] == [r['key'] for r in labels]
    loss = np.array([r['48']['loss'] for r in runs])
    assert inputs(loss, False).tolist() == [r['mass'] for r in labels]
    return runs, labels, loss


def gains(labels):
    return np.array([r['56']-r['48'] for r in labels])


root = Path(sys.argv[1])
start = clock()
train = [load(Path(f'results/r{i}')) for i in (190, 191)]
report = dict(load_check_ns=clock()-start)
report['prior_acquisition_ns'] = sum(r['scan_ns'] + r['48']['extend_ns'] + r['56']['extend_ns']
                                     for runs, _, _ in train for r in runs)
start = clock()
x = inputs(np.vstack([t[2] for t in train]), True)
y = np.concatenate([gains(t[1]) for t in train])
penalty = np.diag([0]+[1]*7)
beta = np.linalg.solve(x.T@x+penalty, x.T@y)
report.update(fit_ns=clock()-start, beta=beta.tolist())
reference = np.linalg.lstsq(np.vstack([x, penalty]), np.r_[y, np.zeros(8)], rcond=None)[0]
np.testing.assert_allclose(beta, reference, atol=1e-10)

runs, labels, loss = load(root)
bounds = []
for b, block in enumerate(np.split(loss, 3)):
    seed = 19201+b
    sl = slice(b*128, (b+1)*128)
    assert runs[sl][0]['key'] == seed*1000
    order = np.random.default_rng(seed+500000).permutation(128)
    arms = {'L': [], 'ridge': []}
    scores = {}
    for repeat in range(32):
        for arm in list(arms)[::1 if repeat%2 else -1]:
            start = clock()
            s = inputs(block, True) @ beta if arm == 'ridge' else inputs(block, False)
            chosen = order[np.argsort(-s[order], kind='stable')[:32]]
            elapsed = clock()-start
            if repeat:
                arms[arm].append(elapsed)
                assert np.array_equal(scores[arm], s)
            scores[arm] = s
    delta = gains(labels[sl])
    base = sum(r['48'] for r in labels[sl])
    result = report[seed] = dict(base=base)
    for arm, s in scores.items():
        p = probability(s)
        selected = sorted(map(int, order), key=lambda j: -s[j].item())[:32]
        assert selected == order[np.argsort(-s[order], kind='stable')[:32]].tolist()
        extension = [r['56']['extend_ns'] for r in runs[sl]]
        result[arm] = dict(scores=s.tolist(), p=p.tolist(), selected=selected,
                           rank_ns=arms[arm], expected=base+p@delta,
                           actual=int(base+delta[selected].sum()), extension_ns=p@extension,
                           wins=p@(delta>0), losses=p@(delta<0))
    ix = np.random.default_rng(seed).integers(128, size=(10000,128))
    diff = probability(scores['ridge'][ix])-probability(scores['L'][ix])
    result['ci'] = np.quantile((diff*delta[ix]).mean(1), [.025,.975]).tolist()
    bounds.append(result['ci'])
report['decision'] = ('PASS' if all(.01 <= l < h for l,h in bounds) else
                      'FAIL' if all(h < .01 for l,h in bounds) else 'UNCERTAIN')
with (root/'audit.json').open('x') as out:
    json.dump(report, out, indent=2)
