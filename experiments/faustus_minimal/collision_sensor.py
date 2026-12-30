"""Optional teacher-side bit sensor for R786 single-concept probes."""
from itertools import combinations
from .collision_program import compile_table


def make_sensor(table):
    """Compile an internal support predicate. Never expose labels to the caller."""
    table = tuple(table)
    compile_table(table)  # use the same rule schema and uniqueness checks
    edges = {(a,b) for a,b,_ in table}
    edges.update((b,a) for a,b,_ in table)

    def read(accepted):
        if len(accepted) != 1:
            raise ValueError('expected one concept')
        entries = next(iter(accepted.values()))
        if len(entries) != 5 or len({entry[0] for entry in entries}) != 5:
            raise ValueError('expected five distinct markers')
        shapes = [entry[1] for entry in entries]
        return sum(pair in edges for pair in combinations(shapes,2)) >= 5
    return read


def compile_projection(table):
    """Emit only concept, sorted marker IDs and sorted shape pair, as in R787."""
    from collections import defaultdict
    from itertools import product

    table = tuple(table)
    compile_table(table)
    keys = tuple((a,b) for a,b,_ in table)

    def project(accepted):
        out = set()
        for concept, entries in accepted.items():
            if len(entries)<2:
                continue
            groups = defaultdict(list)
            for marker,shape,_ in entries:
                groups[shape].append(marker)
            for pair in keys:
                a,b = pair
                if a not in groups or b not in groups:
                    continue
                candidates = (combinations(groups[a],2) if a==b else product(groups[a],groups[b]))
                for u,v in candidates:
                    if u!=v:
                        out.add((concept,(u,v) if u<v else (v,u),pair))
        return out
    return project
