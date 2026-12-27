"""Post hoc repeat error pairs. Gold is used only for evaluation."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
from test_r310 import run

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
root = Path(sys.argv[1])
pairs = Counter()
with (root/'tasks.jsonl').open() as f:
    for r in map(json.loads,f):
        t,b = r['gold']
        first = {}
        for q,y in r['R']['trace']:
            ok = 'correct' if run(t+[b],words[q])==y else 'wrong'
            if q in first:
                pairs[first[q]+'_'+ok] += 1
            else:
                first[q] = ok
print(json.dumps(pairs,indent=2))
