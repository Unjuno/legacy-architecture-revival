"""Learn a parameter supplier or a shared direct rule decoder."""
from sklearn.neural_network import MLPClassifier, MLPRegressor
from r710 import panels, execute, noisy, now, np, sys, Path, save, facts, compile_rule, random
from r709 import RATES, SELF, OTHER, likelihood, task
from r711 import build

FLAG = np.isin(np.arange(15), SELF)


def context(c):
    groups = [c[:,idx].mean(1) for idx in (SELF,OTHER)]
    best = [(c[:,idx,0]+c[:,idx,3]).max(1) for idx in (SELF,OTHER)]
    x = np.column_stack(groups+best)/8
    return np.r_[x.mean(0),x.std(0)]


def inputs(q,x):
    return np.column_stack((q.reshape(-1,4)/8,np.tile(FLAG,len(q)),
                            np.broadcast_to(x,(len(q)*15,len(x)))))


def fit(seed,encode):
    rng = random.Random(seed+100000)
    start = now()
    xs,ys,zs,labels = [],[],[],[]
    for _ in range(500):
        p,r = rng.random(),rng.choice(RATES)
        batch = [task(rng,p) for _ in range(52)]
        c = encode([noisy(rows,r) for _,rows,_ in batch])
        x = context(c[:32])
        xs.append(x)
        ys.append([p,*r])
        zs.append(inputs(c[32:],x))
        labels.extend([key for key,_,_ in batch[32:]])
    z = np.vstack(zs)
    y = (np.arange(15)==np.array(labels)[:,None]).ravel()
    mid = now()
    a = MLPRegressor(hidden_layer_sizes=(16,),random_state=seed,max_iter=60).fit(xs,ys)
    split = now()
    b = MLPClassifier(hidden_layer_sizes=(16,),random_state=seed,max_iter=60,batch_size=1024).fit(z,y)
    end = now()
    models = [m.coefs_+m.intercepts_ for m in (a,b)]
    assert np.allclose(forward(xs,models[0]),a.predict(xs))
    assert np.allclose(1/(1+np.exp(-forward(z,models[1]).ravel())),b.predict_proba(z)[:,1])
    return models,[mid-start,split-mid,end-split],[a.n_iter_,b.n_iter_]


def forward(x,model):
    w,v,b,d = model
    return np.maximum(0,x@w+b)@v+d


def learned(obs,orders,bags,mode,encode,model):
    x = context(encode(obs[:32]))
    q = encode(obs[32:])
    if mode==1:
        p,m,a = np.clip(forward(x,model),.001,.999)
        scores = q @ likelihood(m,a) + FLAG*np.log(2*p/(1-p))
    else:
        scores = forward(inputs(q,x),model).reshape(-1,15)
    keys = [max(order,key=row.__getitem__) for order,row in zip(orders,np.round(scores,10))]
    programs = [compile_rule(k) for k in keys]
    mid = now()
    return [keys,[bool(f(facts(bag))) for f,bag in zip(programs,bags)]],mid


def run(seed):
    start = now()
    index,table = build()
    setup = now()-start

    def encode(rows):
        ids = [index[bag]+y for row in rows for bag,y in row]
        return table[ids].reshape(len(rows),8,15,4).sum(1,dtype=np.uint8)

    models,cost,epochs = fit(seed,encode)
    data = []
    for i,(batch,rates,bags) in enumerate(panels(seed)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        outputs = [None]*3
        times = [[],[],[]]
        for r in range(3):
            for j in range(3):
                mode = (i+r+j)%3
                start = now()
                if mode:
                    out,mid = learned(obs,orders,bags,mode,encode,models[mode-1])
                else:
                    raw,_,mid = execute(obs,orders,bags,2,encode)
                    out = raw[1:]
                end = now()
                assert outputs[mode] in (None,out)
                outputs[mode] = out
                times[mode].append([mid-start,end-mid])
        data.append([outputs,times])
    return dict(setup=setup,offline=cost,epochs=epochs,data=data,
                models=[[w.tolist() for w in m] for m in models])


if __name__=='__main__':
    for seed in range(71201,71206):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
