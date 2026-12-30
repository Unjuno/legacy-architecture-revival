"""Exhaustive replay of identifying interventions on frozen R596 slots."""
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import sys

from r596 import names, compile_table, queries, truth


def replay(source):
    counts = defaultdict(Counter)
    for line in (source/'runs.jsonl').read_text().splitlines():
        r = json.loads(line)
        gold = truth(r['x'])
        for arm in ['direct','fit']:
            pred = r[arm][0]
            for mask in product(range(2),repeat=5):
                target = tuple(a ^ b for a,b in zip(gold,mask))
                flip = target[0] ^ pred[0]
                unchanged = tuple(pred[1:]) == target[1:]
                for mode in ['unchanged','repeat','local','global']:
                    if mode == 'repeat':
                        # Re-observe the first cross edge. All completions preserve it.
                        assert r['x'][0] in (0,1)
                    y = [b ^ (flip if mode=='global' or (mode=='local' and i==0) else 0)
                         for i,b in enumerate(pred)]
                    rules = tuple((n,n,('hit',)) for n,b in zip(names,y) if b)
                    out = compile_table(rules)({i:queries[i] for i in range(1,5)})
                    ok = [p['concept'] for p in out] == [i for i in range(1,5) if target[i]]
                    assert ok == (tuple(y[1:])==target[1:])
                    for prior in (['iid','shared'] if len(set(mask))==1 else ['iid']):
                        counts[arm+'_'+prior+'_'+mode][str(int(unchanged))+str(int(ok))] += 1
            yield [r['seed'],r['family'],r['x'],arm,pred,gold]
    return counts


def run(source, root):
    iterator = replay(source)
    # The compact replay inputs plus fixed mask order determine every outcome.
    records = []
    while True:
        try:
            records.append(next(iterator))
        except StopIteration as stop:
            counts = stop.value
            break
    assert len(records)==5740
    for key,c in counts.items():
        if '_iid_' in key:
            assert (c['01']+c['11'])*16 == sum(c.values())
    passed = all(counts[a+'_shared_global']['01']>0 and
                 counts[a+'_shared_global']['01']+counts[a+'_shared_global']['11']==5740
                 for a in ['fit','direct'])
    result = dict(status='PASS' if passed else 'FAIL', transitions=counts)
    if root.exists():
        assert result == json.loads((root/'report.json').read_text())
    else:
        root.mkdir()
        (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'], counts['direct_shared_global'], counts['direct_iid_global'])


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
