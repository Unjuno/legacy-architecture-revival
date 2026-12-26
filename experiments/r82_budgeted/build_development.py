#!/usr/bin/env python3
"""Build only R82 fit and development data. Confirmation is not supported."""
from __future__ import annotations
import argparse, hashlib, json, platform, random, subprocess, sys, time
from importlib.metadata import version
from collections import Counter
from pathlib import Path

from problog import get_evaluatable
from problog.program import PrologString

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r81_typed_ir"))
from common import cpt_ir, cpt_text, direct_target, make_schema, qe_ir, qe_text, schema_text
from serialize_record import format_ir

ROOT = Path(__file__).resolve().parents[2]
FIT_NETWORK_SEEDS = tuple(range(8200, 8209))
DEV_NETWORK_SEEDS = tuple(range(9300, 9316))
FIT_QES_PER_NETWORK = 200
DEV_QES_PER_NETWORK = 64
PROBABILITIES = (0.10, 0.20, 0.30, 0.40, 0.60, 0.70, 0.80, 0.90)
ALIAS_BANK = (
    ("granite", "marble", "quartz", "shale", "basalt", "gypsum", "mica", "slate"),
    ("falcon", "raven", "sparrow", "robin", "heron", "badger", "otter", "rabbit"),
    ("valve", "lever", "pulley", "piston", "gasket", "hinge", "socket", "spring"),
    ("orchid", "tulip", "daisy", "violet", "poppy", "clover", "iris", "peony"),
)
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
DEV_CPT_TEMPLATES = (
    "For {conditions}, assess the probability that {child} is true: {p}.",
    "The chance assigned to true {child}, given {conditions}, equals {p}.",
)
DEV_Q_TEMPLATES = (
    "Condition on {evidence}; return P({query}=true).",
    "What is the true-state posterior of {query} with observations {evidence}?",
)
CONF_CPT_TEMPLATES = (
    "Under assignment {conditions}, true {child} receives probability {p}.",
    "Determine the true likelihood of {child} for state {conditions}; value {p}.",
)
CONF_Q_TEMPLATES = (
    "Evaluate the posterior that {query} is true after {evidence}.",
    "Given observations {evidence}, quantify the probability of true {query}.",
)

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def file_sha(path: Path) -> str:
    return sha(path.read_bytes())

def write_json_atomic(path: Path, value: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)

def solve(program: str) -> float:
    values = get_evaluatable().create_from(PrologString(program)).evaluate()
    if len(values) != 1:
        raise RuntimeError(f"expected exactly one query, got {len(values)}")
    answer = float(next(iter(values.values())))
    if not 0 <= answer <= 1:
        raise RuntimeError(f"invalid probability {answer}")
    return answer

def assignments(parents: list[str]) -> list[list[list[str]]]:
    if not parents:
        return [[]]
    out = []
    for bits in range(2 ** len(parents)):
        out.append([[name, "true" if bits & (1 << j) else "false"] for j, name in enumerate(parents)])
    return out

def draw_network(seed: int, split: str, ordinal: int) -> dict:
    rng = random.Random(seed)
    aliases = []
    for node in range(4):
        role = node
        if split == "fit":
            idx = rng.randrange(0, 4)
        elif split == "development":
            idx = (ordinal + node) % 4 if node % 2 == 0 else 4 + ((ordinal + node) % 4)
        else:
            raise ValueError("confirmation generation is disabled")
        aliases.append(ALIAS_BANK[role][idx])
    network_id = f"bn{seed}"
    schema = make_schema(network_id, aliases)
    nodes = list(schema)
    parents_by_node: list[list[str]] = []
    cpts: list[dict] = []
    cpt_inputs: list[str] = []
    cpt_targets_a: list[str] = []
    cpt_targets_b: list[str] = []
    cpt_meta: list[dict] = []
    for node, child in enumerate(nodes):
        candidates = nodes[:node]
        nparents = min(len(candidates), rng.choice((0, 1, 1, 2)))
        parents = sorted(rng.sample(candidates, nparents), key=nodes.index)
        parents_by_node.append(parents)
        for row_idx, cond in enumerate(assignments(parents)):
            p_true = rng.choice(PROBABILITIES)
            ir = cpt_ir(child, cond, p_true)
            if split == "fit":
                tpl_id = (node * 3 + row_idx + ordinal) % len(FIT_CPT_TEMPLATES)
                template = FIT_CPT_TEMPLATES[tpl_id]
                template_stratum = "seen_fit"
            else:
                template_seen = (node + row_idx + ordinal) % 2 == 0
                if template_seen:
                    tpl_id = (node + row_idx + ordinal) % len(FIT_CPT_TEMPLATES)
                    template, template_stratum = FIT_CPT_TEMPLATES[tpl_id], "seen_fit"
                else:
                    tpl_id = (node + row_idx + ordinal) % len(DEV_CPT_TEMPLATES)
                    template, template_stratum = DEV_CPT_TEMPLATES[tpl_id], "heldout_development"
            statement = cpt_text(child, cond, p_true, template)
            model_input = schema_text(schema) + "\nSTATEMENT: " + statement
            cpts.append(ir)
            cpt_inputs.append(model_input)
            cpt_targets_a.append(direct_target(ir, schema))
            cpt_targets_b.append(format_ir(ir))
            cpt_meta.append({"alias_stratum": "seen_fit" if child in ALIAS_BANK[node][:4] else "heldout_development",
                             "template_stratum": template_stratum})
    premise_program = "\n".join(cpt_targets_a)
    return {"seed": seed, "network_id": network_id, "split": split, "aliases": aliases,
            "schema": schema, "nodes": nodes, "parents_by_node": parents_by_node,
            "cpts": cpts, "cpt_inputs": cpt_inputs, "cpt_targets_a": cpt_targets_a,
            "cpt_targets_b": cpt_targets_b, "cpt_meta": cpt_meta,
            "premise_program": premise_program, "rng": rng}

