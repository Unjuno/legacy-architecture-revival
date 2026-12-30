"""Factorial timing with a packed arithmetic diagnostic."""
from r724 import (cache, verify, chain, build, readout, now, np, LOG, panels,
                  noisy, save, Path, sys, integrate, json, SHIFT)


def run(seed):
    archive = json.loads(Path(f'results/r723/{seed}.json').read_text())
    start = now()
    index,table = build()
    mid = now()
    codes,lookup = cache(table)
    setup = [mid-start,now()-mid]
    start = now()
    diagnostic = table.astype(np.uint16) @ np.array([81,9,1,0],dtype=np.uint16)
    setup.append(now()-start)
    assert np.array_equal(diagnostic,codes)

    def values(rows,mode):
        ids = [index[bag]+y for row in rows for bag,y in row]
        if mode<2:
            counts = table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)
        else:
            address = codes[ids].reshape(len(rows),8,15).sum(1,dtype=np.uint16)
            if mode<4:
                return lookup[address]
            a,r = np.divmod(address,81)
            b,c = np.divmod(r,9)
            counts = np.stack((a,b,c,8-a-b-c),axis=-1)
        return np.exp(counts@LOG)

    def execute(obs,orders,bags,mode):
        if mode in (0,2):
            cal = values(obs[:32],mode)
            q = values(obs[32:],mode)
        else:
            v = values(obs,mode)
            cal,q = v[:32],v[32:]
        return readout(q,integrate(cal)[:10],orders,bags,now())

    times = []
    streams = chain(panels(seed,SHIFT),panels(seed+5,SHIFT))
    for i,((batch,rates,bags),(out,_)) in enumerate(zip(streams,archive['data'],strict=True)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        samples = [[] for _ in range(5)]
        for j in range(5):
            for r in range(5):
                m = (i+j+r*(1+i%4))%5
                start = now()
                pred,_ = execute(obs,orders,bags,m)
                samples[m].append(now()-start)
                assert pred==out[0]
        times.append(samples)
    return dict(times=times,setup=setup)


if __name__=='__main__':
    verify()
    for seed in range(72301,72306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
