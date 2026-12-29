"""Compare emitted probes and decoded orders across ticket partitions."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import compile_policy, acquire
from experiments.faustus_minimal.priority_lottery import compile_lottery, acquire_lottery, UNITS


class Ticket:
    def randrange(self,n):
        assert n==UNITS
        return self.value


def check(mix,full):
    packed = compile_lottery(mix,full=full)
    trees = [compile_policy(t,depth=10) for _,_,t in mix]
    rng = Ticket()
    tests = 0
    for i in range(1024):
        start = 0
        for j,w in enumerate([w[i//16] for _,w,_ in mix]+[UNITS]):
            if not w or start==UNITS:
                continue
            end = min(start+w,UNITS)
            for ticket in {start,end-1}:
                rng.value = ticket
                for guard in (0,1,2):
                    probes = []
                    def ask(x):
                        probes.append(x)
                        return guard if len(probes)==11 else 2*((i>>(10-len(probes)))&1)
                    actual = acquire_lottery(packed,ask,rng)
                    assert len(probes)==11 and probes[-1]==(0,0,0)
                    observed = probes.copy()
                    probes.clear()
                    if j<len(trees):
                        assert actual==acquire(trees[j],ask,depth=10) and probes==observed
                    else:
                        assert actual is None
                    tests += 1
            start = end
    return tests


for k,full in [(495,False),(499,False),(499,True)]:
    mix = json.loads(Path(f'results/r{k}/mix.json').read_text())
    print(k,full,check(mix,full))
    for bad in (-1,True,UNITS+1):
        try:
            compile_lottery([(0,[bad]*64,mix[0][2])])
        except ValueError:
            continue
        raise AssertionError(bad)
assert compile_policy(json.loads(Path('results/r485/l1m1.json').read_text()),depth=10)==Path('results/r486/policy.bin').read_bytes()
