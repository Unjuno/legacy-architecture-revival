"""Use one incremental tree engine for cached head scans and duels."""
from pathlib import Path
from time import perf_counter_ns as now
import os,sys,json,random,subprocess
import numpy as np
from scipy.stats import t
from r575 import ask_one,load,peak
from r576 import datasets,signature,permutations,relabel,make as previous,tree_policy

arms = ['scan','duel','cached']


def draw(number):
    seen = {}
    for n in range(575,number):
        for _,_,data in datasets(n,(8,),4 if n<577 else 16):
            for g,_ in data:
                seen.setdefault(signature(g,8),set()).add(tuple(sorted(g)))
    for c,seed,data in datasets(number,(8,),16):
        for g,_ in data:
            pool = seen.get(signature(g,c))
            assert not pool or not any(tuple(sorted(relabel(g,p))) in pool for p in permutations(range(c)))
        yield c,seed,data


def make(m,g,c):
    if m!='scan':
        return previous(m,g,c)
    pref = [sum(((x>>i)&1)<<k for k,x in enumerate(g)) for i in range(2*c)]
    def select(state,pred):
        live,saved,j,best = state
        heads = list(saved)
        while live.bit_count()>1:
            while j<c:
                while heads[j]<2*j+2 and live&pref[heads[j]] in (0,live):
                    heads[j] += 1
                i = heads[j]
                if i<2*j+2:
                    if best<0 or pred[heads[best]]>>i&1:
                        best = j
                    elif not pred[i]>>heads[best]&1:
                        return (live,heads,j,best),(i,heads[best])
                j += 1
            live &= pref[heads[best]]
            heads[best] += 1
            j,best = 0,-1
        return [g[live.bit_length()-1]],None
    return tree_policy((255,list(range(0,2*c,2)),0,-1),False,c,select)


def retained(root):
    seen = set()
    def visit(x):
        if x is None or (type(x) is int and -5<=x<=256) or id(x) in seen:
            return 0
        seen.add(id(x))
        return sys.getsizeof(x)+(sum(visit(y) for y in x) if isinstance(x,(list,tuple)) else 0)
    return visit(root)


def summary(blocks,methods):
    assert len(blocks)==16
    result,times,calls = {},{},{}
    for m in methods:
        jobs = [j for b in blocks for j in b[m]['jobs']]
        times[m] = np.array([np.mean([np.median(j['samples']) for j in b[m]['jobs']]) for b in blocks])
        calls[m] = np.array([np.mean([len(log) for j in b[m]['jobs'] for _,log in j['answers']]) for b in blocks])
        samples = [v for j in jobs for v in j['samples']]
        result[m] = dict(typical_ns=times[m].mean(),mean_ns=np.mean(samples),
                         ns=np.quantile(samples,[0,.5,1]).tolist(),calls=calls[m].mean(),
                         cache_bytes=np.mean([j['bytes'] for j in jobs]))
        if m!='cached':
            result[m]['nodes'] = np.mean([j['sizes'] for j in jobs],axis=0).tolist()
    def ci(d):
        rad = t.ppf(.9875,15)*d.std(ddof=1)/4
        return [d.mean()-rad,d.mean(),d.mean()+rad]
    for m in ['cached','scan']:
        a = ci(.95*times[m]-times['duel'])
        b = ci(calls[m]-calls['duel'])
        result[m]['margin_ns'] = a
        result[m]['saved'] = b
    result['status'] = 'FAIL' if a[2]<0 or b[2]<2 else 'PASS' if a[0]>=0 and b[0]>=2 else 'UNCERTAIN'
    return result


def run(root,number=578,methods=arms,builder=make,summarize=summary):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for c,seed,data in draw(number):
        rng = random.Random(seed)
        jobs = {m:[] for m in methods}
        before = peak()
        for g,ranks in data:
            for i in range(5):
                for m in rng.sample(methods,len(methods)):
                    start = now()
                    fn = builder(m,g,c)
                    answers = [ask_one(fn,r) for r in ranks]
                    elapsed = now()-start
                    if i==0:
                        jobs[m].append(dict(samples=[],answers=answers))
                    job = jobs[m][-1]
                    assert answers==job['answers']
                    job['samples'].append(elapsed)
                    del fn,answers
            for m in methods:
                fn = builder(m,g,c)
                job = jobs[m][-1]
                job['sizes'] = []
                for k,r in enumerate(ranks,1):
                    assert ask_one(fn,r)==job['answers'][k-1]
                    if hasattr(fn,'size') and k in (1,10,90):
                        job['sizes'].append(fn.size())
                job['bytes'] = retained(fn.root) if hasattr(fn,'root') else 0
                del fn
            assert jobs['cached'][-1]['answers']==jobs['scan'][-1]['answers']
        high = peak()
        for m in methods:
            (root/f'{c}-{seed}-{m}.json').write_text(json.dumps(dict(
                before=before,peak=high,jobs=jobs[m]),separators=(',',':'))+'\n')
    result = summarize(load(root),methods)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r575 import audit
        audit(Path(sys.argv[1]),578,arms,make,draw,summary)
    else:
        run(Path(sys.argv[1]))
