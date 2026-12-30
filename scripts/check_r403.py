"""Verify every tied prefix and both refits against independent R177 enumeration."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import numpy as np
from check_r402 import read,votes,equivalent
from check_r396 import minimal


def check(root,so,refs=None):
    lib = ct.CDLL(so)
    lib.init367.restype = None
    lib.init367()
    lib.count401.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int]
    lib.check367.argtypes = [ct.c_void_p]*3
    with (root/'tasks.jsonl').open() as src:
        for r,ref in zip(map(json.loads,src),read(400) if refs is None else refs,strict=True):
            key = r['key']
            assert key==ref['key']
            old = next(z for z in ref['runs'] if z['arm']=='H')
            trace = np.array(old['trace'],np.int32)
            weights = np.array([ref['w'][int(q+1).bit_length()-1] for q,_ in trace],np.int32)
            weights[47] = 0
            buf = bytes.fromhex(r['tables'])
            tables = [buf[i:i+11] for i in range(0,len(buf),11)]
            assert tables==sorted(set(tables))
            assert lib.count401(trace.ctypes.data,weights.ctypes.data,r['prefix_cost'])==len(tables)
            for t in tables:
                seen = 1
                for i,k in enumerate(t[:10]):
                    assert i//2<seen and k<=seen and k<5
                    seen += k==seen
                assert seen==5 and 0<t[10]<31 and minimal(t)
                assert weights@(votes(t)[trace[:,0]]!=trace[:,1])==r['prefix_cost']
            original = int(trace[47,0])
            unused = sorted(set(range(511))-set(trace[:47,0]))
            assert len(unused)==464 and r['choices']['B']==original
            yes = np.stack([votes(t) for t in tables]).sum(0)
            gain = yes*(len(tables)-yes)*np.where(np.arange(511)<127,98,82)**2
            assert r['choices']['T']==(unused[np.argmax(gain[unused])] if len(tables)>1 else original)
            for i in range(1,4):
                rng = random.Random((40300+i)*10**9+key)
                assert r['choices'][f'R{i}']==(unused[rng.randrange(464)] if len(tables)>1 else original)
            rng = random.Random(key)
            u = [rng.random() for _ in range(48)][47]
            gold = bytes(ref['gold'][0]+[ref['gold'][1]])
            truth = votes(gold)
            values = {}
            for q in set(r['choices'].values()):
                entry = r['finals'][str(q)]
                err = 1 if q<127 else 9
                actual = int(truth[q])^int(u<err/100)
                assert actual==entry['actual']
                assert len(entry['cases'])==2
                ok = []
                for y,z in enumerate(entry['cases']):
                    trace[47] = q,y
                    weights[47] = ref['w'][(q+1).bit_length()-1]
                    winner = np.empty(11,np.uint8)
                    assert lib.check367(trace.ctypes.data,weights.ctypes.data,winner.ctypes.data)==z['cost']
                    assert winner.tobytes().hex()==z['model']
                    ok.append(int(equivalent(gold,winner.tobytes())))
                if q==original:
                    assert actual==old['trace'][47][1] and entry['cases'][actual]['model']==old['model']
                values[q] = dict(expected=((100-err)*ok[truth[q]]+err*ok[1-truth[q]])/100,
                                 actual=ok[actual],ns=entry['cases'][actual]['ns'])
            yield dict(key=key,tied=len(tables)>1,changed=original!=r['choices']['T'],
                       prefix_ns=r['prefix_ns'],policy_ns=r['policy_ns'],
                       **{a:values[q] for a,q in r['choices'].items()})


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open('x') as f:
        for row in check(root,sys.argv[2]):
            print(json.dumps(row),file=f)
