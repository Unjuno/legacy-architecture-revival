from r835 import case, timing, Path, sys, gc, json


def witness(seed,i):
    g,o,q,e = case(seed,i)
    yes,no = ('I',False,386),('X',False,386)
    a,b = (yes,no) if seed%2 else (no,yes)
    g.update({384:[a],385:[yes],386:[]})
    o[0],o[1] = 384,385
    q = [(386 if name=='Reference Resolution' else v,name) for v,name in q]
    return g,o,q,[(384,0,b)]+e[:31]


if __name__=='__main__':
    gc.disable()
    with (Path(sys.argv[1])/'r837.jsonl').open('x') as f:
        for seed in range(83701,83717):
            for i in range(3):
                print(json.dumps(next(timing(seed,i,witness,(32,)))),file=f)
