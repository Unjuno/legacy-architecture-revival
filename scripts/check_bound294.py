"""Compare native lower bounds to string grouping and completed machines."""
import ctypes as ct
import random
import sys
from collections import defaultdict

fn = ct.CDLL(sys.argv[1]).bound294
fn.argtypes = [ct.c_int]*3+[ct.c_void_p]*3
rng = random.Random(29400)
n = 128
tables = (ct.c_uint8*(10*n))(*(rng.randrange(5) for _ in range(10*n)))
out = (ct.c_int32*n)()
checks = strict = 0
for run in range(8):
    trace = [(rng.randrange(1,512),rng.randrange(2)) for _ in range(38)]
    trace += [(511,0),(511,1)]
    obs = (ct.c_int32*80)(*(v for pair in trace for v in pair))
    for depth in range(1,10):
        expected = []
        for i in range(n):
            full = tables[10*i:10*i+10]
            resolved,missing,final = [defaultdict(lambda:[0,0]) for _ in range(3)]
            for q,y in trace:
                h = 0
                key = None
                word = bin(q)[3:]
                for j,ch in enumerate(word):
                    slot = 2*h+int(ch)
                    if key is None and slot>=depth:
                        key = (slot,word[j+1:])
                    h = full[slot]
                final[h][y] += 1
                if key is None:
                    resolved[h][y] += 1
                else:
                    missing[key][y] += 1
            old,extra,complete = [sum(map(min,d.values())) for d in (resolved,missing,final)]
            assert old<=old+extra<=complete
            strict += int(extra>0)
            expected.append((old,old+extra))
        for flag in (0,1):
            assert fn(n,depth,flag,tables,obs,out)==0
            assert list(out)==[pair[flag] for pair in expected]
            checks += n
assert strict>0
print(checks,'scalar bound checks passed')
