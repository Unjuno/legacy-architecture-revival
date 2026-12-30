#!/bin/bash
set -eu
out=${1:?fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/audit" "$p/full.so" "$p/plain.so"; rmdir "$p"' EXIT
flags=(-std=c++17 -O3 -mavx2 -mpopcnt)
g++ "${flags[@]}" -shared -fPIC "$d/r314.cpp" -o "$p/full.so"
g++ "${flags[@]}" -DR315_NO_PANEL -shared -fPIC "$d/r314.cpp" -o "$p/plain.so"
python "$d/r315.py" "$out" "$p/full.so" "$p/plain.so"
python scripts/test_r315.py "$out"
python scripts/r315_analysis.py "$out" > "$out/summary.json"
for mode in -UR315_NO_PANEL -DR315_NO_PANEL; do
    g++ "${flags[@]}" "$mode" scripts/test_r314.cpp -o "$p/audit"
    python -c 'import json;print(*json.load(open("results/r152/panels.json"))["panel"])' | "$p/audit"
done
