#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/search.so" "$p/check.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r360.cpp" -o "$p/search.so"
python "$d/r360.py" "$out" "$p/search.so"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r359.cpp -o "$p/check.so"
python scripts/test_r360.py "$out" "$p/check.so"
python scripts/r360_analysis.py "$out" > "$out/summary.json"
python scripts/r360_misses.py "$out" > "$out/misses.json"
