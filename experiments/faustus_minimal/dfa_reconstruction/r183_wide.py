"""Same R180 full scan, keep the complete shortlist digest per task."""
import sys, time, json, resource, subprocess, hashlib
from pathlib import Path
import numpy as np
from active_policy import policy,m

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
start = time.perf_counter_ns()
data = ''.join(f'{q} {y}\n' for r in rows for q,y in r['trace'])
raw = subprocess.check_output([sys.argv[2],'wide'],input=data,text=True).splitlines()
pools = [np.fromstring(line,sep=' ',dtype=int) for line in raw[1:]]
ready = time.perf_counter_ns()
logs = []
for r,entry in zip(rows,pools,strict=True):
    def answer(q,j):
        return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][40+j]
    pool = entry[1:].reshape(1024,12)
    log = policy(pool,'active',None,answer,16)
    log.update(model=pool[log['selected'],1:].tolist(),ticks=int(entry[0]))
    logs.append(log)
meta = dict(total_ns=time.perf_counter_ns()-start,scan_ns=ready-start,header=raw[0],
            child_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
for entry,log in zip(pools,logs):
    log['digest'] = hashlib.sha256(entry[1:].astype(np.uint8).tobytes()).hexdigest()
assert time.process_time()<360
with (root/'wide.json').open('x') as fh:
    json.dump(dict(meta=meta,logs=logs),fh)
