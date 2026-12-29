"""Width-controlled R682 fits, with reproducible binary digests."""
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import resource
import sys
from r682 import build, save


def bound(d):
    return next(b for b in range(32) if 2**b>=comb(d,5)*(b+1))


def fit(root,cache,d,extra,seed):
    budget = bound(d)+extra
    key = f'{d}-{budget}-{seed}'
    temp = cache/key
    temp.mkdir()
    build(seed,temp,budget,128,slots=d)
    raw = (temp/f'{seed}.bin').read_bytes()
    meta = json.loads((temp/f'{seed}.json').read_text())
    if d==16 and not extra:
        assert raw==Path(f'results/r683/128/{seed}.bin').read_bytes()
    assert len(raw)==meta['size']<=32<<20
    meta.update(d=d,budget=budget,sha256=sha256(raw).hexdigest())
    save(root/f'{key}.json',meta)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    fit(Path(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
