#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR428 -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r427.cpp" -o "$p/worker"
python "$d/r427.py" "$out" "$p" CEPTLF
python scripts/check_r427.py "$out" --full
