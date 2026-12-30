"""Executable codebook and global threshold census."""
from r784 import PAIRS, bags, compile_rules, facts, Path, sys, json
from itertools import combinations
from collections import Counter
import numpy as np

design = [(a,a,b,b,b) for a,b in PAIRS]


def probe(mask):
    fn = compile_rules([i for i in range(15) if mask>>i&1])
    return [len(fn(facts(b))) for b in design]


def decode(counts,threshold):
    return sum((v>=threshold)<<i for i,v in enumerate(counts))


def sweep():
    events = [Counter(combinations(b,2)) for b in bags[5]]
    contributions = np.array([[c[p] for c in events] for p in PAIRS],dtype=np.uint8)
    ids = np.arange(32768)
    counts = ((ids[:,None]>>np.arange(15))&1).astype(np.uint8) @ contributions
    selected = counts[:,[bags[5].index(b) for b in design]]
    report = {}
    for t in range(1,11):
        binary = np.packbits(counts>=t,axis=1)
        report[t] = dict(binary=len(set(map(bytes,binary))),
                         capped=len(set(map(bytes,np.minimum(t,counts)))))
    return report,selected


if __name__=='__main__':
    root = Path(sys.argv[1])
    result,selected = sweep()
    with (root/'counts.jsonl').open('x') as f:
        for mask in range(32768):
            counts = probe(mask)
            assert counts==selected[mask].tolist()
            print(json.dumps(counts,separators=(',',':')),file=f)
            assert decode(counts,5)==decode(counts,6)==mask
    with (root/'summary.json').open('x') as f:
        print(json.dumps(dict(design=design,classes=result),indent=2),file=f)
    print(result)
