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
python "$d/r282_fit.py" "$out" "$p/lib.so" "$p/ask.so"
python scripts/r282_overlap.py "$out" > "$out/overlap.json"
python scripts/test_r280.py "$out" "$p/lib.so" --r282
bash scripts/deploy_r282.sh "$out"
