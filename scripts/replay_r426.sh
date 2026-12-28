#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r426.cpp" -o "$p/worker"
mkdir "$p/run"
python "$d/r425.py" "$out" "$p/run" 2>"$p/resize" || { cat "$p/resize" >&2; exit 1; }
mv "$p/resize" "$out/resize.txt"
python scripts/check_r426.py "$out"
