#!/usr/bin/env python3
"""Independent integrity and gold-oracle audit for generated R81 development data."""
from __future__ import annotations
import argparse, hashlib, json, math
from collections import Counter, defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.program import PrologString

FIT_SEEDS = set(range(1100, 1112))
DEV_SEEDS = set(range(2200, 2204))
KNOWN_ALIASES = {
    "copper", "silver", "amber", "indigo", "cedar", "maple", "willow", "birch",
    "harbor", "meadow", "summit", "valley", "comet", "meteor", "satellite", "rocket",
}
DEV_ALIASES = {"bronze", "platinum", "aspen", "cypress", "island", "prairie", "probe", "lander"}
FIT_CPT_TEMPLATES = (
    "The chance that {child} is true when {conditions} is {p}.",
    "Given {conditions}, {child} has probability {p} of being true.",
    "If {conditions}, the probability of true for {child} equals {p}.",
    "For {child}, truth is assigned likelihood {p} under {conditions}.",
    "When {conditions}, the true state of {child} occurs with chance {p}.",
    "The conditional probability for {child}=true, with {conditions}, is {p}.",
    "Assuming {conditions}, P({child} true) is {p}.",
    "With {conditions} observed, {child} is true at probability {p}.",
)
DEV_CPT_TEMPLATES = (
    "Under the condition {conditions}, the probability mass on true for {child} is {p}.",
    "The true outcome for {child} has chance {p} in the case {conditions}.",
)
FIT_Q_TEMPLATES = (
    "{evidence} What is the probability that {query} is true?",
    "Estimate whether {query} is true, given {evidence}.",
    "Find P({query}=true) under the observations {evidence}.",
    "How likely is a true {query} with {evidence}?",
    "Using {evidence}, calculate the chance that {query} is true.",
    "What chance does {query} have of being true if {evidence}?",
    "Determine the posterior for {query}=true after {evidence}.",
    "Given observations {evidence}, report the likelihood of true {query}.",
)
DEV_Q_TEMPLATES = (
    "After observing {evidence}, return the posterior probability of true {query}.",
    "Under evidence {evidence}, how probable is the true state of {query}?",
)

def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line]

def compile_ir(ir: dict, schema: dict, kind: str) -> str:
    if kind == "cpt":
        if not isinstance(ir, dict) or set(ir) != {"type", "child", "parents", "p_true"} or ir["type"] != "cpt":
            raise ValueError("invalid CPT IR")
        child, parents, p = ir["child"], ir["parents"], ir["p_true"]
        if child not in schema or not isinstance(parents, list) or isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid CPT fields")
        body, seen = [], set()
        for pair in parents:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("invalid parent pair")
            name, value = pair
            if name not in schema or name == child or name in seen or value not in ("true", "false"):
                raise ValueError("invalid parent value")
            seen.add(name); body.append(schema[name][value])
        prob = float(p)
        return f"{prob:.2f}::{schema[child]['true']}; {1-prob:.2f}::{schema[child]['false']}" + (" :- " + ", ".join(body) if body else "") + "."
    if kind != "qe" or not isinstance(ir, dict) or set(ir) != {"type", "evidence", "query"} or ir["type"] != "qe":
        raise ValueError("invalid QE IR")
    evidence, query = ir["evidence"], ir["query"]
    if not isinstance(evidence, list): raise ValueError("invalid evidence")
    clauses, seen = [], set()
    for pair in evidence:
        if not isinstance(pair, list) or len(pair) != 2: raise ValueError("invalid evidence pair")
        name, value = pair
        if name not in schema or name in seen or value not in ("true", "false"): raise ValueError("invalid evidence value")
        seen.add(name); clauses.append(f"evidence({schema[name][value]}, true).")
    if (not isinstance(query, list) or len(query) != 2 or query[0] not in schema or
            query[0] in seen or query[1] not in ("true", "false")):
        raise ValueError("invalid query")
    clauses.append(f"query({schema[query[0]][query[1]]}).")
    return "\n".join(clauses)

