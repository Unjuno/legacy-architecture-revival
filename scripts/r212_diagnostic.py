"""Post hoc paired input ablation and mismatch audit."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])


def loss(model,trace):
    errors = 0
    for q,y in trace:
        state = 0
        for bit in bin(q+1)[3:]:
            state = model[2*state+int(bit)]
        errors += ((model[10]>>state)&1)!=y
    return errors


def read(name):
    return map(json.loads,(root/(name+'.jsonl')).open())


with (root/'diagnostic.jsonl').open('x') as out:
    for task,r,s in zip(read('tasks'),read('runs'),read('scores'),strict=True):
        assert task['key']==r['key']==s['key']
        errors = {a:loss(r[a]['model'],task['trace']) for a in
                  ('catalogue','consensus','assisted','zero','direct')}
        assert len({v for k,v in errors.items() if k!='direct'})==1
        record = dict(key=s['key'],errors=errors,
                      input_delta=s['assisted']['exact']-s['zero']['exact'],
                      gold_excess=sum(task['noise'])-errors['catalogue'])
        assert record['gold_excess']>=0
        print(json.dumps(record),file=out)
