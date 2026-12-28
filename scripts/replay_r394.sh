#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p"/*; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -DR382_PACKED -DR383 -DR389 -DR390 -DR391 -DR392 -DR393 -DR394 "$d/r381.cpp" -o "$p/worker"
g++ -std=c++17 -I"$d" scripts/test_r383.cpp -o "$p/check"
"$p/check"
python "$d/r394.py" "$out" "$p"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -DR382_PACKED -DR394 -I"$d" scripts/test_r394.cpp -o "$p/panel"
"$p/panel"
python scripts/check_r394.py "$out"
