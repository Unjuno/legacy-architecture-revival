"""Audit threshold witnesses by direct pair multiplicity and saved graph outputs."""
from itertools import combinations_with_replacement, combinations
from pathlib import Path
from collections import Counter
import sys
import json


def check(root):
    slots = list(combinations_with_replacement(range(5),2))
    five = list(combinations_with_replacement(range(5),5))
    r = json.loads((root/'r786/summary.json').read_text())
    assert r['design']==[[a,a,b,b,b] for a,b in slots]
    for mask,line in enumerate((root/'r786/counts.jsonl').read_text().splitlines()):
        def active(a,b):
            return (mask>>slots.index((a,b)))&1
        counts = [active(a,a)+3*active(b,b)+6*active(a,b) for a,b in slots]
        assert json.loads(line)==counts
        for threshold in (5,6):
            assert sum((x>=threshold)<<j for j,x in enumerate(counts))==mask
    assert mask==32767
    for threshold in range(1,11):
        # A missing cross pair loses at most six out of ten events.
        full = [10]*126
        missing = [10-b.count(0)*b.count(1) for b in five]
        single = [10-n for n in missing]
        def bits(row):
            return [n>=threshold for n in row]
        if threshold<=4:
            assert bits(full)==bits(missing)
        if threshold>=7:
            assert bits(single)==bits([0]*126)
        assert (r['classes'][str(threshold)]['binary']==32768)==(threshold in (5,6))
    collisions = json.loads((root/'r785/classes5_1.json').read_text())
    assert collisions[571]==collisions[573]
    for b in five:
        present = sum(1<<slots.index(p) for p in set(combinations(b,2)))
        assert bool(present&571)==bool(present&573)
    errors = Counter()
    seen = set()
    for line in (root/'r787/multiplicity.jsonl').read_text().splitlines():
        s,t,raw,dedup = json.loads(line)
        assert (s,t) not in seen and t.bit_count()==5 and t==dedup
        seen.add((s,t))
        def multiplicity(i,j):
            return ((t>>slots.index((i,j)))&1)+int(i==j==s)
        assert multiplicity(s,s)==2
        predicted = [multiplicity(a,a)+3*multiplicity(b,b)+6*multiplicity(a,b)
                     for a,b in slots]
        assert sum((v>=5)<<i for i,v in enumerate(predicted))==raw
        errors[str(s)] += raw!=t
    assert len(seen)==5005
    report = json.loads((root/'r787/summary.json').read_text())
    assert errors==report['perturbation_errors']
    rows = list(map(json.loads,(root/'r787/graphs.jsonl').read_text().splitlines()))
    assert len({(r['seed'],r['kind'],r['j']) for r in rows})==len(rows)==384
    for name,totals in report['graphs'].items():
        assert totals==list(map(sum,zip(*(r[name] for r in rows))))
    print('PASS',sum(errors.values()),sum(r['total'] for r in rows))


if __name__=='__main__':
    check(Path(sys.argv[1]))
