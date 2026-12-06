#!/usr/bin/env python3
"""Independent integrity, tokenizer, schema, and gold-oracle audit for R82 data."""
from __future__ import annotations
import argparse, hashlib, json, math, re
from collections import Counter, defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.program import PrologString
from transformers import AutoTokenizer

FIT_SEEDS = set(range(1200, 1212))
DEV_SEEDS = set(range(2300, 2304))
ALIAS_BANK = (
    ("granite", "marble", "quartz", "shale", "basalt", "gypsum", "mica", "slate"),
    ("falcon", "raven", "sparrow", "robin", "heron", "badger", "otter", "rabbit"),
    ("valve", "lever", "pulley", "piston", "gasket", "hinge", "socket", "spring"),
    ("orchid", "tulip", "daisy", "violet", "poppy", "clover", "iris", "peony"),
)
KNOWN_ALIASES = {a for row in ALIAS_BANK for a in row[:4]}
DEV_ALIASES = {a for row in ALIAS_BANK for a in row[4:]}
FIT_CPT_TEMPLATES = (
    "The true probability for {child} is {p} when {conditions}.",
    "When {conditions}, {child} is true with probability {p}.",
    "For {child} under {conditions}, the probability of true is {p}.",
    "Assign {child} probability {p} of being true if {conditions}.",
    "If {conditions}, the chance of {child} being true equals {p}.",
    "With {conditions}, true({child}) has probability {p}.",
    "Observed state {conditions} gives {child} a true likelihood of {p}.",
    "Set the likelihood for {child}=true to {p} given {conditions}.",
)
DEV_CPT_TEMPLATES = (
    "For {conditions}, assess the probability that {child} is true: {p}.",
    "The chance assigned to true {child}, given {conditions}, equals {p}.",
)
FIT_Q_TEMPLATES = (
    "{evidence} Give P({query}=true).",
    "{evidence} Is {query} true, and with what probability?",
    "Compute the chance that {query} is true after {evidence}.",
    "Find the posterior probability of true {query} from {evidence}.",
    "{evidence} What posterior probability should be assigned to {query}=true?",
    "Using {evidence}, estimate P({query}=true).",
    "Report how likely {query} is true given {evidence}.",
    "Calculate the probability of true {query} conditional on {evidence}.",
)
DEV_Q_TEMPLATES = (
    "Condition on {evidence}; return P({query}=true).",
    "What is the true-state posterior of {query} with observations {evidence}?",
)

def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line]

def compile_ir(ir: dict, schema: dict, kind: str) -> str:
    role_by_alias = {alias: role for role, role_aliases in enumerate(ALIAS_BANK)
                     for alias in role_aliases}
    node_order = sorted(schema, key=lambda alias: role_by_alias.get(alias, 99))
    if kind == "cpt":
        if not isinstance(ir, dict) or set(ir) != {"type", "child", "parents", "p_true"} or ir["type"] != "cpt":
            raise ValueError("invalid CPT IR")
        child, parents, p = ir["child"], ir["parents"], ir["p_true"]
        if child not in schema or not isinstance(parents, list) or isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid CPT fields")
        body, seen = [], set()
        parent_order = []
        for pair in parents:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("invalid parent pair")
            name, value = pair
            if name not in schema or name == child or name in seen or value not in ("true", "false"):
                raise ValueError("invalid parent value")
            seen.add(name); body.append(schema[name][value])
            parent_order.append(name)
        if parent_order != sorted(parent_order, key=node_order.index):
            raise ValueError("parent aliases are not in network node order")
        prob = float(p)
        return f"{prob:.2f}::{schema[child]['true']}; {1-prob:.2f}::{schema[child]['false']}" + (" :- " + ", ".join(body) if body else "") + "."
    if kind != "qe" or not isinstance(ir, dict) or set(ir) != {"type", "evidence", "query"} or ir["type"] != "qe":
        raise ValueError("invalid QE IR")
    evidence, query = ir["evidence"], ir["query"]
    if not isinstance(evidence, list): raise ValueError("invalid evidence")
    clauses, seen = [], set()
    evidence_order = []
    for pair in evidence:
        if not isinstance(pair, list) or len(pair) != 2: raise ValueError("invalid evidence pair")
        name, value = pair
        if name not in schema or name in seen or value not in ("true", "false"): raise ValueError("invalid evidence value")
        seen.add(name); clauses.append(f"evidence({schema[name][value]}, true).")
        evidence_order.append(name)
    if evidence_order != sorted(evidence_order, key=node_order.index):
        raise ValueError("evidence aliases are not in network node order")
    if (not isinstance(query, list) or len(query) != 2 or query[0] not in schema or
            query[0] in seen or query[1] not in ("true", "false")):
        raise ValueError("invalid query")
    clauses.append(f"query({schema[query[0]][query[1]]}).")
    return "\n".join(clauses)

