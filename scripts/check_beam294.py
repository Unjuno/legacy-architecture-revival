"""Independent scalar beam for the first task per fit."""
from pathlib import Path
import sys
import json
from collections import defaultdict
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r181 import m,encode
from scipy.special import expit


def lower(prefix,trace,extended):
    votes = defaultdict(lambda:[0,0])
    for q,y in trace:
        h = 0
        for pos,ch in enumerate(m.WORDS[q]):
            slot = 2*h+int(ch=='b')
            if slot>=len(prefix):
                if extended:
                    votes[(slot,m.WORDS[q][pos+1:])][y] += 1
                break
            h = prefix[slot]
        else:
            votes[h][y] += 1
    return sum(map(min,votes.values()))


def replay(trace,p,extended):
    beam = [((),0.)]
    counts = []
    for j in range(10):
        children = []
        for t,score in beam:
            for v in range(min(max(t,default=0)+2,5)):
                u = t+(v,)
                if max(u)<min(4,len(u)//2) or max(u)+10-len(u)<4:
                    continue
                children.append((u,score+np.log(max(1e-7,float(p[j*5+v])))))
        counts.append(len(children))
        if j==9:
            return counts,[bytes(t) for t,s in children]
        if len(children)>204:
            children.sort(key=lambda x:(lower(x[0],trace,extended),-x[1]))
        beam = children[:204]


with np.load('results/r181/train.npz') as z:
    prior = z['y'].mean(0)
with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,line in enumerate(src):
        if i%128:
            continue
        r = json.loads(line)
        with np.load(f'results/r181/{18101+i//128}.npz') as z:
            w,v,b,c = [z[f'arr_{k}'] for k in range(4)]
        learned = expit(np.maximum(encode(r['trace'])@w+b,0)@v+c)
        for a,p in [('A',learned),('B',prior),('E',prior),('L',learned)]:
            counts,tables = replay(r['trace'],p,a in 'EL')
            if a in 'AB':
                from r293 import beam
                old,expanded = beam(r['trace'],p)
                assert expanded==counts and old.tobytes().hex()==r['data'][a]['pool']
            arm = r['data'][a]
            assert counts==arm['expanded']
            raw = bytes.fromhex(arm['pool'])
            assert [raw[j:j+10] for j in range(0,len(raw),11)]==tables+[tables[0]]*(1024-len(tables))
print('Scalar prefix replay passed')
