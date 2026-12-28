"""Summarize the fixed-width experiment and audit candidate coverage."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from r377_analysis import report


def coverage(root):
    with gzip.open(root/'selected.jsonl.gz','rt') as src:
        selected = list(map(json.loads,src))
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    assert [r['key'] for r in rows]==[r['key'] for r in selected]
    out = {}
    for a in 'CTL':
        out[a] = []
        for j in range(2):
            groups = [r[a][j] for r in selected]
            out[a].append(dict(hits=sum(r['hit'] for r in groups),
                               mean_best=float(np.mean([r['best'] for r in groups])),
                               mean_cut=float(np.mean([r['cut'] for r in groups]))))
    out['sets_changed_on_L_history'] = [sum(r['L'][j]['replaced']>0 for r in selected) for j in range(2)]
    out['first_questions_changed'] = sum(r['L']['trace'][36:42]!=r['C']['trace'][36:42] for r in rows)
    out['first_target_gains'] = sum(r['L'][0]['hit'] and not r['C'][0]['hit'] for r in selected)
    out['first_target_losses'] = sum(r['C'][0]['hit'] and not r['L'][0]['hit'] for r in selected)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    print(json.dumps(dict(**report(root,379),coverage=coverage(root)),indent=2))
