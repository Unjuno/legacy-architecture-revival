"""Run a data-free sentence smoke with the actual local WordNet A provider."""
from __future__ import annotations

import json
from pathlib import Path
import platform
import resource
import sys
import time

import en_core_web_sm
import spacy

from .provider_interface_mechanics import Evidence, execute_pair
from .whic_provider_adapters import ParsedNounOnlyStaticProvider, WordNetNounProvider


ROOT = Path(__file__).resolve().parents[2]
DB = Path("/tmp/legacy-wn30/dict")
TABLE = json.loads((ROOT / "results/natlog_five_relation_mechanics_20261210_attempt001/audit.json").read_text())[
    "conservative_composition_table"
]
CASES = (
    {"id": "W1", "p": "Some dog barks.", "h": "Some animal barks.", "pt": "dog", "ht": "animal"},
    {"id": "W2", "p": "Every dog barks.", "h": "Every animal barks.", "pt": "dog", "ht": "animal"},
    {"id": "W3", "p": "Some animal barks.", "h": "Some dog barks.", "pt": "animal", "ht": "dog"},
    {"id": "S1", "p": "Tallest dogs bark.", "h": "Tallest animals bark.", "pt": "dogs", "ht": "animals"},
    {"id": "S2", "p": "The dog barks.", "h": "The animal barks.", "pt": "dog", "ht": "animal"},
)


class CountingProvider:
    def __init__(self, wrapped):
        self.wrapped = wrapped
        self.calls = 0

    def __call__(self, query):
        self.calls += 1
        return self.wrapped(query)


class FallbackProvider:
    def __init__(self):
        self.calls = 0

    def __call__(self, _query):
        self.calls += 1
        return Evidence.FALLBACK_REQUIRED


def run():
    process_start = time.perf_counter()
    start = time.perf_counter()
    nlp = spacy.load("en_core_web_sm")
    parser_load_seconds = time.perf_counter() - start
    start = time.perf_counter()
    wordnet = WordNetNounProvider(DB)
    wordnet_load_seconds = time.perf_counter() - start
    static = ParsedNounOnlyStaticProvider(nlp, wordnet)

    outputs = []
    for case in CASES:
        primary = FallbackProvider() if case["id"] == "W1" else CountingProvider(static)
        fallback = CountingProvider(static) if case["id"] == "W1" else None
        t0 = time.perf_counter()
        result = execute_pair(nlp, TABLE, case["p"], case["h"], case["pt"], case["ht"], primary, fallback)
        outputs.append({"case_id": case["id"], "result": result,
                        "primary_calls": primary.calls,
                        "fallback_calls": fallback.calls if fallback else 0,
                        "route_seconds": time.perf_counter() - t0})

    return {
        "status": "RUN_COMPLETE_PENDING_INDEPENDENT_REPLAY",
        "plan": "research/NATLOG_SHARED_EXECUTOR_WORDNET_INTEGRATION_PLAN_20261210.md",
        "data_accessed": False,
        "wordnet_resource": "licensed local Princeton WordNet 3.0 noun files only",
        "wordnet_db_path": str(DB),
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_count": __import__("os").cpu_count(),
        "spacy_version": spacy.__version__,
        "model_version": en_core_web_sm.__version__,
        "parser_load_seconds": parser_load_seconds,
        "wordnet_load_seconds": wordnet_load_seconds,
        "cases": outputs,
        "process_wall_seconds": time.perf_counter() - process_start,
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limitations": ["authored mechanics cases", "dog/animal relation already observed in prior WordNet preflight",
                        "no real learned B/C artifact loaded", "not accuracy, coverage, H1/H2/H3 or efficiency evidence"],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
