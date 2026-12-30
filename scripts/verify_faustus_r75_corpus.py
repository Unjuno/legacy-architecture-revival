#!/usr/bin/env python3
"""Independent fail-closed audit for generated R75 corpus archives.

This module does not import the corpus generator or its relational oracle.
It reconstructs template renders and computes Table 2 path intersections using
separate adjacency/closure code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_faustus_r75_template_registry import validate as validate_registry  # noqa: E402

LABELS = ("I", "D", "S", "C", "F")
SPLIT_ROWS = {"train": 2000, "validation": 500, "confirmation": 1000}
CLUSTERS = {"validation": 100, "confirmation": 200}
QUERY_RE = re.compile(
    r"^Do markers from ([A-Z0-9]{10}) by Elaboration and from "
    r"([A-Z0-9]{10}) by Filler collide at ([A-Z0-9]{10}) as Concretion\?$"
)
ID_RE = re.compile(r"^[A-Z0-9]{10}$")
BOUND_DOCS = {
    "r75_plan": ROOT / "research/R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md",
    "amendment_001": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_001.md",
    "amendment_002": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_002.md",
    "amendment_003": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_003.md",
    "amendment_004": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_004.md",
    "amendment_005": ROOT / "research/R75_PREREGISTRATION_AMENDMENT_005.md",
    "source_crosswalk": ROOT / "research/R75_SOURCE_IMPLEMENTATION_CROSSWALK.md",
    "audit_spec": ROOT / "research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md",
}
GENERATOR = ROOT / "scripts/generate_faustus_r75_data.py"
RUNNER = ROOT / "scripts/run_faustus_r75_h1.py"
LOCK = ROOT / "experiments/faustus_r75/requirements-lock.txt"
MODEL_MANIFEST = ROOT / "experiments/r18_minilm_h1/model_manifest_v1.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_n, line in enumerate(path.read_text().splitlines(), 1):
        try:
            row = json.loads(line)
        except Exception as exc:
            raise ValueError(f"{path.name}:{line_n}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}:{line_n}: row must be an object")
        rows.append(row)
    return rows


def closure(start: set[str], edges: list[dict[str, str]], label: str) -> set[str]:
    reached = set(start)
    todo = list(start)
    while todo:
        source = todo.pop()
        for edge in edges:
            if edge["label"] == label and edge["source_id"] == source and edge["target_id"] not in reached:
                reached.add(edge["target_id"])
                todo.append(edge["target_id"])
    return reached


def forward(nodes: set[str], edges: list[dict[str, str]], label: str) -> set[str]:
    return {edge["target_id"] for edge in edges if edge["label"] == label and edge["source_id"] in nodes}


def backward(nodes: set[str], edges: list[dict[str, str]], label: str) -> set[str]:
    return {edge["source_id"] for edge in edges if edge["label"] == label and edge["target_id"] in nodes}


def targets_from_elaboration(edges: list[dict[str, str]], origin: str) -> set[str]:
    nodes = forward({origin}, edges, "I")
    nodes = closure(nodes, edges, "D")
    nodes = forward(nodes, edges, "S")
    nodes = forward(nodes, edges, "C")
    return closure(nodes, edges, "D")


def targets_from_filler(edges: list[dict[str, str]], origin: str) -> set[str]:
    nodes = backward({origin}, edges, "F")
    nodes = backward(nodes, edges, "S")
    nodes = forward(nodes, edges, "I")
    return closure(nodes, edges, "D")


def answer(edges: list[dict[str, str]], e_origin: str, f_origin: str, target: str) -> bool:
    if e_origin == f_origin:
        return False
    return target in (targets_from_elaboration(edges, e_origin) & targets_from_filler(edges, f_origin))


def template_index(registry: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    templates, splits = {}, {}
    for lineage in registry["lineages"]:
        splits[lineage["lineage_id"]] = lineage["split"]
        for label, template in lineage["templates"].items():
            templates[template["template_id"]] = {**template, "label": label, "lineage_id": lineage["lineage_id"]}
    return templates, splits


def verify_train(inputs: list[dict[str, Any]], gold: list[dict[str, Any]], templates: dict[str, dict[str, Any]], registry: dict[str, Any]) -> tuple[set[str], Counter]:
    if len(inputs) != SPLIT_ROWS["train"] * len(LABELS) or len(gold) != len(inputs):
        raise ValueError("train row total mismatch")
    if [r.get("row_id") for r in inputs] != [r.get("row_id") for r in gold]:
        raise ValueError("train input/gold row IDs or ordering differ")
    ids, counts = set(), Counter()
    for inp, target in zip(inputs, gold):
        if set(inp) != {"row_id", "text"} or set(target) != {"row_id", "label", "source_id", "target_id", "lineage_id", "template_id"}:
            raise ValueError("train input/gold schema contains unexpected or missing fields")
        if target["label"] not in LABELS or target["template_id"] not in templates:
            raise ValueError("unknown train label/template")
        form = templates[target["template_id"]]
        if form["label"] != target["label"] or form["lineage_id"] != target["lineage_id"]:
            raise ValueError("train label/lineage disagrees with registered template")
        if not ID_RE.fullmatch(target["source_id"]) or not ID_RE.fullmatch(target["target_id"]):
            raise ValueError("train entity ID syntax mismatch")
        if target["source_id"] == target["target_id"]:
            raise ValueError("train source and target must be distinct")
        expected_text = form["text"].format(a=target["source_id"], b=target["target_id"])
        if inp["text"] != expected_text:
            raise ValueError("train text does not render the registered directed edge")
        if target["source_id"] in ids or target["target_id"] in ids:
            raise ValueError("train entity IDs must be unique across rows")
        ids.update((target["source_id"], target["target_id"]))
        counts[(target["lineage_id"], target["label"])] += 1
    for lineage in registry["lineages"]:
        if lineage["split"] != "train":
            continue
        for label in LABELS:
            expected_n = lineage["statement_counts"][label]
            if counts[(lineage["lineage_id"], label)] != expected_n:
                raise ValueError(f"train statement allocation mismatch: {lineage['lineage_id']}/{label}")
    return ids, counts


def verify_eval(inputs: list[dict[str, Any]], gold: list[dict[str, Any]], split: str,
                templates: dict[str, dict[str, Any]], registry: dict[str, Any]) -> tuple[set[str], Counter, Counter]:
    n_stories = CLUSTERS[split]
    if len(inputs) != n_stories or len(gold) != n_stories:
        raise ValueError(f"{split} story total mismatch")
    if [r.get("story_id") for r in inputs] != [r.get("story_id") for r in gold]:
        raise ValueError(f"{split} input/gold story IDs or ordering differ")
    all_ids, lineage_counts, subtype_counts = set(), Counter(), Counter()
    story_ids = set()
    for inp, truth in zip(inputs, gold):
        if set(inp) != {"story_id", "facts", "queries"} or set(truth) != {"story_id", "edges", "queries"}:
            raise ValueError(f"{split} story schema mismatch")
        story_id = inp["story_id"]
        if story_id in story_ids:
            raise ValueError(f"duplicate {split} story ID")
        story_ids.add(story_id)
        facts, edges, queries, query_gold = inp["facts"], truth["edges"], inp["queries"], truth["queries"]
        if len(facts) != 25 or len(edges) != 25 or len(queries) != 10 or len(query_gold) != 10:
            raise ValueError(f"{split}/{story_id}: row counts mismatch")
        if [r.get("fact_id") for r in facts] != [r.get("fact_id") for r in edges]:
            raise ValueError(f"{split}/{story_id}: fact IDs/order differ")
        if [r.get("query_id") for r in queries] != [r.get("query_id") for r in query_gold]:
            raise ValueError(f"{split}/{story_id}: query IDs/order differ")
        story_entity_ids = set()
        edge_labels = Counter()
        for inp_fact, edge in zip(facts, edges):
            if set(inp_fact) != {"fact_id", "text"} or set(edge) != {"fact_id", "label", "source_id", "target_id", "lineage_id", "template_id"}:
                raise ValueError(f"{split}/{story_id}: fact schema leaks labels or omits gold fields")
            if edge["label"] not in LABELS or edge["template_id"] not in templates:
                raise ValueError(f"{split}/{story_id}: unknown label/template")
            form = templates[edge["template_id"]]
            if form["label"] != edge["label"] or form["lineage_id"] != edge["lineage_id"]:
                raise ValueError(f"{split}/{story_id}: template label/lineage mismatch")
            if form["lineage_id"] not in {x["lineage_id"] for x in registry["lineages"] if x["split"] == split}:
                raise ValueError(f"{split}/{story_id}: cross-split template lineage")
            if not ID_RE.fullmatch(edge["source_id"]) or not ID_RE.fullmatch(edge["target_id"]):
                raise ValueError(f"{split}/{story_id}: entity ID syntax mismatch")
            if edge["source_id"] == edge["target_id"]:
                raise ValueError(f"{split}/{story_id}: self edge not permitted")
            if inp_fact["text"] != form["text"].format(a=edge["source_id"], b=edge["target_id"]):
                raise ValueError(f"{split}/{story_id}: text/rendered edge mismatch")
            edge_labels[edge["label"]] += 1
            lineage_counts[(edge["lineage_id"], edge["label"])] += 1
            story_entity_ids.update((edge["source_id"], edge["target_id"]))
        if edge_labels != Counter({label: 5 for label in LABELS}):
            raise ValueError(f"{split}/{story_id}: must contain exactly five edges per label")
        edge_dicts = [{"label": e["label"], "source_id": e["source_id"], "target_id": e["target_id"]} for e in edges]
        subtype_counts_story = Counter()
        for inp_q, q in zip(queries, query_gold):
            if set(inp_q) != {"query_id", "text"} or set(q) != {"query_id", "elaboration_origin", "filler_origin", "target_id", "answer", "negative_type"}:
                raise ValueError(f"{split}/{story_id}: query input leaks labels or gold fields")
            match = QUERY_RE.fullmatch(inp_q["text"])
            if match is None:
                raise ValueError(f"{split}/{story_id}: query grammar/ID syntax mismatch")
            e_origin, f_origin, target_id = match.groups()
            if (e_origin, f_origin, target_id) != (q["elaboration_origin"], q["filler_origin"], q["target_id"]):
                raise ValueError(f"{split}/{story_id}: query text and gold arguments disagree")
            predicted = answer(edge_dicts, e_origin, f_origin, target_id)
            if predicted is not q["answer"]:
                raise ValueError(f"{split}/{story_id}/{q['query_id']}: independent path answer mismatch")
            if q["answer"]:
                if q["negative_type"] is not None:
                    raise ValueError("positive query has a negative subtype")
                subtype_counts_story["positive"] += 1
            else:
                subtype = q["negative_type"]
                if subtype not in {"missing_f", "missing_elaboration", "different_terminal"}:
                    raise ValueError("negative query has an unknown subtype")
                subtype_counts_story[subtype] += 1
            story_entity_ids.update((e_origin, f_origin, target_id))
        expected_subtypes = Counter({"positive": 5, "missing_f": 2, "missing_elaboration": 2, "different_terminal": 1})
        if subtype_counts_story != expected_subtypes:
            raise ValueError(f"{split}/{story_id}: query subtype mix mismatch")
        if all_ids & story_entity_ids:
            raise ValueError(f"{split}: entity ID reused across story clusters")
        all_ids.update(story_entity_ids)
        subtype_counts.update(subtype_counts_story)
    for lineage in registry["lineages"]:
        if lineage["split"] != split:
            continue
        for label in LABELS:
            expected_n = lineage["statement_counts"][label]
            if lineage_counts[(lineage["lineage_id"], label)] != expected_n:
                raise ValueError(f"{split} statement allocation mismatch: {lineage['lineage_id']}/{label}")
    return all_ids, lineage_counts, subtype_counts


def verify_archive(archive: Path, registry_path: Path, development: Path | None = None,
                   gate_path: Path | None = None, independent_audit_path: Path | None = None) -> dict[str, Any]:
    manifest_path = archive / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    registry_report = validate_registry(registry_path)
    if registry_report.get("status") != "PASS_FREEZE_GATE":
        raise ValueError("registry is not frozen and approved; corpus archive cannot be accepted")
    if manifest.get("registry_sha256") != sha256(registry_path):
        raise ValueError("registry digest mismatch")
    expected_artifacts = {
        "generator_sha256": sha256(GENERATOR),
        "verifier_sha256": sha256(Path(__file__)),
        "runner_sha256": sha256(RUNNER),
        "dependency_lock_sha256": sha256(LOCK),
        "model_manifest_sha256": sha256(MODEL_MANIFEST),
    }
    for key, value in expected_artifacts.items():
        if manifest.get(key) != value:
            raise ValueError(f"manifest {key} does not match current frozen artifact")
    expected_protocol = {name: sha256(path) for name, path in BOUND_DOCS.items()}
    if manifest.get("protocol_sha256") != expected_protocol:
        raise ValueError("manifest protocol/source hashes are stale")
    templates, _ = template_index(json.loads(registry_path.read_text()))
    for filename, expected_sha in manifest["file_sha256"].items():
        if sha256(archive / filename) != expected_sha:
            raise ValueError(f"data file hash mismatch: {filename}")
    expected_sums = "".join(
        f"{sha256(archive / filename)}  {filename}\n"
        for filename in sorted([*manifest["file_sha256"], "manifest.json"])
    )
    if (archive / "SHA256SUMS").read_text() != expected_sums:
        raise ValueError("SHA256SUMS does not match archived data and manifest")
    checks = {}
    if manifest["stage"] == "development":
        expected_files = {"train_inputs.jsonl", "train_gold.jsonl", "validation_inputs.jsonl", "validation_gold.jsonl"}
        if set(manifest["file_sha256"]) != expected_files:
            raise ValueError("development file inventory mismatch")
        train_ids, train_counts = verify_train(read_jsonl(archive / "train_inputs.jsonl"), read_jsonl(archive / "train_gold.jsonl"), templates, json.loads(registry_path.read_text()))
        validation_ids, val_counts, query_types = verify_eval(read_jsonl(archive / "validation_inputs.jsonl"), read_jsonl(archive / "validation_gold.jsonl"), "validation", templates, json.loads(registry_path.read_text()))
        if train_ids & validation_ids:
            raise ValueError("train and validation entity namespaces overlap")
        checks = {"train_rows": sum(train_counts.values()), "validation_clusters": CLUSTERS["validation"],
                  "validation_queries": sum(query_types.values()), "validation_query_types": dict(query_types),
                  "train_entity_ids": len(train_ids), "validation_entity_ids": len(validation_ids)}
        if manifest["counts"] != {"train_inputs": 10000, "train_gold": 10000, "validation_inputs": 100, "validation_gold": 100}:
            raise ValueError("development manifest counts mismatch")
    elif manifest["stage"] == "confirmation":
        expected_files = {"confirmation_inputs.jsonl", "confirmation_gold.jsonl"}
        if set(manifest["file_sha256"]) != expected_files:
            raise ValueError("confirmation file inventory mismatch")
        if development is None or gate_path is None or independent_audit_path is None:
            raise ValueError("confirmation audit requires its development archive, gate file, and independent development audit report")
        development_audit = verify_archive(development, registry_path)
        if development_audit.get("status") != "INDEPENDENT_CORPUS_AUDIT_PASS":
            raise ValueError("development archive did not pass independent audit")
        if manifest.get("development_gate_sha256") != sha256(gate_path):
            raise ValueError("confirmation archive binds the wrong development gate")
        confirmation_ids, _, query_types = verify_eval(read_jsonl(archive / "confirmation_inputs.jsonl"), read_jsonl(archive / "confirmation_gold.jsonl"), "confirmation", templates, json.loads(registry_path.read_text()))
        development_ids = set()
        if manifest.get("development_manifest_sha256") != sha256(development / "manifest.json"):
            raise ValueError("confirmation archive binds the wrong development manifest")
        gate = json.loads(gate_path.read_text())
        required_gate_keys = {
            "schema", "status", "development_manifest_sha256", "template_registry_sha256",
            "generator_sha256", "runner_sha256", "verifier_sha256", "dependency_lock_sha256",
            "model_assets_sha256", "thresholds_sha256", "independent_audit_sha256",
        }
        if set(gate) != required_gate_keys or gate.get("schema") != "lar-r75-development-gate-v1" or gate.get("status") != "PASS":
            raise ValueError("development gate schema/status is invalid")
        gate_expected = {
            "development_manifest_sha256": sha256(development / "manifest.json"),
            "template_registry_sha256": sha256(registry_path),
            "generator_sha256": sha256(GENERATOR),
            "runner_sha256": sha256(RUNNER),
            "verifier_sha256": sha256(Path(__file__)),
            "dependency_lock_sha256": sha256(LOCK),
            "model_assets_sha256": sha256(MODEL_MANIFEST),
            "thresholds_sha256": hashlib.sha256(json.dumps(expected_protocol, sort_keys=True).encode()).hexdigest(),
        }
        if any(gate.get(key) != value for key, value in gate_expected.items()):
            raise ValueError("development gate is stale or bound to different artifacts")
        if not re.fullmatch(r"[0-9a-f]{64}", str(gate.get("independent_audit_sha256", ""))):
            raise ValueError("development gate lacks independent audit digest")
        if gate["independent_audit_sha256"] != sha256(independent_audit_path):
            raise ValueError("development gate independent audit digest mismatch")
        independent_audit = json.loads(independent_audit_path.read_text())
        if (independent_audit.get("status") != "INDEPENDENT_CORPUS_AUDIT_PASS"
                or independent_audit.get("stage") != "development"
                or independent_audit.get("archive_manifest_sha256") != sha256(development / "manifest.json")):
            raise ValueError("independent audit report is not a passing audit of the bound development archive")
        for split in ("train", "validation"):
            for row in read_jsonl(development / f"{split}_gold.jsonl"):
                if split == "train":
                    development_ids.update((row["source_id"], row["target_id"]))
                else:
                    for edge in row["edges"]:
                        development_ids.update((edge["source_id"], edge["target_id"]))
                    for q in row["queries"]:
                        development_ids.update((q["elaboration_origin"], q["filler_origin"], q["target_id"]))
        if confirmation_ids & development_ids:
            raise ValueError("confirmation entity namespace overlaps development")
        checks = {"confirmation_clusters": CLUSTERS["confirmation"], "confirmation_queries": sum(query_types.values()),
                  "confirmation_query_types": dict(query_types), "confirmation_entity_ids": len(confirmation_ids)}
        if manifest["counts"] != {"confirmation_inputs": 200, "confirmation_gold": 200}:
            raise ValueError("confirmation manifest counts mismatch")
    else:
        raise ValueError("unknown corpus stage")
    return {"status": "INDEPENDENT_CORPUS_AUDIT_PASS", "errors": [], "stage": manifest["stage"], "checks": checks,
            "archive_manifest_sha256": sha256(manifest_path), "registry_sha256": sha256(registry_path)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("registry", type=Path)
    ap.add_argument("--development", type=Path, help="required for confirmation archive audit")
    ap.add_argument("--gate", type=Path, help="required for confirmation archive audit")
    ap.add_argument("--independent-audit", type=Path, help="required development corpus audit report for confirmation audit")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    try:
        report = verify_archive(args.archive, args.registry, args.development, args.gate, args.independent_audit)
    except Exception as exc:
        report = {"status": "INDEPENDENT_CORPUS_AUDIT_FAIL", "errors": [str(exc)]}
    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(payload)
    print(payload, end="")
    if report["status"] != "INDEPENDENT_CORPUS_AUDIT_PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
