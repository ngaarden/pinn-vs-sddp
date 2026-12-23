cd "$(dirname "$0")"; export CORES=F0; : > natt/fp/fri.ferdig
kj(){ python fp_eksport.py $1 $2 $3 $4 48 400 > natt/fp/fri_$1_d$2_$3.log 2>&1; echo "$1 $2 $3 $(date +%H:%M:%S)" >> natt/fp/fri.ferdig; }
export FP_FRI=1 FP_UT=kutt/fpr/
kj par 1 5 60; kj par 2 5x3 60; kj par 3 3x3x3 60; kj par 4 3x3x3x3 40
unset FP_FRI; export FP_UT=kutt/fp/; kj kas 4 3x3x3x3 40
echo slutt >> natt/fp/fri.ferdig
