#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r358.cpp" -o "$p/search.so"
python "$d/r358.py" "$out" "$p/search.so"
python scripts/test_r358.py "$out"
python scripts/r358_analysis.py "$out" > "$out/summary.json"
python scripts/check_r358_history.py "$p/search.so"
python scripts/r358_coverage.py "$out" > "$out/coverage.json"
