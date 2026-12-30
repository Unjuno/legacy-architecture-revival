"""Compare inverse cutoff generation and supervised collision answers."""
from sklearn.neural_network import MLPClassifier
from r854 import (Path,sys,json,random,clock,subprocess,grammar,task,np,sklearn,
                  sample,train,predict,features)
from experiments.faustus_minimal.output_masks import EDGES,compile_bank,evaluate

arms = ('mid','fit','direct','project','answers','extract','gold')


def fit_answers(seed,width=16):
    start = clock()
    rng = random.Random(str(seed)+'train')
    data = [sample(rng,7,.8) for _ in range(1024)]
    ready = clock()
    X,Y = [],[]
    for ks,z in data:
        X.extend(features(z,z))
        Y.extend([[int(d>=k) for d in range(1,6)] for k in ks])
    model = MLPClassifier(hidden_layer_sizes=(width,),activation='tanh',random_state=seed,
                          learning_rate_init=.01,max_iter=150).fit(X,Y)
    return model,[ready-start,clock()-ready,model.n_iter_]


def inputs(seed):
    rng = random.Random(seed)
    universe = sorted(grammar(12))
    for rate in (.8,0):
        for i in range(48):
            ks,z = sample(rng,12,rate)
            x = task(rng,12,48)[0]
            yield rate,i,ks,z,x,rng.sample(universe,175)


def boolean(x,rows,bank):
    cross,repeated = bank
    degree = [0]*12
    out = 0
    for bit,(u,v),mask in zip(x,EDGES,cross):
        if bit:
            degree[u] += 1
            degree[v] += 1
            out |= mask
    for d,row,mask in zip(degree,rows,repeated):
        if d>=6 or (d and row[d-1]):
            out |= mask
    return out


def run(root):
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,np.__version__,sklearn.__version__],training=[])
    rng = random.Random(884)
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(884001,884013):
            scalar,p,t = train(seed)
            classifier,c = fit_answers(seed)
            sizes = [sum(v.nbytes for v in m.coefs_+m.intercepts_)
                     for m in (scalar,classifier)]
            meta['training'].append([t,c,sizes])
            for rate,i,ks,z,x,q in inputs(seed):
                row = dict(seed=seed,rate=rate,i=i,trials=[])
                for _ in range(3):
                    trial = {}
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        if a in ('answers','extract'):
                            rule = classifier.predict(features(z,z)).tolist()
                            if a=='extract':
                                rule = [(v+[1]).index(1)+1 for v in rule]
                        elif a=='gold':
                            rule = ks
                        else:
                            rule = predict(a,z,scalar,p)
                        ready = clock()
                        bank = compile_bank(q)
                        mask = boolean(x,rule,bank) if a=='answers' else evaluate(x,q,rule,bank)
                        trial[a] = [ready-start,clock()-start,rule,mask]
                    row['trials'].append(trial)
                print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta))


if __name__=='__main__':
    run(Path(sys.argv[1]))
