#!/bin/bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 VERY_PERI_REPO="${VERY_PERI_REPO:-$(cd "$HERE/../../.." && pwd)}"
mkdir -p "${1:?рабочая папка}"
cp "$HERE"/*.py "$1"
cd "$1"
python3 plan25.py
for K in Regular Italic; do python3 build25.py t25 $K & done; wait
python3 unreach25.py
for K in Regular Italic; do for T in AA aa Aa aA; do for P in 0 1; do echo $K $T $P 2 t25/$K.ttf a; done; done; done | xargs -P 4 -L 1 python3 space25.py
python3 fit25.py a
cp spacing25.json letters25.json
for K in Regular Italic; do python3 build25.py t25s $K & done; wait
for K in Regular Italic; do python3 punct25.py $K t25s/$K.ttf > /dev/null & done; wait
for K in Regular Italic; do python3 merge25.py $K & done; wait
python3 join25.py spacing25.json space-Regular.json space-Italic.json
for K in Regular Italic; do python3 build25.py t25p $K & done; wait
for K in Regular Italic; do python3 settle25.py $K spacing25.json t25p/$K.ttf set-$K.json & done; wait
python3 join25.py spacing25.json set-Regular.json set-Italic.json
for N in outlines25.json spacing25.json; do cmp $N "$HERE/$N"; done
