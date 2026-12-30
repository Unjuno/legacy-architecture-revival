#!/bin/bash
# Run from repository root with a fresh output path.
set -eu
out=${1:?provide an unused output directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r232.cpp" -o "$p/search.so"
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$out" "$p/search.so" --r232
python "$d/r188_deploy.py" "$out" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$out"
python scripts/r188_analysis.py "$out" > "$out/audit.json"
python scripts/r196_cost.py "$out"
python scripts/check_r200_dispatch.py "$p/bench.so"
