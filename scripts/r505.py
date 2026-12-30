"""Feed frozen R504 tasks and fitted arrays to the native runner."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
stable = sys.argv[3:]==['stable']
if stable:
    from r504 import local
changes = []
quality = []
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
src = Path('results/r504')
arms = ['dp','cheap','50401','50402','50403']
lines = []
nets = []
for seed in arms[2:]:
    net = np.load(src/f'{seed}.npz')
    nets.append(dict(net))
    for j in [0,2,1,3]:
        lines.append(' '.join(map(str,net[f'arr_{j}'].ravel().tolist())))
tasks = (src/'tasks.jsonl').read_text().splitlines()[1024:]
totals = np.zeros((2,5),dtype=int)
for task,row in zip(tasks,(src/'runs.jsonl').read_text().splitlines(),strict=True):
    t,r = json.loads(task),json.loads(row)
    e,o,d = t['edges'],t['order'],t['d']
    pairs = [[i,j] for i in range(8) for j in range(i+1,8) if [i,j] not in e and [j,i] not in e]
    truth = [max(g,key=lambda v:tuple((v>>i&1)*d[i] for i in o)) for g in t['groups']]
    picks = [r['picks'][k] for k in arms]
    if stable:
        x = local(list(map(tuple,e)))
        old = picks.copy()
        for j,net in enumerate(nets):
            z = np.maximum(0,x@net['arr_0']+net['arr_2'])@net['arr_1']+net['arr_3']
            picks[j+2] = int(np.floor(z*1e10+.5).argmin())
        if old!=picks:
            changes.append(dict(row=len(quality),old=old,new=picks))
    wins = [int(np.equal(truth,r['branches'][j]['winners']).sum()) for j in picks]
    quality.append(wins)
    totals += [picks,wins]
    lines.append(' '.join(map(str,sum(e+pairs,[])+list(map(o.index,range(8)))+d+picks+wins+sum(t['groups'],[])+truth)))
meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),cpu=list(os.sched_getaffinity(0)),
            hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
            MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'),
            compiler=subprocess.getoutput('g++ --version | head -1'),python=sys.version,numpy=np.__version__)
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
proc = subprocess.run([sys.argv[2]]+sys.argv[3:],input='\n'.join(lines)+'\n',capture_output=True,text=True)
(root/'raw.txt').write_text(proc.stdout+proc.stderr)
proc.check_returncode()
times = np.zeros((22,6))
for line in proc.stdout.splitlines():
    seed,job,a,ns,total = map(int,line.split())
    assert total==totals[job//3,a] and not times[seed-50500,job]
    times[seed-50500,job] = ns/512
assert times.min()>0
def stats(v):
    return np.sort(v[1:])[[0,5,10,15,20]].tolist()
report = dict(changes=changes,winners=np.sum(quality,axis=0).tolist(),ns=[stats(v) for v in times.T],
              ratios=[stats(times[:,j]/times[:,j//3*3+2]) for j in [0,1,3,4]])
ratio = report['ratios'][0]
report['status'] = 'PASS' if ratio[1]>=2 else 'FAIL' if ratio[3]<2 else 'UNCERTAIN'
(root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
