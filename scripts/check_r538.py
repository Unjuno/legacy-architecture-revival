"""Verify archived winner bytes, hidden-order labels, timings and intervals."""
import itertools
import json
from pathlib import Path
import random
import statistics
import numpy as np
from scipy.stats import t

root = Path('results/r538')
raw = (root/'expected.bin').read_bytes()
assert len(raw)==32768*3
for a in ('direct','shared'):
    assert (root/(a+'.bin')).read_bytes()==bytes(x for j,x in enumerate(raw) if j%3!=2)
pool = np.array(list(itertools.permutations(range(8))),dtype=np.int16)
graphs = []
for line in Path('results/r509/runs.jsonl').read_text().splitlines():
    task = json.loads(line)['task']
    ranks = pool
    for a,b in sorted(task['edges']):
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    graphs.append((task['d'],sorted(map(tuple,ranks.argsort(axis=1).tolist()))))
tasks = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
acc = []
for seed in range(53801,53805):
    rng = random.Random(seed)
    for _ in range(1024):
        j = len(acc)
        i = rng.randrange(512)
        d,orders = graphs[i]
        h = rng.randrange(len(orders))
        assert (tasks[j]['graph'],tasks[j]['hidden'])==(i,h)
        hits = 0
        for k in range(8):
            group = rng.sample(range(256),64)
            p = j*24+3*k
            q,w,g = raw[p:p+3]
            assert q<=14 and w in group
            assert g==max(group,key=lambda x:tuple(d[b]*((x>>b)&1) for b in orders[h]))
            hits += int(w==g)
        acc.append(hits/8)
r = json.loads((root/'report.json').read_text())
assert r['accuracy']==statistics.mean(acc)
assert np.isclose(r['radius'],statistics.stdev(acc)*t.ppf(.975,4095)/64)
assert r['quality']=='PASS' and r['accuracy']-r['radius']>=.99


def stats(v):
    s = sorted(v)
    assert len(s)==21
    return [s[i] for i in (0,5,10,15,20)]


for run in (538,539):
    folder = Path(f'results/r{run}')
    report = json.loads((folder/'report.json').read_text())
    rows = list(map(json.loads,(folder/'blocks.jsonl').read_text().splitlines()))
    assert [x['seed'] for x in rows]==list(range(100*run+11,100*run+32))
    for arm in report['ns']:
        jobs = [x['jobs'][arm] for x in rows]
        uses = int(arm[-1]) if run==539 else 8
        total = 4*sum(256*raw[i]+raw[i+1] for i in range(0,len(raw),3) if i%24<uses*3)
        assert all(j[2]==total for j in jobs)
        assert stats(j[0]/(16384 if run==539 else 131072) for j in jobs)==report['ns'][arm]
        assert stats(j[1] for j in jobs)==report['peak_kib'][arm]
        if run==539:
            assert stats(j[3] for j in jobs)==report['packing_ns'][arm]
            assert all(j[4]==sum(5+10*len(o) for _,o in graphs) for j in jobs)
    pairs = [('direct','shared')] if run==538 else [('scan1','bucket1'),('scan8','bucket8')]
    for a,b in pairs:
        v = stats(x['jobs'][a][0]/x['jobs'][b][0] for x in rows)
        assert v==(report['ratio'] if run==538 else report['ratios'][a[-1]])
        if a==pairs[0][0]:
            assert v[3]<2 and report.get('speed',report.get('status'))=='FAIL'
print('Verified 32768 gold labels and 42 timing blocks',sum(int(x*8) for x in acc))