def solve(program: str) -> float:
    values = get_evaluatable().create_from(PrologString(program)).evaluate()
    if len(values) != 1: raise ValueError("query count mismatch")
    value = float(next(iter(values.values())))
    if not math.isfinite(value) or not 0 <= value <= 1: raise ValueError("invalid oracle probability")
    return value

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    manifest_path = args.data_dir / "data_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    build_state = json.loads((args.data_dir / "build_state.json").read_text())
    manifest_hash = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    if build_state.get("status") != "BUILD_COMPLETE" or build_state.get("data_manifest_sha256") != manifest_hash:
        raise SystemExit("BUILD_STATE_INCOMPLETE_OR_HASH_MISMATCH")
    if manifest.get("stage") != "DEVELOPMENT_ONLY" or manifest.get("confirmation_created") is not False:
        raise SystemExit("INVALID_DATA_STAGE")
    for name, profile in manifest["files"].items():
        if hashlib.sha256((args.data_dir / name).read_bytes()).hexdigest() != profile["sha256"]:
            raise SystemExit(f"DATA_FILE_HASH_MISMATCH:{name}")
        if sum(1 for _ in (args.data_dir / name).open()) != profile["rows"]:
            raise SystemExit(f"DATA_FILE_ROW_COUNT_MISMATCH:{name}")
    train = read_jsonl(args.data_dir / "train.jsonl")
    dev = read_jsonl(args.data_dir / "development.jsonl")
    oracle = read_jsonl(args.data_dir / "development_oracle.jsonl")
    if any("answer" in row for row in train): raise SystemExit("FIT_ANSWER_LEAKAGE")
    if any(row["split"] != "fit" for row in train) or any(row["split"] != "development" for row in dev):
        raise SystemExit("SPLIT_LABEL_MISMATCH")
    fit_ids = {r["network_id"] for r in train}; dev_ids = {r["network_id"] for r in dev}
    fit_seeds = {r["network_seed"] for r in train}; dev_seeds = {r["network_seed"] for r in dev}
    if len(fit_ids) != 12 or len(dev_ids) != 4 or fit_ids & dev_ids or fit_seeds != FIT_SEEDS or dev_seeds != DEV_SEEDS or fit_seeds & dev_seeds:
        raise SystemExit("NETWORK_SEED_SPLIT_MISMATCH")
    id_counts = Counter((r["network_id"], r["kind"]) for r in train + dev)
    if sum(1 for r in train if r["kind"] == "qe") != 2400:
        raise SystemExit("FIT_TOTAL_QE_COUNT_MISMATCH")
    if sum(1 for r in dev if r["kind"] == "qe") != 800:
        raise SystemExit("DEV_TOTAL_QE_COUNT_MISMATCH")
    row_ids = [(r["network_id"], r["kind"], r["record_index"], r["split"]) for r in train + dev]
    if len(row_ids) != len(set(row_ids)): raise SystemExit("DUPLICATE_RECORD_ID")
    for network_id in fit_ids:
        if id_counts[(network_id, "qe")] != 200: raise SystemExit("FIT_QE_COUNT_MISMATCH")
    for network_id in dev_ids:
        if id_counts[(network_id, "qe")] != 200: raise SystemExit("DEV_QE_COUNT_MISMATCH")
    cells = Counter((r["alias_stratum"], r["template_stratum"]) for r in dev if r["kind"] == "qe")
    expected_cells = {("seen_fit", "seen_fit"): 200, ("seen_fit", "heldout_development"): 200,
                      ("heldout_development", "seen_fit"): 200,
                      ("heldout_development", "heldout_development"): 200}
    if dict(cells) != expected_cells: raise SystemExit(f"DEVELOPMENT_FACTORIAL_MISMATCH:{dict(cells)}")
    cells_by_network = Counter((r["network_id"], r["alias_stratum"], r["template_stratum"])
                               for r in dev if r["kind"] == "qe")
    for network_id in dev_ids:
        for alias, template in expected_cells:
            if cells_by_network[(network_id, alias, template)] != 50:
                raise SystemExit("PER_NETWORK_FACTORIAL_MISMATCH")

    for row in train + dev:
        aliases = set(row["network_schema"])
        if row["split"] == "fit" and not aliases <= KNOWN_ALIASES:
            raise SystemExit("UNSEEN_ALIAS_LEAKAGE_IN_FIT")
        if row["split"] == "development" and not aliases <= (KNOWN_ALIASES | DEV_ALIASES):
            raise SystemExit("UNREGISTERED_DEVELOPMENT_ALIAS")
        if row["target_B"] != json.dumps(row["gold_ir"], sort_keys=True, separators=(",", ":")):
            raise SystemExit("IR_TARGET_SERIALIZATION_MISMATCH")
        if row["target_A"] != compile_ir(row["gold_ir"], row["network_schema"], row["kind"]):
            raise SystemExit("DIRECT_TARGET_INDEPENDENT_COMPILER_MISMATCH")
        schema_line = row["input"].split("\n", 1)[0]
        schema_prefix = "NETWORK SCHEMA (name | true atom | false atom): "
        if not schema_line.startswith(schema_prefix):
            raise SystemExit("MODEL_INPUT_SCHEMA_MISMATCH")
        try:
            schema_pairs = json.loads(schema_line[len(schema_prefix):])
            input_schema = {name: {"true": true_atom, "false": false_atom}
                            for name, true_atom, false_atom in schema_pairs}
        except Exception as exc:
            raise SystemExit("MODEL_INPUT_SCHEMA_INVALID:" + str(exc))
        if input_schema != row["network_schema"]:
            raise SystemExit("MODEL_INPUT_SCHEMA_MAPPING_MISMATCH")
        if any(not atom.startswith(row["network_id"] + "_v") for atoms in row["network_schema"].values() for atom in atoms.values()):
            raise SystemExit("SPLIT_OR_NETWORK_ID_NOT_PRESENT_IN_SCHEMA_ATOM")
        statement = row["input"].split("\n", 1)[1]
        ir = row["gold_ir"]
        if row["kind"] == "cpt":
            if not statement.startswith("STATEMENT: ") or ir["child"] not in statement or f"{float(ir['p_true']):.2f}" not in statement:
                raise SystemExit("CPT_TEXT_TARGET_ALIGNMENT_MISMATCH")
            if any(name not in statement or value not in statement for name, value in ir["parents"]):
                raise SystemExit("CPT_PARENT_TEXT_ALIGNMENT_MISMATCH")
            conditions = " and ".join(f"{name} is {value}" for name, value in ir["parents"]) if ir["parents"] else "no other condition"
            rendered = [t.format(child=ir["child"], conditions=conditions, p=f"{float(ir['p_true']):.2f}") for t in FIT_CPT_TEMPLATES]
            rendered_dev = [t.format(child=ir["child"], conditions=conditions, p=f"{float(ir['p_true']):.2f}") for t in DEV_CPT_TEMPLATES]
            family = "seen_fit" if statement.removeprefix("STATEMENT: ") in rendered else "heldout_development" if statement.removeprefix("STATEMENT: ") in rendered_dev else "unknown"
            if family != row["template_stratum"]:
                raise SystemExit("CPT_TEMPLATE_STRATUM_MISMATCH")
            if row["split"] == "development":
                expected_alias = "seen_fit" if ir["child"] in KNOWN_ALIASES else "heldout_development" if ir["child"] in DEV_ALIASES else "unknown"
                if row["alias_stratum"] != expected_alias:
                    raise SystemExit("CPT_ALIAS_STRATUM_MISMATCH")
        else:
            if not statement.startswith("QUERY: ") or ir["query"][0] not in statement:
                raise SystemExit("QE_TEXT_TARGET_ALIGNMENT_MISMATCH")
            if any(name not in statement or value not in statement for name, value in ir["evidence"]):
                raise SystemExit("QE_EVIDENCE_TEXT_ALIGNMENT_MISMATCH")
            evidence_text = " and ".join(f"{name} is {value}" for name, value in ir["evidence"]) if ir["evidence"] else "no observations"
            qrendered = [t.format(evidence=evidence_text, query=ir["query"][0]) for t in FIT_Q_TEMPLATES]
            qrendered_dev = [t.format(evidence=evidence_text, query=ir["query"][0]) for t in DEV_Q_TEMPLATES]
            family = "seen_fit" if statement.removeprefix("QUERY: ") in qrendered else "heldout_development" if statement.removeprefix("QUERY: ") in qrendered_dev else "unknown"
            if family != row["template_stratum"]:
                raise SystemExit("QE_TEMPLATE_STRATUM_MISMATCH")
            if row["split"] == "development":
                expected_alias = "seen_fit" if ir["query"][0] in KNOWN_ALIASES else "heldout_development" if ir["query"][0] in DEV_ALIASES else "unknown"
                if row["alias_stratum"] != expected_alias:
                    raise SystemExit("ALIAS_STRATUM_MISMATCH")
    dev_qes = {(r["network_id"], r["record_index"]): r for r in dev if r["kind"] == "qe"}
    if len(oracle) != 800 or len(dev_qes) != 800: raise SystemExit("ORACLE_ROW_COUNT_MISMATCH")
    mismatches = []
    for row in oracle:
        key = (row["network_id"], row["record_index"])
        source = dev_qes.get(key)
        if source is None: raise SystemExit("ORACLE_ROW_MISSING")
        expected_program = source["gold_premise_program"] + "\n" + source["gold_qe_program"] + "\n"
        if row["program"] != expected_program or abs(float(row["answer"])-float(source["answer"])) > 1e-12:
            raise SystemExit("ORACLE_SOURCE_ALIGNMENT_MISMATCH")
        actual = solve(row["program"])
        if abs(actual-float(row["answer"])) > 1e-12:
            mismatches.append({"network_id": key[0], "record_index": key[1], "actual": actual, "gold": row["answer"]})
    if mismatches: raise SystemExit(f"GOLD_ORACLE_MISMATCH:{mismatches[:3]}")
    report = {"study": "R81 independent development data audit", "status": "DATA_AND_ORACLE_AUDIT_PASS",
              "fit_networks": len(fit_ids), "development_networks": len(dev_ids),
              "fit_rows": len(train), "development_rows": len(dev), "development_qes": len(oracle),
              "factorial_cells": {"|".join(k): v for k, v in sorted(cells.items())},
              "gold_oracle_exact": True, "oracle_mismatches": 0,
              "data_manifest_sha256": hashlib.sha256((args.data_dir / "data_manifest.json").read_bytes()).hexdigest(),
              "confirmation_created": False, "official_data_used": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__": main()
