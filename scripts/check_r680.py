"""Independent oracle and explicit repetition schedule replay."""
from itertools import combinations
from pathlib import Path
import json
import sys
from r665 import save
from r680 import recover


def replay(slots,flip,guard):
    steps = []
    def query(x):
        assert 0<=x<65536
        truth = sum((x>>i)&1 for i in slots)>=3
        if not guard:
            steps.append(x)
            return not truth if len(steps)==flip else truth
        if 0<flip<=len(steps):
            steps.append(x)
        else:
            steps.extend([x,x])
            if 0<flip<=len(steps):
                steps.append(x)
        return truth
    return [recover(query),len(steps)]


def audit(root):
    raw = json.loads((root/'run.json').read_text())
    bank = {sum(1<<i for i in c):c for c in combinations(range(16),5)}
    assert [r[0] for r in raw['runs']]==sorted(bank)
    result = {}
    for g,name in enumerate(('plain','protected')):
        counts = [0]*33
        maximum = 0
        for mask,pair in raw['runs']:
            assert len(pair[g])==33
            for f,record in enumerate(pair[g]):
                assert record==replay(bank[mask],f,g)
                p,n = record
                maximum = max(maximum,n)
                counts[f] += int(p==mask)
        result[name] = dict(max_calls=maximum,exact_by_flip=counts,success=sum(counts))
    assert result['plain']['max_calls']==raw['depth']
    result['status'] = 'PASS' if maximum<=32 and min(counts)==len(bank) else 'FAIL'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
