"""Run preregistered data-free support-boundary cases through the NatLog route."""
from __future__ import annotations

import json
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

import en_core_web_sm
import spacy

from experiments.natlog_h1.run_synthetic_full_path_attempt002 import execute_case


CASES = (
    {"case_id": "U1", "premise": "Some dog barks.", "hypothesis": "Some animal barks.",
     "premise_target": "dog", "hypothesis_target": "animal", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1", "d2"], "expected": {"polarity": "up", "relation": "@", "answer": "YES"}},
    {"case_id": "D1", "premise": "Every dog barks.", "hypothesis": "Every animal barks.",
     "premise_target": "dog", "hypothesis_target": "animal", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1", "d2"], "expected": {"polarity": "down", "relation": "A", "answer": "NO"}},
    {"case_id": "I1", "premise": "Some dog barks.", "hypothesis": "Some dog loudly barks.",
     "premise_target": "dog", "hypothesis_target": "dog", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1"], "expected": {}, "expected_status": "UNSUPPORTED_ALIGNMENT_SHAPE"},
    {"case_id": "X1", "premise": "Some dog loudly barks.", "hypothesis": "Some dog barks.",
     "premise_target": "dog", "hypothesis_target": "dog", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1"], "expected": {}, "expected_status": "UNSUPPORTED_ALIGNMENT_SHAPE"},
    {"case_id": "M1", "premise": "Some dog chases cat.", "hypothesis": "Some animal chases vehicle.",
     "premise_target": "dog", "hypothesis_target": "animal", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1", "d2"], "expected": {}, "expected_status": "UNSUPPORTED_POLARITY"},
    {"case_id": "N1", "premise": "Tallest dogs bark.", "hypothesis": "Tallest animals bark.",
     "premise_target": "dogs", "hypothesis_target": "animals", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1", "d2"], "expected": {}, "expected_status": "UNSUPPORTED_POLARITY"},
    {"case_id": "D2", "premise": "The tallest dog barks.", "hypothesis": "The tallest animal barks.",
     "premise_target": "dog", "hypothesis_target": "animal", "premise_extension": ["d1"],
     "hypothesis_extension": ["d1", "d2"], "expected": {}, "expected_status": "UNSUPPORTED_POLARITY"},
    {"case_id": "L1", "premise": "Some dog barks.", "hypothesis": "Some vehicle barks.",
     "premise_target": "dog", "hypothesis_target": "vehicle", "premise_extension": ["d1"],
     "hypothesis_extension": ["v1"], "expected": {}, "expected_status": "UNSUPPORTED_LEXICAL_RELATION"},
)


def run() -> dict:
    root = Path(__file__).resolve().parents[2]
    table_path = root / "results/natlog_five_relation_mechanics_20261210_attempt001/audit.json"
    table = json.loads(table_path.read_text())["conservative_composition_table"]
    start = time.perf_counter()
    nlp = spacy.load("en_core_web_sm")
    model_load = time.perf_counter() - start
    rows = []
    for case in CASES:
        row = execute_case(nlp, table, case)
        row["expected_status"] = case.get("expected_status", "PASS")
        rows.append(row)
    return {
        "plan": "research/NATLOG_FAIL_CLOSED_SUPPORT_BOUNDARY_PLAN_20261210.md",
        "status": "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "case_count": len(rows),
        "model": "en_core_web_sm",
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_count": __import__("os").cpu_count(),
        "model_load_seconds": model_load,
        "process_wall_seconds": time.perf_counter() - start,
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "cases": rows,
        "limitations": ["authored mechanics only", "artificial lexical extensions", "no dataset or learned model",
                        "no accuracy, coverage, H1/H2/H3, or efficiency claim"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
