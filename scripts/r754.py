from r753 import build, keys, masks, Path, json, sys

groups = [sum(1 << i for i,k in enumerate(keys) if len(set(k)) == j) for j in (1,2,3)]


def potential(a, b):
    p,q,r = groups
    return (12*(a&p).bit_count()+8*(a&q).bit_count()+2*(a&r).bit_count()
            +4*(b&(p|q)).bit_count()+(b&r).bit_count())


def reject(a,b,d):
    return d >= 3 and potential(a,b) > 32+17*(d-3)


if __name__ == '__main__':
    with (Path(sys.argv[1])/'search.jsonl').open('x') as f:
        for depth in (15,16):
            row, tree = build(depth, False, reject)
            print(row, flush=True)
            print(json.dumps(dict(row,tree=tree)),file=f,flush=True)
            if tree is not None:
                break
