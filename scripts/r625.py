"""Repeat relation probes with independently sampled entity names."""
from collections import Counter
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock

from scipy.stats import binomtest
from r624 import ROOT, frame, gen, gold, keys, stories, teacher


def batches(seed):
    names = gen.Names(random.Random(seed),set())
    for _ in range(5):
        facts = []
        for k in keys:
            h,t = names.make(),names.make()
            facts.append(dict(head=h,tail=t,text=k.format(head=h,tail=t)))
        yield facts


def run(root,model):
    root.mkdir()
    start = clock()
    predict = teacher(model)
    meta = dict(load_ns=clock()-start,commit=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta)+'\n')
    with (root/'votes.jsonl').open('x') as out:
        for seed in range(62501,62513):
            facts,labels = [],[]
            for i,batch in enumerate(batches(seed),1):
                start = clock()
                y = predict(batch)
                mid = clock()
                facts.extend(batch)
                labels.extend(y)
                bank = frame.compile_bank(facts,labels) if i in (1,5) else None
                print(json.dumps(dict(seed=seed,i=i,y=y,bank=bank,score_ns=mid-start,
                                      update_ns=clock()-mid)),file=out,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
