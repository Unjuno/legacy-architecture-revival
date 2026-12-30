"""Choose verification probes for likelihood on each clean prefix."""
import itertools as it
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS, compile_policy

patterns = list(it.product((-1,0,1),repeat=3))[:13]


def bit(x,rule):
    p,d = rule
    return int(next((x[k]*s for k,s in zip(p,d) if x[k]),0)>0)


def build(base):
    questions = {k:v for k,v in base['queries'].items() if len(k)<6}
    actions = [-1]*512
    clean = {}
    for j,o in enumerate(ORDERS):
        prefix = ''
        for _ in range(6):
            prefix += str(bit(questions[prefix],o))
        assert prefix not in clean
        clean[prefix] = j
    for i in range(64):
        prefix = format(i,'06b')
        probes = patterns[:3]
        if prefix in clean:
            j = clean[prefix]
            others = [o for k,o in enumerate(ORDERS) if k!=j]
            weights = [19**sum(bit(questions[prefix[:z]],o)==int(prefix[z])
                               for z in range(6)) for o in others]
            factors = [[19 if bit(x,o)==bit(x,ORDERS[j]) else 1 for o in others]
                       for x in patterns]
            def loss(triple):
                a,b,c = (factors[k] for k in triple)
                return sum(w*x*y*z for w,x,y,z in zip(weights,a,b,c))
            triple = min(it.combinations_with_replacement(range(13),3),key=loss)
            probes = [patterns[k] for k in triple]
            suffix = ''.join(str(bit(x,ORDERS[j])) for x in probes)
            actions[int(prefix+suffix,2)] = j
        for depth,x in enumerate(probes):
            for path in it.product('01',repeat=depth):
                questions[prefix+''.join(path)] = x
    return dict(queries=questions,actions=actions)


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    base = json.loads(Path('results/r476/retry/V.json').read_text())
    start = clock()
    policy = build(base)
    packed = compile_policy(policy)
    elapsed = clock()-start
    (root/'P.json').write_text(json.dumps(policy)+'\n')
    (root/'meta.json').write_text(json.dumps(dict(build_ns=elapsed,payload_bytes=len(packed),
        python=sys.version,cpu=list(os.sched_getaffinity(0)),revision=subprocess.getoutput('git rev-parse HEAD'),
        model=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
        MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo')),indent=2)+'\n')
