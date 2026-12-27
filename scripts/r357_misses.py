"""Post-registration diagnosis: score all equivalent candidates via gold replies."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from test_r310 import run


def classify(rows,source):
    counts = Counter()
    for line,ref in zip(rows,source,strict=True):
        r = json.loads(line)
        fit = json.loads(ref).get('fit')
        if fit:
            w = fit['weights']
        if not r['frontier']['covered'] or r['pred']['J']['exact']:
            continue
        t,b = r['gold']
        score = 0
        for q,y in r['C']:
            word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
            score += w[len(word)]*(run(t+[b],word)!=y)
        minimum = r['cost'][1]
        assert score>=minimum
        if r['pred']['W']['exact']:
            assert score==minimum
            counts['rescued'] += 1
        elif score==minimum:
            counts['tie'] += 1
        else:
            counts['strictly_worse'] += 1
    return counts


if __name__=='__main__':
    root = Path(sys.argv[1])
    with gzip.open(root/'replay.gz','rt') as rows,gzip.open('results/r356/tasks.jsonl.gz','rt') as old:
        replay = classify(rows,old)
    with gzip.open(root/'tasks.jsonl.gz','rt') as fresh:
        lines = list(fresh)
    print(json.dumps(dict(replay=replay,fresh=classify(lines,lines)),indent=2))
