"""Verify by marker multiplicity and bootstrap paired population gaps."""
from r726 import PAIRS, Path, sys, save, json
import numpy as np


def check(root):
    trials,wrong = [],[]
    for seed in range(72601,72606):
        rows = json.loads((root/f'{seed}.json').read_text())
        assert len(rows)==300
        for keys,shapes,t in rows:
            wrong.append(keys[0]!=keys[-1])
            for n,arms in zip((4,12,32),t,strict=True):
                counts = [shapes[:n].count(i) for i in range(5)]
                for key,(flag,exact,size) in zip(keys,arms,strict=True):
                    a,b = PAIRS[key]
                    assert size==(counts[a]*counts[b] if a!=b else counts[a]*(counts[a]-1)//2)
                    assert flag==(bool(size)==bool(arms[-1][2]))
                    assert exact==(key==keys[-1] or size==arms[-1][2]==0)
            trials.append(t)
    h = np.array(trials)[...,:2]
    gap = h[:,:,0,0]-h[:,:,0,1]
    def group(x):
        return np.array(x).reshape(5,2,25,6).transpose(0,2,1,3).reshape(125,12)
    denom = group(wrong)
    num = group(gap[:,2]-gap[:,0])*denom
    rng = np.random.default_rng(72699)
    samples = []
    for _ in range(100):
        idx = (np.arange(125)[:,None],rng.integers(12,size=(100,125,12)))
        assert denom[idx].sum((1,2)).min()>0
        samples.extend(num[idx].sum((1,2))/denom[idx].sum((1,2)))
    lo,hi = np.quantile(samples,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.20 else 'FAIL' if hi<.20 else 'UNCERTAIN')
    flips = h-h[:,:,:1]
    report = dict(hits=h.sum(0).tolist(),wrong=sum(wrong),hidden=gap[wrong].sum(0).tolist(),
                  delta=num.sum()/denom.sum(),interval=[lo,hi],status=status,
                  flips=[(flips==i).sum(0).tolist() for i in (1,-1,0)])
    print({k:v for k,v in report.items() if k!='flips'})
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
