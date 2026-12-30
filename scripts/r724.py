"""Pack three count cells into one base-nine address per candidate."""
from itertools import chain
from r715 import build, execute, readout, now, np, LOG, panels, noisy, save, Path, sys
from r713 import integrate, json
from r721 import SHIFT


def cache(table):
    codes = table.astype(np.uint16) @ np.array([81,9,1,0],dtype=np.uint16)
    a,b,c = np.indices((9,9,9)).reshape(3,-1)
    cells = np.column_stack((a,b,c,8-a-b-c))
    lookup = np.exp(cells@LOG)
    lookup[cells[:,3]<0] = np.nan
    return codes,lookup


def verify():
    # Bits in a candidate mask and observed mask define the four count cells.
    unit,lookup = cache(np.eye(4,dtype=np.uint8))
    seen = set()
    for mask in range(256):
        for labels in range(256):
            a = (mask&labels).bit_count()
            b = (mask&~labels).bit_count()
            c = (~mask&labels).bit_count()
            cells = (a,b,c,8-a-b-c)
            address = sum(int(unit[3-2*((mask>>i)&1)-((labels>>i)&1)]) for i in range(8))
            assert address==81*a+9*b+c
            seen.add(cells)
    assert len(seen)==165
    for row in seen:
        assert np.allclose(lookup[np.dot(row,unit)],np.exp(row@LOG),rtol=1e-12,atol=0)


def run(seed):
    archive = json.loads(Path(f'results/r723/{seed}.json').read_text())
    start = now()
    index,table = build()
    mid = now()
    codes,lookup = cache(table)
    setup = [mid-start,now()-mid]

    def dense(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    def cached(obs,orders,bags):
        ids = [index[bag]+y for row in obs for bag,y in row]
        v = lookup[codes[ids].reshape(52,8,15).sum(1,dtype=np.uint16)]
        x = integrate(v[:32])[:10]
        return readout(v[32:],x,orders,bags,now())

    times = []
    streams = chain(panels(seed,SHIFT),panels(seed+5,SHIFT))
    for i,((batch,rates,bags),(out,_)) in enumerate(zip(streams,archive['data'],strict=True)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        pair = [[],[]]
        for j in range(3):
            for r in range(2):
                m = (i+j+r)%2
                start = now()
                pred,_ = cached(obs,orders,bags) if m else execute(obs,orders,bags,dense,None,0)
                pair[m].append(now()-start)
                assert pred==out[0]
        times.append(pair)
    return dict(times=times,setup=setup,bytes=codes.nbytes+lookup.nbytes)


if __name__=='__main__':
    verify()
    for seed in range(72301,72306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
