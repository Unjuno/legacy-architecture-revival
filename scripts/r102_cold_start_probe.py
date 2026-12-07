#!/usr/bin/env python3
"""Measure fresh-process Python, framework import, and checkpoint load costs."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

started = time.perf_counter_ns()
import torch
framework_import_ns = time.perf_counter_ns() - started

parser = argparse.ArgumentParser()
parser.add_argument("--checkpoint", required=True)
args = parser.parse_args()
started = time.perf_counter_ns()
from experiments.faustus_r102.route import load_model
model = load_model(args.checkpoint)
checkpoint_load_ns = time.perf_counter_ns() - started
print(json.dumps({"python_executable": sys.executable,
                  "torch_version": torch.__version__,
                  "framework_import_ns": framework_import_ns,
                  "checkpoint_load_ns": checkpoint_load_ns,
                  "parameter_count": sum(int(p.numel()) for p in model.parameters()),
                  "scope": "fresh child process; includes framework/model imports in import time"}))
