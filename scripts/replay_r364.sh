#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/search.so" "$p/check.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r364.cpp" -o "$p/search.so"
python "$d/r364.py" "$out" "$p/search.so"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r359.cpp -o "$p/check.so"
python scripts/test_r364.py "$out" "$p/check.so"
python scripts/r364_analysis.py "$out" > "$out/summary.json"
python scripts/r364_strata.py "$out" > "$out/strata.json"
