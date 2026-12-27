"""Post hoc partition of losses conditional on topology coverage."""
import json
from pathlib import Path
import sys
from collections import Counter
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import m

counts = {a:Counter() for a in 'BAEL'}
with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for row in map(json.loads,src):
        noise = sum(m.accepts(*row['gold'],m.WORDS[q])!=y for q,y in row['trace'])
        for a,c in counts.items():
            rec = row['data'][a]['arms']['J']['records']['1024']
            if rec['covered']:
                assert noise>=rec['loss']
            label = ('missing' if not rec['covered'] else 'exact' if rec['exact']
                     else 'tie' if rec['loss']==noise else 'strict')
            c[label]+=1
print(json.dumps(counts,indent=2))
