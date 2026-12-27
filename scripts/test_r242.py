"""Scalar replay of the minority-mass calculation and selected outcomes."""
import json
from pathlib import Path
import random
import sys

root = Path(sys.argv[1])
rows = list(map(json.loads, (root/'runs.jsonl').open()))
logs = list(map(json.loads, (root/'allocations.jsonl').open()))
summary = json.loads((root/'summary.json').read_text())
assert len(rows)==len(logs)==768
for i, block in enumerate(summary['blocks']):
    tasks = rows[256*i:256*(i+1)]
    saved = logs[256*i:256*(i+1)]
    scores = []
    for r, a in zip(tasks, saved, strict=True):
        assert r['key']==a['key']
        bank = bytes.fromhex(r['B']['bank'])
        models = [bank[2+j*19:13+j*19] for j in range(bank[0])]
        errors = r['B']['errors']
        weights = [19**(max(errors)-e) for e in errors]
        bits = random.Random(r['key']+800000000).choices([0,1], k=128*70)
        minority = 0
        for j in range(0,len(bits),70):
            word = bits[j:j+70]
            yes = 0
            for table, weight in zip(models,weights,strict=True):
                state = 0
                for b in word:
                    state = table[2*state+b]
                if table[10] & (1<<state):
                    yes += weight
            minority += min(yes,sum(weights)-yes)
        scores.append(minority/(128*sum(weights)))
        assert scores[-1]==a['score']
    n = sum(r['gate'] for r in tasks)
    selected = set(sorted(range(256),key=lambda j:-scores[j])[:n])
    assert selected=={j for j,a in enumerate(saved) if a['selected']}
    for name, ids in [('probe',selected),('tie',{j for j,r in enumerate(tasks) if r['gate']})]:
        final = [r['A' if j in ids else 'B'] for j,r in enumerate(tasks)]
        assert sum(x['C'] for x in final)==block[name]['correct']
        assert sum(x['C_exact'] for x in final)==block[name]['exact']
print('Verified 768 scores, selections and paired outcomes')
