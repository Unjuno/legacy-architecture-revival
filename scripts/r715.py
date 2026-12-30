"""Distill the marginal population predictor into a histogram regression."""
from sklearn.linear_model import Ridge
from r713 import (build, panels, mixture, now, np, LOG, SELF, OTHER, compile_rule,
                  facts, noisy, save, Path, sys, random, RATES, task)

TEST = ((.08,.08),(.28,.28),(.08,.36),(.36,.08),(.18,.30))


def hist(rows):
    return np.bincount([sum(y for _,y in row) for row in rows],minlength=9)


def training_rows(seed,encode,summary):
    rng = random.Random(seed+100000)
    x,y = [],[]
    start = now()
    for _ in range(1500):
        p,r = rng.random(),rng.choice(RATES)
        rows = [noisy(task(rng,p)[1],r) for _ in range(32)]
        x.append(summary(rows))
        y.append(mixture(encode(rows))[:10])
    return x,y,start


def train(seed,encode,summary=hist):
    x,y,start = training_rows(seed,encode,summary)
    mid = now()
    reg = Ridge(alpha=1).fit(x,y)
    model = [reg.coef_,reg.intercept_,np.mean(y,axis=0)]
    end = now()
    assert np.allclose(reg.predict(x),np.array(x)@model[0].T+model[1])
    return model,[mid-start,end-mid]


def execute(obs,orders,bags,encode,model,m,summary=hist):
    if m==0:
        x = mixture(encode(obs[:32]))[:10]
    elif m==3:
        mean,scale,w,v,b,d = model
        h = np.maximum(0,((summary(obs[:32])-mean)/scale)@w+b)
        x = np.maximum(h@v+d,1e-8)
        x /= x.sum()
    elif m==1:
        x = np.maximum(model[0]@summary(obs[:32])+model[1],1e-8)
        x /= x.sum()
    else:
        x = model[2]
    mid = now()
    v = np.exp(encode(obs[32:])@LOG)
    return readout(v,x,orders,bags,mid)


def readout(v,x,orders,bags,mid):
    scores = np.empty((20,15))
    scores[:,SELF] = v[:,SELF]@x[:5]/5
    scores[:,OTHER] = v[:,OTHER]@x[5:]/10
    keys = [max(order,key=row.__getitem__) for order,row in zip(orders,np.log(scores).round(10))]
    programs = [compile_rule(k) for k in keys]
    fired = [bool(f(facts(b))) for f,b in zip(programs,bags)]
    return [keys,fired],mid


def run(seed):
    start = now()
    index,table = build()
    setup = now()-start

    def encode(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    model,cost = train(seed,encode)
    data = []
    for i,(batch,rates,bags) in enumerate(panels(seed,TEST)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        out = [None]*3
        times = [[],[],[]]
        for j in range(3):
            for r in range(3):
                m = (i+j+r)%3
                start = now()
                pred,mid = execute(obs,orders,bags,encode,model,m)
                end = now()
                assert out[m] in (None,pred)
                out[m] = pred
                times[m].append([mid-start,end-mid])
        data.append([out,times])
    return dict(data=data,setup=setup,offline=cost,model=[w.tolist() for w in model])


if __name__=='__main__':
    for seed in range(71501,71506):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
