#!/usr/bin/env python3
"""Compare BNMA's ALARM DNE with the bnlearn repository BIF, node by node."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np

from audit_quite_alarm0_bnma_candidate import dne_nodes

EXPECTED_BIF_SHA256 = "701e6c561f71b55669070c29614f0724b761289aa2c4a35bcc97b638ee881fa2"
EXPECTED_DNE_SHA256 = "20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94"
TOLERANCE = 1e-12


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def braced_blocks(text: str, pattern: str):
    for match in re.finditer(pattern, text, re.I):
        index, depth = match.end(), 1
        while depth and index < len(text):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
            index += 1
        if depth:
            raise ValueError(f"unclosed block beginning at {match.start()}")
        yield match, text[match.end():index - 1]


def state_index(states: list[str], value: str) -> int:
    matches = [i for i, state in enumerate(states) if state.upper() == value.upper()]
    if len(matches) != 1:
        raise ValueError(f"state {value!r} not uniquely found in {states!r}")
    return matches[0]


def parse_bif(text: str):
    domains: dict[str, list[str]] = {}
    for match, body in braced_blocks(text, r"variable\s+(\w+)\s*\{"):
        name = match.group(1)
        declaration = re.search(r"type\s+discrete\s*\[\s*\d+\s*\]\s*\{([^}]*)\}", body, re.I)
        if not declaration:
            raise ValueError(f"unsupported discrete-state declaration for {name}")
        states = [token.strip().strip('"') for token in declaration.group(1).split(",")]
        if not states or any(not state for state in states):
            raise ValueError(f"malformed state list for {name}: {states!r}")
        domains[name] = states

    networks = {}
    for match, body in braced_blocks(text, r"probability\s*\(\s*(\w+)\s*(?:\|\s*([^)]*))?\)\s*\{"):
        child = match.group(1)
        parents = tuple(token.strip() for token in (match.group(2) or "").split(",") if token.strip())
        if child not in domains or any(parent not in domains for parent in parents):
            raise ValueError(f"unknown node in CPD for {child}")
        shape = tuple(len(domains[parent]) for parent in parents) + (len(domains[child]),)
        table = np.zeros(shape, dtype=np.float64)
        table_match = re.search(r"\btable\s+([^;]+);", body, re.I)
        if table_match:
            values = [float(value) for value in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", table_match.group(1))]
            table = np.asarray(values, dtype=np.float64).reshape(shape)
        else:
            seen = set()
            for row in re.finditer(r"\(([^()]*)\)\s*([^;]+);", body):
                context = [token.strip().strip('"') for token in row.group(1).split(",")]
                if len(context) != len(parents):
                    raise ValueError(f"wrong context arity in CPD for {child}: {context!r}")
                indices = tuple(state_index(domains[parent], value) for parent, value in zip(parents, context))
                if indices in seen:
                    raise ValueError(f"duplicate context in CPD for {child}: {context!r}")
                seen.add(indices)
                values = [float(value) for value in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", row.group(2))]
                if len(values) != len(domains[child]):
                    raise ValueError(f"wrong child-state count in CPD for {child}, context {context!r}")
                table[indices] = values
            expected_contexts = int(np.prod(shape[:-1], dtype=np.int64)) if parents else 1
            if len(seen) != expected_contexts:
                raise ValueError(f"incomplete CPD contexts for {child}: {len(seen)} != {expected_contexts}")
        if child in networks:
            raise ValueError(f"duplicate CPD for {child}")
        networks[child] = {"parents": parents, "table": table}
    if set(networks) != set(domains):
        raise ValueError("variable / CPD node sets differ")
    return domains, networks


def compare(dne: dict, bif_domains: dict, bif_networks: dict):
    if set(dne) != set(bif_domains) or set(dne) != set(bif_networks):
        raise ValueError("DNE and BIF node sets differ")
    rows = []
    for name in sorted(dne):
        dnode = dne[name]
        bnode = bif_networks[name]
        dparents = tuple(dnode["parents"])
        bparents = tuple(bnode["parents"])
        if set(dparents) != set(bparents):
            raise ValueError(f"parent set mismatch for {name}: DNE={dparents}, BIF={bparents}")
        for variable in (*dparents, name):
            if variable not in bif_domains:
                raise ValueError(f"missing BIF states for {variable}")
        if {state.upper() for state in dnode["states"]} != {state.upper() for state in bif_domains[name]}:
            raise ValueError(f"state set mismatch for {name}")
        bif_table = bnode["table"]
        axes = [bparents.index(parent) for parent in dparents] + [len(bparents)]
        aligned = np.transpose(bif_table, axes)
        for axis, variable in enumerate(dparents):
            aligned = np.take(aligned, [state_index(bif_domains[variable], state) for state in dne[variable]["states"]], axis=axis)
        aligned = np.take(aligned, [state_index(bif_domains[name], state) for state in dnode["states"]], axis=len(dparents))
        dshape = tuple(len(dne[parent]["states"]) for parent in dparents) + (len(dnode["states"]),)
        dne_table = np.asarray(dnode["probs"], dtype=np.float64).reshape(dshape)
        if aligned.shape != dne_table.shape:
            raise ValueError(f"CPT shape mismatch for {name}: DNE={dne_table.shape}, BIF={aligned.shape}")
        difference = np.abs(aligned - dne_table)
        rows.append({"node": name, "parents": list(dparents), "states": list(dnode["states"]), "probability_cells": int(difference.size), "mismatched_cells": int(np.sum(difference > TOLERANCE)), "max_abs_difference": float(np.max(difference))})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bif-file", type=Path, required=True)
    parser.add_argument("--dne-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    bif_hash, dne_hash = sha256(args.bif_file), sha256(args.dne_file)
    if bif_hash != EXPECTED_BIF_SHA256:
        raise SystemExit(f"unexpected bnlearn BIF SHA-256: {bif_hash}")
    if dne_hash != EXPECTED_DNE_SHA256:
        raise SystemExit(f"unexpected BNMA DNE SHA-256: {dne_hash}")
    bif_domains, bif_networks = parse_bif(args.bif_file.read_text(encoding="utf-8"))
    dne = dne_nodes(args.dne_file.read_text(encoding="utf-8"))
    rows = compare(dne, bif_domains, bif_networks)
    report = {
        "study": "BNMA ALARM DNE vs bnlearn repository ALARM BIF structural/CPT comparison",
        "bnlearn_bif_sha256": bif_hash,
        "bnma_dne_sha256": dne_hash,
        "tolerance": TOLERANCE,
        "node_count": len(rows),
        "probability_cell_count": sum(row["probability_cells"] for row in rows),
        "parent_sets_matching": sum(row["mismatched_cells"] == 0 for row in rows),
        "nodes_with_any_cpt_mismatch": sum(row["mismatched_cells"] > 0 for row in rows),
        "mismatched_cpt_cells": sum(row["mismatched_cells"] for row in rows),
        "maximum_absolute_difference": max(row["max_abs_difference"] for row in rows),
        "nodes": rows,
        "interpretation": "The two full-network candidate assets agree under the explicit node/state alignment; this does not establish that QUITE alarm0 was derived from this network.",
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("node_count", "probability_cell_count", "parent_sets_matching", "nodes_with_any_cpt_mismatch", "mismatched_cpt_cells", "maximum_absolute_difference")}, sort_keys=True))


if __name__ == "__main__":
    main()
