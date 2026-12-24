set -e
cd "$(dirname "$0")"
python master21.py | cut -c1-110
python clear21.py Regular Regular.ttf > clear-Regular.txt & python clear21.py Italic Italic.ttf > clear-Italic.txt & wait
head -qn1 clear-Regular.txt clear-Italic.txt
python free21.py
python hint21.py Regular | cut -c1-90 & python hint21.py Italic | cut -c1-90 & wait
for K in Regular Italic; do cp n-$K.ttf data/release-1.121/masters/$K.ttf; done
python manifest21.py | cut -c1-900 | grep -v "разброс"
