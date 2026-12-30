"""Persistent inverse index for trusted dense graphs in increasing ID order."""
from bisect import insort
from .column_queries import TRANSITIONS, ACCEPT, label_map, immutable_columns
from .source_masks import bind_sources


class Snapshot:
    def __init__(self, graph, table):
        if list(graph) != list(range(len(graph))):
            raise ValueError("expected ordered dense graph")
        self._channels, previous = immutable_columns(graph, 'hybrid')
        self._rules = label_map(table)
        self._states = {name:s for s,names in ACCEPT.items() for name in names}
        self.run = bind_sources(previous, self._rules, self._states)

    def patch(self, delta, clone=False):
        """Consume trusted (source, removed edge, added edge) triples from staging."""
        groups = tuple(d.copy() for d in self._channels)
        if clone:
            for group in groups:
                for key in group:
                    group[key] = group[key].copy()
        changed = {}
        for u, old, new in delta:
            for adding, (link, inv, v) in enumerate((old, new)):
                group = groups[inv]
                if link not in group:
                    continue
                if group[link] is self._channels[inv][link]:
                    group[link] = group[link].copy()
                key = link, inv, v
                if key not in changed:
                    changed[key] = list(group[link][v])
                if adding:
                    insort(changed[key], u)
                else:
                    changed[key].remove(u)
        for (link, inv, v), bucket in changed.items():
            groups[inv][link][v] = tuple(bucket)
        previous = {}
        for (src, (link, inv)), dst in TRANSITIONS.items():
            previous.setdefault(dst, []).append((groups[inv][link], src))
        child = object.__new__(Snapshot)
        child._channels = groups
        child._rules, child._states = self._rules, self._states
        child.run = bind_sources(previous, self._rules, self._states)
        return child
