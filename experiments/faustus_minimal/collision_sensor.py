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
