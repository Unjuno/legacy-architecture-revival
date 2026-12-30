"""Enumerate active pairs and audit extrema without using the cached count table."""
from check_r721 import audit, combinations, PAIRS, np, json, Path, sys, save, panels, SHIFT
from itertools import chain


def indices(obs):
    for row in obs[:32]:
        events = [(set(combinations(bag,2)),y) for bag,y in row]
        groups = [[],[]]
        for k in PAIRS:
            miss = sum(k in pairs and not y for pairs,y in events)
            alarm = sum(k not in pairs and y for pairs,y in events)
            groups[int(k[0]!=k[1])].append((miss+alarm,miss,alarm))
        for i,g in enumerate(groups):
            tied = [item for item in g if item[0]==min(g)[0]]
            for j,(_,m,a) in enumerate((min(tied),max(tied))):
                yield 130+81*(2*i+j)+9*m+a


def check(root):
    hits,times,setup,cost = [],[],[],[]
    for seed in range(72301,72306):
        raw = json.loads((root/f'{seed}.json').read_text())
        old = json.loads(Path(f'results/r719/{seed-400}.json').read_text())
        w,b,_ = map(np.array,old['model'])
        u,d,_ = map(np.array,raw['model'])
        cost.append(raw['offline'])

        def extra(obs,base):
            v = np.maximum(u[:,base+list(indices(obs))].sum(1)+d,1e-8)
            return v/v.sum()

        streams = chain(panels(seed,SHIFT),panels(seed+5,SHIFT))
        for (batch,rates,bags),(out,t) in zip(streams,raw['data'],strict=True):
            audit(batch,rates,bags,out,hits,w,b,extra=extra)
            times.append(t)
            setup.append([raw['setup'][0]]+[sum(raw['setup'])]*2)
    h = np.array(hits).reshape(5,2,5,5,6,3,20,2)
    t = np.array(times)
    assert t.shape==(1500,3,3,2) and t.min()>0
    ns = np.median(t.sum(3),axis=2)+np.array(setup)/150
    diff = h[:,:,:,2:4,:,2]-h[:,:,:,2:4,:,1]
    d = diff[...,0].mean(-1).transpose(0,2,3,1,4).reshape(50,12)
    rng = np.random.default_rng(72399)
    draws = [d[np.arange(50)[:,None],rng.integers(12,size=(100,50,12))].mean((1,2))
             for _ in range(100)]
    lo,hi = np.quantile(draws,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
              'FAIL' if hi<.01 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,2,3,4,6)).tolist(),by_rate=h.sum((0,1,2,4,6)).tolist(),
                  delta=d.mean(),interval=[lo,hi],status=status,
                  primary_flips=[(diff.reshape(-1,2)==i).sum(0).tolist() for i in (1,-1,0)],
                  mean_ns=ns.mean(0).tolist(),median_ns=np.median(ns,0).tolist(),
                  range_ns=[ns.min(0).tolist(),ns.max(0).tolist()],
                  offline_ns=np.mean(cost,0).tolist())
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
