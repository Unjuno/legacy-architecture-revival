#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p"/*; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -O3 -std=c++17 -shared -fPIC "$d/r403.cpp" -o "$p/solve.so"
python "$d/r405.py" "$out" "$p/solve.so"
g++ -O3 -std=c++17 -shared -fPIC -I"$d" scripts/check_r401.cpp -o "$p/check.so"
python scripts/check_r405.py "$out" "$p/check.so"
python scripts/r405_analysis.py "$out"
python scripts/r405_overlap.py "$out"
