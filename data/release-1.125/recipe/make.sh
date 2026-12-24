#!/bin/bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 VERY_PERI_REPO="${VERY_PERI_REPO:-$(cd "$HERE/../../.." && pwd)}"
OUT="$(mkdir -p "${1:?папка для мастеров}" && cd "$1" && pwd)"
cd "$HERE"
for K in Regular Italic; do python3 build25.py "$OUT" $K & done; wait
for K in Regular Italic; do cmp "$OUT/$K.ttf" "../masters/$K.ttf"; done
export VERY_PERI_MASTERS="$OUT"
for K in Regular Italic; do for P in 0 1; do echo $K $P 2 "$OUT"; done; done | xargs -P 4 -L 1 python3 check25.py
for K in Regular Italic; do python3 hit25.py $K "$OUT" & python3 check_latin.py $K & done; wait
