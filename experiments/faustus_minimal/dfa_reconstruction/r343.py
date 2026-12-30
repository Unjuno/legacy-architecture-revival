"""Local delayed response experiment with separate prefix retrieval per timed arm."""
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time

from r339 import clock, excluded, five_targets, setup, task


def main(root, so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    seen = excluded(True)
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open("results/r342/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    meta, lib = setup(so, cpu, True)
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz', 'xt', compresslevel=1) as dst:
        for seed in range(34301, 34304):
            stream = five_targets(seed, seen)
            for i in range(1024):
                key = seed*10000+i
                gold = next(stream)
                row = task(lib, key, gold, None, True, policies='DTW')
                if i < 32:
                    for arm in random.Random(key+343).sample('DTW', 3):
                        waits = []

                        def delay():
                            t = clock()
                            time.sleep(.005)
                            waits.append(clock()-t)

                        timed = task(lib, key, gold, None, True, policies=arm, pause=delay)
                        assert timed['pool'] == row['pool']
                        rec = timed[arm]
                        for field in ('trace', 'model', 'labels', 'exact'):
                            assert rec[field] == row[arm][field]
                        rec.update(common=timed['common'], waits=waits)
                        row[arm+'5'] = rec
                print(json.dumps(row, separators=(',', ':')), file=dst)
                assert time.process_time() < 360
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2])
