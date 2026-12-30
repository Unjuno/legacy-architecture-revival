"""Optional ordered collision iterators, preserving both paths and labels."""
from collections import defaultdict
from itertools import combinations, product
from .collision_program import compile_table, dict_literal

FIELDS = ('concept', 'marker_a', 'shape_a', 'path_a', 'marker_b', 'shape_b',
          'path_b', 'suggestion_class')


def positional(concept, a, b, label):
    return (concept, a[0], a[1], a[2], b[0], b[1], b[2], label)


def compile_stream(table, *, tuples=False):
    table = tuple(table)
    compile_table(table)
    emit = positional if tuples else dict_literal

    def generate(accepted):
        for concept, entries in accepted.items():
            if len(entries) < 2:
                continue
            groups = defaultdict(list)
            for entry in entries:
                groups[entry[1]].append(entry)
            for left, right, labels in table:
                if left not in groups or right not in groups:
                    continue
                pairs = (combinations(groups[left], 2) if left == right
                         else product(groups[left], groups[right]))
                for a,b in pairs:
                    if a[0] != b[0]:
                        for label in labels:
                            yield emit(concept, a, b, label)
    return generate


def project_stream(table, *, tuples=False):
    """Consume only canonical table order, where shape_a <= shape_b."""
    rows = compile_stream(table, tuples=tuples)
    if tuples:
        def project(accepted):
            return {(c, (u,v) if u<v else (v,u), (a,b))
                    for c,u,a,_,v,b,_,_ in rows(accepted)}
    else:
        def project(accepted):
            out = set()
            for r in rows(accepted):
                u,v = r['marker_a'], r['marker_b']
                out.add((r['concept'], (u,v) if u<v else (v,u), (r['shape_a'],r['shape_b'])))
            return out
    return project


def compile_records(table, *, nested=True):
    """Materialize ordered records. Nested output borrows immutable marker tuples."""
    table = tuple(table)
    compile_table(table)

    def execute(accepted):
        out = []
        for concept, entries in accepted.items():
            if len(entries)<2:
                continue
            groups = defaultdict(list)
            for entry in entries:
                groups[entry[1]].append(entry)
            for left,right,labels in table:
                if left not in groups or right not in groups:
                    continue
                pairs = (combinations(groups[left],2) if left==right
                         else product(groups[left],groups[right]))
                for a,b in pairs:
                    if a[0]!=b[0]:
                        for label in labels:
                            out.append((concept,a,b,label) if nested else positional(concept,a,b,label))
        return out
    return execute


def dictionaries(records):
    """Expand nested records when legacy dictionary consumers require it."""
    return [dict_literal(*r) for r in records]
