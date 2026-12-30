"""Minimal RAMS event-role graph contract based on the official field schema.

This module is dataset-independent. It accepts only already-structured values;
it does not read text, infer links, or implement any unstated relation semantics.
RAMS span offsets are inclusive token indices.
"""

from dataclasses import dataclass
from typing import Iterable, Tuple


@dataclass(frozen=True, order=True)
class Span:
    start: int
    end: int

    def __post_init__(self):
        if self.start < 0 or self.end < self.start:
            raise ValueError("span must be a nonnegative inclusive interval")


@dataclass(frozen=True, order=True)
class Event:
    trigger: Span
    event_type: str

    def __post_init__(self):
        if not self.event_type:
            raise ValueError("event_type must be nonempty")


@dataclass(frozen=True, order=True)
class RoleEdge:
    event: Event
    role: str
    filler: Span

    def __post_init__(self):
        if not self.role:
            raise ValueError("role must be nonempty")


@dataclass(frozen=True)
class EventRoleGraph:
    edges: Tuple[RoleEdge, ...]

    @classmethod
    def from_edges(cls, edges: Iterable[RoleEdge]):
        # Set semantics are explicit: duplicate triples represent one fact.
        return cls(tuple(sorted(set(edges))))

    def query(self, event: Event, role: str) -> Tuple[Span, ...]:
        """Return the distinct inclusive filler spans for an exact event/role key."""
        return tuple(sorted({
            edge.filler for edge in self.edges
            if edge.event == event and edge.role == role
        }))

    def exact_triples(self):
        """Canonical tuple for a mechanics-only exact graph comparison."""
        return tuple((e.event.trigger.start, e.event.trigger.end,
                      e.event.event_type, e.role, e.filler.start, e.filler.end)
                     for e in self.edges)
