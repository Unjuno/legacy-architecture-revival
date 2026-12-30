"""Independent scalar replay of 16-round shared search."""
from itertools import permutations
import json
from pathlib import Path
import random
import sys

from test_r310 import audit,run

root = Path(sys.argv[1])
previous = list(map(json.loads,Path('results/r310/tasks.jsonl').read_text().splitlines()))
with open('results/r300/tasks.jsonl') as f, (root/'tasks.jsonl').open() as g, open('results/r309/tasks.jsonl') as h:
    for i,(r,row,old) in enumerate(zip(map(json.loads,f),map(json.loads,g),map(json.loads,h),strict=True)):
        block = 30001+i//128
        if i%128==0:
            source = list(map(json.loads,Path(f'results/r307/{block}P.jsonl').read_text().splitlines()))
        key = row['key']
        src = source[i%128]
        assert key==r['key']==old['key']==src['key']==block*1000+i%128
        trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
        examples = [(list(map(int,bin(q+1)[3:])),y) for q,y in trace]
        edges,mask = r['gold']
        gold = edges+[mask]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        cache = {}
        prev = previous[i]
        assert prev['key']==key
        graphs = set()
        for perm in permutations(range(1,5)):
            p = (0,)+perm
            graphs.add(bytes(p.index(edges[2*s+b]) for s in p for b in (0,1)))
        starts = [bytes.fromhex(old['G']['initial'])[:10]]+list(map(bytes.fromhex,prev['extra']))
        for arm in 'CRL':
            rec = row[arm]
            assert len(rec['reset'])==(0 if arm=='C' else 4)
            assert rec['path'][:8]==prev['GW']['path']
            assert rec['loss']<=prev['GW']['loss']
            assert not prev['GW']['covered'] or rec['covered']
            audit(rec,starts,'W',examples,cache,gold,test,truth,16,graphs)
assert i==383
print('Verified 18432 rounds, 3022848 visits and 147456 labels')
