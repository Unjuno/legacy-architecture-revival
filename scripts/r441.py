"""Pair R440 trajectories under a permutation of prices and their tapes."""
from pathlib import Path
import json
import sys
import numpy as np
from r440 import N, SEEDS, inputs, collect, report, verdict


def order(seed):
    x,_ = inputs(seed)
    rng = np.random.Generator(np.random.PCG64(seed+100))
    return np.concatenate([rng.permutation(q) for q in np.argsort(x[:,2]).reshape(4,N)])


def shifted(seed):
    ids = order(seed)
    x,tape = inputs(seed)
    return x[ids],tape[ids]


def run(root,worker):
    root.mkdir()
    for seed in SEEDS:
        for arm in ('SM' if seed==44002 else 'MS'):
            collect(root/f'{arm}{seed}',worker,inputs if arm=='M' else shifted,[seed])
    for arm in 'MS':
        dest = root/arm
        dest.mkdir()
        with (dest/'runs.jsonl').open('x') as log:
            for seed in SEEDS:
                src = root/f'{arm}{seed}'
                log.write((src/'runs.jsonl').read_text())
                for name in ('meta.json',f'{seed}.npz'):
                    (src/name).rename(dest/(f'meta-{seed}.json' if name=='meta.json' else name))


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
