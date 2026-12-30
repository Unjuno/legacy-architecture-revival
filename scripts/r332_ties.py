"""Post hoc count of recoverable ties and observed cost crossings."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
from test_r310 import fit

root = Path(sys.argv[1])
summary = json.loads((root/'summary.json').read_text())
words = [w for n in range(9) for w in product((0,1),repeat=n)]
out = {}
for a in ('32','128','512'):
    counts = Counter()
    with (root/'tasks.jsonl').open() as f:
        for r in map(json.loads,f):
            target,b = r['gold']
            data = bytes.fromhex(r[a]['bank'])
            if bytes(target) not in {data[j:j+10] for j in range(0,len(data),10)}:
                counts['missing'] += 1
                continue
            examples = [(words[q],y) for q,y in r['trace']]
            loss,mask = fit(target,examples)
            best = fit(data[:10],examples)[0]
            assert best<=loss
            if loss>best:
                counts['strict'] += 1
            elif mask!=b:
                counts['mask_at_minimum'] += 1
            elif not r[a]['exact']:
                counts['recoverable_tie'] += 1
            else:
                counts['exact'] += 1
    excess = summary[a]['local_ms']-summary['I']['local_ms']
    out[a] = dict(stages=counts,time_only_index_crossing=summary['index_ms']/excess if excess>0 else None)
print(json.dumps(out,indent=2))
