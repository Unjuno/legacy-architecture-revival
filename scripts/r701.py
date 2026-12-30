"""Independent calibration replication with repeated source controls."""
import random
from math import log,sqrt
from pathlib import Path
import sys
from r699 import fits,REGIMES,CHANNELS,route,save


def run(seed):
    weights = fits(seed-200)
    rng = random.Random(seed)
    rows = []
    for _ in range(2000):
        u = [rng.random() for _ in range(32)]
        episode = []
        for k in REGIMES:
            errors = [x<CHANNELS[k][i%2] for i,x in enumerate(u)]
            for n in (32,8):
                a,b = [sum(errors[j:n:2])*(32//n) for j in range(2)]
                choices = [route(weights,16,a,b,c) for c in (0,1)]
                odds = sum(t*(v-w) for t,v,w in zip((16-a,a,b,16-b),weights[1],weights[0]))
                assert abs(odds)>1e-10 and choices==[int(odds>0)]*2
                episode.append([a,b,*choices])
        rows.append(episode)
    return rows


if __name__=='__main__':
    root = Path(sys.argv[1])
    radius = sqrt(log(320)/20000)
    all_rows = []
    for seed in range(70101,70106):
        rows = run(seed)
        save(root/f'{seed}.json',rows)
        all_rows.extend(rows)
    result = {}
    for j,design in enumerate(['independent','repeated']):
        stats = {}
        for i,k in enumerate(REGIMES):
            for start in (0,1):
                count = sum(row[2*i+j][2+start]!=i for row in all_rows)
                rate = count/10000
                lo,hi = max(0,rate-radius),min(1,rate+radius)
                status = 'PASS' if hi<=.05 else 'FAIL' if lo>.05 else 'UNCERTAIN'
                stats[k+('_false' if start==i else '_miss')] = dict(count=count,interval=[lo,hi],status=status)
        result[design] = stats
    save(root/'report.json',result)
    print(result)
