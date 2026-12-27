"""Paired downstream effects and acquisition timings after independent replay."""
import json
import sys
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
tasks = list(map(json.loads, (root/'uniform/tasks.jsonl').open()))
first = tasks[0]['key']//1000
other = {19401: 'weighted', 19501: 'novelty'}[first]
arms = ('uniform', other)
assert (root/'uniform/tasks.jsonl').read_bytes() == (root/other/'tasks.jsonl').read_bytes()


def read(name):
    return [list(map(json.loads, (root/arm/name).open())) for arm in arms]


runs = read('runs.jsonl')
scores = read('scores.jsonl')
keys = [seed*1000+i for seed in range(first,first+3) for i in range(128)]
for rows in runs+scores:
    assert [r['key'] for r in rows] == keys
assert all(u['digest'] == w['digest'] for u,w in zip(*runs))
report = dict(included=sum(r['included'] for r in scores[0]))
for n in ('48','56'):
    steps = ['48'] if n == '48' else ['48','56']
    data = report[n] = {}
    for arm,logs in zip(arms,runs):
        latency = np.array([sum(x[s]['extend_ns'] for s in steps) for x in logs])
        words = [[q for s in steps for q,_ in x[s]['trace']] for x in logs]
        data[arm] = dict(total_ns=int(latency.sum()), scan_ns=sum(x['scan_ns'] for x in logs),
                         min_median_max_ns=np.quantile(latency,[0,.5,1]).tolist(),
                         repeat_calls=sum(len(w)-len(set(w)) for w in words))
        if first == 19501:
            initial = [{q for q,_ in task['trace']} for task in tasks]
            data[arm]['all_repeats'] = sum(len(w)-len(set(w)-prior)
                                            for w,prior in zip(words,initial))
            data[arm]['symbols'] = sum((q+1).bit_length()-1 for w in words for q in w)
    data['different_trace'] = sum(any(u[s]['trace'] != w[s]['trace'] for s in steps)
                                  for u,w in zip(*runs))
    data['different_model'] = sum(u[n]['model'] != w[n]['model'] for u,w in zip(*runs))
    baseline,treatment = np.array([[r[n] for r in rows] for rows in scores])
    bounds = []
    for i in range(3):
        seed = first+i
        sl = slice(128*i,128*(i+1))
        delta = treatment[sl]-baseline[sl]
        draw = np.random.default_rng(seed).choice(delta, size=(10000,128))
        ci = np.quantile(draw.mean(1), [.025,.975]).tolist()
        bounds.append(ci)
        data[seed] = dict(ci=ci, uniform=int(baseline[sl].sum()), **{other: int(treatment[sl].sum())},
                          wins=int(sum(delta>0)), losses=int(sum(delta<0)))
    if n == '48':
        report['decision'] = ('PASS' if all(.01 <= l < h for l,h in bounds) else
                              'FAIL' if all(h < .01 for l,h in bounds) else 'UNCERTAIN')
with (root/'audit.json').open('x') as f:
    json.dump(report, f, indent=2)
