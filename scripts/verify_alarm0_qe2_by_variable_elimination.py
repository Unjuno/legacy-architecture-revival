#!/usr/bin/env python3
"""Independently verify ALARM/alarm0 QE 2 by factor multiplication/elimination."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from audit_quite_alarm0_bnma_candidate import EXPECTED_DNE_SHA256, dne_nodes, sha256

SOURCE_NODES = (
    "DISCONNECT", "INTUBATION", "KINKEDTUBE", "MINVOLSET",
    "VENTMACH", "VENTTUBE", "PRESS",
)
EVIDENCE = {"VENTMACH": "NORMAL"}
QUERY_NODE = "PRESS"
QUERY_STATE = "LOW"
OFFICIAL_GOLD = 0.2486338
FIT_PROBLOG_EXECUTION = 0.24668883199999997


def multiply(factors: list[tuple[tuple[str, ...], np.ndarray]], domains: dict[str, list[str]]):
    variables: list[str] = []
    for vars_, _ in factors:
        for var in vars_:
            if var not in variables:
                variables.append(var)
    result = np.ones(tuple(len(domains[v]) for v in variables), dtype=np.float64)
    for vars_, values in factors:
        shape = [1] * len(variables)
        for axis, var in enumerate(vars_):
            shape[variables.index(var)] = len(domains[var])
        result *= values.reshape(shape)
    return tuple(variables), result


def restrict_factor(vars_: tuple[str, ...], values: np.ndarray, evidence: dict[str, str], domains: dict[str, list[str]]):
    selectors = []
    kept = []
    for axis, var in enumerate(vars_):
        if var in evidence:
            selectors.append(domains[var].index(evidence[var]))
        else:
            selectors.append(slice(None))
            kept.append(var)
    return tuple(kept), np.asarray(values[tuple(selectors)], dtype=np.float64)


def infer(dne: dict[str, dict[str, object]]) -> dict[str, object]:
    domains = {name: list(dne[name]["states"]) for name in SOURCE_NODES}
    factors = []
    for name in SOURCE_NODES:
        parents = tuple(dne[name]["parents"])
        vars_ = parents + (name,)
        shape = tuple(len(domains[v]) for v in vars_)
        table = np.asarray(dne[name]["probs"], dtype=np.float64).reshape(shape)
        factors.append(restrict_factor(vars_, table, EVIDENCE, domains))

    # Eliminate every variable except the query using a fixed, explicit ordering.
    for variable in ("DISCONNECT", "INTUBATION", "KINKEDTUBE", "MINVOLSET", "VENTMACH", "VENTTUBE"):
        selected = [f for f in factors if variable in f[0]]
        factors = [f for f in factors if variable not in f[0]]
        if not selected:
            continue
        vars_, joint = multiply(selected, domains)
        axis = vars_.index(variable)
        reduced = np.sum(joint, axis=axis)
        reduced_vars = tuple(v for v in vars_ if v != variable)
        factors.append((reduced_vars, reduced))

    vars_, final = multiply(factors, domains)
    if vars_ != (QUERY_NODE,):
        raise RuntimeError(f"unexpected final factor scope: {vars_}")
    total = float(np.sum(final))
    if total <= 0:
        raise RuntimeError("nonpositive evidence mass")
    probability = float(final[domains[QUERY_NODE].index(QUERY_STATE)] / total)
    return {"posterior": probability, "evidence_mass": total}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dne-file", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    asset_hash = sha256(args.dne_file)
    if asset_hash != EXPECTED_DNE_SHA256:
        raise SystemExit(f"unexpected BNMA DNE SHA-256: {asset_hash}")
    result = infer(dne_nodes(args.dne_file.read_text(encoding="utf-8")))
    result.update({
        "study": "Independent factor variable-elimination check of QUITE ALARM/alarm0 QE index 2",
        "bnma_asset_sha256": asset_hash,
        "evidence": EVIDENCE,
        "query": {"node": QUERY_NODE, "state": QUERY_STATE},
        "official_fit_gold": OFFICIAL_GOLD,
        "fit_target_ProbLog_execution": FIT_PROBLOG_EXECUTION,
        "candidate_minus_gold": result["posterior"] - OFFICIAL_GOLD,
        "candidate_minus_fit_target_execution": result["posterior"] - FIT_PROBLOG_EXECUTION,
        "method": "Float64 factor construction, evidence restriction, multiplication, and sum elimination; no full-joint enumeration.",
        "limits": [
            "Shares only the DNE parser with the full-joint comparison script; inference is an independent algorithm.",
            "Does not establish whether BNMA record 79 is QUITE's authoritative source version.",
            "The official gold-label discrepancy remains unexplained.",
        ],
    })
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"posterior": result["posterior"], "evidence_mass": result["evidence_mass"], "official_gold": OFFICIAL_GOLD}, sort_keys=True))


if __name__ == "__main__":
    main()
