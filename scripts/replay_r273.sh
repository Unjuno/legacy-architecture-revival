#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
g++ -std=c++17 -O3 -mpopcnt -shared -fPIC "$d/r272.cpp" -o "$p/grouped.so"
python "$d/r273.py" "$out" "$p/lib.so" "$p/grouped.so"
python scripts/test_r273.py "$out"
python scripts/r273_analysis.py "$out" > "$out/summary.json"
