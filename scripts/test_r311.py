"""Check minimality, path edits and all aligned distances independently."""
import itertools
import json
from pathlib import Path
import sys


def read(path):
    return list(map(json.loads,Path(path).read_text().splitlines()))


def end(t,q,state=0):
    for b in bin(q+1)[3:]:
        state = t[2*state+int(b)]
    return state


def move(parents,k):
    lane,j = divmod(k,41)
    t = parents[lane].copy()
    if j:
        slot,v = divmod(j-1,4)
        t[slot] = v+(v>=t[slot])
    return t


data = [read(f'results/r{n}/tasks.jsonl') for n in (300,309,310)]
results = read(Path(sys.argv[1])/'tasks.jsonl')
for i,(task,old,row,result) in enumerate(zip(*data,results,strict=True)):
    block = 30001+i//128
    if i%128==0:
        source = read(f'results/r307/{block}P.jsonl')
    src = source[i%128]
    assert task['key']==old['key']==row['key']==result['key']==src['key']==block*1000+i%128
    t,mask = task['gold']
    assert {end(t,q) for q in range(31)}==set(range(5))
    assert len({tuple((mask>>end(t,q,s))&1 for q in range(31)) for s in range(5)})==5
    variants = []
    for perm in itertools.permutations(range(1,5)):
        p = (0,)+perm
        variants.append([p.index(t[2*s+b]) for s in p for b in (0,1)])
    trace = task['trace']+[[s['q'],s['y']] for s in src['steps']]
    labels = [[y for q,y in trace if end(t,q)==s] for s in range(5)]
    votes = [v.count(1)-v.count(0) for v in labels]
    assert votes==result['balances']
    assert sum(v.count(1-((mask>>s)&1)) for s,v in enumerate(labels))==result['gold_loss']
    for arm in ('GI','GA','GW','BI','BA','BW'):
        parents = [list(bytes.fromhex(old[arm[0]]['initial'])[:10])]+[list(bytes.fromhex(x)) for x in row['extra']]
        rounds = []
        for moves in row[arm]['path']:
            rounds.append([min(sum(x!=y for x,y in zip(u,v)) for v in variants) for u in parents])
            parents = [move(parents,k) for k in moves]
        rec = result[arm]
        assert len(rounds)==8 and rounds==rec['rounds']
        assert rec['distance']==min(map(min,rounds))
        if row[arm]['exact']:
            reason = 'exact'
        elif row[arm]['covered']:
            reason = 'selection_lower' if row[arm]['loss']<result['gold_loss'] else 'selection_tie'
        elif rec['distance']>1:
            reason = 'absent'
        else:
            reason = 'mask_tie' if sum(min(v.count(0),v.count(1)) for v in labels)==result['gold_loss'] else 'mask_strict'
        assert rec['reason']==reason
assert i==383
print('Verified 384 minimal targets, 73728 parent distances and 2304 classifications')
