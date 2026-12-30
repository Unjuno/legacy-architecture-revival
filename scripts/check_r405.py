"""Independent prefix enumeration, query replay and canonical refits."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r402 import read,votes,equivalent
from check_r396 import minimal


def audit(r,ref,late,lib):
    key = r['key']
    assert key==ref['key']==late['key']
    old = next(z for z in ref['runs'] if z['arm']=='H')
    trace = np.array(old['trace'],np.int32)
    w = np.array([ref['w'][int(q+1).bit_length()-1] for q,_ in trace],np.int32)
    saved = w.copy()
    w[42:] = 0
    buf = bytes.fromhex(r['tables'])
    tables = [buf[i:i+11] for i in range(0,len(buf),11)]
    assert tables==sorted(set(tables))
    assert lib.count401(trace.ctypes.data,w.ctypes.data,r['cost'])==len(tables)
    yes = np.zeros(511,np.int64)
    for t in tables:
        seen = 1
        for i,k in enumerate(t[:10]):
            assert i//2<seen and k<=seen and k<5
            seen += k==seen
        assert seen==5 and 0<t[10]<31 and minimal(t)
        v = votes(t)
        assert w@(v[trace[:,0]]!=trace[:,1])==r['cost']
        yes += v
    unused = sorted(set(range(511))-set(trace[:47,0]))
    gain = yes*(len(tables)-yes)*np.where(np.arange(511)<127,98,82)**2
    qs = dict.fromkeys('BTR',int(trace[47,0]))
    if len(tables)>1:
        qs.update(T=unused[np.argmax(gain[unused])],
                  R=unused[random.Random(405000000+key).randrange(464)])
    gold = bytes(ref['gold'][0]+[ref['gold'][1]])
    truth = votes(gold)
    rng = random.Random(key)
    u = [rng.random() for _ in range(48)][-1]
    result = dict(key=key,count=len(tables),inside=gold in tables,
                  late=late['T']['actual'],changed=qs['B']!=qs['T'])
    w[:] = saved
    checked = {}
    for a,q in qs.items():
        z = r[a]
        assert z['q']==q and z['y']==truth[q]^(u<(.01 if q<127 else .09))
        if q not in checked:
            trace[47] = q,z['y']
            w[47] = ref['w'][(q+1).bit_length()-1]
            winner = np.empty(11,np.uint8)
            cost = lib.check367(trace.ctypes.data,w.ctypes.data,winner.ctypes.data)
            checked[q] = cost,winner.tobytes().hex()
        assert checked[q]==(z['loss'],z['model'])
        result[a] = int(equivalent(gold,bytes.fromhex(z['model'])))
    assert old['model']==r['B']['model']
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    lib = ct.CDLL(sys.argv[2])
    lib.init367.restype = None
    lib.init367()
    lib.count401.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int]
    lib.check367.argtypes = [ct.c_void_p]*3
    with (root/'tasks.jsonl').open() as src, open('results/r404/audit.jsonl') as late, (root/'audit.jsonl').open('x') as out:
        for args in zip(map(json.loads,src),read(404),map(json.loads,late),strict=True):
            print(json.dumps(audit(*args,lib)),file=out,flush=True)
