"""Two lossless encodings of the same adaptive acquisition tree."""
from hashlib import sha256
from pathlib import Path
import resource
from struct import pack, unpack_from
import sys
from time import perf_counter_ns as now
from check_r685 import read_tree
from r665 import save

FLAG = 1<<23


def encode(nodes,pool):
    start = now()
    header = pack('<128I',*pool)
    ids = {x:i for i,x in enumerate(pool)}
    pre = bytearray(header)
    for j,(x,l,r) in enumerate(nodes):
        if x in ids:
            assert l==j+1 and r<1<<24
            word = (r<<8)|ids[x]
        else:
            word = (x<<8)|255
        pre.extend(word.to_bytes(4,'little'))
    mid = now()
    dag = bytearray(header)
    refs = {}
    def intern(j):
        x,l,r = nodes[j]
        if x not in ids:
            return FLAG|x
        key = (ids[x],intern(l),intern(r))
        if key not in refs:
            refs[key] = len(refs)
            op,a,b = key
            dag.append(op)
            dag.extend(a.to_bytes(3,'little'))
            dag.extend(b.to_bytes(3,'little'))
        return refs[key]
    assert intern(0)==len(refs)-1<FLAG
    end = now()
    return pre,dag,[mid-start,end-mid]


def verify(nodes,pre,dag):
    pool = unpack_from('<128I',pre)
    assert pool==unpack_from('<128I',dag)
    assert len(pre)==512+4*len(nodes) and (len(dag)-512)%7==0
    n = (len(dag)-512)//7
    seen = set()
    def walk(j,k):
        x,l,r = nodes[j]
        z, = unpack_from('<I',pre,512+4*j)
        if z&255==255:
            assert z>>8==x and k==FLAG|x and x.bit_count()==5
            return
        assert 0<=k<n
        seen.add(k)
        pos = 512+7*k
        a = int.from_bytes(dag[pos+1:pos+4],'little')
        b = int.from_bytes(dag[pos+4:pos+7],'little')
        assert pool[z&255]==x==pool[dag[pos]] and j+1==l and z>>8==r
        assert (a<k or a&FLAG) and (b<k or b&FLAG)
        walk(j+1,a)
        walk(r,b)
    walk(0,n-1)
    assert len(seen)==n
    return n


if __name__=='__main__':
    meta,cache,root = map(Path,sys.argv[1:])
    m,nodes = read_tree(meta,cache)
    if not m['failures']:
        pre,dag,t = encode(nodes,m['pool'])
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        count = verify(nodes,pre,dag)
        result = dict(ns=t,peak=peak,internal=(len(nodes)-1)//2,distinct=count)
        for key,data in [('pre',pre),('dag',dag)]:
            result[key] = dict(size=len(data),sha256=sha256(data).hexdigest())
            if meta.stem=='20-20-68201':
                with (root/f'{meta.stem}.{key}').open('xb') as f:
                    f.write(data)
        save(root/meta.name,result)
