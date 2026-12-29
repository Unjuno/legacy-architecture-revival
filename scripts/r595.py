"""Cold program acquisition and exact collision replay."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import scipy
from scipy.stats import t
from r594 import timed, fixture, collect, prepare, independent_accepts, independent_collisions, signature
from r589 import tape
from experiments.faustus_minimal.collision_program import known, acquire, compile_table, propose_collisions

builders = dict(stock=None, known=lambda: compile_table(known()),
                extracted=lambda: compile_table(acquire()))
seeds = range(59501, 59517)


def cases():
    for seed in seeds:
        rng = random.Random(seed)
        for j in range(2):
            for kind in rng.sample(['copies', 'dense'], 2):
                inputs = fixture(seed, j, 3) if kind == 'copies' else tape(seed, j, 64, 32)
                orders = [rng.sample(list(builders), 3) for _ in range(3)]
                yield dict(seed=seed, j=j, kind=kind, orders=orders), inputs


def summary(rows):
    result = {}
    for kind in ['copies', 'dense']:
        subset = [r for r in rows if r['kind'] == kind]
        report = result[kind] = dict(count=sum(r['count'] for r in subset))
        for i, phase in enumerate(['total', 'setup', 'updates', 'search', 'proposal', 'search_cpu']):
            stats = report[phase] = {}
            means = {}
            for arm in builders:
                raw = np.array([[v[i] for v in r[arm]] for r in subset])
                means[arm] = np.median(raw, axis=1).reshape(16, 2).mean(axis=1)
                stats[arm] = dict(mean_ns=means[arm].mean(), raw_ns=np.quantile(raw,[0,.5,1]).tolist())
            delta = 1 - means['extracted'] / means['stock']
            radius = t.ppf(.9875, 15) * delta.std(ddof=1) / 4
            stats['saving'] = [delta.mean()-radius, delta.mean(), delta.mean()+radius]
    bounds = [(result['copies'][phase]['saving'], target)
              for phase, target in [('proposal', .2), ('total', .1)]]
    result['status'] = ('PASS' if all(v[0] >= d for v,d in bounds) else
                        'FAIL' if any(v[2] < d for v,d in bounds) else 'UNCERTAIN')
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'), python=sys.version,
                cpu=list(os.sched_getaffinity(0)), numpy=np.__version__, scipy=scipy.__version__,
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                table=acquire(), sparse_probe=acquire(witnesses=1))
    (root/'meta.json').write_text(json.dumps(meta, indent=2)+'\n')
    assert acquire() == known()
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for row, inputs in cases():
            ref = collect(inputs, 'stock')[0]
            row['count'] = sum(len(p) for _,p in ref)
            for order in row['orders']:
                for arm in order:
                    output, times = timed(inputs, 'early', builders[arm])
                    assert output == ref
                    row.setdefault(arm, []).append(times)
                    del output
            print(json.dumps(row), file=f, flush=True)
            rows.append(row)
    (root/'report.json').write_text(json.dumps(summary(rows), indent=2)+'\n')


def audit(root):
    rows = list(map(json.loads, (root/'runs.jsonl').read_text().splitlines()))
    meta = json.loads((root/'meta.json').read_text())
    assert acquire() == known() and len(acquire(witnesses=1)) == 3
    assert meta['table'] == json.loads(json.dumps(known()))
    for bad in [(('Unknown','View',('x',)),), known()*2, (('Ref','Ref',(1,)),)]:
        try:
            compile_table(bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    calls = []
    def teacher(x):
        calls.append(1)
        return propose_collisions(x)
    execute = compile_table(acquire(teacher))
    for row, (case, inputs) in zip(rows, cases(), strict=True):
        assert all(row[k] == v for k,v in case.items())
        ref = collect(inputs, 'stock')[0]
        assert row['count'] == sum(len(p) for _,p in ref)
        for arm in builders:
            assert len(row[arm]) == 3 and all(min(v)>0 and sum(v[1:5])<=v[0] for v in row[arm])
            assert timed(inputs, 'early', builders[arm])[0] == ref
        edges, origins, changes = inputs
        graph = prepare(edges)
        for markers, edits, (items, proposals) in zip(origins, changes, ref, strict=True):
            for u,i,v in edits:
                graph[u][i] = v
            accepted = independent_accepts(graph, markers)
            assert accepted == {(m,u,l) for u,entries in items for m,l,_ in entries}
            assert independent_collisions(accepted) == set(map(signature, proposals))
            assert list(map(list, execute(dict(items)))) == list(map(list, proposals))
    assert calls == [1]
    assert summary(rows) == json.loads((root/'report.json').read_text())
    print('1024 versions verified, one probe, zero downstream teacher calls')


if __name__ == '__main__':
    (audit if sys.argv[2:] == ['check'] else run)(Path(sys.argv[1]))
