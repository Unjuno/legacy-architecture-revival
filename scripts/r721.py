"""Compare linear and neural maps on identical frozen structural summaries."""
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPRegressor
from r715 import training_rows, Ridge
from r720 import fused_encoders, np, now, panels, noisy, execute, save, json, Path, sys

SHIFT = ((.15,.15),(.37,.37),(.03,.43),(.43,.03),(.24,.16))


def run(seed):
    old = json.loads(Path(f'results/r719/{seed-200}.json').read_text())
    ridge = [np.array(a) for a in old['model']]
    setup,encode,_,fused = fused_encoders()
    x,y,start = training_rows(seed-600,encode,fused)
    mid = now()
    fit = Ridge(alpha=1).fit(x,y)
    split = now()
    scale = StandardScaler().fit(x)
    z = scale.transform(x)
    net = MLPRegressor(hidden_layer_sizes=(32,),random_state=seed-600,max_iter=200).fit(z,y)
    end = now()
    assert np.allclose(fit.predict(x),np.array(x)@ridge[0].T+ridge[1])
    model = [scale.mean_,scale.scale_,*net.coefs_,*net.intercepts_]
    _,_,w,v,b,d = model
    assert np.allclose(net.predict(z),np.maximum(0,z@w+b)@v+d)
    arms = [(None,0),(ridge,1),(model,3)]
    data = []
    for i,(batch,rates,bags) in enumerate(panels(seed,SHIFT)):
        obs = [noisy(rows,rates) for _,rows,_ in batch]
        orders = [order for _,_,order in batch[32:]]
        out = [None]*3
        times = [[],[],[]]
        for j in range(3):
            for r in range(3):
                m = (i+j+r)%3
                start_ns = now()
                pred,t = execute(obs,orders,bags,encode,*arms[m],fused)
                stop = now()
                assert out[m] in (None,pred)
                out[m] = pred
                times[m].append([t-start_ns,stop-t])
        data.append([out,times])
    return dict(data=data,setup=setup,offline=[mid-start,split-mid,end-split],
                epochs=net.n_iter_,model=[w.tolist() for w in model])


if __name__=='__main__':
    for seed in range(72101,72106):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
