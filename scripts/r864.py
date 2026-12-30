"""Separate population training, observed features and per-task evidence."""
from math import log
import sqlite3
from r860 import Path,sys,json,clock,subprocess,inputs,random,setup,infer
from r858 import train,laws,weights
from r856 import acquire
from experiments.faustus_minimal.probe_hits import resolve

arms = ('local','likelihood','disagree','exact')


def run(root):
    start = clock()
    priors,_ = setup()
    a,b = (laws(w)[7] for w in weights)
    ratios = {k:log(b[k]/a[k]) for k in a}
    meta = dict(catalog_ns=clock()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                versions=[sys.version,sqlite3.sqlite_version],panels=[])
    data = []
    for s in range(864001,864065):
        for f in range(2):
            start = clock()
            hist = train(s,f)
            built = clock()
            chosen = int(sum(v*ratios[c] for c,v in hist.items())>0)
            meta['panels'].append([s,f,chosen,built-start,clock()-built])
            data.extend((s,f,i,chosen,t) for i,t in enumerate(inputs(s,f)))
    start = clock()
    db = sqlite3.connect(':memory:')
    db.execute('create table evidence(id integer primary key, cutoff integer)')
    db.executemany('insert into evidence values(?,?)',
                   ((j*12+u,k) for j,(*_,(ks,z,x,q)) in enumerate(data) for u,k in enumerate(ks)))
    db.commit()
    meta['source_ns'] = clock()-start
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rng = random.Random(864)

    def read(u,d):
        hit = db.execute('select cutoff <= ? from evidence where id=?',(d,key*12+u)).fetchone()[0]
        calls.append((u,d,hit))
        return hit

    def predict(z):
        if method=='local':
            return [acquire('mid',z,None)]
        if method=='likelihood':
            return [infer(z,priors[chosen])]
        return [infer(z,p) for p in priors]

    with (root/'runs.jsonl').open('x') as dest:
        for key,(s,f,i,chosen,(_,z,x,q)) in enumerate(data):
            row = dict(seed=s,f=f,i=i,trials=[])
            for _ in range(3):
                trial = {}
                for method in rng.sample(arms,len(arms)):
                    calls = []
                    start = clock()
                    mask = resolve(z,x,q,read,method,predict)
                    trial[method] = [clock()-start,mask,calls]
                row['trials'].append(trial)
            print(json.dumps(row),file=dest)
    db.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
