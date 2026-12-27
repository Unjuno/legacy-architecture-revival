#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
mkdir "$out"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
python "$d/r265.py" "$out" "$p/lib.so" --r269
python "$d/r269.py" "$out"
python scripts/test_r269.py "$out"
python scripts/r269_analysis.py "$out" > "$out/summary.json"
python scripts/r269_sensitivity.py "$out" > "$out/sensitivity.json"
