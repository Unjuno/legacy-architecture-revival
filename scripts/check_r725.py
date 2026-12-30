"""Paired block bootstrap over all five timing arms."""
from r724 import np, Path, sys, json, save, verify


def check(root):
    verify()
    timings = []
    for seed in range(72301,72306):
        raw = json.loads((root/f'{seed}.json').read_text())
        t = np.array(raw['times'])
        assert t.shape==(300,5,5) and t.min()>0
        common,lookup,code = raw['setup']
        cost = common+np.array([0,0,lookup,lookup,code])
        timings.append(np.median(t,2)+cost/150)
    ns = np.array(timings)
    blocks = ns.reshape(5,10,30,5).mean(2)
    rng = np.random.default_rng(72599)
    samples = []
    for _ in range(100):
        draw = blocks[np.arange(5)[:,None],rng.integers(10,size=(100,5,10))].mean((1,2))
        samples.extend(draw[:,2:4]/draw[:,:2])
    lo,hi = np.quantile(samples,[.0125,.9875],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else 'PASS' if max(hi)<=.95
              else 'FAIL' if max(lo)>.95 else 'UNCERTAIN')
    mean = ns.mean((0,1))
    report = dict(mean_ns=mean.tolist(),median_ns=np.median(ns,(0,1)).tolist(),
                  range_ns=[ns.min((0,1)).tolist(),ns.max((0,1)).tolist()],
                  by_run=ns.mean(1).tolist(),lookup=(mean[2:4]/mean[:2]).tolist(),
                  fusion=(mean[[1,3]]/mean[[0,2]]).tolist(),
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
