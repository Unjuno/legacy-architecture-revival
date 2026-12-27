#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p/stream" "$p/select.so" "$p/audit.so"; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 "$d/r367.cpp" -o "$p/stream"
g++ -std=c++17 -O3 -shared -fPIC "$d/r348_score.cpp" -o "$p/select.so"
python "$d/r367.py" "$out" "$p/stream" "$p/select.so"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r367.cpp -o "$p/audit.so"
python scripts/test_r367.py "$out" "$p/audit.so"
python scripts/r367_analysis.py "$out" > "$out/summary.json"
