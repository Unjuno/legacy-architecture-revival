"""Check each new stream and resample within the same fitted map and cell."""
from check_r721 import SHIFT, audit, panels, np, Path, sys, save, json


def check(root):
    hits = []
    for seed in range(72201,72221):
        raw = json.loads((root/f'{seed}.json').read_text())
        fit = 71901+(seed-72201)%5
        assert raw['fit']==fit
        old = json.loads(Path(f'results/r719/{fit}.json').read_text())
        w,b,_ = [np.array(a) for a in old['model']]
        for (batch,rates,bags),out in zip(panels(seed,SHIFT),raw['data'],strict=True):
            audit(batch,rates,bags,out,hits,w,b)
    h = np.array(hits).reshape(4,125,6,2,20,2)
    diff = h[:,:,:,1]-h[:,:,:,0]
    d = diff[:,:,:,:,0].mean(3).transpose(1,0,2).reshape(125,24)
    rng = np.random.default_rng(72299)
    samples = [d[np.arange(125)[:,None],rng.integers(24,size=(100,125,24))].mean((1,2))
               for _ in range(100)]
    lo,hi = np.quantile(samples,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=-.01 else
              'FAIL' if hi<-.01 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,2,4)).tolist(),delta=d.mean(),interval=[lo,hi],
                  rate_delta=d.reshape(5,5,5,24).mean((0,1,3)).tolist(),
                  flips=[(diff==i).sum((0,1,2,3)).tolist() for i in (1,-1,0)],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
