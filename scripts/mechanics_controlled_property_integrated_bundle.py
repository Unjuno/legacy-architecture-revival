#!/usr/bin/env python3
"""Run a disposable one-seed integrated mechanics bundle for A/B/C/D/E/G/O.

This harness intentionally cannot run registered data. It generates 100 small
development worlds for H2's fixed sampler, adds one large development world
for H3 coverage, and uses one synthetic train world per scale. Its output must
never be presented as a schema-v2 registered result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.generate_controlled_property_inheritance import build_world

ROUTES = ["A", "B", "C", "D", "E", "G", "O"]
H2_GROUPS = "11:development"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def run(command: list[str], log_path: Path) -> None:
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    log_path.write_text(
        json.dumps({"command": command, "returncode": result.returncode,
                    "stdout": result.stdout, "stderr": result.stderr}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    if result.returncode:
        raise RuntimeError(f"subprocess failed ({result.returncode}); details in {log_path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--minilm-dir", type=Path)
    parser.add_argument("--flan-dir", type=Path)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error(f"refusing to overwrite nonempty output directory: {output}")
    output.mkdir(parents=True, exist_ok=True)
    (output / "routes").mkdir()
    (output / "logs").mkdir()

    fit_worlds = [build_world(11, "train", scale, 0) for scale in (16, 64)]
    eval_worlds = [build_world(11, "development", 16, index) for index in range(100)]
    eval_worlds.append(build_world(11, "development", 64, 0))
    fit_path, worlds_path = output / "fit_worlds.jsonl", output / "worlds.jsonl"
    write_jsonl(fit_path, fit_worlds)
    write_jsonl(worlds_path, eval_worlds)

    route_specs = [
        ("h1", [sys.executable, "scripts/run_controlled_property_h1.py", "--fit-worlds", str(fit_path),
                "--worlds", str(worlds_path), "--output-dir", str(output / "routes" / "h1"),
                "--mode", "mechanics-only"] + ( ["--model-dir", str(args.minilm_dir.resolve(strict=True))] if args.minilm_dir else [] )),
        ("h2", [sys.executable, "scripts/run_controlled_property_h2.py", "--worlds", str(worlds_path),
                "--output-dir", str(output / "routes" / "h2"), "--mode", "mechanics-only"] +
                (["--model-dir", str(args.flan_dir.resolve(strict=True))] if args.flan_dir else [])),
        ("h3", [sys.executable, "scripts/run_controlled_property_h3.py", "--fit-worlds", str(fit_path),
                "--worlds", str(worlds_path), "--output-dir", str(output / "routes" / "h3"),
                "--mode", "mechanics-only"]),
        ("o", [sys.executable, "scripts/run_controlled_property_o.py", "--worlds", str(worlds_path),
               "--output-dir", str(output / "routes" / "o"), "--mode", "mechanics-only"]),
    ]
    for name, command in route_specs:
        run(command, output / "logs" / f"{name}.json")

    prediction_rows, extraction_rows, timing_rows = [], [], []
    for name in ("h1", "h2", "h3", "o"):
        route_dir = output / "routes" / name
        for filename, target in (("predictions.jsonl", prediction_rows), ("extractions.jsonl", extraction_rows),
                                 ("timing_records.jsonl", timing_rows)):
            with (route_dir / filename).open(encoding="utf-8") as stream:
                target.extend(json.loads(line) for line in stream)
    predictions_path, extractions_path, timings_path = (
        output / "predictions.jsonl", output / "extractions.jsonl", output / "timing_records.jsonl")
    write_jsonl(predictions_path, prediction_rows)
    write_jsonl(extractions_path, extraction_rows)
    write_jsonl(timings_path, timing_rows)

    replay_specs = [
        ("prediction_replay", [sys.executable, "scripts/verify_controlled_property_predictions.py", "--worlds", str(worlds_path),
                               "--predictions", str(predictions_path), "--report", str(output / "prediction_replay.json"),
                               "--expected-routes", ",".join(ROUTES), "--expected-h2-groups", H2_GROUPS]),
        ("extraction_replay", [sys.executable, "scripts/verify_controlled_property_extractions.py", "--worlds", str(worlds_path),
                               "--extractions", str(extractions_path), "--report", str(output / "extraction_replay.json"),
                               "--expected-routes", ",".join(ROUTES), "--expected-h2-groups", H2_GROUPS]),
        ("timing_replay", [sys.executable, "scripts/verify_controlled_property_timings.py", "--worlds", str(worlds_path),
                           "--predictions", str(predictions_path), "--timing-records", str(timings_path),
                           "--report", str(output / "timing_replay.json")]),
    ]
    replay_statuses = {}
    for name, command in replay_specs:
        try:
            run(command, output / "logs" / f"{name}.json")
        except RuntimeError:
            replay_statuses[name] = "FAIL"
        else:
            replay = json.loads((output / f"{name}.json").read_text(encoding="utf-8"))
            replay_statuses[name] = replay.get("status")
    route_reports = {}
    for name in ("h1", "h2", "h3", "o"):
        route_reports[name] = json.loads((output / "routes" / name / "runner_report.json").read_text(encoding="utf-8"))
    summary = {
        "status": "PASS_MECHANICS_ONLY" if all(value == "PASS" for value in replay_statuses.values()) else "FAIL_MECHANICS",
        "registered_result": False,
        "route_inventory": ROUTES,
        "h2_groups": [H2_GROUPS],
        "fit_world_count": len(fit_worlds), "evaluation_world_count": len(eval_worlds),
        "world_counts": {"development_16": 100, "development_64": 1, "train_16": 1, "train_64": 1},
        "prediction_count": len(prediction_rows), "extraction_record_count": len(extraction_rows),
        "timing_group_count": len(timing_rows), "replay_statuses": replay_statuses,
        "route_statuses": {name: report.get("status") for name, report in route_reports.items()},
        "inputs_sha256": {"fit_worlds": sha256(fit_path), "worlds": sha256(worlds_path)},
        "outputs_sha256": {"predictions": sha256(predictions_path), "extractions": sha256(extractions_path),
                            "timing_records": sha256(timings_path)},
        "limitation": "synthetic one-seed mechanics only; no schema-v2 inventory pass, hypothesis decision, or confirmation authorization",
    }
    (output / "mechanics_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("status", "route_inventory", "prediction_count", "extraction_record_count", "timing_group_count", "replay_statuses")}, sort_keys=True))
    return 0 if summary["status"] == "PASS_MECHANICS_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
