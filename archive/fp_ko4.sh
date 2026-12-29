cd "$(dirname "$0")"; export CORES=F0
until [ -f kutt/fp/kas_n4_d2_3x7_60.json ]; do sleep 1; done; sleep 1
echo "kas 2 3x7 $(date +%H:%M:%S)" >> natt/fp/ko3.ferdig
python fp_eksport.py par 2 5x13 60 48 900 > natt/fp/sddp_par_d2_5x13.log 2>&1; echo "par 2 5x13 $(date +%H:%M:%S)" >> natt/fp/ko3.ferdig
: > natt/fp/fast.log
for a in "2 5" "2 25" "2 100" "1 5" "1 25" "1 100"; do timeout 90 $1 fp_fast.py $a 4 25 2>&1 | grep noder >> natt/fp/fast.log; done
echo slutt >> natt/fp/ko3.ferdig
