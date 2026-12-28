"""Independent table and group audit. Times in ns."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert [v['seed'] for v in runs]==list(range(47001,47025))
patterns = list(it.product((-1,0,1),repeat=3))
grammar = set()
for order in it.permutations(range(3)):
    for d in it.product((-1,1),repeat=3):
        grammar.add(tuple(2 if tuple(s[j]*d[j] for j in order)>(0,0,0)
                          else int(s==(0,0,0)) for s in patterns))
assert len(grammar)==48


def key(x):
    return x[0],-x[1],x[2]


def expected(group):
    scores = list(map(key,group))
    top = max(scores)
    return ''.join(('A' if scores.count(top)==1 else 'D') if v==top else 'R' for v in scores)


units = []
for v in runs:
    blocked = set()
    for (a,b),y in zip(v['pairs'],v['labels'],strict=True):
        assert y==int(key(a)>key(b))+int(key(a)>=key(b))
        blocked.update([(tuple(a),tuple(b)),(tuple(b),tuple(a))])
    assert len(set(tuple(map(tuple,p)) for p in v['pairs']))==64
    unit = dict(seed=v['seed'],tables={})
    for k,t in v['tables'].items():
        assert len(t)==27 and set(t)<={0,1,2}
        unit['tables'][k] = dict(grammar=tuple(t) in grammar,equality=t[13]==1,
                                reversal=all(a+b==2 for a,b in zip(t,t[::-1])),
                                exact=t==v['tables']['oracle'])
    assert unit['tables']['induced']['grammar']
    assert v['tables']['oracle']==[int(key(s)>(0,0,0))+int(key(s)>=(0,0,0)) for s in patterns]
    for name,n in [('small',4),('wide',16)]:
        r = v[name]
        assert len(r['groups'])==256
        for i,g in enumerate(r['groups']):
            assert len(g)==n and not blocked.intersection(it.combinations(map(tuple,g),2))
            truth = expected(g)
            assert truth==r['outputs']['agenda'][i]==r['outputs']['tuple'][i]
            if i%4==0:
                assert truth.count('D')>=2
            for k,t in v['tables'].items():
                leaders = [0]
                for j in range(1,n):
                    cmp = tuple(int(a>b)-int(a<b) for a,b in zip(g[j],g[leaders[0]]))
                    y = t[patterns.index(cmp)]
                    if y==2:
                        leaders = [j]
                    elif y==1:
                        leaders.append(j)
                assert r['outputs'][k][i]==''.join('R' if j not in leaders else
                    'D' if len(leaders)>1 else 'A' for j in range(n))
        good = {k:np.equal(o,r['outputs']['agenda']) for k,o in r['outputs'].items()}
        unit[name] = {k:int(g.sum()) for k,g in good.items()}
        unit[name].update(gains=int((good['sign']&~good['raw']).sum()),
                          losses=int((good['raw']&~good['sign']).sum()))
    times = v['wide']['ns']
    assert len(times)==7
    unit['ns'] = {k:np.median([t[k] for t in times]) for k in times[0]}
    unit['speed'] = np.median([t['tuple']-2*t['induced'] for t in times])
    units.append(unit)

ix = np.random.default_rng(47099).integers(24,size=(20000,24))
out = {}
for k,values,margin in [('H1',[(u['wide']['sign']-u['wide']['raw'])*100/256 for u in units],5),
                        ('H09',[u['speed'] for u in units],0)]:
    lo,hi = np.quantile(np.array(values)[ix].mean(axis=1),[.0125,.9875])
    errors = any(u[n]['induced']<256 for u in units for n in ('small','wide'))
    status = 'FAIL' if hi<margin or (k=='H09' and errors) else 'PASS' if lo>=margin and (k=='H1' or lo>0) else 'UNCERTAIN'
    out[k] = dict(mean=np.mean(values),ci=[lo,hi],status=status)
for n in ('small','wide'):
    out[n] = {k:sum(u[n][k] for u in units) for k in units[0][n]}
out['tables'] = {k:{m:sum(u['tables'][k][m] for u in units) for m in t}
                 for k,t in units[0]['tables'].items()}
out['median_ns'] = {k:np.median([u['ns'][k] for u in units]) for k in units[0]['ns']}
out['offline_ns'] = {k:np.median([v['offline_ns'][k] for v in runs]) for k in runs[0]['offline_ns']}
print(json.dumps(out))
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(out,units=units),indent=2),file=f)
