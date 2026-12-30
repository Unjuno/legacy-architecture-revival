#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/search.so" "$p/rank" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r345.cpp" -o "$p/search.so"
python "$d/r345.py" "$out" "$p/search.so"
python scripts/test_r345.py "$out"
g++ -std=c++17 -O3 "$d/r345_audit.cpp" -o "$p/rank"
python scripts/r345_rank.py "$out" "$p/rank"
python scripts/r345_analysis.py "$out" > "$out/summary.json"
python scripts/r345_diagnose.py "$out" > "$out/diagnosis.json"
