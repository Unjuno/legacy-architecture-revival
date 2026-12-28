"""Emit both conditional structures without reading the target or future noise."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from r409 import base,prepare,choose,predict

LENGTH = np.array([(q+1).bit_length()-1 for q in range(511)])


def build(bank,trace,w,arm):
    if arm=='C':
        return -1,[base.features((None,None,bank,trace,w),True)]*2
    t,mass = prepare(bank,trace,w)
    if len(t)==1:
        return -1,[bytes(t[0])]*2
    rates = np.where(LENGTH<=6,.01,.09) if arm=='F' else (1/(1+np.exp(w/1000.)))[LENGTH]
    e = rates.min()
    if arm!='A' and ((1-e)*mass[1:].max()-e*mass[0])/mass.sum()<.05:
        return -1,[bytes(t[0])]*2
    q = choose(t,mass,trace,'A' if arm=='A' else 'G',None,rates)
    if q<0:
        return -1,[bytes(t[0])]*2
    vote = np.array([predict(x,q) for x in t])
    return q,[bytes(t[(mass*np.where(vote==y,1-rates[q],rates[q])).argmax()]) for y in (0,1)]


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for panel in (410,412):
            for key,_,bank,trace,w,_ in base.read(panel):
                rng = random.Random(key+413)
                runs = []
                for rep in range(3):
                    for a in rng.sample('CAGF',4):
                        start = clock()
                        q,models = build(bank,trace,w,a)
                        elapsed = clock()-start
                        runs.append([a,rep,q,b''.join(models).hex(),elapsed])
                print(json.dumps(dict(key=key,runs=runs)),file=dst)
