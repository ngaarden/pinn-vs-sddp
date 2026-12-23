cd "$(dirname "$0")"; export CORES=F0; : > natt/fp/ko3.ferdig
en(){ python fp_eksport.py $1 $2 $3 $4 48 900 > natt/fp/sddp_$1_d$2_$3.log 2>&1; echo "$1 $2 $3 $(date +%H:%M:%S)" >> natt/fp/ko3.ferdig; }
en par 1 5 60; en par 2 3x7 60; en kas 1 5 60; en kas 2 3x7 60
echo sddp >> natt/fp/ko3.ferdig
bash fp_fast.sh $1
echo slutt >> natt/fp/ko3.ferdig
