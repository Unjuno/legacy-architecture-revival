"""Masked inverse synthesis over R596 families."""
from itertools import combinations_with_replacement
from r596 import (names,edges,clock,families,truth,options,loss,compile_table,
                  Path,sys,json,random,MLPClassifier,np,scipy,sklearn,subprocess)

pairs = edges+[(i,i) for i in range(5)]
triples = list(combinations_with_replacement(range(5),3))
bags = {i:[(m,names[t],()) for m,t in enumerate(ts)] for i,ts in enumerate(triples)}
arms = ('fit','direct','partial','random','extra','gold')


def encode(x,j):
    return x[:j]+(0,)+x[j+1:]+tuple(int(i==j) for i in range(10))


def predict(arm,z,j,model,k,majority,coin):
    if arm in ('direct','partial'):
        pred = tuple(map(int,model.predict([z])[0]))
        bit = pred[j]
    else:
        bit = coin if arm=='random' else majority
    x = z[:j]+(bit,)+z[j+1:10]
    return x+(pred[10:] if arm=='direct' else options(x)[k])


def execute(bits):
    assert len(bits)==15 and all(type(b) is int and b in (0,1) for b in bits)
    rules = tuple((names[a],names[b],('hit',)) for (a,b),v in zip(pairs,bits) if v)
    return compile_table(rules)


def run(root):
    start = clock()
    groups = families()
    train = [x for g in groups[:17] for x in g]
    targets = [truth(x) for x in train]
    common = clock()-start
    start = clock()
    k = min(range(6),key=lambda q:sum(loss(options(x)[q],y) for x,y in zip(train,targets)))
    majority = int(2*sum(map(sum,train))>=10*len(train))
    fit = clock()-start
    start = clock()
    features = [encode(x,j) for x in train for j in range(10)]
    labels = [x+y for x,y in zip(train,targets) for _ in range(10)]
    expand = clock()-start
    meta = dict(common_ns=common,fit_ns=fit,expand_ns=expand,k=k,majority=majority,
                versions=[sys.version,np.__version__,sklearn.__version__,scipy.__version__],
                revision=subprocess.getoutput('git rev-parse HEAD'),training_ns=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(83901,83906):
            rng = random.Random(seed)
            start = clock()
            model = MLPClassifier((32,),activation='tanh',learning_rate_init=.01,
                                  random_state=seed,max_iter=100).fit(features,labels)
            meta['training_ns'].append([seed,clock()-start,model.n_iter_])
            for family in range(21,33):
                for x in groups[family]:
                    j,coin = rng.randrange(10),rng.randrange(2)
                    gold = x+truth(x)
                    row = dict(seed=seed,family=family,x=x,j=j,coin=coin)
                    for a in rng.sample(arms,len(arms)):
                        start = clock()
                        if a=='gold':
                            b = gold
                        elif a=='extra':
                            b = x+options(x)[k]
                        else:
                            b = predict(a,encode(x,j),j,model,k,majority,coin)
                        built = clock()
                        program = execute(b)
                        ready = clock()
                        hits = sorted({r['concept'] for r in program(bags)})
                        done = clock()
                        row[a] = [b,hits,[built-start,ready-built,done-ready]]
                    print(json.dumps(row),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    run(Path(sys.argv[1]))