def independent_record(ir: dict) -> str:
    """Independent canonical serializer used only for gold-target comparison."""
    if ir.get("type") == "cpt" and set(ir) == {"type", "child", "parents", "p_true"}:
        pairs = "none" if not ir["parents"] else ",".join(f"{a}={v}" for a, v in ir["parents"])
        return f"type:cpt; child:{ir['child']}; parents:{pairs}; p:true={float(ir['p_true']):.2f}"
    if ir.get("type") == "qe" and set(ir) == {"type", "evidence", "query"}:
        pairs = "none" if not ir["evidence"] else ",".join(f"{a}={v}" for a, v in ir["evidence"])
        return f"type:qe; evidence:{pairs}; query:{ir['query'][0]}={ir['query'][1]}"
    raise ValueError("invalid typed-record target")

def independent_record_compile(text: str, kind: str, schema: dict) -> str:
    """Parse the frozen grammar independently, then compile with this auditor's IR compiler."""
    if not isinstance(text, str) or "\n" in text or "\r" in text or "{" in text or "}" in text:
        raise ValueError("record is not canonical one-line brace-free text")
    fields = text.split("; ")
    if fields[0] != f"type:{kind}":
        raise ValueError("record type mismatch")
    if kind == "cpt" and len(fields) == 4:
        if not fields[1].startswith("child:") or not fields[2].startswith("parents:") or not fields[3].startswith("p:true="):
            raise ValueError("CPT field order mismatch")
        child = fields[1][6:]
        parent_text = fields[2][8:]
        parents = []
        if parent_text != "none":
            for item in parent_text.split(","):
                if item.count("=") != 1: raise ValueError("invalid parent pair")
                parents.append(item.split("=", 1))
        p_text = fields[3][7:]
        if not re.fullmatch(r"(?:0\.[0-9]{2}|1\.00)", p_text):
            raise ValueError("invalid probability format")
        ir = {"type": "cpt", "child": child, "parents": parents, "p_true": float(p_text)}
        return compile_ir(ir, schema, kind)
    if kind == "qe" and len(fields) == 3:
        if not fields[1].startswith("evidence:") or not fields[2].startswith("query:"):
            raise ValueError("QE field order mismatch")
        ev_text = fields[1][9:]
        evidence = []
        if ev_text != "none":
            for item in ev_text.split(","):
                if item.count("=") != 1: raise ValueError("invalid evidence pair")
                evidence.append(item.split("=", 1))
        query_text = fields[2][6:]
        if query_text.count("=") != 1: raise ValueError("invalid query pair")
        ir = {"type": "qe", "evidence": evidence, "query": query_text.split("=", 1)}
        return compile_ir(ir, schema, kind)
    raise ValueError("field count mismatch")

