"""Supply the complete single-query posterior mixture to a fixed-width decoder."""
import json
from r712 import (np, random, now, Path, sys, save, inputs, forward, context, panels,
                  MLPClassifier, SELF, OTHER, RATES, task, noisy, build, compile_rule, facts)
from r709 import LOG, NODES, WEIGHTS


def mixture(cal):
    return integrate(np.exp(cal @ LOG))


def integrate(v):
    a,b = v[:,SELF].mean(1),v[:,OTHER].mean(1)
    mass = WEIGHTS*np.prod(b[...,None]+(a-b)[...,None]*NODES,axis=0)
    return np.r_[mass@NODES,mass@(1-NODES),np.zeros(10)]/mass.sum()


def train(seed,encode):
    rng = random.Random(seed+100000)
    start = now()
    xs,labels = [],[]
    for _ in range(500):
        p,r = rng.random(),rng.choice(RATES)
        batch = [task(rng,p) for _ in range(52)]
        c = encode([noisy(rows,r) for _,rows,_ in batch])
        xs.append(inputs(c[32:],mixture(c[:32])))
        labels.extend([key for key,_,_ in batch[32:]])
    z = np.vstack(xs)
    y = (np.arange(15)==np.array(labels)[:,None]).ravel()
    mid = now()
    net = MLPClassifier(hidden_layer_sizes=(16,),random_state=seed,max_iter=60,
                        batch_size=1024).fit(z,y)
    end = now()
    m = net.coefs_+net.intercepts_
    assert np.allclose(1/(1+np.exp(-forward(z,m).ravel())),net.predict_proba(z)[:,1])
    return m,[mid-start,end-mid],net.n_iter_


def run(seed):
    index,table = build()

    def encode(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    old = json.loads(Path(f'results/r712/{seed}.json').read_text())
    base = [np.array(w) for w in old['models'][1]]
    model,cost,epochs = train(seed,encode)
    data = []
    for batch,rates,bags in panels(seed+100):
        c = encode([noisy(rows,rates) for _,rows,_ in batch])
        x = mixture(c[:32])
        q = c[32:]
        v = np.exp(q@LOG)
        ref = np.empty((20,15))
        ref[:,SELF] = v[:,SELF]@x[:5]/5
        ref[:,OTHER] = v[:,OTHER]@x[5:10]/10
        scores = [forward(inputs(q,context(c[:32])),base).reshape(20,15),
                  forward(inputs(q,x),model).reshape(20,15),np.log(ref)]
        out = []
        for arm in scores:
            keys = [max(order,key=row.__getitem__) for row,(_,_,order)
                    in zip(arm.round(10),batch[32:])]
            out.append([keys,[bool(compile_rule(k)(facts(b))) for k,b in zip(keys,bags)]])
        data.append([x.tolist(),out])
    return dict(model=[w.tolist() for w in model],offline=cost,epochs=epochs,data=data)


if __name__=='__main__':
    for seed in range(71201,71206):
        save(Path(sys.argv[1])/f'{seed+100}.json',run(seed))
