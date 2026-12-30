"""Local batch label service and warm acquisition through compilation."""
from r731 import SCHEDULES, GRID, Path, json, sys, save
from r729 import now, random, RULES, BAGS, facts
from r694 import compile_rule


def batches(nodes,schedule):
    rounds = []
    depth = 0
    for size in schedule:
        requests = []
        for prefix in range(1<<depth):
            node = (1<<depth)-1+prefix
            request = []
            for _ in range(size):
                request.append(nodes[node])
                node = 2*node+1
            requests.append(tuple(request))
        rounds.append(requests)
        depth += size
    return rounds


def acquire(policy,order,service):
    rounds,masks = policy
    prefix = 0
    for requests in rounds:
        for answer in service(requests[prefix]):
            prefix = prefix*2+answer
    mask = masks[prefix]
    key = next(k for k in order if mask&(1<<k))
    return prefix,key,compile_rule(key)


def trials(seed):
    rng = random.Random(seed)
    for m,a in GRID:
        for _ in range(100):
            yield rng.randrange(15),rng.sample(range(15),15),[rng.randrange(100) for _ in range(8)],m,a


def run(seed,trees):
    policies,costs = [],[]
    for (nodes,masks),schedule in zip(trees,SCHEDULES,strict=True):
        start = now()
        policies.append((batches(nodes,schedule),masks))
        costs.append(now()-start)
    rows = []
    for i,(key,order,draws,m,a) in enumerate(trials(seed)):
        def service(request):
            result = []
            for idx in request:
                y = bool(RULES[key](facts(BAGS[idx])))
                result.append(y^(next(noise)<(m if y else a)))
            return result

        times = [[] for _ in policies]
        outputs = [None]*4
        for j in range(4):
            for r in range(4):
                mode = (i+j+r*(1+2*(i%2)))%4
                noise = iter(draws)
                start = now()
                leaf,pick,program = acquire(policies[mode],order,service)
                times[mode].append(now()-start)
                assert next(noise,None) is None
                assert outputs[mode] in (None,[leaf,pick])
                outputs[mode] = [leaf,pick]
        rows.append([outputs,times])
    return dict(setup=costs,data=rows)


if __name__=='__main__':
    trees = json.loads(Path('results/r731/policies.json').read_text())['policies']
    for seed in range(73201,73206):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed,trees))
