set -e
python build12.py | grep -v "^cp\|ranges"
python patch12.py Regular & python patch12.py Italic & wait
python kern12.py Regular & python kern12.py Italic & wait
python hint12.py Regular & python hint12.py Italic & wait
python pack12.py Regular & python pack12.py Italic & wait
