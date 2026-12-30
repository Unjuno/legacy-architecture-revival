"""Exploratory exact length-68 error counts on the binary product automaton."""
import json
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'experiments/faustus_minimal/dfa_reconstruction')
from r110_family_generalization import build_catalog


def errors(left, right):
    t, a = left
    u, b = right
    paths = {(0, 0): 1}
    first = None
    for length in range(69):
        count = sum(v for (i, j), v in paths.items() if ((a >> i) ^ (b >> j)) & 1)
        assert sum(paths.values()) == 2**length
        if count and first is None:
            first = length
        if length == 68:
            return first, count
        nxt = Counter()
        for (i, j), v in paths.items():
            for k in range(2):
                nxt[t[2*i+k], u[2*j+k]] += v
        paths = nxt


cat = build_catalog()
for path in sorted(Path(sys.argv[1]).glob('1760?.jsonl')):
    for line in path.read_text().splitlines():
        row = json.loads(line)
        machines = dict(R=cat[row['restricted']][:2], D=cat[row['chosen']][:2],
                        H=(row['hard'][:-1], row['hard'][-1]))
        out = dict(key=row['key'], states=len(row['gold'][0])//2)
        for arm, machine in machines.items():
            first, count = errors(machine, row['gold'])
            assert first is None or first < 4*out['states']
            out[arm] = [first, str(count)]
        print(json.dumps(out))
