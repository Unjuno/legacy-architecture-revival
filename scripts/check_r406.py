"""Independent prefix enumeration, query replay and canonical refits."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r402 import read,votes,equivalent
from test_r350 import votes as predict_bank


def audit(r,ref,late,lib):
    key = r['key']
    assert key==ref['key']==late['key']
    old = next(z for z in ref['runs'] if z['arm']=='H')
    trace = np.array(old['trace'],np.int32)
    w = np.array([ref['w'][int(q+1).bit_length()-1] for q,_ in trace],np.int32)
    bank = np.frombuffer(bytes.fromhex(ref['pool']),np.uint8).reshape(1024,12)[:,1:]
    pred = predict_bank(bank)
    loss = w[:42]@(pred[trace[:42,0]]!=trace[:42,1,None])
    assert loss.tolist()==r['losses']
    minimum = np.flatnonzero(loss==loss.min())
    expanded = np.flatnonzero(loss<=loss.min()+max(ref['w']))
    unused = sorted(set(range(511))-set(trace[:47,0]))
    qs = dict.fromkeys('BTUMR',int(trace[47,0]))
    for a in 'TUM':
        groups = {}
        for i in minimum if a=='M' else expanded:
            name = () if a=='U' else tuple(pred[trace[42:47,0],i])
            groups.setdefault(name,[]).append(i)
        gain = np.zeros(511,np.int64)
        for ids in groups.values():
            yes = pred[:,ids].sum(1,dtype=np.int64)
            gain += yes*(len(ids)-yes)
        gain *= np.where(np.arange(511)<127,98,82)**2
        if gain[unused].max()>0:
            qs[a] = unused[np.argmax(gain[unused])]
            if a=='T':
                qs['R'] = unused[random.Random(405000000+key).randrange(464)]
    gold = bytes(ref['gold'][0]+[ref['gold'][1]])
    truth = votes(gold)
    rng = random.Random(key)
    u = [rng.random() for _ in range(48)][-1]
    hit = (bank==np.frombuffer(gold,np.uint8)).all(1)
    result = dict(key=key,count=len(expanded),minimum=len(minimum),
                  in_bank=bool(hit.any()),inside=bool(hit[expanded].any()),
                  in_min=bool(hit[minimum].any()),changed=qs['B']!=qs['T'],
                  late=late['T']['actual'])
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
