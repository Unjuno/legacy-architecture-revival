"""Rebuild both runs and independently traverse the retained graphs."""
from pathlib import Path
import sys
from r575 import load,ask_one
from r578 import draw,make
from r579 import builder


def measure(root):
    pending = [root]
    objects = {}
    while pending:
        x = pending.pop()
        if x is None or (type(x) is int and -5<=x<=256):
            continue
        if id(x) in objects:
            continue
        objects[id(x)] = x
        if type(x) in (list,tuple):
            pending.extend(x)
        else:
            assert type(x) in (bytes,int)
    return sum(map(sys.getsizeof,objects.values()))


if __name__=="__main__":
    for path in sys.argv[1:]:
        blocks = load(Path(path))
        number = blocks[0]['seed']//100
        assert number in (578,579,580)
        create = make if number==578 else builder
        for b,(c,seed,data) in zip(blocks,draw(number),strict=True):
            assert (b['c'],b['seed'])==(c,seed)
            for k,(g,ranks) in enumerate(data):
                assert b['scan']['jobs'][k]['answers']==b['cached']['jobs'][k]['answers']
                for m in set(b)-{'seed','c'}:
                    job = b[m]['jobs'][k]
                    assert len(job['samples'])==5 and min(job['samples'])>0
                    if m=='cached':
                        assert not job['bytes']
                        continue
                    fn = create(m,g,c)
                    for r in ranks:
                        ask_one(fn,r)
                    assert measure(fn.root)==job['bytes']
        print(number,'retained bytes verified')
