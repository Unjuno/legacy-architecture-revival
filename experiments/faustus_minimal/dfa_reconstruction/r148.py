"""Replay frozen R147 components without fitting or searching for new structures."""
from collections import Counter
import json
from pathlib import Path
import sys
import time
import r110_family_generalization as m

def agreement(left, right):
    paths = {(0,0):1}
    for _ in range(64):
        nxt = Counter()
        for (i,j), n in paths.items():
            for a in range(2):
                nxt[left[0][2*i+a],right[0][2*j+a]] += n
        paths = nxt
    assert sum(paths.values()) == 2**64
    return sum(n for (i,j),n in paths.items()
               if ((left[1]>>i) ^ (right[1]>>j)) & 1 == 0)


def repair(machine,trace):
    t,mask = machine
    balance = [0]*4
    for q,y in trace:
        s = 0
        for c in m.WORDS[q]:
            s = t[2*s+int(c=='b')]
        balance[s] += 2*y-1
    for s,v in enumerate(balance):
        if v>0:
            mask |= 1<<s
        elif v<0:
            mask &= ~(1<<s)
    return t,mask


def evaluate(machine,gold):
    return dict(machine=machine,valid=m.grammar_valid(*machine),
                exact=m.equivalent(machine,gold),agree=agreement(machine,gold))


out = Path(sys.argv[1])
out.mkdir()
cat = m.build_catalog()
for seed in range(14701,14704):
    rows = list(map(json.loads,Path(f'results/r147/{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    with (out/f'{seed}.jsonl').open('x') as f:
        for i,r in enumerate(rows):
            gold = cat[r['target']][:2]
            donor = rows[(i+1)%256]['target']
            machines = {k:(tuple(r[k]['machine'][0]),r[k]['machine'][1]) for k in 'ABD'}
            machines['gold'] = gold
            for k in 'BD':
                t,a = machines[k]
                machines[k+'_repair'] = repair((t,a),r['trace'])
                for name,(u,b) in [('gold',gold),('other',cat[donor][:2]),('A',machines['A'])]:
                    machines[k+'_'+name+'_T'] = u,a
                    machines[k+'_'+name+'_M'] = t,b
            result = {k:evaluate(v,gold) for k,v in machines.items()}
            print(json.dumps(dict(target=r['target'],donor=donor,arms=result)),file=f)
            assert time.process_time()<180
print(m.cpu_model_name(),sys.version,time.process_time())
