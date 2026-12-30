"""R102 output-label metrics and fit/development-only calibration helpers."""
from __future__ import annotations

import numpy as np

from experiments.faustus_r102.common import PROPERTIES


def target_array(target: dict, origins: dict[str, int], n_nodes: int):
    names = list(sorted(origins))
    marker_to_row = {name: i for i, name in enumerate(names)}
    prop_to_col = {name: i for i, name in enumerate(PROPERTIES)}
    out = np.zeros((len(names), n_nodes, len(PROPERTIES)), dtype=np.bool_)
    for marker, node, prop in target["accepted"]:
        if marker not in marker_to_row or not 0 <= int(node) < n_nodes or prop not in prop_to_col:
            raise ValueError("target row outside registered schema")
        out[marker_to_row[marker], int(node), prop_to_col[prop]] = True
    return out


def threshold_prediction(probabilities: np.ndarray, thresholds):
    thresholds = np.asarray(thresholds, dtype=np.float32).reshape(1, 1, len(PROPERTIES))
    return probabilities >= thresholds


def confusion(pred: np.ndarray, gold: np.ndarray):
    p = np.asarray(pred, dtype=np.bool_)
    y = np.asarray(gold, dtype=np.bool_)
    if p.shape != y.shape or p.ndim != 3 or p.shape[-1] != len(PROPERTIES):
        raise ValueError("expected aligned [marker,node,property] arrays")
    tp = np.logical_and(p, y).sum(axis=(0, 1)).astype(np.int64)
    fp = np.logical_and(p, np.logical_not(y)).sum(axis=(0, 1)).astype(np.int64)
    fn = np.logical_and(np.logical_not(p), y).sum(axis=(0, 1)).astype(np.int64)
    exact_per_marker = np.all(p == y, axis=(1, 2))
    return {"tp": tp, "fp": fp, "fn": fn,
            "exact_correct": int(exact_per_marker.sum()),
            "exact_total": int(len(exact_per_marker))}


def metrics_from_counts(counts):
    tp, fp, fn = counts["tp"], counts["fp"], counts["fn"]
    tp_all, fp_all, fn_all = int(tp.sum()), int(fp.sum()), int(fn.sum())
    den = 2 * tp_all + fp_all + fn_all
    micro = (2 * tp_all / den) if den else 1.0
    prop = []
    for i, name in enumerate(PROPERTIES):
        d = 2 * tp[i] + fp[i] + fn[i]
        f1 = float(2 * tp[i] / d) if d else 1.0
        prec = float(tp[i] / (tp[i] + fp[i])) if tp[i] + fp[i] else 1.0
        rec = float(tp[i] / (tp[i] + fn[i])) if tp[i] + fn[i] else 1.0
        prop.append({"property": name, "precision": prec, "recall": rec, "f1": f1})
    return {"micro_f1": float(micro),
            "exact_per_marker_accuracy": (counts["exact_correct"] / counts["exact_total"]
                                           if counts["exact_total"] else 1.0),
            "property": prop,
            "tp": tp.tolist(), "fp": fp.tolist(), "fn": fn.tolist(),
            "exact_correct": counts["exact_correct"], "exact_total": counts["exact_total"]}


def choose_property_thresholds(rows_by_depth, thresholds=tuple(i / 100 for i in range(1, 100))):
    """Maximize each property's pooled dev F1; threshold ties choose the higher value."""
    result = {}
    for depth, rows in rows_by_depth.items():
        selected = []
        for prop_i in range(len(PROPERTIES)):
            best = None
            for threshold in thresholds:
                tp = fp = fn = 0
                for probs, gold in rows:
                    p = probs[:, :, prop_i] >= threshold
                    y = gold[:, :, prop_i]
                    tp += int(np.logical_and(p, y).sum())
                    fp += int(np.logical_and(p, np.logical_not(y)).sum())
                    fn += int(np.logical_and(np.logical_not(p), y).sum())
                denom = 2 * tp + fp + fn
                f1 = (2 * tp / denom) if denom else 1.0
                candidate = (f1, threshold)
                if best is None or candidate > best:
                    best = candidate
            selected.append(float(best[1]))
        result[int(depth)] = selected
    return result

