"""Independent permutation replay of emitted winner and question bytes."""
from collections import defaultdict
from itertools import combinations,permutations
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
report = json.loads((root/'report.json').read_text())
run = json.loads((root/'tasks.jsonl').read_text().splitlines()[0])['seed']//100 if 'pair7' in report['arms'] else 542 if 'pair6' in report['arms'] else 541 if 'pair8' in report['arms'] else 538
reference = root if run>=541 else Path('results/r538')
arms = list(report['arms'])
pool = np.array(list(permutations(range(8))),dtype=np.int16)
trees = list(map(json.loads,Path('results/r537/trees.jsonl').read_text().splitlines()))
tasks = list(map(json.loads,Path('results/r509/runs.jsonl').read_text().splitlines()))
samples = defaultdict(list)
for seed in range(run*100+1,run*100+5):
    rng = random.Random(seed)
    for _ in range(1024):
        i = rng.randrange(512)
        h = rng.randrange(trees[i]['n'])
        groups = [rng.sample(range(256),64) for _ in range(8)]
        samples[i].append((h,groups))
raw = {a:np.fromfile(root/(a+'.bin'),dtype=np.uint8).reshape(4096,8,2) for a in arms}
ids = defaultdict(list)
for j,line in enumerate((reference/'tasks.jsonl').read_text().splitlines()):
    ids[json.loads(line)['graph']].append(j)
gold = np.fromfile(reference/'expected.bin',dtype=np.uint8).reshape(4096,8,3)[:,:,2]
rr = random.Random(54000)
sizes = dict.fromkeys(arms,0)
for i,row in enumerate(tasks):
    t = row['task']
    edges = set(map(tuple,t['edges']))
    ranks = pool
    for a,b in sorted(edges):
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    ranks = np.array(sorted(map(tuple,ranks.argsort(axis=1).tolist()))).argsort(axis=1)
    qs = [q for q in combinations(range(8),2) if q not in edges and q[::-1] not in edges]
    answers = np.array([ranks[:,a]<ranks[:,b] for a,b in qs]).T
    q,yes,no = trees[i]['tree']
    leaf = 2*answers[:,q]+np.where(answers[:,q],answers[:,yes[0]],answers[:,no[0]])
    for z,(h,groups) in zip(ids[i],samples[i],strict=True):
        order = ranks[h].argsort().tolist()
        for j,group in enumerate(groups):
            assert gold[z,j]==max(group,key=lambda x:tuple((x>>b&1)*t['d'][b] for b in order))
    for j in range(4):
        candidates = np.where(leaf==j)[0].tolist()
        selection = {'full':candidates}
        for k in [4,8,16]:
            n = len(candidates)
            selection[f'mid{k}'] = candidates if n<=k else [candidates[int(n*(b+.5)/k)] for b in range(k)]
        selection['random8'] = candidates if n<=8 else sorted(rr.sample(candidates,8))
        if run>=541:
            for arm in (['mean8','pair8'] if run==541 else [a for a in arms if a.startswith('pair')]):
                chosen = []
                x = 2*answers[candidates].astype(np.int64)-1
                if arm.startswith('pair'):
                    x = np.column_stack([x]+[x[:,a]*x[:,b] for a,b in combinations(range(14),2)])
                for step in range(min(int(arm[-1]),n)):
                    diff = n*(x[chosen].sum(axis=0)+x)-(step+1)*x.sum(axis=0)
                    costs = (diff**2).sum(axis=1)
                    costs[chosen] = np.iinfo(np.int64).max
                    chosen.append(int(costs.argmin()))
                selection[arm] = [candidates[x] for x in chosen]
        for a in arms:
            sizes[a] += len(selection[a])*10
        sub = [(z,h,g) for z,(h,g) in zip(ids[i],samples[i],strict=True) if leaf[h]==j]
        if not sub:
            continue
        idx,h,g = zip(*sub)
        g = np.array(g).reshape(-1,64)
        bits = ((g[:,:,None]>>np.arange(8))&1)*t['d']
        for a in arms:
            sel = selection[a]
            win = (bits@(128>>ranks[sel].T)).argmax(axis=1)
            # Candidate order is the stable tie breaker.
            votes = (win[:,:,None]==np.arange(64)).astype(np.int16)
            total = votes.sum(axis=1)
            positive = votes.transpose(0,2,1)@answers[sel].astype(np.int16)
            negative = total[:,:,None]-positive
            gains = positive.max(axis=1)+negative.max(axis=1)
            pick = np.column_stack([total.max(axis=1),gains]).argmax(axis=1)
            direction = np.repeat(answers[list(h)],8,axis=0)
            final = np.where(direction[:,None,:],positive,negative)
            hist = np.concatenate([total[:,:,None],final],axis=2)
            winners = hist[np.arange(len(g)),:,pick].argmax(axis=1)
            predicted = np.column_stack([pick,g[np.arange(len(g)),winners]])
            assert np.array_equal(predicted,raw[a][list(idx)].reshape(-1,2))
for a in arms:
    assert sizes[a]+512*15==report['arms'][a]['bytes']
gold = np.fromfile(reference/'expected.bin',dtype=np.uint8).reshape(-1,3)[:,2]
base = raw['full'].reshape(-1,2)
for a in arms:
    q,w = raw[a].reshape(-1,2).T
    lost = (base[:,1]==gold)&(w!=gold)
    assert lost.sum()==report['arms'][a]['loss']
    print(a,'lost, skipped vs live, changed live, same query',
          lost.sum(),(lost&(q==0)&(base[:,0]!=0)).sum(),(lost&(q!=0)&(base[:,0]!=q)).sum(),
          (lost&(base[:,0]==q)).sum())

from scipy.stats import t as student
blocks = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
experiment = 540 if run==538 else run
count = 41 if run>=542 else 21
assert [r['seed'] for r in blocks]==list(range(100*experiment+11,100*experiment+11+count))
def summary(v):
    return np.sort(v)[[0,12,20,28,40] if count==41 else [0,4,10,16,20]]
for a in arms:
    m = report['arms'][a]
    jobs = np.array([r['jobs'][a] for r in blocks])
    baseline = np.array([r['jobs']['full'][0] for r in blocks])
    q,w = raw[a].reshape(-1,2).astype(int).T
    assert np.all(jobs[:,2]==4*(256*q+w).sum())
    assert np.all(jobs[:,4]+5120==m['bytes'])
    for k,v in [('speed',baseline/jobs[:,0]),('peak',jobs[:,1]),('ns',jobs[:,0]/16384),('packing',jobs[:,3])]:
        np.testing.assert_allclose(summary(v),m[k],rtol=1e-12)
    paired = ((w==gold).astype(float)-(base[:,1]==gold)).reshape(-1,8).mean(axis=1)
    radius = student.ppf(.9875,4095)*paired.std(ddof=1)/64
    np.testing.assert_allclose(paired.mean()+np.array([-radius,0,radius]),m['gap'])
    assert (w==gold).mean()==m['accuracy'] and (q!=0).mean()==m['live']
print('All labels and timing summaries verified',experiment)
