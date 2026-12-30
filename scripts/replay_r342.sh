#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r340.cpp" -o "$p/search.so"
python "$d/r342.py" "$out" "$p/search.so"
python scripts/test_r339.py "$out" --schedule
python scripts/r342_analysis.py "$out" > "$out/summary.json"
python scripts/r341_ties.py "$out" > "$out/ties.json"
python scripts/check_r342_compat.py "$p/search.so"
