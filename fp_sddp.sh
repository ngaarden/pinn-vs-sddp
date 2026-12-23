cd "$(dirname "$0")";export CORES=F0
en(){ python fp_eksport.py $1 $2 $3 $4 48 900 > natt/fp/sddp_$1_d$2_$3.log 2>&1; echo "$1 $2 $3 $(date +%H:%M:%S)" >> natt/fp/sddp.ferdig; }
en par 2 5x3 60; en par 3 3x3x3 60; en kas 2 5x3 60; en kas 3 3x3x3 60; en par 3 5x3x3 60; en par 4 3x3x3x3 40; en kas 4 3x3x3x3 40
echo slutt >> natt/fp/sddp.ferdig
