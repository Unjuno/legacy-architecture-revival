"""Larger paired confirmation with frozen R719 maps."""
from r721 import (SHIFT, fused_encoders, np, panels, noisy, execute, save, json, Path, sys)


def run(seed):
    fit = 71901+(seed-72201)%5
    old = json.loads(Path(f'results/r719/{fit}.json').read_text())
    model = [np.array(a) for a in old['model']]
    _,encode,_,fused = fused_encoders()
    data = []
    for batch,rates,bags in panels(seed,SHIFT):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        data.append([execute(obs,orders,bags,encode,model,m,fused)[0] for m in (0,1)])
    return dict(fit=fit,data=data)


if __name__=='__main__':
    for seed in range(72201,72221):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
