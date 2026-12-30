#!/usr/bin/env python3
"""One in-memory R75 generation fixture; never writes corpus rows."""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from generate_faustus_r75_data import LABELS, ROLE_ORDER, SEEDS, build_eval_cluster  # noqa: E402
from verify_faustus_r75_corpus import answer  # noqa: E402

QUERY = re.compile(
    r"^Do markers from ([A-Z0-9]{10}) by Elaboration and from "
    r"([A-Z0-9]{10}) by Filler collide at ([A-Z0-9]{10}) as Concretion\?$"
)


def run() -> dict:
    rng = random.Random(SEEDS["validation"])
    used: set[str] = set()
    _, edges, queries = build_eval_cluster(rng, used)
    labels = Counter(row["label"] for row in edges)
    types = Counter(q["negative_type"] or "positive" for q in queries)
    mismatches = []
    bare_edges = [{k: e[k] for k in ("label", "source_id", "target_id")} for e in edges]
    for q in queries:
        # Independently build the query text/parser in this smoke test.
        text = (f"Do markers from {q['elaboration_origin']} by Elaboration and from "
                f"{q['filler_origin']} by Filler collide at {q['target_id']} as Concretion?")
        parsed = QUERY.fullmatch(text)
        if not parsed or parsed.groups() != (q["elaboration_origin"], q["filler_origin"], q["target_id"]):
            mismatches.append(f"query grammar: {q['query_id']}")
        actual = answer(bare_edges, q["elaboration_origin"], q["filler_origin"], q["target_id"])
        if actual is not q["answer"]:
            mismatches.append(f"answer: {q['query_id']}")
    expected_types = Counter({"positive": 5, "missing_f": 2, "missing_elaboration": 2, "different_terminal": 1})
    if len(edges) != 25 or labels != Counter({x: 5 for x in LABELS}):
        mismatches.append("edge allocation")
    if types != expected_types:
        mismatches.append("query subtype allocation")
    if len(used) != len(ROLE_ORDER):
        mismatches.append("entity namespace cardinality")
    return {
        "status": "PASS" if not mismatches else "FAIL",
        "fixture_only": True,
        "corpus_rows_written": 0,
        "independent_answer_mismatches": mismatches,
        "edge_count": len(edges),
        "edge_label_counts": dict(sorted(labels.items())),
        "query_count": len(queries),
        "query_type_counts": dict(sorted(types.items())),
        "entity_id_count": len(used),
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "PASS":
        raise SystemExit(1)
