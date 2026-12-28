"""Selectors see observations and unused IDs only. Removal preserves tie order."""
import numpy as np
from r368 import encode, forward, clock, m


def shortest(trace,order,factors):
    order.sort(key=lambda q:len(m.WORDS[q]))
    return [order.pop(0) for _ in range(6)]


def policies(seed,meta):
    tick = clock()
    with np.load(f'results/r339/{seed-3800}.npz') as f:
        net = tuple(f.values())
    lengths = np.array([len(x) for x in m.WORDS])
    meta['load'].append(clock()-tick)

    def neural(trace,order,factors):
        p = forward(encode(trace),net).astype(float)
        scores = p*(1-p)*factors[lengths]
        return [order.pop(int(np.argmax(scores[order]))) for _ in range(6)]

    return {'N':neural,'H':shortest}
