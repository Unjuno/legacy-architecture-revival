"""Round lower bound and two-batch decision table."""
from r745 import KEYS
from functools import lru_cache
from subprocess import Popen, PIPE
from r747 import partition, orbits, BAGS, MASKS, FULL, compile_triple, Path, sys, save


def fixed_bound():
    pure = sum(1<<i for i,k in enumerate(KEYS) if len(set(k))==1)
    assert pure.bit_count()==5 and max((m&pure).bit_count() for m in MASKS)==1
    groups = [sorted([m.bit_count() for m in MASKS if bool(m&pure)==flag],reverse=True)
              for flag in (True,False)]
    bounds = [sum(groups[0][:k])+sum(groups[1][:9-k]) for k in range(4,10)]
    return dict(maxima=bounds,required=9+2*(35-10))


def run(proc):
    print(*MASKS,file=proc.stdin,flush=True)

    @lru_cache(None)
    def separate(cell):
        print(cell,file=proc.stdin,flush=True)
        answer = proc.stdout.readline().strip()
        if answer=='-':
            return None
        ids = list(map(int,answer.split()))
        assert len(ids)==5 and all(0<=i<126 for i in ids)
        return ids

    bound = fixed_bound()
    reps,_ = orbits()
    def remaining(first):
        cell = FULL
        for i in first:
            cell &= ~MASKS[i]
        return cell.bit_count(),first
    for trial,first in enumerate(sorted(reps,key=remaining),1):
        cells = partition(first)
        policy = {}
        for bits,cell in sorted(cells.items(),key=lambda x:-x[1].bit_count()):
            choice = separate(cell)
            if choice is None:
                break
            policy[bits] = choice
        else:
            decoder = {}
            for k in range(35):
                f = compile_triple(k)
                def bits(ids):
                    return ''.join(str(int(bool(f(BAGS[i])))) for i in ids)
                prefix = bits(first)
                decoder[prefix+bits(policy[prefix])] = k
            assert len(decoder)==35
            return dict(bound=bound,trial=trial,first=list(first),policy=policy,
                        decoder=decoder,status='PASS' if max(bound['maxima'])<bound['required'] else 'UNCERTAIN')
    return dict(status='FAIL',bound=bound)


if __name__=='__main__':
    with Popen([sys.argv[2]],stdin=PIPE,stdout=PIPE,text=True) as proc:
        report = run(proc)
        proc.stdin.close()
        assert proc.wait()==0
    print(report['status'],report['bound'],report.get('trial'))
    save(Path(sys.argv[1])/'report.json',report)
