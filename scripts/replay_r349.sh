#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/search.so" "$p/audit" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r349.cpp" -o "$p/search.so"
python "$d/r349.py" "$out" "$p/search.so"
g++ -std=c++17 -O3 "$d/r349_audit.cpp" -o "$p/audit"
python scripts/test_r349.py "$out" "$p/audit"
python scripts/r349_analysis.py "$out" > "$out/summary.json"
python scripts/r349_diagnose.py "$out" > "$out/diagnosis.json"
python scripts/r349_compat.py "$p/search.so"
