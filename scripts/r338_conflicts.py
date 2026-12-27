"""Post hoc first-conflict diagnostics, using labels only for evaluation."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
from test_r310 import run

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
counts = Counter()
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for row in map(json.loads,f):
        first = {}
        for j,(q,y) in enumerate(row['R']['trace'][:-1]):
            if first.setdefault(q,y)==y:
                continue
            t,b = row['gold']
            gold = t+[b]
            third,value = row['T']['trace'][j+1]
            assert third==q
            tag = 'correct' if value==run(gold,words[q]) else 'wrong'
            delta = int(row['T']['exact'])-int(row['U']['exact'])
            counts[tag] += 1
            counts[tag+'_'+{-1:'lost',0:'same',1:'gained'}[delta]] += 1
            counts['R_U_different_trace'] += row['R']['trace']!=row['U']['trace']
            counts['different_model'] += row['T']['model']!=row['U']['model']
            pool = bytes.fromhex(row['pool'])
            counts['target_missing'] += not any(pool[k+1:k+12]==bytes(gold) for k in range(0,len(pool),12))
            break
print(json.dumps(counts,indent=2))
