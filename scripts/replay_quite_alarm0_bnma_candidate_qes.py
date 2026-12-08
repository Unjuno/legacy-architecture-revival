#!/usr/bin/env python3
"""Replay QUITE ALARM/alarm0 fit queries against licensed BNMA Alarm #79 by enumeration."""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import math
import re
from pathlib import Path

from audit_quite_alarm0_bnma_candidate import (
    EXPECTED_DNE_SHA256,
    EXPECTED_FIT_SHA256,
    SOURCE_TO_TARGET,
    dne_nodes,
    sha256,
)

EXPECTED_JSON_SHA256 = "4c6948b938328f85c91b965b4b30e2599f3be3fdb7e054364ff69787cb3c0211"
TARGET_TO_SOURCE = {target: source for source, target in SOURCE_TO_TARGET.items()}


def parse_target(target: str) -> tuple[list[tuple[str, str]], tuple[str, str]]:
    evidence: list[tuple[str, str]] = []
    query: tuple[str, str] | None = None
    for statement in target.splitlines():
        statement = statement.strip().rstrip(".")
        if statement.startswith("evidence("):
            inner = statement[len("evidence("):-1]
            first = inner.split(",", 1)[0].strip()
            negated = first.startswith("not ")
            atom = first[4:] if negated else first
            if "(" in atom:
                pred, value = atom[:-1].split("(", 1)
            else:
                pred, value = atom, "true"
            evidence.append((pred, "false" if negated else value))
        elif statement.startswith("query("):
            inner = statement[len("query("):-1].strip()
            negated = inner.startswith("not ")
            atom = inner[4:] if negated else inner
            if "(" in atom:
                pred, value = atom[:-1].split("(", 1)
            else:
                pred, value = atom, "true"
            query = (pred, "false" if negated else value)
    if query is None:
        raise ValueError(f"query statement missing: {target}")
    return evidence, query


def normalize_value(source_node: str, value: str) -> str:
    if source_node in {"DISCONNECT", "KINKEDTUBE"}:
        return "TRUE" if value.lower() == "true" else "FALSE"
    if source_node == "INTUBATION" and value.lower() == "esophagus":
        return "ESOPHAGEAL"
    return value.upper()


