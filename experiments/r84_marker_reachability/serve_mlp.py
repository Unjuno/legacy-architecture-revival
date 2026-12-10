#!/usr/bin/env python3
"""NumPy float32 batch-one MLP serving path for R84."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from features import feature


def load_model(path: Path) -> list[tuple[np.ndarray, np.ndarray]]:
    archive = np.load(path, allow_pickle=False)
    return [(archive[f"w{i}"], archive[f"b{i}"]) for i in range(3)]


def answer(model: list[tuple[np.ndarray, np.ndarray]], x: np.ndarray) -> int:
    value = x.astype(np.float32, copy=False)
    for weight, bias in model[:2]:
        value = np.maximum(value @ weight.T + bias, 0.0)
    logit = (value @ model[2][0].T + model[2][1])[0]
    return int(logit >= 0.0)


def predict(model: list[tuple[np.ndarray, np.ndarray]], edges: list[list[int]], facts: list[int], target: int) -> int:
    return answer(model, feature(edges, facts, target))
