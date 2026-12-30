"""Round lower bound and two-batch decision table."""
from r745 import separate, KEYS
from r747 import partition, orbits, BAGS, MASKS, FULL, compile_triple, Path, sys, save


def fixed_bound():
    pure = sum(1<<i for i,k in enumerate(KEYS) if len(set(k))==1)
    assert pure.bit_count()==5 and max((m&pure).bit_count() for m in MASKS)==1
    groups = [sorted([m.bit_count() for m in MASKS if bool(m&pure)==flag],reverse=True)
              for flag in (True,False)]
    bounds = [sum(groups[0][:k])+sum(groups[1][:9-k]) for k in range(4,10)]
    return dict(maxima=bounds,required=9+2*(35-10))


def run():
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
            choice = separate(cell,5)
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
    report = run()
    print(report['status'],report['bound'],report.get('trial'))
    save(Path(sys.argv[1])/'report.json',report)