def posterior(nodes: dict[str, dict[str, object]], evidence: list[tuple[str, str]], query: tuple[str, str]) -> dict[str, object]:
    source_evidence = {TARGET_TO_SOURCE[p]: normalize_value(TARGET_TO_SOURCE[p], v) for p, v in evidence}
    qnode, qvalue = TARGET_TO_SOURCE[query[0]], normalize_value(TARGET_TO_SOURCE[query[0]], query[1])
    names = list(SOURCE_TO_TARGET)
    domains = [nodes[name]["states"] for name in names]
    den = num = 0.0
    for values in itertools.product(*domains):
        assignment = dict(zip(names, values))
        if any(assignment[node] != value for node, value in source_evidence.items()):
            continue
        joint = 1.0
        for name in names:
            node = nodes[name]
            states = node["states"]
            parents = node["parents"]
            parent_config = tuple(assignment[p] for p in parents)
            config_index = 0
            for parent, value in zip(parents, parent_config):
                config_index = config_index * len(nodes[parent]["states"]) + nodes[parent]["states"].index(value)
            state_index = states.index(assignment[name])
            joint *= node["probs"][config_index * len(states) + state_index]
        den += joint
        if assignment[qnode] == qvalue:
            num += joint
    if den == 0.0:
        return {"status": "inconsistent_evidence", "probability": None, "evidence_mass": 0.0}
    return {"status": "numeric", "probability": num / den, "evidence_mass": den}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dne-file", type=Path, required=True)
    ap.add_argument("--fit-jsonl", type=Path, default=Path("results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"))
    ap.add_argument("--official-json", type=Path, required=True, help="pinned QUITE fit alarm0.json")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    hashes = {"bnma_dne": sha256(args.dne_file), "fit_jsonl": sha256(args.fit_jsonl), "quite_alarm0_json": sha256(args.official_json)}
    if hashes["bnma_dne"] != EXPECTED_DNE_SHA256 or hashes["fit_jsonl"] != EXPECTED_FIT_SHA256 or hashes["quite_alarm0_json"] != EXPECTED_JSON_SHA256:
        raise SystemExit(f"input hash mismatch: {hashes}")
    nodes = dne_nodes(args.dne_file.read_text(encoding="utf-8"))
    fit_rows = []
    fit_minvolset_prior: dict[str, float] = {}
    for line in args.fit_jsonl.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("subnetwork") == "alarm0" and row.get("kind") == "qe":
            fit_rows.append(row)
        if row.get("subnetwork") == "alarm0" and row.get("kind") == "premise":
            if row["target"].startswith("0.95::minvolset("):
                fit_minvolset_prior = {
                    value.upper(): float(probability)
                    for probability, value in re.findall(r"([0-9]+(?:\.[0-9]+)?)::minvolset\(([^()]*)\)", row["target"])
                }
    fit_rows.sort(key=lambda row: row["record_index"])
    gold = json.loads(args.official_json.read_text(encoding="utf-8"))["evidence_query_pairs"]
    if len(fit_rows) != 18 or len(gold) != 18 or [r["record_index"] for r in fit_rows] != list(range(18)):
        raise SystemExit("expected exactly 18 position-aligned fit QEs and official labels")
    if set(fit_minvolset_prior) != set(nodes["MINVOLSET"]["states"]):
        raise SystemExit("could not recover all fit MINVOLSET prior states")
    counterfactual_nodes = copy.deepcopy(nodes)
    counterfactual_nodes["MINVOLSET"]["probs"] = [
        fit_minvolset_prior[state] for state in nodes["MINVOLSET"]["states"]
    ]
    output_rows = []
    for row, answer in zip(fit_rows, gold):
        if row["record_index"] != answer["id"]:
            raise SystemExit("fit record index and official JSON QE ID do not align")
        evidence, query = parse_target(row["target"])
        pred = posterior(nodes, evidence, query)
        counterfactual = posterior(counterfactual_nodes, evidence, query)
        gold_value = answer["answer"]
        correct = (
            pred["status"] == "numeric" and math.isclose(pred["probability"], gold_value, rel_tol=1e-4, abs_tol=0.0)
        ) or (pred["status"] == "inconsistent_evidence" and gold_value == -1)
        counterfactual_correct = (
            counterfactual["status"] == "numeric" and math.isclose(counterfactual["probability"], gold_value, rel_tol=1e-4, abs_tol=0.0)
        ) or (counterfactual["status"] == "inconsistent_evidence" and gold_value == -1)
        output_rows.append({
            "record_index": row["record_index"],
            "query_target": row["target"],
            "gold_answer": gold_value,
            "source_candidate_result": pred,
            "official_numeric_isclose_rel_1e-4_abs_0": correct,
            "posthoc_fit_minvolset_prior_counterfactual": counterfactual,
            "posthoc_counterfactual_matches_official_label": counterfactual_correct,
        })
    correct = sum(r["official_numeric_isclose_rel_1e-4_abs_0"] for r in output_rows)
    counterfactual_correct = sum(r["posthoc_counterfactual_matches_official_label"] for r in output_rows)
    report = {
        "study": "R80 QUITE ALARM/alarm0 fit-only posterior replay using BNMA Alarm record 79 candidate",
        "status": "EXPLORATORY_CANDIDATE_SOURCE_REPLAY",
        "source_hashes": hashes,
        "bnma_license": "CC-BY-SA; BNMA record 79, CC BY-SA 3.0 link",
        "quite_license": "CC BY 4.0 corpus; pinned source commit 2d5197b867452da937ab9cd44091ec962da8a0b4",
        "n": len(output_rows),
        "correct_under_official_numeric_tolerance": correct,
        "accuracy": correct / len(output_rows),
        "posthoc_minvolset_prior_counterfactual_matches": counterfactual_correct,
        "posthoc_minvolset_prior_counterfactual_accuracy": counterfactual_correct / len(output_rows),
        "posthoc_counterfactual_note": "Exploratory sensitivity check replaces only the candidate MINVOLSET root prior with the already-visible fit target prior. It is post-hoc and not evidence that the candidate is the source BN.",
        "metric": "math.isclose(rel_tol=1e-4, abs_tol=0); exact -1 sentinel for inconsistent evidence",
        "limitations": [
            "BNMA record 79 is a structurally strong but not authoritatively declared QUITE alarm0 source mapping.",
            "Candidate BN differs from fit targets in four CPT cells; no post-hoc corrections were applied.",
            "This uses fit only and does not test H1/H2/H3, architecture efficiency, or historical cause.",
        ],
        "rows": output_rows,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "n": report["n"], "correct": correct, "accuracy": report["accuracy"], "posthoc_counterfactual_correct": counterfactual_correct}, sort_keys=True))


if __name__ == "__main__":
    main()
