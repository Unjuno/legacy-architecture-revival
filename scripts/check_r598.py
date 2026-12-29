"""Independent exhaustive partition check using integer masks and no fitter."""
from collections import Counter
import json
from pathlib import Path
import sys


def bit(m,i):
    return (m >> (4-i)) & 1


def partitions(i,j,k):
    buckets = [[],[],[],[]]
    for m in range(32):
        a = bit(m,i)
        buckets[2*a+bit(m,k if a else j)].append(m)
    return buckets


def best(groups,weights):
    return sum(max(weights[m] for m in g) for g in groups)


def check(root):
    spaces = {tuple((a,b,c)): partitions(a,b,c) for a in range(5)
              for b in range(5) for c in range(5) if a!=b and a!=c}
    transitions = {arm:Counter() for arm in ('fixed','greedy')}
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(rows)==32
    for row in rows:
        modes = [int(''.join(map(str,v)),2) for v in row['modes']]
        weights = [33 if m in modes else 1 for m in range(32)]
        for arm in ['fixed','adaptive']:
            candidates = [p for t,p in spaces.items() if arm=='adaptive' or t[1]==t[2]]
            assert max(best(p,weights) for p in candidates)==(100 if arm=='fixed' else 132)
            successes = [m for m,r in enumerate(row[arm][2]) if r[1]==m]
            assert sum(row['counts'][m] for m in successes)==max(best(p,row['counts']) for p in candidates)
            assert sum(weights[m] for m in successes)==(100 if arm=='fixed' else 132)
        for arm in transitions:
            for m,w in enumerate(weights):
                before = int(row[arm][2][m][1]==m)
                after = int(row['adaptive'][2][m][1]==m)
                transitions[arm][f'{before}{after}'] += w
    print(transitions)
    path = root/'transitions.json'
    if path.exists():
        assert json.loads(path.read_text())==transitions
    else:
        path.write_text(json.dumps(transitions,indent=2)+'\n')


if __name__=='__main__':
    check(Path(sys.argv[1]))
