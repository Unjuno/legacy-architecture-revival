"""R68 query path indicators: exact feature order is (body1, body2), then head ID."""
from __future__ import annotations
import numpy as np


def query_path_features(edges, queries):
    """Return 20 float32s/query: 16 directed two-edge path indicators + 4 head one-hot.

    Edge direction is source -> target. Base relations are integer IDs 0..3;
    derived query relation IDs are 4..7. The feature routine sees no labels or
    oracle program. It uses sets so repeated input edges cannot inflate values.
    """
    outgoing = [dict() for _ in range(4)]
    for source, relation, target in edges:
        relation = int(relation)
        if not 0 <= relation < 4:
            raise ValueError("path feature input must contain base relations 0..3")
        outgoing[relation].setdefault(source, set()).add(target)
    rows = np.zeros((len(queries), 20), dtype=np.float32)
    for qi, q in enumerate(queries):
        head = int(q["relation"])
        if not 4 <= head < 8:
            raise ValueError("query relation must be derived relation 4..7")
        target = q["target"]
        k = 0
        for r1 in range(4):
            mids = outgoing[r1].get(q["source"], ())
            for r2 in range(4):
                rows[qi, k] = float(any(target in outgoing[r2].get(mid, ()) for mid in mids))
                k += 1
        rows[qi, 16 + head - 4] = 1.0
    return rows


def row_features(row):
    return query_path_features(row["edges"], row["queries"])
