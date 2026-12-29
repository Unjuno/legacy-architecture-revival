"""Streaming WordNet membership retention on edited graphs."""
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
from r616 import intervention, streams, load_db, digest, measure, memory, sequence, pools, execute, schedule
from r607 import Sets, Reverse

seeds = range(61701,61713)
arms = ['sets','cached','patch','packed']


class Cached(Sets):
    limit = 9

    def __init__(self,lemmas,graph):
        super().__init__(lemmas,graph)
        self.by_id = {}

    def update(self,targets,patch):
        groups = []
        for word in targets:
            u = self.lemmas[word][0]
            if u not in self.by_id:
                if len(self.by_id)>=self.limit:
                    raise ValueError('too many targets')
                seen = set()
                stack = [u]
                while stack:
                    v = stack.pop()
                    if v not in seen:
                        seen.add(v)
                        stack.extend(self.children.get(v,()))
                self.by_id[u] = seen
            groups.append(self.by_id[u])
        self.groups = groups

    def clear_targets(self):
        self.groups.clear()
        self.by_id.clear()


class Packed(Reverse):
    limit = 9

    def __init__(self,lemmas,graph):
        super().__init__(lemmas,graph)
        self.bits = {}
        self.tables = {}

    def extend(self,ids):
        for u in ids:
            if u in self.bits:
                continue
            if len(self.bits)>=self.limit:
                raise ValueError('too many targets')
            bit = 1<<len(self.bits)
            self.bits[u] = bit
            stack = [u]
            while stack:
                v = stack.pop()
                old = self.flags.get(v,0)
                if not old&bit:
                    self.flags[v] = old|bit
                    stack.extend(self.children.get(v,()))

    def update(self,targets,patch):
        if len(targets)!=5:
            raise ValueError('expected five output slots')
        ids = tuple(self.lemmas[w][0] for w in targets)
        if ids not in self.tables:
            self.extend(ids)
            # Later-added target bits must not change an earlier projection.
            shifts = [0]*9
            for i,u in enumerate(ids):
                shifts[self.bits[u].bit_length()-1] |= 16>>i
            table = [0]
            for shift in shifts:
                table += [value|shift for value in table]
            self.tables[ids] = bytes(table)
        self.table = self.tables[ids]

    def query(self,word):
        value = 0
        for u in self.lemmas[word]:
            value |= self.flags.get(u,0)
        return self.table[value]

    def clear_targets(self):
        self.flags.clear()
        self.bits.clear()
        self.tables.clear()
        self.table = None


def remove(children,changes):
    if changes:
        execute(children,changes,'stump',dict(stump=259))


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    bins = pools(graph)[1]
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=sequence,stump=259)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            inputs = streams(keys,seed)
            k,edits = schedule(bins,seed)
            row = dict(seed=seed,hub=k)
            for arm in random.Random(seed).sample(arms,4):
                recv,send = ctx.Pipe(False)
                cls = {'cached':Cached,'packed':Packed}.get(arm)
                args = (arm,lemmas,graph,inputs,send,False,intervention(edits,True,remove),cls)
                p = ctx.Process(target=measure,args=args)
                p.start()
                send.close()
                row[arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [[b.hex() for b in group] for group in outputs]
                assert row.setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
