#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r325.cpp" -o "$p/search.so"
python "$d/r326.py" "$out" "$p/search.so"
python scripts/test_r326.py "$out"
python scripts/r326_analysis.py "$out" > "$out/summary.json"
python scripts/r326_diagnostics.py "$out" > "$out/diagnostics.json"
