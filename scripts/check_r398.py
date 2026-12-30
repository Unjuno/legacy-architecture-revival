"""Verify train-only normalization using exhaustive vote matrices."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r397 import inputs,verify,report


def training_scale():
    raw = marginal = 0.
    keys = set()
    for n in (385,388,389,390,392):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz') as src:
            for row in map(json.loads,src):
                keys.add(row['key'])
                x,y = inputs(row,'B')
                raw += x@x
                marginal += y@y
    assert len(keys)==1920 and raw==1920*48
    return np.sqrt(marginal/raw)


def check(root):
    scale = json.loads((root/'meta.json').read_text())['scale']
    assert abs(scale-training_scale())<1e-12
    for seed in range(39701,39704):
        for a in 'MJ':
            name = f'{seed}{a}.npz'
            with np.load(root/name) as actual, np.load(Path('results/r397')/name) as old:
                assert all(np.array_equal(old[k],actual[k]) for k in old.files)
    arms = 'MJEUV'
    records = list(verify(root,arms=arms,scale=scale))
    summary = report(records,arms=arms,seed=398,tests=[
        ('E','J',.03),('E','M',-.01),('E','U',.01)])
    with gzip.open(root/'audit.jsonl.gz','xt') as out:
        for r in records:
            print(json.dumps(r),file=out)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)


if __name__=='__main__':
    check(Path(sys.argv[1]))
