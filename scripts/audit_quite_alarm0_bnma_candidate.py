#!/usr/bin/env python3
"""Compare the archived QUITE ALARM/alarm0 fit premise CPTs to BNMA Alarm #79.

The downloaded CC-BY-SA .dne is supplied by the caller and intentionally is not
stored in this repository. This is an exploratory source-candidate comparison,
not an authoritative QUITE-to-source mapping claim.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path

EXPECTED_DNE_SHA256 = "20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94"
EXPECTED_FIT_SHA256 = "c5e57edb750d9103b89753e08c495d35beec595643afb289b39b4ceba9a88f9d"
SOURCE_TO_TARGET = {
    "DISCONNECT": "ventilatordisconnected",
    "INTUBATION": "intubation",
    "KINKEDTUBE": "kinkedtube",
    "MINVOLSET": "minvolset",
    "VENTMACH": "ventilatormachine",
    "VENTTUBE": "ventilatortube",
    "PRESS": "pressure",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dne_nodes(text: str) -> dict[str, dict[str, object]]:
    out: dict[str, dict[str, object]] = {}
    for m in re.finditer(r"node\s+(\w+)\s*\{", text):
        name = m.group(1)
        i, depth = m.end(), 1
        while depth and i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        if depth:
            raise ValueError(f"unclosed DNE node block: {name}")
        body = text[m.end():i - 1]

        def field(key: str) -> str:
            found = re.search(r"\b" + key + r"\s*=\s*(.*?);", body, re.S)
            if not found:
                raise ValueError(f"missing {key} in DNE node {name}")
            return found.group(1).strip()

        state_match = re.fullmatch(r"\(([^()]*)\)", field("states"), re.S)
        parent_match = re.fullmatch(r"\(([^()]*)\)", field("parents"), re.S)
        if not state_match or not parent_match:
            raise ValueError(f"unsupported states/parents syntax in node {name}")
        states = [x.strip() for x in state_match.group(1).split(",")]
        parents = [x.strip() for x in parent_match.group(1).split(",") if x.strip()]
        prob_text = re.sub(r"//[^\n]*", "", field("probs"))
        probs = [float(x) for x in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", prob_text)]
        out[name] = {"states": states, "parents": parents, "probs": probs}
    for name, node in out.items():
        nconfig = 1
        for parent in node["parents"]:  # type: ignore[index]
            if parent not in out:
                raise ValueError(f"unknown parent {parent} in {name}")
            nconfig *= len(out[parent]["states"])  # type: ignore[index]
        expected = len(node["states"]) * nconfig  # type: ignore[arg-type]
        if len(node["probs"]) != expected:  # type: ignore[arg-type]
            raise ValueError(f"DNE probability count mismatch for {name}: expected {expected}")
    return out


def target_state(pred: str, value: str) -> str:
    if pred in {"ventilatordisconnected", "kinkedtube"}:
        return "TRUE" if value.lower() == "true" else "FALSE"
    if pred == "intubation" and value.lower() == "esophagus":
        return "ESOPHAGEAL"
    return value.upper()


def fit_cpts(path: Path) -> tuple[dict[str, dict[tuple[tuple[tuple[str, str], ...], str], float]], int]:
    cpts: dict[str, dict[tuple[tuple[tuple[str, str], ...], str], float]] = {}
    premise_rows = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("subnetwork") != "alarm0" or row.get("kind") != "premise":
            continue
        premise_rows += 1
        target = row["target"]
        conditions: list[tuple[str, str]] = []
        if ":-" in target:
            body = target.split(":-", 1)[1].strip().rstrip(".")
            for literal in body.split(","):
                literal = literal.strip()
                negated = literal.startswith("not ")
                atom = literal[4:] if negated else literal
                if "(" in atom:
                    pred, value = atom[:-1].split("(", 1)
                else:
                    pred, value = atom, "true"
                conditions.append((pred, target_state(pred, "false" if negated else value)))
        atoms = list(re.finditer(r"([0-9]+(?:\.[0-9]+)?)::([a-z][\w]*)\(([^()]*)\)", target))
        if atoms:
            for atom in atoms:
                probability, pred, value = atom.groups()
                cpts.setdefault(pred, {})[(tuple(conditions), target_state(pred, value))] = float(probability)
        else:
            atom = re.search(r"([0-9]+(?:\.[0-9]+)?)::([a-z][\w]*)\.", target)
            if not atom:
                raise ValueError(f"could not parse fit premise target: {target}")
            probability, pred = atom.groups()
            cpts.setdefault(pred, {})[(tuple(conditions), "TRUE")] = float(probability)
    return cpts, premise_rows


def compare(dne: dict[str, dict[str, object]], fit: dict[str, dict[tuple[tuple[tuple[str, str], ...], str], float]]) -> dict[str, object]:
    per_node: dict[str, object] = {}
    all_diffs: list[dict[str, object]] = []
    total_cells = 0
    total_matched = 0
    node_structure_matches = 0
    for source_name, target_name in SOURCE_TO_TARGET.items():
        node = dne[source_name]
        states = node["states"]
        parents = node["parents"]
        probabilities = node["probs"]
        parent_configs = list(itertools.product(*[dne[p]["states"] for p in parents])) if parents else [()]
        expected: dict[tuple[tuple[tuple[str, str], ...], str], float] = {}
        index = 0
        for config in parent_configs:
            target_conditions = tuple(
                (SOURCE_TO_TARGET[parent], target_state(SOURCE_TO_TARGET[parent], state))
                for parent, state in zip(parents, config)
            )
            for state in states:
                expected[(target_conditions, target_state(target_name, state))] = probabilities[index]
                index += 1
        actual = fit.get(target_name, {})
        # QUITE expresses binary root Bernoulli variables as P(true) facts; false is residual.
        if not parents and len(states) == 2 and ((), "FALSE") not in actual:
            if ((), "TRUE") in actual:
                actual = dict(actual)
                actual[((), "FALSE")] = 1.0 - actual[((), "TRUE")]

        expected_parent_names = {SOURCE_TO_TARGET[p] for p in parents}
        actual_parent_names = {p for cond, _state in actual for p, _v in cond}
        structure_match = set(actual) == set(expected) and actual_parent_names == expected_parent_names
        if structure_match:
            node_structure_matches += 1
        diffs = []
        node_matches = 0
        for key, source_probability in expected.items():
            actual_probability = actual.get(key)
            total_cells += 1
            if actual_probability is None:
                diff = {"conditions": key[0], "state": key[1], "fit": None, "bnma": source_probability}
                diffs.append(diff)
            elif abs(actual_probability - source_probability) <= 1e-12:
                total_matched += 1
                node_matches += 1
            else:
                diff = {"conditions": key[0], "state": key[1], "fit": actual_probability, "bnma": source_probability, "absolute_delta": abs(actual_probability-source_probability)}
                diffs.append(diff)
        per_node[target_name] = {
            "source_node": source_name,
            "source_parents": parents,
            "fit_parent_structure_matches": structure_match,
            "source_state_count": len(states),
            "parent_configurations": len(parent_configs),
            "cpt_cells": len(expected),
            "exact_cells_within_1e-12": node_matches,
            "differences": diffs,
        }
        all_diffs.extend([{"target_node": target_name, **d} for d in diffs])
    return {
        "candidate_mapping": SOURCE_TO_TARGET,
        "mapped_nodes": len(SOURCE_TO_TARGET),
        "node_parent_structure_matches": node_structure_matches,
        "fit_subnetwork_is_parent_closed": all(
            p in SOURCE_TO_TARGET for source in SOURCE_TO_TARGET for p in dne[source]["parents"]
        ),
        "cpt_cells_compared": total_cells,
        "cpt_cells_exact_within_1e-12": total_matched,
        "cpt_cells_different_or_missing": len(all_diffs),
        "per_node": per_node,
        "cell_differences": all_diffs,
        "status": "STRONG_STRUCTURAL_CANDIDATE_MATCH; FOUR_CPT_CELL_DIFFERENCES; EXACT_UPSTREAM_MAPPING_UNCONFIRMED",
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dne-file", type=Path, required=True, help="BNMA record 79 .dne file")
    ap.add_argument("--fit-jsonl", type=Path, default=Path("results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    dne_hash, fit_hash = sha256(args.dne_file), sha256(args.fit_jsonl)
    if dne_hash != EXPECTED_DNE_SHA256:
        raise SystemExit(f"unexpected BNMA DNE SHA-256: {dne_hash}")
    if fit_hash != EXPECTED_FIT_SHA256:
        raise SystemExit(f"unexpected fit JSONL SHA-256: {fit_hash}")
    nodes = dne_nodes(args.dne_file.read_text(encoding="utf-8"))
    cpts, premise_rows = fit_cpts(args.fit_jsonl)
    result = compare(nodes, cpts)
    result.update({
        "study": "R80 QUITE ALARM/alarm0 fit-only comparison to BNMA Alarm record 79",
        "bnma_asset_sha256": dne_hash,
        "fit_train_jsonl_sha256": fit_hash,
        "bnma_network_node_count": len(nodes),
        "selected_fit_premise_rows": premise_rows,
        "license_metadata": "CC-BY-SA (BNMA record 79; CC BY-SA 3.0 license link)",
        "source_citation": "Beinlich et al. (1989), The ALARM monitoring system: A case study with two probabilistic inference techniques for belief networks; BNMA record 79; Netica DNE export created 2013-12-18 by a MonashU user using Netica 5.12.",
        "interpretation_limit": "BNMA record 79 is a strong candidate, not an explicit QUITE alarm0 mapping. No claim that discrepancies arose from Appendix E, subnetworking, model architecture, or answer generation.",
    })
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("status", "mapped_nodes", "node_parent_structure_matches", "fit_subnetwork_is_parent_closed", "cpt_cells_compared", "cpt_cells_exact_within_1e-12", "cpt_cells_different_or_missing")}, sort_keys=True))


if __name__ == "__main__":
    main()
