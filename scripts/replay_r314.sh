#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/audit" "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r314.cpp" -o "$p/search.so"
python "$d/r314.py" "$out" "$p/search.so"
python scripts/test_r314.py "$out"
python scripts/r314_analysis.py "$out" > "$out/summary.json"
g++ -std=c++17 -O3 -mavx2 -mpopcnt scripts/test_r314.cpp -o "$p/audit"
python -c 'import json;print(*json.load(open("results/r152/panels.json"))["panel"])' | "$p/audit"
