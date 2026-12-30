"""Adversarial post-sensor bit errors for the R786 codebook."""
from itertools import combinations
from collections import Counter
from r786 import design, bags, PAIRS, Path, sys, json, decode


def recover(read, errors=1, adaptive=True):
    # First collect all mandatory observations. A callable may provide a real sensor.
    need = errors+1
    repeats = need if adaptive else 2*errors+1
    votes = [0]*15
    for _ in range(repeats):
        for i in range(15):
            votes[i] += read(i)
    result = 0
    for i,v in enumerate(votes):
        n = repeats
        while v < need and n-v < need:
            v += read(i)
            n += 1
        result |= int(v >= need)<<i
    return result


def replay(code,errors,adaptive,flips):
    used = 0
    def read(i):
        nonlocal used
        bit = ((code>>i)&1) ^ (used in flips)
        used += 1
        return bit
    return recover(read,errors,adaptive),used


def run(root):
    active = [[i for i in range(15) if c[PAIRS[i]]>=5]
              for c in map(lambda b: Counter(combinations(b,2)),bags[5])]
    assert max(map(len,active))==1 and len(active)==126
    assert [active[bags[5].index(b)] for b in design]==[[i] for i in range(15)]
    masks = [decode(json.loads(line),5) for line in Path('results/r786/counts.jsonl').read_text().splitlines()]
    assert masks==list(range(32768))
    out = {}
    for name,e,feedback,limit in [('single',0,False,15),('fixed',1,False,45),('adaptive',1,True,31)]:
        stats = Counter()
        with (root/f'{name}.jsonl').open('x') as f:
            for mask in masks:
                failed = 0
                depths = []
                for flip in range(-1,limit):
                    pred,used = replay(mask,e,feedback,(flip,))
                    failed |= int(pred!=mask)<<(flip+1)
                    stats[used,pred==mask] += 1
                    depths.append(used)
                assert failed==(65534 if not e else 0) and max(depths)<=limit
                print(json.dumps([mask,failed,depths],separators=(',',':')),file=f)
        out[name] = [[n,correct,count] for (n,correct),count in stats.items()]
    examples = [0,1,4336,32767]
    for mask in examples:
        for flips in combinations(range(47),2):
            pred,n = replay(mask,2,True,flips)
            assert n<=47 and pred==mask
    return dict(active=active,results=out,two_flip_examples=examples)


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = run(root)
    print(result['results'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result),file=f)
