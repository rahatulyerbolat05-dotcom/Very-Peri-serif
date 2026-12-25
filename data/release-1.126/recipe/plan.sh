#!/bin/bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 VERY_PERI_REPO="${VERY_PERI_REPO:-$(cd "$HERE/../../.." && pwd)}"
mkdir -p "${1:?рабочая папка}"
cp "$HERE"/*.py "$1"
cd "$1"
python3 draw26.py outlines26.json
for K in Regular Italic; do python3 build26.py shapes $K & done; wait
for K in Regular Italic; do for T in AA aa Aa aA; do echo $K $T shapes/$K.ttf sp-$K-$T.json; done; done | xargs -P 4 -L 1 python3 space26.py
for K in Regular Italic; do python3 fit26.py $K shapes/$K.ttf letters-$K.json & done; wait
python3 gather26.py spacing26.json letters-Regular.json letters-Italic.json
for K in Regular Italic; do python3 build26.py letters $K & done; wait
for K in Regular Italic; do for W in b a; do echo $K letters/$K.ttf punct-$K-$W.json $W; done; done | xargs -P 4 -L 1 python3 punct26.py > punct.txt
for K in Regular Italic; do python3 join26.py $K shapes/$K.ttf set-$K.json letters-$K.json punct-$K-b.json punct-$K-a.json & done; wait
python3 gather26.py spacing26.json set-Regular.json set-Italic.json
for N in outlines26.json spacing26.json; do cmp $N "$HERE/$N"; done
