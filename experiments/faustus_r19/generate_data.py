#!/usr/bin/env python3
"""Generate fresh R19 train/validation data and gated confirmatory graphs."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/faustus_minimal"))
import relation_task_v2 as task  # noqa: E402

TEMPLATE = ROOT / "experiments/faustus_r19/template_manifest_v1.json"
MODEL_MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"
GENERATOR = Path(__file__).resolve()
RUNNER = ROOT / "experiments/faustus_r19/run_candidate.py"
VERIFIER = ROOT / "scripts/verify_faustus_r19.py"
GATE_HELPER = ROOT / "scripts/prepare_faustus_r19_test_gate.py"
TASK_SOURCE = ROOT / "experiments/faustus_minimal/relation_task_v2.py"
ENGINE_SOURCE = ROOT / "experiments/faustus_minimal/marker_states.py"
MODEL_SEEDS = (17, 23, 41)
TRAIN_N_PER_LABEL = 200
DEV_N_PER_LABEL = 100
LABELS = ("I", "D", "S", "C", "F", "V", "=", "#")
VAL_SEEDS = (591, 592, 593)
TEST_SEEDS = (601, 602, 603, 604, 605)
CLASSES = ("positive", "N1_near_miss", "N2_disjoint")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_rows(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows))


def facts_from_graph(graph: dict) -> list[tuple[str, str, str]]:
    facts: set[tuple[str, str, str]] = set()
    for src, edges in graph.items():
        for label, inverse, dst in edges:
            facts.add((dst, label, src) if inverse else (src, label, dst))
    return sorted(facts)


def template_text(templates: dict, label: str, family: int, index: int, split: str) -> str:
    a = f"term_{split}_{index}_source"
    b = f"term_{split}_{index}_target"
    return templates[label][family].format(a=a, b=b)


def make_supervised_rows(templates: dict) -> list[dict]:
    rows: list[dict] = []
    for label_index, label in enumerate(LABELS):
        for i in range(TRAIN_N_PER_LABEL):
            family = i % 6
            row_id = f"train-{label}-{i:04d}"
            rows.append({"row_id": row_id, "split": "train", "label": label,
                         "family": family,
                         "text": template_text(templates, label, family, len(rows), "train")})
        for i in range(DEV_N_PER_LABEL):
            row_id = f"validation-{label}-{i:04d}"
            rows.append({"row_id": row_id, "split": "validation", "label": label,
                         "family": 6,
                         "text": template_text(templates, label, 6, len(rows), "validation")})
    random.Random(19051205).shuffle(rows)
    return rows


def make_graph_rows(templates: dict, seeds: tuple[int, ...], per_cell: int, split: str) -> list[dict]:
    rows: list[dict] = []
    for seed in seeds:
        local_index = 0
        for cls in CLASSES:
            for prefix_d in range(3):
                for suffix_d in range(3):
                    for rep in range(per_cell):
                        base = task.generate_base(seed, local_index, cls, prefix_d, suffix_d)
                        oracle = task.independent_label(base["graph"], base["origins"], base["target"])
                        if oracle != (cls == "positive"):
                            raise ValueError(f"independent graph oracle disagreement: {seed}/{local_index}")
                        facts = facts_from_graph(base["graph"])
                        statements = []
                        for fi, (src, label, dst) in enumerate(facts):
                            row_id = f"{split}-s{seed}-i{local_index:04d}-f{fi:03d}"
                            text = templates[label][7].format(a=src, b=dst)
                            statements.append({"fact_id": row_id, "source": src, "label": label,
                                               "target": dst, "family": 7, "text": text})
                        query_id = f"{split}-s{seed}-i{local_index:04d}"
                        rows.append({"query_id": query_id, "graph_seed": seed,
                                     "example_index": local_index, "class": cls,
                                     "prefix_d": prefix_d, "suffix_d": suffix_d,
                                     "gold": cls == "positive", "graph": base["graph"],
                                     "origins": base["origins"], "target": base["target"],
                                     "statements": statements})
                        local_index += 1
    return rows


def make_test_relation_rows(templates: dict) -> list[dict]:
    rows = []
    for label in LABELS:
        for i in range(100):
            index = len(rows)
            source = f"term_testrel_{index}_source"
            target = f"term_testrel_{index}_target"
            rows.append({"row_id": f"test-rel-{label}-{i:03d}", "label": label,
                         "family": 7, "source": source, "target": target,
                         "text": templates[label][7].format(a=source, b=target)})
    return rows


def load_gate(path: Path, input_dir: Path) -> dict:
    gate = json.loads(path.read_text())
    if gate.get("decision") != "PASS_R19_VALIDATION_ADEQUACY" or gate.get("independent_audit") != "PASS":
        raise ValueError("R19 test generation requires independently audited passing validation")
    audit_path = Path(gate.get("source_audit_path", ""))
    if not audit_path.is_absolute():
        audit_path = ROOT / audit_path
    if not audit_path.exists() or gate.get("source_audit_sha256") != sha(audit_path):
        raise ValueError("validation gate does not match current independent audit")
    if gate.get("template_manifest_sha256") != sha(TEMPLATE):
        raise ValueError("template manifest changed after validation")
    if gate.get("model_manifest_sha256") != sha(MODEL_MANIFEST):
        raise ValueError("MiniLM model specification changed after validation")
    if gate.get("train_validation_sha256") != sha(input_dir / "train_validation.jsonl"):
        raise ValueError("validation gate is bound to different R19 training inputs")
    if gate.get("data_manifest_sha256") != sha(input_dir / "data_manifest.json"):
        raise ValueError("validation gate is bound to different R19 input manifest")
    if gate.get("generator_sha256") != sha(GENERATOR):
        raise ValueError("data generator hash differs from registered validation gate")
    if gate.get("runner_sha256") != sha(RUNNER) or gate.get("verifier_sha256") != sha(VERIFIER):
        raise ValueError("R19 runner or independent verifier changed after validation")
    if gate.get("task_source_sha256") != sha(TASK_SOURCE) or gate.get("engine_source_sha256") != sha(ENGINE_SOURCE):
        raise ValueError("R19 task generator or fixed Figure-8 engine changed after validation")
    if gate.get("gate_helper_sha256") != sha(GATE_HELPER):
        raise ValueError("R19 test gate helper changed after validation")
    return gate


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("validation", "test"), required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--validation-gate", type=Path)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    templates_doc = json.loads(TEMPLATE.read_text())
    if templates_doc.get("status") != "FROZEN_BEFORE_R19_DATA_GENERATION":
        raise ValueError("R19 template manifest is not frozen")
    templates = templates_doc["templates"]
    if args.stage == "validation":
        if any((args.output_dir / name).exists() for name in ("train_validation.jsonl", "validation_queries.jsonl", "test_queries.jsonl", "test_relation_rows.jsonl")):
            raise FileExistsError("refusing to overwrite or mix R19 inputs")
        supervised = make_supervised_rows(templates)
        queries = make_graph_rows(templates, VAL_SEEDS, 5, "validation")
        write_rows(args.output_dir / "train_validation.jsonl", supervised)
        write_rows(args.output_dir / "validation_queries.jsonl", queries)
        manifest = {
            "protocol": "R19_FAUSTUS_MINILM_H1_PLAN",
            "stage": "validation_only_test_not_generated",
            "generator_sha256": sha(GENERATOR),
            "task_source_sha256": sha(TASK_SOURCE),
            "engine_source_sha256": sha(ENGINE_SOURCE),
            "template_manifest_sha256": sha(TEMPLATE),
            "model_manifest_sha256": sha(MODEL_MANIFEST),
            "train_validation_sha256": sha(args.output_dir / "train_validation.jsonl"),
            "validation_queries_sha256": sha(args.output_dir / "validation_queries.jsonl"),
            "train_rows": sum(r["split"] == "train" for r in supervised),
            "validation_relation_rows": sum(r["split"] == "validation" for r in supervised),
            "validation_graph_queries": len(queries),
            "validation_graph_seeds": list(VAL_SEEDS),
            "entity_namespaces_disjoint": True,
            "test_generated": False,
        }
        (args.output_dir / "data_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        print(json.dumps(manifest, indent=2))
        return

    if not args.validation_gate or not args.validation_gate.exists():
        raise ValueError("test stage requires --validation-gate")
    if not (args.output_dir / "data_manifest.json").exists():
        raise FileNotFoundError("R19 validation inputs are missing")
    if any((args.output_dir / name).exists() for name in ("test_queries.jsonl", "test_relation_rows.jsonl")):
        raise FileExistsError("refusing to overwrite R19 test inputs")
    gate = load_gate(args.validation_gate, args.output_dir)
    queries = make_graph_rows(templates, TEST_SEEDS, 10, "test")
    relation_rows = make_test_relation_rows(templates)
    write_rows(args.output_dir / "test_queries.jsonl", queries)
    write_rows(args.output_dir / "test_relation_rows.jsonl", relation_rows)
    manifest_path = args.output_dir / "data_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest.update({"stage": "validation_passed_test_generated_once",
                     "test_generated": True,
                     "test_queries_sha256": sha(args.output_dir / "test_queries.jsonl"),
                     "test_relation_rows_sha256": sha(args.output_dir / "test_relation_rows.jsonl"),
                     "test_relation_rows": len(relation_rows),
                     "test_graph_queries": len(queries),
                     "test_graph_seeds": list(TEST_SEEDS),
                     "validation_gate_sha256": sha(args.validation_gate),
                     "validation_audit_sha256": gate["source_audit_sha256"]})
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
