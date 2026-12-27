#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r275.cpp" -o "$p/ask.so"
python "$d/r276.py" "$out" "$p/lib.so" "$p/ask.so"
python scripts/test_r275.py "$p/ask.so"
python scripts/test_r276.py "$out"
python scripts/r276_analysis.py "$out" > "$out/summary.json"
