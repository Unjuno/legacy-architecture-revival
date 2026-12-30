#!/bin/bash
set -eu
mkdir -p "$1"
flags=(-std=c++17 -O3 -Wall -Wextra -Werror -mavx512f -mavx512bw -mavx512vl)
g++ "${flags[@]}" scripts/r538.cpp -o "$1/direct"
g++ "${flags[@]}" -DSHARED scripts/r538.cpp -o "$1/shared"
