"""Reproduce each response bit directly and check every scheduled request."""
import numpy as np
from r732 import Path, json, sys, save, SCHEDULES, trials, batches
from check_r729 import TRUTH

def check(root):
    trees = json.loads(Path('results/r731/policies.json').read_text())['policies']
    sizes = []
    for (nodes,masks),schedule in zip(trees,SCHEDULES,strict=True):
        rounds = batches(nodes,schedule)
        sizes.append(sum(len(x)*len(x[0]) for x in rounds)+2*len(masks))
        for leaf in range(256):
            prefix = 0
            depth = 0
            for requests in rounds:
                for idx in requests[prefix]:
                    assert idx==nodes[2**depth-1+prefix]
                    prefix = prefix*2+((leaf>>(7-depth))&1)
                    depth += 1
            assert prefix==leaf and depth==8
    rows = []
    for seed in range(73201,73206):
        raw = json.loads((root/f'{seed}.json').read_text())
        times = []
        for (key,order,draws,m,a),(out,t) in zip(trials(seed),raw['data'],strict=True):
            for (nodes,masks),(leaf,pick) in zip(trees,out,strict=True):
                node = 0
                for u in draws:
                    y = bool(TRUTH[nodes[node],key])
                    node = node*2+1+int(y^(u<(m if y else a)))
                assert node-255==leaf
                assert pick==next(k for k in order if masks[leaf]&(1<<k))
            times.append(t)
        t = np.array(times)
        assert t.shape==(900,4,4) and t.min()>0
        ns = np.median(t,2)
        means = ns.mean(0)
        rows.append(dict(seed=seed,mean=means.tolist(),median=np.median(ns,0).tolist(),
                         low=ns.min(0).tolist(),high=ns.max(0).tolist(),ratio=means[1]/means[3]))
    ratios = [r['ratio'] for r in rows]
    status = 'PASS' if max(ratios)<=.9 else 'FAIL' if min(ratios)>.9 else 'UNCERTAIN'
    report = dict(rows=rows,packed_bytes=sizes,status=status,
                  mean_ns=np.mean([r['mean'] for r in rows],0).tolist())
    print(status,ratios,sizes,report['mean_ns'])
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
