#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r440.cpp" -o "$p/worker"
python scripts/r441.py "$out" "$p/worker"
PYTHONPATH=scripts python -c 'from r441 import repeat_shifted,Path,sys; repeat_shifted(Path(sys.argv[1]),Path(sys.argv[2]))' "$out" "$p/worker"
