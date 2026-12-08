#!/usr/bin/env python3
"""Generate an authored-record compiler fixture; no QUITE payload is read."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from record import compile_record, parse_record

RECORDS = (
    "type:ad; body:none; outcomes:weather=sunny@0.700,weather=cloudy@0.200; residual:0.100",
    "type:ad; body:weather=sunny; outcomes:light=on@0.600,light=off@0.300; residual:0.100",
    "type:rule; p:0.800; head:road=safe; body:weather=sunny",
    "type:rule; p:0.400; head:road=safe; body:not weather=cloudy",
)
QE_RECORDS = (
    "type:qe; evidence:none; query:road=safe",
    "type:qe; evidence:not weather=cloudy; query:road=safe",
    "type:qe; evidence:not weather=sunny; query:not road=safe",
    "type:qe; evidence:weather=sunny; query:light=on",
    "type:qe; evidence:not weather=sunny; query:not light=on",
    "type:qe; evidence:none; query:light=on",
)
EXPECTED_COMPILED_RULES = (
    "0.700::state(weather,sunny); 0.200::state(weather,cloudy).\n"
    "0.600::state(light,on); 0.300::state(light,off) :- state(weather,sunny).\n"
    "0.800::state(road,safe) :- state(weather,sunny).\n"
    "0.400::state(road,safe) :- not state(weather,cloudy)."
)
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
INVALID = (
    "type:rule; p:0.8; head:x=true; body:none",
    "type:rule; p:0.800; head:not x=true; body:none",
    "type:rule; p:0.800; head:x=true; body:none; extra:y",
    "type:ad; body:none; outcomes:x=a@0.700,x=b@0.200; residual:0.000",
    "type:ad; body:none; outcomes:x=a@0.700,x=b@0.200; residual:0.200",
    "type:qe; evidence:x=true,x=true; query:y=true",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    compiled_rules = [compile_record(x) for x in RECORDS]
    if "\n".join(compiled_rules) != EXPECTED_COMPILED_RULES:
        raise SystemExit("AUTHORED_COMPILER_OUTPUT_MISMATCH")
    compiled_qes = [compile_record(x) for x in QE_RECORDS]
    rejected = 0
    for item in INVALID:
        try:
            parse_record(item)
        except ValueError:
            rejected += 1
        else:
            raise SystemExit("INVALID_AUTHORED_RECORD_ACCEPTED")
    data = {
        "status": "FIXTURE_GENERATED_AWAITING_INDEPENDENT_SOLVER_REPLAY",
        "scope": "project-authored synthetic mechanics; no dataset, labels, model, or benchmark",
        "records": list(RECORDS), "compiled_rules": compiled_rules,
        "qe_records": list(QE_RECORDS), "compiled_qes": compiled_qes,
        "independent_oracle_rules": ORACLE_RULES,
        "independent_oracle_qe_suffixes": list(ORACLE_QE_SUFFIXES),
        "invalid_records_rejected": rejected,
        "expected_answer_count": len(QE_RECORDS),
        "benchmark_claim": False,
    }
    fixture = args.output / "fixture.json"
    fixture.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    root = Path(__file__).resolve().parents[2]
    parser_path = Path(__file__).with_name("record.py")
    generator_path = Path(__file__)
    manifest = {"study": "R80 typed-record authored mechanics fixture",
                "status": data["status"], "fixture_sha256": sha(fixture),
                "parser_sha256": sha(parser_path), "generator_sha256": sha(generator_path),
                "invalid_records_rejected": rejected, "payload_accessed": False,
                "model_run": False, "benchmark_claim": False}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
