"""Exact batch scheduling for one fixed prefix."""
from functools import lru_cache
from itertools import combinations
from collections import Counter
import json
from r747 import partition, MASKS, BAGS, Path, sys, save
from r743 import KEYS


def schedules(n):
    if n==0:
        yield ()
    for k in range(1,n+1):
        for tail in schedules(n-k):
            yield (k,)+tail


@lru_cache(None)
def tree(cell,schedule):
    n = cell.bit_count()
    if n==1:
        return cell.bit_length()-1
    if n>2**sum(schedule):
        return None
    unique = {}
    for i,m in enumerate(MASKS):
        v = min(cell&m,cell&~m)
        if v:
            unique.setdefault(v,i)
    width = schedule[0]
    ids = sorted(unique.values(),key=lambda i:abs(2*(MASKS[i]&cell).bit_count()-n))
    for choice in combinations(ids,min(width,len(ids))):
        batch = list(choice)+[0]*max(0,width-len(ids))
        parts = {'':cell}
        for i in batch:
            parts = {s+str(j):x for s,c in parts.items()
                     for j,x in enumerate((c&~MASKS[i],c&MASKS[i])) if x}
        if len(parts)==1:
            continue
        children = {}
        for s,c in sorted(parts.items(),key=lambda x:-x[1].bit_count()):
            child = tree(c,schedule[1:])
            if child is None:
                break
            children[s] = child
        else:
            return [batch,children]
    return None


def verify(policy):
    depths = []
    for k,key in enumerate(KEYS):
        node = policy
        used = 0
        while type(node) is list:
            batch,children = node
            bits = ''.join(str(int(Counter(key)<=Counter(BAGS[i]))) for i in batch)
            used += len(batch)
            node = children[bits]
        assert node==k and used<=9
        depths.append(used)
    return depths


def run():
    first = json.loads(Path('results/r748/report.json').read_text())['witness']['first']
    cells = partition(first)
    policies = {}
    for sched in sorted(schedules(5),key=len):
        children = {}
        for bits,c in sorted(cells.items(),key=lambda x:-x[1].bit_count()):
            node = tree(c,sched)
            if node is None:
                break
            children[bits] = node
        else:
            policy = [first,children]
            policies[''.join(map(str,sched))] = dict(policy=policy,depths=verify(policy))
    return dict(status='PASS' if any(len(s)==2 for s in policies) else 'FAIL',
                tested=[''.join(map(str,s)) for s in schedules(5)],policies=policies)


if __name__=='__main__':
    report = run()
    print(report['status'],list(report['policies']))
    save(Path(sys.argv[1])/'report.json',report)
