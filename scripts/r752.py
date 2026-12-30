"""Replay batch policies without the synthesis dependencies."""
import json
import sys
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path

keys = list(combinations_with_replacement(range(5), 3))
bags = list(combinations_with_replacement(range(5), 5))


def replay(node, key, repeat, flip, widths):
    used = 0
    for width in widths:
        if type(node) is int:
            break
        batch, children = node
        assert len(batch) == width
        bits = ''
        for i in batch:
            assert type(i) is int and 0 <= i < len(bags)
            truth = Counter(key) <= Counter(bags[i])
            votes = sum(truth ^ (used+j == flip) for j in range(repeat))
            used += repeat
            bits += str(int(2*votes > repeat))
        if bits not in children:
            return None
        node = children[bits]
    assert type(node) is int and 0 <= node < len(keys)
    return node


def run(root):
    proof = json.loads((root/'r748/report.json').read_text())
    minimum = min(map(int, proof['hist']))
    assert minimum == 12 and minimum*7 > 64
    policies = json.loads((root/'r751/report.json').read_text())['policies']
    assert set(policies) == {'212', '1112', '2111', '11111'}
    rows = []
    for suffix, item in policies.items():
        for repeat in (1, 3):
            counts = Counter()
            for i, key in enumerate(keys):
                for flip in range(-1, 9*repeat):
                    pred = replay(item['policy'], key, repeat, flip, map(int, '4'+suffix))
                    if flip == -1 or repeat == 3:
                        assert pred == i
                    if flip >= 0:
                        counts['abstain' if pred is None else 'right' if pred == i else 'wrong'] += 1
                    rows.append([suffix, repeat, i, flip, pred])
            print(suffix, repeat, counts)
    return dict(lower=11, upper=27, columns=['suffix','repeat','key','flip','prediction'], rows=rows)


if __name__ == '__main__':
    report = run(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as dst:
        json.dump(report, dst)
        dst.write('\n')
