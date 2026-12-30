#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
python "$d/r297.py" "$out"
python scripts/test_r297.py "$out" > "$out/oracle.jsonl"
python scripts/r297_analysis.py "$out" > "$out/summary.json"
