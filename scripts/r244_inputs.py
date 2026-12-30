"""Adapt verified R242 observations to the grouped R238 deployment format."""
import json
from pathlib import Path
import sys

base = Path('results/r242')
rows = list(map(json.loads,(base/'runs.jsonl').open()))
alloc = list(map(json.loads,(base/'allocations.jsonl').open()))
assert len(rows)==len(alloc)==768
for policy in ('stop','tie','probe'):
    dest = Path(sys.argv[1])/policy
    dest.mkdir()
    with (dest/'scores.jsonl').open('x') as scores, (dest/'acquired.jsonl').open('x') as logs:
        for i in range(0,768,256):
            seed = rows[i]['key']//1000
            with (dest/f'{seed}.jsonl').open('x') as labels:
                for r,a in zip(rows[i:i+256],alloc[i:i+256],strict=True):
                    key = r['key']
                    assert key==a['key']
                    extend = {'stop':False,'tie':r['gate'],'probe':a['selected']}[policy]
                    x = r['A' if extend else 'B']
                    bank = bytes.fromhex(x['bank'])
                    assert len(bank)==306 and len(x['compiled'])==11
                    outputs = {k:list(bytes.fromhex(x[k+'_labels'])) for k in 'DAC'}
                    print(json.dumps(dict(key=key,outputs=outputs)),file=labels)
                    rec = {k:[x[k]/64] for k in 'DAC'}
                    rec.update(key=key,dominant=bool(bank[1]),C_exact=x['C_exact'],D_exact=x['D_exact'])
                    print(json.dumps(rec),file=scores)
                    shared = r['common_ns']+r['B']['select_ns']+r['gate_ns']
                    if extend:
                        shared += x['select_ns']
                    log = dict(key=key,model=list(bank[2:13]),compiled=x['compiled'],bank=x['bank'],
                               total_ns=shared,teacher_ns=x['bank_ns'],compile_ns=x['compile_ns'])
                    print(json.dumps(log),file=logs)
