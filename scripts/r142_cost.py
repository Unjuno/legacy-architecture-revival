"""Descriptive trace overlap and component timings, excluding evaluation."""
import json
import sys
from pathlib import Path
from statistics import median

root = Path(sys.argv[1])
fit = json.loads((root/'fit.json').read_text())
blocks = {}
r143 = sys.argv[2:] == ['--r143']
start = 14301 if r143 else 14201
arms = ('fit','known','continue') + (('fit_exact','known_exact') if r143 else ())
for seed in range(start,start+3):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    block = blocks[seed] = {}
    for arm in arms:
        build = [r[arm]['build_ns'] for r in rows]
        run = [r[arm]['run_ns'] for r in rows]
        def describe(ns):
            return [min(ns)/1e6,median(ns)/1e6,max(ns)/1e6]
        both = [a+b for a,b in zip(build,run)]
        block[arm] = dict(build_ms=describe(build),run_ms=describe(run),
                          combined_ms=describe(both),total_ms=sum(both)/1e6,
                          same_trace=sum(r[arm]['trace']==r['fit']['trace'] for r in rows),
                          same_output=sum(r[arm]['chosen']==r['fit']['chosen'] for r in rows))
print(json.dumps(dict(fit_ms=fit['ns']/1e6,blocks=blocks),indent=2))
