"""Compare a fresh R260 replay against all archived non-timing fields."""
import json
from pathlib import Path
import sys


def records(root):
    with (Path(root)/'runs.jsonl').open() as source:
        for line in source:
            row = json.loads(line)
            for name in ('early','late'):
                for key in ('ns','total_ns','audit_ns'):
                    del row[name][key]
            yield row


n = 0
for ref,new in zip(records('results/r260'),records(sys.argv[1]),strict=True):
    assert ref==new,ref['key']
    n += 1
assert n==192
print(n,'R260 pairs reproduced excluding timings')
