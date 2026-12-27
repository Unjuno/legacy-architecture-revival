"""Paired native table-to-plan timings. Do not overlap the verifier."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
lib = ct.CDLL(sys.argv[2])
lib.timed.argtypes = [ct.c_int]*3+[ct.c_void_p]*3
lib.timed.restype = ct.c_uint64
with np.load('results/r220/models.npz') as archive:
    lut = archive['lut']
assert lut.shape==(128,) and lut.dtype==np.uint16
runs = list(map(json.loads,(root/'runs.jsonl').open()))
historic = list(map(json.loads,open('results/r220/inputs.jsonl')))
names = ('full','early','lookup')
with (root/'times.jsonl').open('x') as times, (root/'plans.jsonl').open('x') as plans:
    for seed in (22101,22102,22103,21900):
        rows = historic if seed==21900 else [
            r for r in runs if r['key']//1000==seed and r['ties']==4]
        assert rows
        tables = np.array([r['tables'] for r in rows],np.uint8)
        assert tables.shape==(len(rows),4,11) and (tables[:,:,:10]<5).all() and (tables[:,:,10]<32).all()
        out = np.empty((128,len(rows)),np.uint32)
        rng = random.Random(seed)
        ref = {}
        for step in range(-1,21):
            ns = {}
            for mode in rng.sample(range(3),3):
                name = names[mode]
                ns[name] = lib.timed(mode,len(rows),128,tables.ctypes.data,lut.ctypes.data,out.ctypes.data)
                assert (out==out[0]).all()
                if step<0:
                    ref[name] = out[0].tolist()
                assert ref[name]==out[0].tolist()
            print(json.dumps(dict(seed=seed,step=step,n=len(rows),ns=ns)),file=times)
        for i,row in enumerate(rows):
            print(json.dumps(dict(seed=seed,key=row['key'],codes={k:v[i] for k,v in ref.items()})),file=plans)
