"""Verify observed loss, target index and exact counts on retained tables."""
import json
from pathlib import Path
import sys
from r251_exact import count, run


def load(p):
    with open(p) as f:
        return {r['key']:r for r in map(json.loads,f)}


root = Path(sys.argv[1])
records = load(root/'runs.jsonl')
tasks = load('results/r249/tasks/runs.jsonl')
prior = load('results/r255/runs.jsonl')
assert records.keys()==prior.keys()
oracle = dict(frozen=0,fresh=0,plain=0)
for key,r in records.items():
    t = tasks[key]
    gold = bytes(t['gold'][0]+[t['gold'][1]])
    trace = t['trace']+t['B']['trace']+t['A']['trace']+prior[key]['balance']['trace']
    cache = {}
    for name in oracle:
        a = r[name]
        tables = [bytes.fromhex(v) for v in a['tables']]
        assert len(set(tables))==len(tables)
        assert a['included']==(gold in tables)
        assert a['exact']==(gold==tables[a['choice']])
        if name=='fresh':
            assert a['included']==(r['rank52']<=len(tables))
            if a['included']:
                assert r['rank52']==tables.index(gold)+1
        order = []
        for table,loss in zip(tables,a['loss'],strict=True):
            errors = [run(table,bin(q+1)[3:])!=y for q,y in trace]
            assert sum(errors)==loss
            order.append((loss,table) if name=='plain' else
                         (loss,sum(errors[:48]),sum(errors[:40]),table))
            if table not in cache:
                cache[table] = count(table,gold,70)
        assert sorted(order)==order
        assert a['hits']==cache[tables[a['choice']]]
        oracle[name]+=max(cache[table] for table in tables)
print('Verified 180 shortlists. Post hoc gold selection:',{k:v/(60<<70) for k,v in oracle.items()})