def solve(program: str) -> float:
    values = get_evaluatable().create_from(PrologString(program)).evaluate()
    if len(values) != 1: raise ValueError("query count mismatch")
    value = float(next(iter(values.values())))
    if not math.isfinite(value) or not 0 <= value <= 1: raise ValueError("invalid oracle probability")
    return value

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--tokenizer-dir", type=Path, required=True)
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
    if manifest.get("fit_network_seeds") != sorted(FIT_SEEDS) or manifest.get("development_network_seeds") != sorted(DEV_SEEDS):
        raise SystemExit("MANIFEST_SEED_SPLIT_MISMATCH")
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

    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer_dir, local_files_only=True)
    tokenizer_target_count = 0
    for row in train + dev:
        aliases = set(row["network_schema"])
        if row["split"] == "fit" and not aliases <= KNOWN_ALIASES:
            raise SystemExit("UNSEEN_ALIAS_LEAKAGE_IN_FIT")
        if row["split"] == "development" and not aliases <= (KNOWN_ALIASES | DEV_ALIASES):
            raise SystemExit("UNREGISTERED_DEVELOPMENT_ALIAS")
        if len(aliases) != 4 or len(row["network_schema"]) != 4:
            raise SystemExit("NETWORK_SCHEMA_CARDINALITY_MISMATCH")
        expected_network_id = f"bn{row['network_seed']}"
        if row["network_id"] != expected_network_id:
            raise SystemExit("NETWORK_ID_SEED_MISMATCH")
        if row["split"] == "fit" and row["network_seed"] not in FIT_SEEDS:
            raise SystemExit("FIT_NETWORK_SEED_NOT_REGISTERED")
        if row["split"] == "development" and row["network_seed"] not in DEV_SEEDS:
            raise SystemExit("DEVELOPMENT_NETWORK_SEED_NOT_REGISTERED")
        role_by_alias = {alias: role for role, role_aliases in enumerate(ALIAS_BANK)
                         for alias in role_aliases}
        node_aliases = sorted(aliases, key=lambda alias: role_by_alias[alias])
        for index, alias in enumerate(node_aliases):
            atoms = row["network_schema"][alias]
            if atoms != {"true": f"{row['network_id']}_v{index}_true",
                         "false": f"{row['network_id']}_v{index}_false"}:
                raise SystemExit("NETWORK_SCHEMA_ATOM_MAPPING_MISMATCH")
            role_aliases = ALIAS_BANK[index]
            if row["split"] == "fit" and alias not in role_aliases[:4]:
                raise SystemExit("FIT_ALIAS_ROLE_MISMATCH")
            if row["split"] == "development":
                expected_index = (int(row["network_seed"]) - min(DEV_SEEDS) + index) % 4
                expected_alias = role_aliases[expected_index if index % 2 == 0 else 4 + expected_index]
                if alias != expected_alias:
                    raise SystemExit("DEVELOPMENT_ALIAS_ASSIGNMENT_MISMATCH")
        try:
            if row["target_B"] != independent_record(row["gold_ir"]):
                raise SystemExit("TYPED_RECORD_SERIALIZATION_MISMATCH")
            if independent_record_compile(row["target_B"], row["kind"], row["network_schema"]) != row["target_A"]:
                raise SystemExit("TYPED_RECORD_COMPILE_MISMATCH")
        except ValueError as exc:
            raise SystemExit("INVALID_TYPED_RECORD:" + str(exc))
        token_ids = tokenizer(row["target_B"], return_tensors="pt")["input_ids"][0].tolist()
        if tokenizer.unk_token_id in token_ids:
            raise SystemExit("UNKNOWN_TOKEN_IN_TYPED_TARGET")
        if tokenizer.decode(token_ids, skip_special_tokens=True) != row["target_B"]:
            raise SystemExit("TYPED_TARGET_TOKENIZER_ROUNDTRIP_MISMATCH")
        tokenizer_target_count += 1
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
    report = {"study": "R82 independent development data audit", "status": "DATA_AND_ORACLE_AUDIT_PASS",
              "fit_networks": len(fit_ids), "development_networks": len(dev_ids),
              "fit_rows": len(train), "development_rows": len(dev), "development_qes": len(oracle),
              "factorial_cells": {"|".join(k): v for k, v in sorted(cells.items())},
              "gold_oracle_exact": True, "oracle_mismatches": 0,
              "typed_targets_tokenizer_roundtripped": tokenizer_target_count,
              "unknown_tokens_in_typed_targets": 0,
              "data_manifest_sha256": hashlib.sha256((args.data_dir / "data_manifest.json").read_bytes()).hexdigest(),
              "confirmation_created": False, "official_data_used": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    audit_copy = args.data_dir / "data_audit.json"
    if audit_copy.exists():
        raise SystemExit("REFUSE_OVERWRITE_EXISTING_DATA_AUDIT")
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    audit_copy.write_text(rendered)
    args.output.write_text(rendered)
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__": main()
