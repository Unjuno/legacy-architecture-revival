"""Deterministic token-level Levenshtein alignment mechanics fixture.

This deliberately omits NatLog's constituency/constituent-span cost model.
It offers a reproducible baseline path for data-free edit fixtures only.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Edit:
    op: str
    premise_i: int | None
    hypothesis_i: int | None
    premise_lemma: str | None
    hypothesis_lemma: str | None


def align(premise_lemmas, hypothesis_lemmas):
    """Return a minimum-cost token edit path with fixed tie ordering.

    Priority for equal-cost backtrace choices: KEEP, SUB, DELETE, INSERT.
    Every token edit costs one; equal normalized lemmas are zero-cost KEEP.
    """
    a, b = tuple(premise_lemmas), tuple(hypothesis_lemmas)
    n, m = len(a), len(b)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0], back[i][0] = i, "DELETE"
    for j in range(1, m + 1):
        cost[0][j], back[0][j] = j, "INSERT"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            same = a[i - 1].casefold() == b[j - 1].casefold()
            candidates = []
            if same:
                candidates.append((cost[i - 1][j - 1], 0, "KEEP"))
            else:
                candidates.append((cost[i - 1][j - 1] + 1, 1, "SUB"))
            candidates.append((cost[i - 1][j] + 1, 2, "DELETE"))
            candidates.append((cost[i][j - 1] + 1, 3, "INSERT"))
            value, _, op = min(candidates)
            cost[i][j], back[i][j] = value, op
    edits = []
    i, j = n, m
    while i or j:
        op = back[i][j]
        if op in {"KEEP", "SUB"}:
            edits.append(Edit(op, i - 1, j - 1, a[i - 1], b[j - 1]))
            i -= 1
            j -= 1
        elif op == "DELETE":
            edits.append(Edit(op, i - 1, None, a[i - 1], None))
            i -= 1
        elif op == "INSERT":
            edits.append(Edit(op, None, j - 1, None, b[j - 1]))
            j -= 1
        else:
            raise RuntimeError(f"invalid backtrace at {(i, j)}")
    edits.reverse()
    return cost[n][m], tuple(edits)
