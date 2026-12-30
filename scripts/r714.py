"""Matched full episode timing on R713 tapes."""
from r713 import (build, panels, mixture, inputs, forward, now, json, np, LOG, SELF,
                  OTHER, compile_rule, facts, noisy, save, Path, sys)


def execute(obs,orders,bags,index,table,model):
    ids = [index[bag]+y for row in obs for bag,y in row]
    c = table[ids].reshape(52,8,15,4).sum(1,dtype=np.uint8)
    x = mixture(c[:32])
    q = c[32:]
    mid = now()
    if model is None:
        v = np.exp(q@LOG)
        scores = np.empty((20,15))
        scores[:,SELF] = v[:,SELF]@x[:5]/5
        scores[:,OTHER] = v[:,OTHER]@x[5:10]/10
        scores = np.log(scores)
    else:
        scores = forward(inputs(q,x),model).reshape(20,15)
    keys = [max(order,key=row.__getitem__) for order,row in zip(orders,scores.round(10))]
    programs = [compile_rule(k) for k in keys]
    fired = [bool(f(facts(b))) for f,b in zip(programs,bags)]
    return [keys,fired],mid


def run(seed):
    raw = json.loads(Path(f'results/r713/{seed}.json').read_text())
    models = [None,[np.array(w) for w in raw['model']]]
    start = now()
    index,table = build()
    setup = now()-start
    times = []
    for i,((batch,rates,bags),(_,out)) in enumerate(zip(panels(seed),raw['data'],strict=True)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        pair = [[],[]]
        for r in range(3):
            for j in range(2):
                m = (i+r+j)%2
                start = now()
                pred,mid = execute(obs,orders,bags,index,table,models[m])
                end = now()
                assert pred==out[2-m]
                pair[m].append([mid-start,end-mid])
        times.append(pair)
    return dict(setup=setup,times=times)


if __name__=='__main__':
    for seed in range(71301,71306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
