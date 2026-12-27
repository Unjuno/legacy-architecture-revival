#!/bin/bash
set -eu
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/peak" && rmdir "$p"' EXIT
cc -Wall -Wextra -O3 -ffp-contract=off -DMEASURE -DR234 "$d/r187.c" "$d/dfa5.c" -o "$p/peak"
python scripts/deploy_r343.py "$1" "$p/peak"
