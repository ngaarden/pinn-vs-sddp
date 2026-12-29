cd "$(dirname "$0")"; PY=$1; : > natt/fp/fast.log
for d in 1 2 3; do for K in 5 25 100; do timeout 90 $PY fp_fast.py $d $K 4 25 2>&1 | grep noder >> natt/fp/fast.log; done; done
echo slutt >> natt/fp/fast.log
