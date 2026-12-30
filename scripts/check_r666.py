"""Check set validity, stratify interventions and reproduce paired intervals."""
from pathlib import Path
import json
import sys
from check_r660 import compare
from r665 import audit, save


def evaluate(run):
    rows = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    gold = [r['gold'] for r in rows]
    groups = [r['group'] for r in rows]
    base = json.loads(Path('results/r661/runs.json').read_text())['arms']['direct']['ids']
    bank = run['bank']
    assert bank == sorted(bank) and len(set(map(tuple,bank))) == len(bank)
    assert all(sorted(set(v))==v and min(v)>=0 and max(v)<217 for v in bank)
    cases = audit()['cases']
    parts = {k:[i for i,c in enumerate(cases) if c['kind']==k]
             for k in ['correct','ranking','count','outside']}
    parts.update(seen=[i for i,g in enumerate(gold) if g in bank],
                 novel=[i for i,g in enumerate(gold) if g not in bank])
    result = dict(classes=len(bank), sizes={k:len(v) for k,v in parts.items()})
    for name, p in (run['arms'] | dict(base=base)).items():
        assert len(p)==535
        if name!='base':
            assert all(v in bank for v in p)
        result[name] = dict(exact=sum(a==b for a,b in zip(p,gold)),
                            **{k:sum(p[i]==gold[i] for i in idx) for k,idx in parts.items()})
    result['primary'] = compare(run['arms']['lexical'],base,gold,groups,.01)
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = evaluate(json.loads((root/'run.json').read_text()))
    save(root/'report.json',result)
    print(result)
