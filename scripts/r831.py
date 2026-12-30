"""Hold edge payloads and query schedules fixed while concentrating destinations."""
import random
from r828 import Path,sys,json,measure,profile,panel,builder

arms = ('list','tuple','freeze')


def stress(first,levels=(0,25,75)):
    for key,g,jobs in panel(first,384):
        if key[-1]!=4:
            continue
        seed = key[0]
        rng = random.Random(seed+4000000)
        hub = rng.randrange(len(g))
        jobs = [(o,[(hub if label=='Reference Resolution' else t,label)
                    for t,label in q]) for o,q in jobs]
        assert all(sum(l=='Reference Resolution' for _,l in q)==1 for _,q in jobs)
        marks = {u:[rng.randrange(100) for _ in edges] for u,edges in g.items()}
        for level in levels:
            graph = {u:[(l,i,hub if rank<level else v)
                        for (l,i,v),rank in zip(edges,marks[u],strict=True)] for u,edges in g.items()}
            yield (*key,level),graph,jobs


def cases():
    return stress(83101)


if __name__=='__main__':
    root = Path(sys.argv[1])
    measure(root,cases,arms,builder,831,(16,))
    profile(root,cases,arms,builder)
