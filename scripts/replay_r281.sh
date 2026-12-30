#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/lib.so" && unlink "$p/ask.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r275.cpp" -o "$p/ask.so"
python "$d/r280.py" "$out" "$p/lib.so" "$p/ask.so" --r281
python scripts/test_r275.py "$p/ask.so"
python scripts/test_r280.py "$out" "$p/lib.so" --r281
python scripts/r280_analysis.py "$out" --r281 > "$out/summary.json"
python scripts/r281_gap.py "$out" > "$out/gap.json"
