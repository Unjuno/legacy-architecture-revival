#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/worker.so" "$p/select.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -shared -fPIC "$d/r375_solve.cpp" -o "$p/worker.so"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r375.cpp" -o "$p/select.so"
timeout 300 python "$d/r375.py" "$out" "$p/select.so" "$p/worker.so"
python scripts/test_r375.py "$out"
python scripts/r375_analysis.py "$out" > "$out/summary.json"
