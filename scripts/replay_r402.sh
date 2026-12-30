#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
python experiments/faustus_minimal/dfa_reconstruction/r402.py "$out"
python scripts/check_r402.py "$out"
