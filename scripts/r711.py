"""Cache finite R694 feature contributions, not decisions."""
from itertools import combinations_with_replacement, combinations
import json
from r710 import panels, execute, dense, noisy, now, np, sys, Path, features, save
from r707 import PAIRS


def build():
    index, cells = {}, []
    for size in range(3,7):
        for bag in combinations_with_replacement(range(5),size):
            active = set(combinations(bag,2))
            index[bag] = len(cells)
            for y in (0,1):
                cells.append([3-y-2*(pair in active) for pair in PAIRS])
    return index,np.eye(4,dtype=np.uint8)[cells]


def run(seed):
    ref = json.loads(Path(f'results/r710/{seed}.json').read_text())
    start = now()
    index,table = build()
    setup = now()-start
    for bag,i in index.items():
        for y in (0,1):
            assert table[i+y].tolist()==features([(bag,y)])

    def cached(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    times = []
    for i,((batch,rates,bags),(archive,_)) in enumerate(zip(panels(seed),ref,strict=True)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        pair = [[],[]]
        for r in range(3):
            for j in range(2):
                m = (i+r+j)%2
                encoder = (dense,cached)[m]
                start = now()
                out,_,_ = execute(obs,orders,bags,2,encoder)
                pair[m].append(now()-start)
                assert out==archive[2]
        times.append(pair)
    return dict(setup=setup,entries=len(index),payload=table.nbytes,times=times)


if __name__=='__main__':
    root = Path(sys.argv[1])
    for seed in range(71001,71006):
        save(root/f'{seed}.json',run(seed))
