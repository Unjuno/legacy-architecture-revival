"""Use a single gather to recover all R719 features."""
from r719 import (encoders, np, now, panels, TEST, noisy, execute, save, json,
                  Path, sys, SELF, OTHER)


def fused_encoders():
    index,offsets,match,setup,encode,_,original = encoders()
    start = now()
    packed = np.empty((len(match),17),dtype=np.uint8)
    packed[:,:15] = match[:,SELF+OTHER]
    for bag,i in index.items():
        for y in (0,1):
            packed[i+y,15:] = y,offsets[bag]+y
    setup.append(now()-start)

    def fused(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        block = packed[ids]
        totals = block.reshape(len(rows),8,17).sum(1,dtype=np.uint8)
        best = 9*totals[:,:5].max(1)+totals[:,5:15].max(1)
        return np.concatenate((np.bincount(totals[:,15],minlength=9),
                               np.bincount(block[:,16],minlength=40),
                               np.bincount(best,minlength=81)))

    return setup,encode,original,fused


def run(seed):
    raw = json.loads(Path(f'results/r719/{seed}.json').read_text())
    model = [np.array(a) for a in raw['model']]
    setup,encode,original,fused = fused_encoders()
    times = []
    arms = [(None,0,original),(model,1,original),(model,1,fused)]
    for i,((batch,rates,bags),(archive,_)) in enumerate(zip(panels(seed,TEST),raw['data'],strict=True)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        pair = [[],[],[]]
        for j in range(3):
            for r in range(3):
                m = (i+j+r)%3
                start = now()
                out,_ = execute(obs,orders,bags,encode,*arms[m])
                pair[m].append(now()-start)
                assert out==archive[2 if m else 0]
        assert np.array_equal(original(obs[:32]),fused(obs[:32]))
        times.append(pair)
    return dict(setup=setup,times=times)


if __name__=='__main__':
    for seed in range(71901,71906):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