def make_queries(net: dict) -> list[dict]:
    rng = net["rng"]
    nodes = net["nodes"]
    network_id = net["network_id"]
    schema = net["schema"]
    all_rows = []
    qes_per_network = FIT_QES_PER_NETWORK if net["split"] == "fit" else DEV_QES_PER_NETWORK
    cell_n = qes_per_network // 4
    if net["split"] == "fit":
        cells = [("seen_fit", "seen_fit", cell_n * 4)]
    else:
        cells = [(a, t, cell_n) for a in ("seen_fit", "heldout_development")
                 for t in ("seen_fit", "heldout_development")]
    record = 0
    for alias_stratum, template_stratum, count in cells:
        eligible = [i for i, name in enumerate(nodes)
                    if ((name in ALIAS_BANK[i][:4]) == (alias_stratum == "seen_fit"))]
        if net["split"] == "fit":
            eligible = list(range(len(nodes)))
        if not eligible:
            raise RuntimeError(f"no query targets for {alias_stratum}")
        for _ in range(count):
            target_node = rng.choice(eligible)
            query = [nodes[target_node], "true"]
            other_nodes = [n for n in nodes if n != query[0]]
            n_ev = rng.randrange(0, len(other_nodes) + 1)
            chosen = sorted(rng.sample(other_nodes, n_ev), key=nodes.index)
            evidence = [[n, rng.choice(("true", "false"))] for n in chosen]
            ir = qe_ir(evidence, query)
            if net["split"] == "fit":
                tpl_id = record % len(FIT_Q_TEMPLATES)
                template = FIT_Q_TEMPLATES[tpl_id]
                actual_t_stratum = "seen_fit"
            elif template_stratum == "seen_fit":
                tpl_id = record % len(FIT_Q_TEMPLATES)
                template = FIT_Q_TEMPLATES[tpl_id]
                actual_t_stratum = "seen_fit"
            else:
                tpl_id = record % len(DEV_Q_TEMPLATES)
                template = DEV_Q_TEMPLATES[tpl_id]
                actual_t_stratum = "heldout_development"
            statement = qe_text(evidence, query, template)
            model_input = schema_text(schema) + "\nQUERY: " + statement
            gold_qe_a = direct_target(ir, schema)
            program = net["premise_program"] + "\n" + gold_qe_a + "\n"
            row = {"network_id": network_id, "network_seed": net["seed"], "split": net["split"],
                   "record_index": record, "kind": "qe", "input": model_input,
                   "network_schema": schema, "target_A": gold_qe_a, "target_B": format_ir(ir), "gold_ir": ir,
                   "alias_stratum": alias_stratum, "template_stratum": actual_t_stratum}
            if net["split"] == "development":
                row["answer"] = solve(program)
                row["gold_premise_program"] = net["premise_program"]
                row["gold_qe_program"] = gold_qe_a
            all_rows.append(row)
            record += 1
    return all_rows

def network_examples(net: dict) -> tuple[list[dict], list[dict]]:
    premises = []
    for i, (inp, target_a, target_b, meta) in enumerate(zip(
            net["cpt_inputs"], net["cpt_targets_a"], net["cpt_targets_b"], net["cpt_meta"])):
        premises.append({"network_id": net["network_id"], "network_seed": net["seed"],
                         "split": net["split"], "record_index": i, "kind": "cpt",
                         "input": inp, "network_schema": net["schema"], "target_A": target_a, "target_B": target_b,
                         "gold_ir": net["cpts"][i], **meta})
    queries = make_queries(net)
    return premises, queries

