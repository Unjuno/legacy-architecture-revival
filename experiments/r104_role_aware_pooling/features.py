"""R104 mention-order input and contextual pooling mechanics.

The helper derives E1/E2 from surface occurrence only. It has no parameter for
gold relation, source, target, orientation, or answer labels by design.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MarkedInput:
    text: str
    e1_span: tuple[int, int]
    e2_span: tuple[int, int]


def mark_mentions_by_surface_order(text: str, entity_a: str, entity_b: str) -> MarkedInput:
    """Replace two unique opaque mentions with E1/E2 markers in text order."""
    if not entity_a or not entity_b or entity_a == entity_b:
        raise ValueError("entities must be distinct nonempty strings")
    if "[E1]" in text or "[E2]" in text:
        raise ValueError("input text already contains a reserved entity marker")
    positions = []
    for entity in (entity_a, entity_b):
        first = text.find(entity)
        if first < 0 or text.find(entity, first + len(entity)) >= 0:
            raise ValueError("each entity must occur exactly once")
        positions.append((first, first + len(entity), entity))
    if positions[0][0] == positions[1][0] or max(positions[0][0], positions[1][0]) < min(positions[0][1], positions[1][1]):
        raise ValueError("entity mentions overlap")
    ordered = sorted(positions)

    marked = text
    # Apply right-to-left so earlier offsets remain valid.
    for index, (_, _, entity) in reversed(list(enumerate(ordered, start=1))):
        marker = f"[E{index}]"
        start = marked.find(entity)
        if start < 0:
            raise AssertionError("entity disappeared during marker substitution")
        marked = marked[:start] + marker + marked[start + len(entity):]
    # Re-read spans in final text: replacing an earlier, longer entity shifts
    # the later marker even though reverse-order edits preserve lookup safety.
    e1_start = marked.find("[E1]")
    e2_start = marked.find("[E2]")
    if e1_start < 0 or e2_start < 0 or marked.find("[E1]", e1_start + 1) >= 0 or marked.find("[E2]", e2_start + 1) >= 0:
        raise AssertionError("entity markers are not unique after substitution")
    return MarkedInput(marked, (e1_start, e1_start + 4), (e2_start, e2_start + 4))


def _overlapping_token_indices(
    offsets: list[tuple[int, int]] | tuple[tuple[int, int], ...],
    span: tuple[int, int],
) -> list[int]:
    start, end = span
    return [i for i, (left, right) in enumerate(offsets) if right > left and left < end and right > start]


def ordered_pair_features(
    hidden: np.ndarray,
    attention_mask: np.ndarray,
    offsets: list[tuple[int, int]] | tuple[tuple[int, int], ...],
    e1_span: tuple[int, int],
    e2_span: tuple[int, int],
) -> np.ndarray:
    """Concatenate global mean, E1 mean, E2 mean, and ordered E1−E2."""
    states = np.asarray(hidden, dtype=np.float32)
    mask = np.asarray(attention_mask, dtype=bool)
    if states.ndim != 2 or mask.ndim != 1 or states.shape[0] != mask.shape[0] or len(offsets) != len(mask):
        raise ValueError("hidden states, mask, and offsets must align as sequence × dimension")
    active = np.flatnonzero(mask)
    if active.size == 0:
        raise ValueError("attention mask has no active token")
    e1_ids = _overlapping_token_indices(offsets, e1_span)
    e2_ids = _overlapping_token_indices(offsets, e2_span)
    if not e1_ids or not e2_ids:
        raise ValueError("entity marker span maps to no tokenizer offsets")
    global_mean = states[active].mean(axis=0)
    e1 = states[e1_ids].mean(axis=0)
    e2 = states[e2_ids].mean(axis=0)
    return np.concatenate((global_mean, e1, e2, e1 - e2)).astype(np.float32, copy=False)
