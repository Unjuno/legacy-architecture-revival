#!/usr/bin/env python3
"""Temporary generated-world smoke for the H3 marker/MLP runner."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_generator():
    spec = importlib.util.spec_from_file_location("h3_runner_fixture_generator", ROOT / "scripts/generate_controlled_property_inheritance.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load synthetic world generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def run() -> dict:
    generator = load_generator()
    cases = {}
    with tempfile.TemporaryDirectory(prefix="controlled_property_h3_runner_") as temp:
        root = Path(temp)
        fit_path, eval_path = root / "fit.jsonl", root / "eval.jsonl"
        fit_path.write_text("")
        eval_path.write_text("")
        for partition, path in (("train", fit_path), ("development", eval_path)):
            with path.open("w", encoding="utf-8") as stream:
                for entities in (16, 64):
                    world = generator.build_world(11, partition, entities, 0)
                    stream.write(json.dumps(world, sort_keys=True) + "\n")
        output = root / "out"
        command = [sys.executable, str(ROOT / "scripts/run_controlled_property_h3.py"),
                   "--fit-worlds", str(fit_path), "--worlds", str(eval_path),
                   "--output-dir", str(output), "--mode", "mechanics-only"]
        proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
        report = json.loads((output / "runner_report.json").read_text()) if (output / "runner_report.json").exists() else {}
        predictions = read_jsonl(output / "predictions.jsonl") if (output / "predictions.jsonl").exists() else []
        timings = read_jsonl(output / "timing_records.jsonl") if (output / "timing_records.jsonl").exists() else []
        prediction_replay_path, timing_replay_path, extraction_replay_path = (root / "prediction_replay.json", root / "timing_replay.json", root / "extraction_replay.json")
        prediction_replay = subprocess.run([
            sys.executable, str(ROOT / "scripts/verify_controlled_property_predictions.py"),
            "--worlds", str(eval_path), "--predictions", str(output / "predictions.jsonl"),
            "--report", str(prediction_replay_path), "--expected-routes", "E,G",
        ], cwd=ROOT, capture_output=True, text=True, check=False)
        timing_replay = subprocess.run([
            sys.executable, str(ROOT / "scripts/verify_controlled_property_timings.py"),
            "--worlds", str(eval_path), "--predictions", str(output / "predictions.jsonl"),
            "--timing-records", str(output / "timing_records.jsonl"), "--report", str(timing_replay_path),
        ], cwd=ROOT, capture_output=True, text=True, check=False)
        extraction_replay = subprocess.run([
            sys.executable, str(ROOT / "scripts/verify_controlled_property_extractions.py"),
            "--worlds", str(eval_path), "--extractions", str(output / "extractions.jsonl"),
            "--report", str(extraction_replay_path), "--expected-routes", "E,G",
        ], cwd=ROOT, capture_output=True, text=True, check=False)
        prediction_report = json.loads(prediction_replay_path.read_text()) if prediction_replay_path.exists() else {}
        timing_report = json.loads(timing_replay_path.read_text()) if timing_replay_path.exists() else {}
        extraction_report = json.loads(extraction_replay_path.read_text()) if extraction_replay_path.exists() else {}
        groups = {(row["world_id"], row["route"], row["cell"]) for row in predictions}
        timing_groups = {(row["world_id"], row["route"], row["cell"]) for row in timings}
        component_sums = all(sum(row["components_ns"].values()) == row["elapsed_wall_ns"] for row in timings)
        expected_groups = {
            (world["world_id"], route, str(q))
            for world in read_jsonl(eval_path)
            for route in ("E", "G")
            for q in ({16: (1, 4, 16), 64: (1, 16, 64)}[world["scale"]["entities"]])
        }
        cases["registered_h3_training_and_independent_replay"] = {
            "pass": proc.returncode == 0 and groups == timing_groups == expected_groups and component_sums and len(report.get("learned_artifacts", [])) == 2 and prediction_replay.returncode == 0 and timing_replay.returncode == 0 and extraction_replay.returncode == 0,
            "returncode": proc.returncode,
            "checks": {"route_cell_coverage": groups == expected_groups, "timing_pair_coverage": timing_groups == expected_groups,
                       "component_sums_match_elapsed": component_sums, "two_scale_heads_saved": len(report.get("learned_artifacts", [])) == 2,
                       "mechanics_status_labeled": report.get("status") == "PASS_MECHANICS_ONLY",
                       "prediction_replay_pass": prediction_replay.returncode == 0 and prediction_report.get("status") == "PASS",
                       "timing_replay_pass": timing_replay.returncode == 0 and timing_report.get("status") == "PASS",
                       "extraction_replay_pass": extraction_replay.returncode == 0 and extraction_report.get("status") == "PASS"},
        }

        confirmation_fit, confirmation_eval = root / "confirmation_fit.jsonl", root / "confirmation_eval.jsonl"
        with confirmation_fit.open("w", encoding="utf-8") as stream:
            stream.write(json.dumps(generator.build_world(11, "train", 16, 0), sort_keys=True) + "\n")
            stream.write(json.dumps(generator.build_world(11, "train", 64, 0), sort_keys=True) + "\n")
        with confirmation_eval.open("w", encoding="utf-8") as stream:
            stream.write(json.dumps(generator.build_world(11, "confirmation", 16, 0), sort_keys=True) + "\n")
            stream.write(json.dumps(generator.build_world(11, "confirmation", 64, 0), sort_keys=True) + "\n")
        confirmation_output = root / "blocked_confirmation"
        blocked = subprocess.run([
            sys.executable, str(ROOT / "scripts/run_controlled_property_h3.py"),
            "--fit-worlds", str(confirmation_fit), "--worlds", str(confirmation_eval),
            "--output-dir", str(confirmation_output), "--mode", "mechanics-only",
        ], cwd=ROOT, capture_output=True, text=True, check=False)
        cases["confirmation_without_gate_or_development_manifest_rejected"] = {
            "pass": blocked.returncode != 0 and "confirmation requires registered mode" in blocked.stderr,
            "returncode": blocked.returncode,
            "stderr": blocked.stderr[-1000:],
        }
        return {
            "status": "PASS_MECHANICS_ONLY" if all(case["pass"] for case in cases.values()) else "FAIL_MECHANICS",
            "scope": "two temporary generated worlds and one seed; no registered data or hypothesis outcome",
            "command": command,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr[-2000:],
            "cases": cases,
            "prediction_rows": len(predictions), "timing_records": len(timings),
            "replay_errors": {"prediction": prediction_report.get("errors"), "timing": timing_report.get("errors"),
                              "extraction": extraction_report.get("integrity_errors")},
        }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
