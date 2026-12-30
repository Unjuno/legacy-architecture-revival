"""Run matched interactive policies in independent Linux fork workers."""
import json,sys,os,subprocess,random
from pathlib import Path
from time import perf_counter_ns as now
from itertools import permutations
import numpy as np
from scipy.stats import t
from r571 import peak
from r567 import groups,relabel
from r573 import cached,dominance
from r574 import tree_policy

arms = ['vote','lazy','cached']


def signature(g,c):
    return tuple(sorted(tuple(sorted(x>>(2*i)&3 for x in g)) for i in range(c)))


def datasets(number=575,widths=(4,6,8),streams=4):
    for c in widths:
        seen = {}
        if c==4:
            for n in range(567,575):
                for _,_,g in groups(n):
                    seen.setdefault(signature(g,c),set()).add(tuple(sorted(g)))
        for seed in range(number*100+1,number*100+1+streams):
            rng = random.Random(f'{seed}:{c}')
            data = []
            for j in range(16):
                while True:
                    g = rng.sample(range(1<<(2*c)),8)
                    pool = seen.setdefault(signature(g,c),set())
                    if not pool or not any(tuple(sorted(relabel(g,p))) in pool for p in permutations(range(c))):
                        pool.add(tuple(sorted(g)))
                        break
                ranks = []
                while len(ranks)<90:
                    seq = rng.sample(list(range(c))*2,2*c)
                    r = [seq.index(i//2) if i%2==0 else 2*c-1-seq[::-1].index(i//2) for i in range(2*c)]
                    if r not in ranks:
                        ranks.append(r)
                data.append((g,ranks))
            yield c,seed,data


def build(m,g,c):
    if m=='vote':
        return dominance(g,chains=c)
    if m=='lazy':
        return tree_policy(g,False,c)
    return cached(g,c)


def ask_one(fn,r):
    log = []
    def ask(i,j):
        yes = r[i]<r[j]
        log.append(2*(len(r)*i+j)+yes)
        return yes
    return fn(ask),log


def worker(m,c,data,make):
    before = peak()
    jobs = []
    for g,ranks in data:
        start = now()
        fn = make(m,g,c)
        mid = now()
        answers = []
        sizes = []
        for i,r in enumerate(ranks,1):
            answers.append(ask_one(fn,r))
            if hasattr(fn,'size') and i in (1,10,90):
                sizes.append(fn.size())
        end = now()
        jobs.append(dict(build=mid-start,ns=end-start,sizes=sizes,answers=answers))
        del fn
    return dict(before=before,peak=peak(),jobs=jobs)


def report(blocks,methods):
    result = {}
    for c in sorted(set(b['c'] for b in blocks)):
        subset = [b for b in blocks if b['c']==c]
        assert len(subset)==4
        means = {}
        stats = {}
        for m in methods:
            jobs = [j for b in subset for j in b[m]['jobs']]
            means[m] = np.array([np.mean([j['ns'] for j in b[m]['jobs']]) for b in subset])
            stats[m] = dict(mean_ns=means[m].mean(),ns=np.quantile([j['ns'] for j in jobs],[0,.5,1]).tolist(),
                            calls=np.mean([len(log) for j in jobs for _,log in j['answers']]),
                            peak_KiB=[b[m]['peak'] for b in subset])
            if m=='lazy':
                stats[m]['expanded'] = np.mean([j['sizes'] for j in jobs],axis=0).tolist()
                pending = []
                for j in jobs:
                    values = []
                    for n in (1,10,90):
                        logs = [tuple(a[1]) for a in j['answers'][:n]]
                        internal = {x[:i] for x in logs for i in range(len(x))}
                        values.append(1+len(internal)-len(set(logs)))
                    pending.append(values)
                stats[m]['pending'] = np.mean(pending,axis=0).tolist()
        d = .5*means['vote']-means['lazy']
        rad = t.ppf(.975,3)*d.std(ddof=1)/2
        stats['interval_ns'] = [d.mean()-rad,d.mean(),d.mean()+rad]
        result[str(c)] = stats
    result['status'] = 'PASS' if d.mean()-rad>=0 else 'FAIL' if d.mean()+rad<0 else 'UNCERTAIN'
    return result


def run(root,number=575,methods=arms,make=build,draw=datasets,summarize=report):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    for c,seed,data in draw(number):
        for m in random.Random(f'{c}/{seed}').sample(methods,len(methods)):
            pid = os.fork()
            if not pid:
                try:
                    out = worker(m,c,data,make)
                    (root/f'{c}-{seed}-{m}.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
                except BaseException:
                    import traceback
                    traceback.print_exc()
                    os._exit(1)
                os._exit(0)
            assert os.waitpid(pid,0)[1]==0
    result = summarize(load(root),methods)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


def load(root):
    blocks = {}
    for path in sorted(root.glob('*-*-*.json')):
        c,seed,m = path.stem.split('-')
        blocks.setdefault((int(c),int(seed)),dict(c=int(c),seed=int(seed)))[m] = json.loads(path.read_text())
    return list(blocks.values())


if __name__=='__main__':
    run(Path(sys.argv[1]))