def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows))

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("development",), required=True)
    ap.add_argument("--registered-commit", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != args.registered_commit or dirty:
        raise SystemExit("CLEAN_REGISTERED_COMMIT_REQUIRED")
    if version("problog") != "2.3.0":
        raise SystemExit("PINNED_PROBLOG_2_3_0_REQUIRED")
    if args.output.exists():
        raise SystemExit("REFUSE_EXISTING_OUTPUT_PATH")
    output = args.output
    output.mkdir(parents=True)
    build_state = {"study": "R82 budgeted order-invariant typed-record H1 screen", "stage": "DEVELOPMENT_ONLY",
                   "registered_commit": head, "status": "IN_PROGRESS",
                   "started_unix": time.time(), "confirmation_created": False}
    write_json_atomic(output / "build_state.json", build_state)
    fit_rows, dev_rows = [], []
    dev_oracle = []
    network_profiles = []
    for split, seeds in (("fit", FIT_NETWORK_SEEDS), ("development", DEV_NETWORK_SEEDS)):
        for ordinal, seed in enumerate(seeds):
            net = draw_network(seed, split, ordinal)
            premises, queries = network_examples(net)
            rows = premises + queries
            (fit_rows if split == "fit" else dev_rows).extend(rows)
            if split == "development":
                for row in queries:
                    dev_oracle.append({"network_id": row["network_id"], "record_index": row["record_index"],
                                       "program": row["gold_premise_program"] + "\n" + row["gold_qe_program"] + "\n",
                                       "answer": row["answer"], "alias_stratum": row["alias_stratum"],
                                       "template_stratum": row["template_stratum"]})
            network_profiles.append({"network_id": net["network_id"], "network_seed": seed,
                                     "split": split, "nodes": len(net["nodes"]),
                                     "cpt_rows": len(premises), "qes": len(queries),
                                     "alias_names": net["aliases"]})
    write_jsonl(output / "train.jsonl", fit_rows)
    write_jsonl(output / "development.jsonl", dev_rows)
    write_jsonl(output / "development_oracle.jsonl", dev_oracle)
    if len(dev_oracle) != len(DEV_NETWORK_SEEDS) * DEV_QES_PER_NETWORK:
        raise RuntimeError("development QE count mismatch")
    if any("answer" in row for row in fit_rows):
        raise RuntimeError("answer leakage into fit rows")
    if any(row.get("kind") == "qe" and not ("answer" in row and "gold_premise_program" in row)
           for row in dev_rows):
        raise RuntimeError("development QE oracle fields missing")
    files = {}
    for name in ("train.jsonl", "development.jsonl", "development_oracle.jsonl"):
        p = output / name
        files[name] = {"sha256": file_sha(p), "bytes": p.stat().st_size,
                       "rows": sum(1 for _ in p.open())}
    cells = Counter((r["alias_stratum"], r["template_stratum"]) for r in dev_rows if r["kind"] == "qe")
    expected_cells = {("seen_fit", "seen_fit"): 256,
                      ("seen_fit", "heldout_development"): 256,
                      ("heldout_development", "seen_fit"): 256,
                      ("heldout_development", "heldout_development"): 256}
    if dict(cells) != expected_cells:
        raise RuntimeError(f"development factorial mismatch: {dict(cells)}")
    manifest = {
        "study": "R82 budgeted order-invariant typed-record H1 screen",
        "stage": "DEVELOPMENT_ONLY",
        "registered_commit": head,
        "builder_sha256": file_sha(Path(__file__).resolve()),
        "r81_common_sha256": file_sha(Path(__file__).resolve().parents[1] / "r81_typed_ir" / "common.py"),
        "record_parser_sha256": file_sha(Path(__file__).with_name("record_order_invariant.py")),
        "target_serializer_sha256": file_sha(Path(__file__).with_name("serialize_record.py")),
        "runner_sha256": file_sha(Path(__file__).with_name("run_route.py")),
        "independent_verifier_sha256": file_sha(Path(__file__).with_name("verify_route.py")),
        "data_auditor_sha256": file_sha(Path(__file__).with_name("audit_data.py")),
        "development_finalizer_sha256": file_sha(Path(__file__).with_name("finalize_development.py")),
        "protocol_sha256": file_sha(ROOT / "research" / "R82_ORDER_INVARIANT_H1_BUDGETED_PREREGISTRATION_20261226.md"),
        "requirements_sha256": file_sha(Path(__file__).with_name("requirements-lock.txt")),
        "fit_network_seeds": list(FIT_NETWORK_SEEDS),
        "development_network_seeds": list(DEV_NETWORK_SEEDS),
        "confirmation_created": False,
        "confirmation_scored": False,
        "networks": network_profiles,
        "development_qe_factorial_cells": {"|".join(k): v for k, v in sorted(cells.items())},
        "files": files,
        "runtime": {"python": sys.version.split()[0], "platform": platform.platform(), "problog": version("problog")},
        "no_external_or_paid_api": True,
    }
    write_json_atomic(output / "data_manifest.json", manifest)
    build_state.update({"status": "BUILD_COMPLETE", "completed_unix": time.time(),
                        "data_manifest_sha256": file_sha(output / "data_manifest.json")})
    write_json_atomic(output / "build_state.json", build_state)
    print(json.dumps({"stage": manifest["stage"], "fit_examples": len(fit_rows),
                      "development_examples": len(dev_rows), "development_qes": len(dev_oracle),
                      "factorial_cells": manifest["development_qe_factorial_cells"],
                      "confirmation_created": False, "status": "READY_FOR_INDEPENDENT_AUDIT"}, indent=2))

if __name__ == "__main__":
    main()
