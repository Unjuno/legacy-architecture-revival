"""Build a 4+4+1 policy by allowing two surviving keys after eight labels."""
import json
from r749 import Popen, PIPE, lru_cache, MASKS, Path, sys, save, partition, orbits, BAGS, compile_triple
from r743 import FIRST


def candidates():
    yield FIRST
    yield json.loads(Path('results/r748/report.json').read_text())['witness']['first']
    reps,_ = orbits()
    yield from sorted(reps,key=lambda x:(max(c.bit_count() for c in partition(x).values()),x))


def run(proc):
    print(*MASKS,file=proc.stdin,flush=True)

    @lru_cache(None)
    def separate(cell):
        print(cell,file=proc.stdin,flush=True)
        answer = proc.stdout.readline().strip()
        if answer=='-':
            return None
        ids = list(map(int,answer.split()))
        assert len(ids)==4 and all(0<=i<126 for i in ids)
        return ids

    for trial,first in enumerate(candidates(),1):
        second = {}
        for bits,cell in sorted(partition(first).items(),key=lambda x:-x[1].bit_count()):
            probes = separate(cell)
            if probes is None:
                break
            second[bits] = probes
        else:
            last,decoder = {},{}
            for k in range(35):
                f = compile_triple(k)
                def answers(ids):
                    return ''.join(str(int(bool(f(BAGS[i])))) for i in ids)
                prefix = answers(first)
                history = prefix+answers(second[prefix])
                decoder.setdefault(history,[]).append(k)
            for history,keys in decoder.items():
                assert len(keys)<=2
                if len(keys)==2:
                    last[history] = next(i for i,m in enumerate(MASKS)
                                         if ((m>>keys[0])^(m>>keys[1]))&1)
            return dict(status='PASS',trial=trial,first=list(first),second=second,
                        last=last,groups=decoder)
    return dict(status='FAIL')


if __name__=='__main__':
    with Popen([sys.argv[2]],stdin=PIPE,stdout=PIPE,text=True) as proc:
        report = run(proc)
        proc.stdin.close()
        assert proc.wait()==0
    print(report['status'],report.get('trial'))
    save(Path(sys.argv[1])/'report.json',report)
