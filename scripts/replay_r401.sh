#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/loss.so" "$p/worker" "$p/check.so"; rmdir "$p"' EXIT
g++ -O3 -std=c++17 -shared -fPIC "$d/r396.cpp" -o "$p/loss.so"
g++ -O3 -std=c++17 "$d/r401.cpp" -o "$p/worker"
g++ -O3 -std=c++17 -shared -fPIC -I"$d" scripts/check_r401.cpp -o "$p/check.so"
python "$d/r401.py" "$out" "$p/worker" "$p/loss.so"
python scripts/check_r401.py "$out" "$p/check.so"
