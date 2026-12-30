"""Hindsight bounds conditional on R877 measured session medians."""
from check_r877 import Path,sys,json,np,records,arms,rates


def audit(root):
    rows = list(records(root,'runs'))
    out = {}
    costs = []
    for rate in rates:
        panels = [r for r in rows if r['rate']==rate]
        assert [r['seed'] for r in panels]==list(range(877001,877065))
        times = np.array([[np.median([t[a][0] for t in r['trials']]) for a in arms]
                          for r in panels])
        costs.append(times)
        rec = dict(best=arms[int(times.mean(0).argmin())])
        for a in arms:
            traces = [r['trials'][0][a][1] for r in panels]
            assert all(v&255==255 and not v&256 for v in traces)
            lengths = []
            for v in traces:
                j = 8
                while j<48:
                    if not (v>>j)&1:
                        j += 1
                        continue
                    start = j
                    while j<48 and (v>>j)&1:
                        j += 1
                    lengths.append(j-start)
            rec[a] = dict(returns=len(lengths),graphs=sum(lengths),
                          short=sum(n<4 for n in lengths))
        out[rate] = rec
    x = np.array(costs)
    base = x[:,:,0].mean()
    rate_gain = 1-x.mean(1).min(1).mean()/base
    panel_gain = 1-x.min(2).mean()/base
    assert panel_gain>=rate_gain
    out.update(rate_gain=rate_gain,panel_gain=panel_gain,status='PASS' if rate_gain>=.05 else 'FAIL')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'headroom.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
