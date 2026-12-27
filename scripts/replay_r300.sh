#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/bench.so" "$p/direct.c" "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" -o "$p/search.so"
cc -O3 -Wall -Wextra -ffp-contract=off -shared -fPIC "$d"/{r248,r235,r187,dfa5}.c -o "$p/bench.so"
python scripts/test_r248.py "$p/bench.so"
python "$d/r300.py" "$out" "$p/search.so" "$p/bench.so"
python scripts/test_r300.py "$out"
python scripts/r300_analysis.py "$out" > "$out/summary.json"
