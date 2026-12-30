"""Measure independent processes retaining compiled plans without input graphs."""
import gc
import json
import os
from pathlib import Path
import random
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.source_masks import compile_sources
from experiments.faustus_minimal.collision_program import acquire
from experiments.faustus_minimal.generate_graph_parity_fixtures import LABELS

arms = ('list','tuple','bytes')


def fixture(seed,i,labels):
    rng = random.Random(f'{seed}/{i}/resident')
    g = {u:[(rng.choice(LABELS),bool(rng.getrandbits(1)),rng.randrange(96))
            for _ in range(14+4*(i%2))] for u in range(96)}
    o = dict(enumerate(rng.sample(range(96),6)))
    q = [(rng.randrange(96),label) for label in labels]
    return g,o,q


def labels(table):
    return [label for _,_,names in table for label in names]


def memory():
    rss = next(line for line in Path('/proc/self/smaps_rollup').read_text().splitlines()
               if line.startswith('Rss:'))
    hwm = next(line for line in Path('/proc/self/status').read_text().splitlines()
               if line.startswith('VmHWM:'))
    assert rss.endswith('kB') and hwm.endswith('kB')
    return dict(rss_kib=int(rss.split()[1]),hwm_kib=int(hwm.split()[1]))


def child(seed,arm,*,arms=arms,fixture=fixture,checkpoints=(1,64,256),retain=False):
    assert arm in arms and 'numpy' not in sys.modules
    plans,answers = [],[]
    originals = []
    table = acquire()
    names = labels(table)
    gc.collect()
    samples = {0:memory()}
    for i in range(max(checkpoints)):
        g,o,q = fixture(seed,i,names)
        run = compile_sources(g,table,lazy=True,layout=None if arm=='list' else arm)
        plans.append(run)
        answers.append(run(o,q))
        if retain:
            originals.append(g)
        del g,o,q,run
        if len(plans) in checkpoints:
            gc.collect()
            samples[len(plans)] = memory()
    assert len(originals)==(max(checkpoints) if retain else 0)
    return dict(seed=seed,arm=arm,samples=samples,answers=answers)


def measure(root):
    with (root/'runs.jsonl').open('x') as f:
        for i in range(16):
            j = i%3
            for m in arms[j:]+arms[:j]:
                output = subprocess.check_output([sys.executable,__file__,'child',str(82901+i),m],
                    env=dict(os.environ,PYTHONHASHSEED='0'),text=True)
                print(output.strip(),file=f,flush=True)


if __name__=='__main__':
    if sys.argv[1]=='child':
        print(json.dumps(child(int(sys.argv[2]),sys.argv[3])))
    else:
        measure(Path(sys.argv[1]))
