"""Profile whole-policy construction against the specialized R729 baseline."""
from r729 import build
from r733 import prepare, search, compile_policy, now, batches, np, sys, Path, save
from r730 import json


def greedy():
    _,policies,_ = build([(4,4)])
    nodes,masks = policies[0]
    return [batches(nodes,(4,4)),masks]


def run():
    ref = greedy()
    baseline = []
    for _ in range(7):
        start = now()
        result = greedy()
        baseline.append(now()-start)
        assert result==ref
    records = []
    for seed in range(73401,73406):
        arms = {}
        for j in range(3):
            for i in range(5):
                n = (1,4,8,16,32)[(i+j+seed)%5]
                start = now()
                pos,prefix = prepare()
                choices,indices = search(pos,prefix,seed,n)
                mid = now()
                policy = compile_policy(pos,prefix,choices)
                end = now()
                rec = arms.setdefault(str(n),dict(policy=policy,indices=indices,times=[]))
                assert rec['policy']==policy
                rec['times'].append([mid-start,end-mid])
        records.append(dict(seed=seed,arms=arms))
    return dict(greedy=ref,baseline=baseline,records=records)


if __name__=='__main__':
    save(Path(sys.argv[1])/'profile.json',run())
