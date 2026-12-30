"""FewRel train-only exploratory transfer. No source sentences are archived."""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now
from r621 import teacher

relations = ['P22','P527','P131']
revision = '276ca291'
split = 'results/fewrel_sparse_distillation_20261205_r1/train_only.json'


def select(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1'
    data = json.loads(path.read_text())
    old = json.loads(subprocess.check_output(['git','show',revision+':'+split]))
    rng = random.Random(63400)
    used,strings = set(),set()
    groups = {}
    for part,n in [('evaluation_ids',24),('train_ids',48)]:
        pools = [[i for i in sorted(old[part]) if i.startswith(r+':')] for r in relations]
        for pool in pools:
            rng.shuffle(pool)
        chosen = []
        for _ in range(n):
            for y,pool in enumerate(pools):
                while pool:
                    idx = pool.pop()
                    row = data[relations[y]][int(idx.split(':')[1])]
                    h,t = row['h'],row['t']
                    ids = {h[1],t[1]}
                    if len(ids)<2 or ids&used or len(h[2])!=1 or len(t[2])!=1:
                        continue
                    a,b = h[2][0],t[2][0]
                    if set(a)&set(b) or any(s!=list(range(min(s),max(s)+1)) for s in (a,b)):
                        continue
                    tokens = row['tokens'][:]
                    raw = ' '.join(tokens).casefold()
                    for span,name in sorted([(a,'Alice'),(b,'Bob')],reverse=True):
                        tokens[min(span):max(span)+1] = [name]
                    text = ' '.join(tokens)
                    if {raw,text.casefold()}&strings:
                        continue
                    used.update(ids)
                    strings.update([raw,text.casefold()])
                    chosen.append((idx,text,y))
                    break
                else:
                    raise ValueError((part,y,len(chosen)))
        groups[part] = chosen
    batches = []
    for i in range(12):
        batch = groups['evaluation_ids'][6*i:6*i+6]
        random.Random(63401+i).shuffle(batch)
        batches.append(batch)
    rng.shuffle(groups['train_ids'])
    return batches+[groups['train_ids'][j:j+16] for j in range(0,144,16)]


def collect(path,model,out):
    start = now()
    batches = select(path)
    mid = now()
    predict = teacher(model,probabilities=True)
    meta = dict(select_ns=mid-start,load_ns=now()-mid,commit=subprocess.getoutput('git rev-parse HEAD'))
    out.mkdir()
    (out/'meta.json').write_text(json.dumps(meta)+'\n')
    with (out/'scores.jsonl').open('x') as f:
        for batch in batches:
            start = now()
            prob = predict([dict(text=text) for _,text,_ in batch])
            print(json.dumps(dict(ns=now()-start,ids=[i for i,_,_ in batch],scores=prob)),file=f,flush=True)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
