#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p"/*; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -DR382_PACKED -DR383 -DR389 -DR390 -DR391 -DR392 -DR393 -DR394 -DR395 "$d/r381.cpp" -o "$p/worker"
g++ -std=c++17 -I"$d" scripts/test_r383.cpp -o "$p/check"
"$p/check"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r375.cpp" -o "$p/select.so"
g++ -std=c++17 -O3 -I"$d" scripts/test_r392.cpp -o "$p/slots"
"$p/slots"
python "$d/r400_panel.py" "$out" "$p"
g++ -std=c++17 -O3 -shared -fPIC -I"$d" scripts/check_r381.cpp -o "$p/audit.so"
python scripts/check_r400_panel.py "$out" "$p/audit.so"
g++ -O3 -std=c++17 -shared -fPIC "$d/r396.cpp" -o "$p/loss.so"
MKL_NUM_THREADS=1 python "$d/r400_fit.py" "$out" "$p/loss.so"
python scripts/check_r400.py "$out"
