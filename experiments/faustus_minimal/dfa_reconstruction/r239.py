"""Matched four-call extensions of archived R237 evidence."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r233 import build, library, m, scan

base = Path('results/r237')
clock = time.perf_counter_ns


def extend(a,key,loss,votes,answer):
    loss = loss.copy()
    rng = random.Random(key+2000000)
    trace = []
    for j in range(4):
        if a=='R':
            q = rng.randrange(511)
        else:
            top = loss.argsort(kind='stable')[:16]
            v = votes[top]
            if a=='A':
                gap = np.abs(v.sum(0)-8)
                gap[v[0]==v[1]] = 9
            else:
                weights = 19**np.maximum(0,12+loss[top[0]]-loss[top])
                weights[loss[top]>loss[top[0]]+12] = 0
                gap = np.abs(2*(weights@v)-weights.sum())
            q = int(gap.argmin())
        y = answer(q,j)
        trace.append((q,y))
        loss += votes[:,q]!=y
    return trace,loss


def study(root,path):
    root.mkdir()
    start = clock()
    lib = library(str(path/'lib.so'))
    vote = ct.CDLL(str(path/'vote.so')).vote188
    vote.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    setup = clock()-start
    buf = (ct.c_uint8*64)()
    streams = [map(json.loads,(base/f'{s}.jsonl').open()) for s in ('tasks','acquired','scores')]
    with (root/'runs.jsonl').open('x') as fh:
        for r,ref,score in zip(*streams,strict=True):
            key = r['key']
            assert key==ref['key']==score['key']
            rng = random.Random(key)
            noise = [int(rng.random()<.05) for _ in range(48)]
            assert noise[:44]==r['noise']

            def answer(q,j):
                return m.accepts(*r['gold'],m.WORDS[q])^noise[44+j]

            raw = bytes(random.Random(key+500000000).choices(b'ab',k=4480))
            truth = np.array([m.accepts(*r['gold'],raw[j:j+70].decode()) for j in range(0,4480,70)])
            pool = scan(lib,r['trace'])
            assert hashlib.sha256(pool.tobytes()).hexdigest()==ref['digest']
            start = clock()
            states = np.zeros((1024,511),np.uint8)
            ix = np.arange(1024)
            for q in range(1,511):
                states[:,q] = pool[ix,1+2*states[:,(q-1)//2]+(q-1)%2]
            votes = ((pool[:,11,None]>>states)&1).astype(np.int16)
            prep = clock()-start
            loss = pool[:,0].astype(int)
            for q,y in ref['trace']:
                loss += votes[:,q]!=y
            rec = dict(key=key,prep_ns=prep,gate=not score['dominant'])
            for a in ['B']+random.Random(key).sample('RAW',3):
                start = clock()
                trace,updated = ([],loss) if a=='B' else extend(a,key,loss,votes,answer)
                select = clock()-start
                models,log = build(key,pool,updated)
                log.update(trace=trace,select_ns=select)
                if a=='B':
                    assert log['bank']==ref['bank'] and log['compiled']==ref['compiled']
                for label,arm in [('D','d'),('A','J'),('C','c')]:
                    assert vote(ord(arm),models[label],raw,buf)==0
                    log[label] = int((np.array(buf)==truth).sum())
                    if a=='B':
                        assert log[label]==64*score[label][0]
                    if label!='A':
                        model = models[label]
                        log[label+'_exact'] = m.equivalent((model[:10],model[10]),r['gold'])
                rec[a] = log
            print(json.dumps(rec),file=fh)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version,setup_ns=setup,
                cpu_s=time.process_time(),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),Path(sys.argv[2]).resolve())
