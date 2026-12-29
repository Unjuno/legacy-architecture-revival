"""Test early FIFO reservation under the ordered slot updater."""
from collections import deque
from pathlib import Path
import sys,json
from r589 import run,tape,collect
from experiments.faustus_minimal.transition_cache import bind_replacements


def factory(graph,m):
    return bind_replacements(graph,reservation=m)


args = (590,['late','early','split'],('late',),'early',factory)


def measure(inputs,mode):
    stats = []
    class Queue(deque):
        def __init__(self,items):
            super().__init__(items)
            self.row = [len(self),len(self)]
            stats.append(self.row)

        def append(self,item):
            super().append(item)
            self.row[0] += 1
            self.row[1] = max(self.row[1],len(self))
    def counted(graph,m):
        return bind_replacements(graph,reservation=m,queue_type=Queue)
    output = collect(inputs,mode,factory=counted)[0]
    return stats,output


def counts(root):
    for line in (root/'runs.jsonl').read_text().splitlines():
        r = json.loads(line)
        inputs = tape(r['seed'],r['j'],r['degree'])
        late,a = measure(inputs,'late')
        early,b = measure(inputs,'early')
        assert a==b
        for (n,_),items in zip(early,b,strict=True):
            assert n>=sum(len(v) for _,v in items[0])
        yield dict(seed=r['seed'],j=r['j'],degree=r['degree'],late=late,early=early)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        from check_r589 import audit
        audit(root,*args)
        assert list(counts(root))==list(map(json.loads,(root/'queue.jsonl').read_text().splitlines()))
    else:
        run(root,*args)
        with (root/'queue.jsonl').open('x') as f:
            for row in counts(root):
                print(json.dumps(row),file=f)
