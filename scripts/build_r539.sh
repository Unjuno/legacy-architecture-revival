#!/bin/bash
set -eu
mkdir -p "$1"
flags=(-std=c++17 -O3 -Wall -Wextra -Werror -mavx512f -mavx512bw -mavx512vl)
g++ "${flags[@]}" scripts/r539.cpp -o "$1/scan"
g++ "${flags[@]}" -DBUCKET scripts/r539.cpp -o "$1/bucket"
