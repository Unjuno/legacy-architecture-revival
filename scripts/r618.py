"""Project only aggregate flags that requests actually encounter."""
import gzip
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
import scipy
from r617 import (Cached, Packed, intervention, streams, load_db, digest, measure,
                  memory, sequence, pools, remove, schedule)

terms = ('animal plant artifact person location bird tree vehicle worker dog cat fish '
         'mammal flower food tool machine building city country river mountain book music '
         'science language student teacher doctor artist sport disease').split()
windows = [[terms[(i+j)%32] for j in range(5)] for i in range(0,33,2)]
seeds = range(61801,61809)


class Persistent(Cached):
    limit = 32


class Sparse(Packed):
    limit = 32

    def update(self,targets,patch):
        ids = tuple(self.lemmas[w][0] for w in targets)
        if ids not in self.tables:
            self.extend(ids)
            self.tables[ids] = tuple(self.bits[u] for u in ids),{}
        self.slots,self.table = self.tables[ids]

    def query(self,word):
        value = 0
        for u in self.lemmas[word]:
            value |= self.flags.get(u,0)
        result = self.table.get(value)
        if result is None:
            result = sum(16>>i for i,bit in enumerate(self.slots) if value&bit)
            self.table[value] = result
        return result

    def clear_targets(self):
        super().clear_targets()
        self.slots = None


configs = {'nine':{'cached':Persistent,'packed':Packed,'sparse':Sparse},
           'wide':{'cached':Persistent,'patch':None,'sparse':Sparse}}


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    assert len({lemmas[w][0] for w in terms})==32
    keys = sorted(lemmas)
    bins = pools(graph)[1]
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=[sequence,windows],stump=259)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            inputs = streams(keys,seed)
            wide = [[(v,words) for v,(_,words) in zip(windows,b,strict=True)] for b in inputs]
            k,edits = schedule(bins,seed)
            row = dict(seed=seed,hub=k,nine={},wide={})
            order = [(mode,a) for mode in configs for a in configs[mode]]
            random.Random(seed).shuffle(order)
            for mode,arm in order:
                recv,send = ctx.Pipe(False)
                args = (arm,lemmas,graph,wide if mode=='wide' else inputs,send,False,
                        intervention(edits,True,remove),configs[mode][arm])
                p = ctx.Process(target=measure,args=args)
                p.start()
                send.close()
                row[mode][arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [[b.hex() for b in group] for group in outputs]
                assert row[mode].setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
