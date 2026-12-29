#!/bin/bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 VERY_PERI_REPO="${VERY_PERI_REPO:-$(cd "$HERE/../../.." && pwd)}"
OUT="$(mkdir -p "${1:?папка для мастеров}" && cd "$1" && pwd)"
cd "$HERE"
for K in Regular Italic; do python3 build27.py "$OUT" $K & done; wait
for K in Regular Italic; do cmp "$OUT/$K.ttf" "../masters/$K.ttf"; done
python3 light27.py "$OUT" "$OUT/thin.json" 4
cmp "$OUT/thin.json" ../thin.json
echo "мастера и тонкое положение оси повторены байт в байт"
