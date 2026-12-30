#!/usr/bin/env python3
"""Synthetic fixture check for R26 H3 parser, mechanisms and frozen checkpoint."""
import hashlib, json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.r26_babi_task18 import h3_confirm as runner
from scripts import verify_r26_babi_task18_h3 as auditor

FIXTURE = (b"1 The football fits inside the suitcase.\n"
           b"2 The suitcase fits inside the cupboard.\n"
           b"3 The box fits inside the drawer.\n"
           b"4 The drawer fits inside the shelf.\n"
           b"5 The shoe fits inside the boot.\n"
           b"6 The boot fits inside the trunk.\n"
           b"7 Does the football fit in the cupboard?\tyes\t1 2\n"
           b"8 Is the cupboard bigger than the football?\tyes\t1 2\n"
           b"9 Is the football bigger than the cupboard?\tno\t1 2\n")
EXPECTED = ["yes", "yes", "no"]

rows, elapsed = runner.parse_test(FIXTURE)
independent = auditor.independent_parse(FIXTURE)
if [{k: r[k] for k in ("index", "story_id", "query_line", "facts", "source", "target", "gold", "support_lines")} for r in rows] != [
    {k: r[k] for k in ("index", "story_id", "query_line", "facts", "source", "target", "gold", "support_lines")} for r in independent
]:
    raise SystemExit("runner and independent fixture parsers disagree")
if ["yes" if runner.oracle(r["facts"], r["source"], r["target"]) else "no" for r in rows] != EXPECTED:
    raise SystemExit("prefix reachability fixture output mismatch")
if any(not runner.support_valid(r) or not auditor.support_check(q) for r, q in zip(rows, independent)):
    raise SystemExit("fixture support proof orientation mismatch")
for r, expected in zip(rows, EXPECTED):
    graph = runner.build_graph(r["facts"])
    b, _ = runner.bfs(graph, r["source"], r["target"])
    m, _, cap = runner.marker(graph, r["source"], r["target"])
    if cap or b != (expected == "yes") or m != (expected == "yes"):
        raise SystemExit("classical fixture mechanism mismatch")
torch, model, labels, torch_s, load_s = runner.model_worker_setup()
predicted = []
for r in rows:
    graph = runner.build_graph(r["facts"])
    label, _, _, _ = runner.execute("rgcn", r, graph, (torch, model, labels))
    if label not in ("yes", "no"):
        raise SystemExit("frozen R-GCN emitted invalid fixture label")
    predicted.append(label)
print(json.dumps({"fixture": "PASS", "questions": len(rows), "expected_classical": EXPECTED,
                  "rgcn_fixture_labels": predicted, "torch_import_seconds": torch_s,
                  "fixture_entity_count": max(len({node for edge in r["facts"] for node in edge} | {r["source"], r["target"]}) for r in rows),
                  "model_load_seconds": load_s, "fixture_sha256": hashlib.sha256(FIXTURE).hexdigest(),
                  "test_member_accessed": False}, indent=2))
