"""Intern finite calibration outputs and replay the executable tables."""
import json
from pathlib import Path
import struct
import sys
from time import perf_counter_ns as now
from statistics import median
from r699 import tasks,likelihood,compile_scores,bit_scores,noisy,save
from r702 import RATES


def build():
    unique = {}
    addresses = []
    for a in range(65):
        for b in range(65):
            table = compile_scores(likelihood((a+1)/66,(b+1)/66))
            addresses.append(unique.setdefault(table,len(unique)))
    code = 'B' if len(unique)<=256 else 'H'
    return struct.pack('<4225'+code,*addresses),b''.join(unique),code


def verify(root):
    start = now()
    addresses,bank,code = build()
    compile_ns = now()-start
    step = struct.calcsize(code)
    for name,data in [('index',addresses),('bank',bank)]:
        path = root/name
        if path.exists():
            assert path.read_bytes()==data
        else:
            with path.open('xb') as f:
                f.write(data)
    times = []
    builds = []
    for s in range(70301,70306):
        data = json.loads(Path(f'results/r703/{s}.json').read_text())
        for j in range(100):
            batch = list(tasks(s*100+j+10000000))
            for k,p in RATES.items():
                a,b,_,_,cost,arms = data[k][j]
                start = now()
                idx, = struct.unpack_from('<'+code,addresses,(65*a+b)*step)
                table = bank[idx*729:(idx+1)*729]
                times.append(now()-start)
                builds.append(cost[2])
                for i,(target,rows,order) in enumerate(batch):
                    scores = bit_scores(noisy(rows,p),table)
                    top = sorted(order,key=lambda v:-scores[v])
                    assert arms['rebuild'][0][i]==(target if top[0]==target else top[1])
    n = len(bank)//729
    saving = median(builds)-median(times)
    return dict(count=n,bytes=len(bank)+len(addresses),compile_ns=compile_ns,
                median_ns=median(times),rebuild_ns=median(builds),
                crossover=int(compile_ns//saving)+1 if saving>0 else None,
                status='PASS' if n<423 else 'FAIL')


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = verify(root)
    print(result)
    path = root/'report.json'
    if path.exists():
        old = json.loads(path.read_text())
        assert all(old[k]==result[k] for k in ('count','bytes','status'))
    else:
        save(path,result)
