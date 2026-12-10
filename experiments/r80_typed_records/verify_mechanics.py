#!/usr/bin/env python3
"""Independent solver parity check for the hand-authored mechanics fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

from problog import get_evaluatable
from problog.program import PrologString

ORACLE_RULES = (
    "0.700::weather_sunny; 0.200::weather_cloudy.\n"
    "0.600::light_on; 0.300::light_off :- weather_sunny.\n"
    "0.800::road_safe :- weather_sunny.\n"
    "0.400::road_safe :- not weather_cloudy.\n"
)
ORACLE_QE_SUFFIXES = (
    "query(road_safe).\n",
    "evidence(not weather_cloudy,true).\nquery(road_safe).\n",
    "evidence(not weather_sunny,true).\nquery(not road_safe).\n",
    "evidence(weather_sunny,true).\nquery(light_on).\n",
    "evidence(not weather_sunny,true).\nquery(not light_on).\n",
    "query(light_on).\n",
)
EXPECTED = (0.656, 0.820, 0.8666666666666667, 0.600, 1.000, 0.420)
EXPECTED_TYPED = (
    "0.700::state(weather,sunny); 0.200::state(weather,cloudy).\n"
    "0.600::state(light,on); 0.300::state(light,off) :- state(weather,sunny).\n"
    "0.800::state(road,safe) :- state(weather,sunny).\n"
    "0.400::state(road,safe) :- not state(weather,cloudy)."
)
EXPECTED_TYPED_QES = (
    "query(state(road,safe)).",
    "evidence(not state(weather,cloudy),true).\nquery(state(road,safe)).",
    "evidence(not state(weather,sunny),true).\nquery(not state(road,safe)).",
    "evidence(state(weather,sunny),true).\nquery(state(light,on)).",
    "evidence(not state(weather,sunny),true).\nquery(not state(light,on)).",
    "query(state(light,on)).",
)


def evaluate(program: str) -> float:
    values = get_evaluatable().create_from(PrologString(program)).evaluate()
    if len(values) != 1:
        raise ValueError(f"expected one query result, got {len(values)}")
    return float(next(iter(values.values())))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    raw = args.fixture.read_bytes()
    fixture = json.loads(raw)
    if tuple(fixture["compiled_rules"]) != tuple(EXPECTED_TYPED.splitlines()):
        raise SystemExit("TYPED_RULE_FIXTURE_MISMATCH")
    if tuple(fixture["compiled_qes"]) != EXPECTED_TYPED_QES:
        raise SystemExit("TYPED_QE_FIXTURE_MISMATCH")
    if tuple(fixture["independent_oracle_qe_suffixes"]) != ORACLE_QE_SUFFIXES:
        raise SystemExit("ORACLE_QUERY_FIXTURE_MISMATCH")
    rows = []
    for index, (typed_qe, oracle_suffix, expected) in enumerate(zip(EXPECTED_TYPED_QES, ORACLE_QE_SUFFIXES, EXPECTED)):
        typed = evaluate(EXPECTED_TYPED + "\n" + typed_qe + "\n")
        oracle = evaluate(ORACLE_RULES + oracle_suffix)
        if abs(typed - expected) > 1e-12 or abs(oracle - expected) > 1e-12:
            raise SystemExit(f"POSTERIOR_MISMATCH_{index}: typed={typed}, oracle={oracle}, expected={expected}")
        rows.append({"case": index, "typed_posterior": typed, "independent_oracle_posterior": oracle,
                     "expected": expected, "absolute_difference": abs(typed-oracle), "status": "PASS"})
    result = {"study": "R80 typed-record authored mechanics fixture",
              "status": "PASS_MECHANICS_ONLY", "problog_version": version("problog"),
              "fixture_sha256": hashlib.sha256(raw).hexdigest(), "cases": rows,
              "invalid_records_rejected_by_generator": fixture["invalid_records_rejected"],
              "payload_accessed": False, "model_run": False, "benchmark_claim": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
