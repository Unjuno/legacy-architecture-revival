"""Replay winning policies and analyze paired optimizer seeds."""
from statistics import mean, median
import random
from check_r755 import execute, keys, sys, json, Path


def analyze(rows):
    data = {(r['seed'], r['mode']):r for r in rows}
    modes = ['random', 'local', 'learned']
    seeds = range(7580,7592)
    assert len(rows) == len(data) == 36
    for seed in seeds:
        first = data[seed, 'local']['trials'][:8]
        for mode in modes:
            r = data[seed,mode]
            assert len(r['trials']) == 32
            assert all(sorted(t['tokens']) == list(range(13)) for t in r['trials'])
            assert all(a['order'] == b['order'] and a.get('total') == b.get('total')
                       for a,b in zip(first,r['trials']))
            depths = [[execute(r['tree'],k,f,16) for f in range(-1,16)] for k in keys]
            assert r['total'] == sum(x[0] for x in depths)
            assert r['total'] == min([249]+[t['total'] for t in r['trials'] if 'total' in t])
    result = {}
    for mode in modes:
        group = [data[s,mode] for s in seeds]
        times = [r['wall_s'] for r in group]
        scores = [r['total'] for r in group]
        timed = [min([249]+[t['total'] for t in r['trials']
                             if 'total' in t and t['elapsed'] <= 0.5]) for r in group]
        result[mode] = dict(totals=scores, mean=mean(scores)/35, timed_mean=mean(timed)/35,
                            seconds=[min(times),median(times),max(times)],
                            valid=sum('total' in t for r in group for t in r['trials']))
    delta = [(data[s,'local']['total']-data[s,'learned']['total'])/35 for s in seeds]
    rng = random.Random(759)
    boot = sorted(mean(rng.choices(delta,k=12)) for _ in range(10000))
    lo, hi = boot[249],boot[9749]
    result.update(delta=mean(delta),interval=[lo,hi],
                  decision='PASS' if lo>=0.1 else 'FAIL' if hi<0.1 else 'UNCERTAIN')
    return result


if __name__ == '__main__':
    result = analyze(list(map(json.loads,Path(sys.argv[1]).read_text().splitlines())))
    print(result)
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)
