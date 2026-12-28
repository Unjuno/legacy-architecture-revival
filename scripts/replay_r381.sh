#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/worker" "$p/select.so" "$p/audit.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt "$d/r381.cpp" -o "$p/worker"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r375.cpp" -o "$p/select.so"
python "$d/r381.py" "$out" "$p/select.so" "$p/worker"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r381.cpp -o "$p/audit.so"
python scripts/test_r381.py "$out" "$p/audit.so"
python scripts/r381_analysis.py "$out" > "$out/summary.json"
python scripts/r381_membership.py "$out" > "$out/membership.json"
