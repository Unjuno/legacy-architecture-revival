"""Rank banks without labels and audit both allocations on paired tasks."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock

import numpy as np


def score(key, bank):
    raw = bytes.fromhex(bank)
    tables = np.frombuffer(raw[2:], np.uint8).reshape(16, 19)[:raw[0]]
    weights = np.array([int.from_bytes(t[11:], 'little') for t in tables])
    bits = np.array(random.Random(key + 800000000).choices([0, 1], k=128*70)).reshape(128, 70)
    states = np.zeros((len(tables), 128), int)
    ids = np.arange(len(tables))[:, None]
    for bit in bits.T:
        states = tables[ids, states*2 + bit]
    votes = (tables[:, 10, None] >> states) & 1
    yes = weights @ votes
    total = int(weights.sum())
    return sum(map(int, np.minimum(yes, total-yes))) / (128*total)


def block(rows, rng):
    tie = np.array([r['gate'] for r in rows])
    start = clock()
    scores = [score(r['key'], r['B']['bank']) for r in rows]
    priority = np.argsort(-np.array(scores), kind='stable').argsort()
    mask = priority < tie.sum()
    elapsed = clock()-start
    gain = np.array([r['A']['C']-r['B']['C'] for r in rows])
    ix = rng.integers(256, size=(10000, 256))
    quota = tie[ix].sum(1)
    ranked = np.take_along_axis(gain[ix], priority[ix].argsort(axis=1), axis=1)
    change = (ranked*(np.arange(256)<quota[:, None])).sum(1)-(gain*tie)[ix].sum(1)
    delta = gain*mask-gain*tie
    stats = dict(seed=rows[0]['key']//1000, slots=int(tie.sum()), score_ns=elapsed,
                 diverted=int((mask & ~tie).sum()), better=int((delta>0).sum()),
                 worse=int((delta<0).sum()), added=int(gain[mask & ~tie].sum()),
                 removed=int(gain[tie & ~mask].sum()), delta=float(delta.mean()/64),
                 ci=np.quantile(change/(256*64), [.025, .975]).tolist())
    for name, selected in [('tie', tie), ('probe', mask)]:
        final = [r['A' if v else 'B'] for r, v in zip(rows, selected)]
        build = sum(r['common_ns']+r['gate_ns']+r['B']['select_ns']+
                    (r['A']['select_ns'] if v else 0) for r, v in zip(rows, selected))
        build += sum(a['bank_ns']+a['compile_ns'] for a in final)
        stats[name] = dict(correct=sum(a['C'] for a in final), exact=sum(a['C_exact'] for a in final),
                           build_ns=build+(elapsed if name=='probe' else 0))
    return stats, [dict(key=r['key'], score=s, selected=bool(v), delta=int(d))
                   for r, s, v, d in zip(rows, scores, mask, delta)]


def main(root):
    rows = list(map(json.loads, (root/'runs.jsonl').open()))
    assert len(rows)==768
    rng = np.random.default_rng(24201)
    blocks = []
    with (root/'allocations.jsonl').open('x') as f:
        for i in range(0, 768, 256):
            stats, logs = block(rows[i:i+256], rng)
            blocks.append(stats)
            for log in logs:
                print(json.dumps(log), file=f)
    bounds = [b['ci'] for b in blocks]
    decision = ('UNCERTAIN' if any(l==h for l,h in bounds) else
                'PASS' if min(l for l,h in bounds)>=.001 else
                'FAIL' if max(h for l,h in bounds)<.001 else 'UNCERTAIN')
    with (root/'summary.json').open('x') as f:
        json.dump(dict(decision=decision, blocks=blocks), f, indent=2)


if __name__=='__main__':
    main(Path(sys.argv[1]))
