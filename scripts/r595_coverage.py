"""Descriptive witness ablation on R595. No timing or selection."""
from collections import Counter
import json
from pathlib import Path
import sys
from r595 import cases, collect, acquire, compile_table


def measure():
    incomplete = acquire(witnesses=1)
    sparse = compile_table(incomplete)
    full = compile_table(acquire())
    for case, inputs in cases():
        for version, (items, expected) in enumerate(collect(inputs, 'stock')[0]):
            accepted = dict(items)
            before = sparse(accepted)
            restored = full(accepted)
            assert restored == expected and sparse(accepted) == before
            assert before == [r for r in expected if r['shape_a'] != r['shape_b']]
            missing = Counter(r['suggestion_class'] for r in expected if r['shape_a'] == r['shape_b'])
            yield dict(seed=case['seed'], j=case['j'], kind=case['kind'], version=version,
                       missing=missing, retained=len(before), total=len(expected))


if __name__ == '__main__':
    path = Path(sys.argv[1])/'coverage.jsonl'
    rows = list(measure())
    if path.exists():
        assert rows == list(map(json.loads, path.read_text().splitlines()))
    else:
        with path.open('x') as f:
            for row in rows:
                print(json.dumps(row), file=f)
    for kind in ['copies','dense']:
        subset = [r for r in rows if r['kind']==kind]
        print(kind, sum(bool(r['missing']) for r in subset), sum(r['total'] for r in subset),
              sum((Counter(r['missing']) for r in subset), Counter()))
