"""Distill calibration with error-direction histograms for tied best candidates."""
from r715 import train
from r720 import fused_encoders, np, now, panels, noisy, execute, save, json, Path, sys, SELF, OTHER
from r721 import SHIFT


def directions(c):
    result = []
    for group in (SELF,OTHER):
        misses = c[:,group,1]
        errors = misses+c[:,group,2]
        best = errors.min(1)
        ties = errors==best[:,None]
        for m in (np.where(ties,misses,9).min(1),np.where(ties,misses,0).max(1)):
            result.append(np.bincount(8*m+best,minlength=81))
    return np.concatenate(result)


def run(seed):
    old = json.loads(Path(f'results/r719/{seed-400}.json').read_text())
    base = [np.array(a) for a in old['model']]
    setup,encode,_,fused = fused_encoders()

    def augmented(rows):
        return np.concatenate((fused(rows),directions(encode(rows))))

    model,cost = train(seed-800,encode,augmented)
    arms = [(None,0,fused),(base,1,fused),(model,1,augmented)]
    data = []
    for stream in (seed,seed+5):
        for i,(batch,rates,bags) in enumerate(panels(stream,SHIFT)):
            obs = [noisy(rows,rates) for _,rows,_ in batch]
            orders = [order for _,_,order in batch[32:]]
            out = [None]*3
            times = [[],[],[]]
            for j in range(3):
                for r in range(3):
                    m = (i+j+r)%3
                    start = now()
                    pred,t = execute(obs,orders,bags,encode,*arms[m])
                    end = now()
                    assert out[m] in (None,pred)
                    out[m] = pred
                    times[m].append([t-start,end-t])
            data.append([out,times])
    return dict(data=data,setup=setup,offline=cost,model=[w.tolist() for w in model])


if __name__=='__main__':
    for seed in range(72301,72306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
