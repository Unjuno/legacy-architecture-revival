"""Separate paid-once construction from resident calls on the same task."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
with (root/'inputs.jsonl').open() as src:
    rows = list(map(json.loads,src))
assert len(rows)==2304
summary = json.loads((root/'summary.json').read_text())
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
stage = {k:np.mean([x[k+'_ns'] for x in rows])/1e6 for k in
         ('initial','extra','pack','compile','build')}
build = stage['build']+setup/len(rows)
teacher = build-stage['compile']
student_us = summary['mean_us']['c']
teacher_us = summary['narrow']['speed']*student_us
gain = teacher_us-student_us
cost = dict(setup_ms=setup,stages_ms=stage,student_ms=build,teacher_estimate_ms=teacher,
            teacher_us=teacher_us,student_us=student_us,
            break_even_batches=stage['compile']*1000/gain if gain>0 else None,
            amortized_ms={n:dict(teacher=teacher+n*teacher_us/1000,
                                 student=build+n*student_us/1000)
                          for n in (100,10000,1000000)})
print(json.dumps(cost,indent=2))
