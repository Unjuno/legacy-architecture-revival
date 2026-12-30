"""Crossed acquisition and construction on frozen R365 observations."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from r350 import m,words,panel,other


def passive(key,gold):
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    noise = random.Random(key)
    trace = []
    for q in qs+order[:12]:
        x = m.WORDS[q]
        trace.append([q,m.accepts(*gold,x)^int(noise.random()<(.09 if len(x)>6 else .01))])
    return trace


def run(root,exe,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    lib = ct.CDLL(so)
    lib.select348.argtypes = [ct.c_void_p]*4
    with gzip.open('results/r365/tasks.jsonl.gz','rt') as f:
        old = list(map(json.loads,f))
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                os=platform.platform(),revision=subprocess.getoutput('git rev-parse HEAD'),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),runs=[])
    with (root/'tasks.jsonl').open('x') as dst:
        for block in range(3):
            rows = old[128*block:128*(block+1)]
            records = []
            for r in rows:
                key = r['key']
                if 'fit' in r:
                    w = r['fit']['weights']
                tick = clock()
                p = passive(key,r['gold'])
                elapsed = clock()-tick
                assert p[:36]==r['L']['trace'][:36]
                records.append(dict(key=key,A=r['L']['trace'],P=p,passive=elapsed,w=w))
            for a in random.Random(block+367).sample('AP',2):
                lines = []
                for z in records:
                    tick = clock()
                    triples = [(q,y,z['w'][len(m.WORDS[q])]) for q,y in z[a]]
                    z[a+'weight'] = clock()-tick
                    lines.extend(f'{q} {y} {v}' for q,y,v in triples)
                buf = '\n'.join(lines)+'\n'
                tick = clock()
                output = subprocess.check_output([exe],input=buf,text=True,timeout=300).splitlines()
                wall = clock()-tick
                size,peak,unit = output.pop().split()
                assert unit=='kB'
                meta['runs'].append(dict(block=block,mode=a,wall_ns=wall,bytes=int(size),peak_kib=int(peak)))
                for r,z,line in zip(rows,records,output,strict=True):
                    dt,n,l,cost,*table = map(int,line.split())
                    z[a+'S'] = dict(build=dt,visited=n,leaves=l,cost=cost,model=bytes(table).hex())
                    bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8).reshape(1024,12)
                    weights = np.array(z['w'],np.int32)
                    tick = clock()
                    trace = np.array(z[a],np.int32)
                    visits = ct.c_int()
                    k = lib.select348(bank.ctypes.data,trace.ctypes.data,weights.ctypes.data,ct.byref(visits))
                    assert 0<=k<1024
                    raw = bytes(bank[k,1:])
                    z[a+'B'] = dict(build=clock()-tick,model=raw.hex())
            for r,z in zip(rows,records):
                assert z['AB']['model']==r['L']['model']
                test = words(z['key'],967000000)
                truth = bytes(m.accepts(*r['gold'],x) for x in test)
                for a in random.Random(z['key']).sample(['AB','AS','PB','PS'],4):
                    rec = z[a]
                    raw = bytes.fromhex(rec['model'])
                    model = raw[:10],raw[10]
                    tick = clock()
                    labels = bytes(m.accepts(*model,x) for x in test)
                    rec.update(execute=clock()-tick,labels=labels.hex(),exact=bool(m.equivalent(model,r['gold'])),
                               correct=sum(x==y for x,y in zip(labels,truth)))
                print(json.dumps(z,separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]),*sys.argv[2:])
