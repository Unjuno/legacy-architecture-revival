#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/loss.so" "$p/worker" "$p/check.so"; rmdir "$p"' EXIT
g++ -O3 -std=c++17 -shared -fPIC "$d/r396.cpp" -o "$p/loss.so"
python "$d/r408.py" "$out" "$p/loss.so"
python scripts/check_r408.py "$out"
python scripts/r408_analysis.py "$out"
python scripts/r408_limits.py "$out"
