#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/worker.so" "$p/select.so" "$p/audit.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 "$d/r367.cpp" -o "$p/worker.so"
timeout 300 python "$d/r380.py" "$out" "$p/worker.so"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r367.cpp -o "$p/audit.so"
python scripts/test_r380.py "$out" "$p/audit.so"
python scripts/r380_analysis.py "$out" > "$out/summary.json"
python scripts/r380_sensitivity.py "$out" > "$out/sensitivity.json"
