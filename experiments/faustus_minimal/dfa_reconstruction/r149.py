"""Conditional mask reconstruction. Only the diagnostic T arm receives gold transitions."""
import json
from pathlib import Path
import sys
import time
import r110_family_generalization as m


def solve(t,trace,hint):
    loss = [sum(m.accepts(t,a,m.WORDS[q])!=y for q,y in trace) for a in range(16)]
    valid = [a for a in range(16) if m.grammar_valid(t,a)]
    choices = dict(direct=hint,zero=loss.index(min(loss)),
                   guided=min(range(16),key=lambda a:(loss[a],(a^hint).bit_count())),
                   minimal=min(valid,key=loss.__getitem__))
    return dict(loss=loss,choices=choices)


out = Path(sys.argv[1])
out.mkdir()
cat = m.build_catalog()
for seed in range(14701,14704):
    with (out/f'{seed}.jsonl').open('x') as f:
        for line in Path(f'results/r147/{seed}.jsonl').read_text().splitlines():
            r = json.loads(line)
            gold = cat[r['target']][:2]
            result = dict(target=r['target'])
            for name,t in [('T',gold[0]),('A',tuple(r['A']['machine'][0]))]:
                v = solve(t,r['trace'],r['D']['machine'][1])
                v['exact'] = {k:m.equivalent((t,a),gold) for k,a in v['choices'].items()}
                result[name] = v
            print(json.dumps(result),file=f)
            assert time.process_time()<120
print(time.process_time())
