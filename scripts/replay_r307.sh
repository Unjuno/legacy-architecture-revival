#!/bin/bash
set -eu
out=${1:?fresh directory}
mkdir "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/search.so"; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r307.cpp" "$d/r294.cpp" -o "$p/search.so"
{ git rev-parse HEAD; grep -m1 'model name' /proc/cpuinfo; g++ -dumpfullversion; python -V; python -c 'import scipy,numpy,os; print(scipy.__version__,numpy.__version__,min(os.sched_getaffinity(0)))'; } > "$out/meta.txt"
for pair in 30001:PLERD 30002:DRLEP 30003:ELPDR; do
    for a in $(echo "${pair#*:}" | grep -o .); do
        python "$d/r307.py" "$out" "$p/search.so" "$a" "${pair%:*}"
    done
done
python scripts/test_r307.py "$out"
python scripts/r307_analysis.py "$out" > "$out/summary.json"
