#!/usr/bin/env python3
"""Pure NumPy feature encoding shared by offline training and serving."""
from __future__ import annotations

import numpy as np


def feature(edges: list[list[int]], facts: list[int], target: int) -> np.ndarray:
    x = np.zeros(288, dtype=np.float32)
    for a, b in edges:
        x[a * 16 + b] = 1.0
    x[256 + np.asarray(facts, dtype=np.int64)] = 1.0
    x[272 + target] = 1.0
    return x
